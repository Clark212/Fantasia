"""0.6.4 Analogical Transfer: carry causal knowledge to a system whose variables have other names.

A new system's variables are matched to a known system's by how they behave, not by their names:
  `profile`           each variable's value distribution (from its design records as a target when it has them,
                      which no passive shift reaches; else passive) and each pair's passive mutual information;
  `map_variables`     scores every one-to-one mapping between variables with the same number of values and keeps
                      the cheapest (distribution distance + mutual-information mismatch); a handful of variables
                      makes the search exhaustive;
  `transfer_mapping`  uses the cheapest mapping only if its cost is within what a correct mapping costs in this
                      population at the target's budget (calibrated by the same search on earlier systems cut to that
                      budget), since choosing the best of many mappings would otherwise let an unrelated system fit;
  `renamed_layer`     a known layer with its records renamed through a mapping, so 0.6.3's guarded
                      MultiPopulationPrior can lend its knowledge; the prior's guards refuse a wrong mapping or an
                      unrelated system, as they refuse a foreign one.
"""
from __future__ import annotations

import itertools
import math
from collections import Counter

from .causal_layer import CausalLayer


def renamed_layer(layer: CausalLayer, mapping: dict) -> CausalLayer:
    """A copy of `layer` with every variable v renamed to mapping[v] (variables not in the mapping keep their names)."""
    m = lambda v: mapping.get(v, v)  # noqa: E731
    st = layer.state()
    st = dict(st, passive=[[t, {m(k): x for k, x in r.items()}] for t, r in st["passive"]],
              design={m(y): [[t, {m(k): x for k, x in s.items()}, val] for t, s, val in rows] for y, rows in st["design"].items()},
              do=[[m(x), xv, m(y), items] for x, xv, y, items in st["do"]],
              experiments=[[m(x), xv, n] for x, xv, n in st["experiments"]],
              since={m(k): t for k, t in st["since"].items()})
    return CausalLayer.from_state(st)


def profile(layers: list, variables: list[str]) -> tuple[dict, dict]:
    """({v: value distribution}, {(a, b): passive mutual information}) pooled over `layers` (one system, or a population
    of related systems with the same names)."""
    marg, mi = {}, {}
    for v in variables:
        c = Counter(val for lay in layers for _, val in lay._rows(v)) or Counter(r[v] for lay in layers for r in lay.passive_rows if v in r)
        n = sum(c.values()) or 1
        marg[v] = {a: k / n for a, k in c.items()}
    rows = [r for lay in layers for r in lay.passive_rows]
    for a, b in itertools.combinations(variables, 2):
        joint = Counter((r[a], r[b]) for r in rows if a in r and b in r)
        n = sum(joint.values())
        if not n:
            mi[(a, b)] = mi[(b, a)] = 0.0
            continue
        pa, pb = Counter(), Counter()
        for (x, y), k in joint.items():
            pa[x] += k
            pb[y] += k
        mi[(a, b)] = mi[(b, a)] = sum(k / n * math.log(k * n / (pa[x] * pb[y])) for (x, y), k in joint.items())
    return marg, mi


def map_variables(target: CausalLayer, t_vars: list[str], source_layers: list, s_vars: list[str],
                  with_runner_up: bool = False, top: int = 1):
    """(the cheapest one-to-one mapping target variable -> source variable among those with at least as many values,
    its cost), or (None, inf) when no such mapping exists. Cost = sum of total-variation distances between mapped value
    distributions + sum over pairs of |mutual information difference|. With top > 1: the `top` cheapest
    [(mapping, cost)], cheapest first."""
    tm, tmi = profile([target], t_vars)
    sm, smi = profile(source_layers, s_vars)
    t_k = {t: len(target.domain(t)) for t in t_vars}
    s_k = {s: max(len(lay.domain(s)) for lay in source_layers) for s in s_vars}
    ranked = []
    for perm in itertools.permutations(s_vars, len(t_vars)):
        if any(t_k[t] > s_k[s] for t, s in zip(t_vars, perm)):  # a few records may not show every value yet
            continue
        c = sum(0.5 * sum(abs(tm[t].get(a, 0) - sm[s].get(a, 0)) for a in set(tm[t]) | set(sm[s])) for t, s in zip(t_vars, perm))
        mapping = dict(zip(t_vars, perm))
        c += sum(abs(tmi[(a, b)] - smi[(mapping[a], mapping[b])]) for a, b in itertools.combinations(t_vars, 2))
        ranked.append((c, mapping))
    ranked.sort(key=lambda x: x[0])
    if top > 1:
        return [(m, c) for c, m in ranked[:top]]
    best, cost = (ranked[0][1], ranked[0][0]) if ranked else (None, math.inf)
    second = ranked[1][0] if len(ranked) > 1 else math.inf
    return (best, cost, second) if with_runner_up else (best, cost)


def surprise(prior, layer: CausalLayer, variables: list[str]) -> float:
    """Total surprise of the layer's design records under the prior's pooled cells (parents from its consensus graph):
    the sum of -log P(recorded value) (0.6.4 b; development only)."""
    edges, total = prior.consensus(variables), 0.0
    for v in variables:
        parents, dom = sorted(a for a, b in edges if b == v), layer.domain(v)
        for st, val in layer._rows(v):
            if all(p in st for p in parents):
                pop = prior.cell_dist(v, parents, tuple(st[p] for p in parents), dom)
                if pop is not None:
                    total -= math.log(max(pop[0].get(val, 0.0), 1e-6))
    return total


def _subsample(layer: CausalLayer, n_passive: int, n_design: int, rnd) -> CausalLayer:
    """`layer` with only n_passive of its passive records and n_design of its design records (whole designs)."""
    st = layer.state()
    times = sorted({t for rows in st["design"].values() for t, _, _ in rows})
    keep = set(rnd.sample(times, min(n_design, len(times))))
    st = dict(st, passive=st["passive"][:n_passive],
              design={y: [r for r in rows if r[0] in keep] for y, rows in st["design"].items()})
    return CausalLayer.from_state(st)


def transfer_mapping(target: CausalLayer, t_vars: list[str], source_layers: list, s_vars: list[str], seed: int = 0,
                     prior=None, top: int = 5):
    """(mapping or None, details). The cheapest mapping is used only if its cost is no worse than what a correct
    mapping costs in this population at the target's budget: each earlier system, cut to the target's record counts,
    is mapped against the others by the same search (so the search's own selection is in the reference too). A
    target no earlier system's cost reaches is not taken to be an analogue, and nothing is transferred.
    0.6.4 b: with `prior` (a MultiPopulationPrior of the source layers, in their names), the mapping is chosen among
    the `top` cheapest as the one under which the target, renamed into the source's names, is least surprising to the
    prior (`surprise`), not by cost alone; ties go to the cheaper mapping."""
    import random
    if prior is None:
        mapping, cost = map_variables(target, t_vars, source_layers, s_vars)
    else:
        ranked = map_variables(target, t_vars, source_layers, s_vars, top=top)
        fit = [(-surprise(prior, renamed_layer(target, m), list(s_vars)), -c, m, c) for m, c in ranked]
        mapping, cost = (max(fit, key=lambda f: f[:2])[2:] if fit else (None, math.inf))
    if mapping is None or len(source_layers) < 2:
        return None, {"cost": cost, "reference": None}
    rnd = random.Random(seed)
    n_design = len({t for rows in target.design_times.values() for t in rows})
    reference = []
    for i, lay in enumerate(source_layers):
        sub = _subsample(lay, len(target.passive_rows), n_design, rnd)
        reference.append(map_variables(sub, s_vars, source_layers[:i] + source_layers[i + 1:], s_vars)[1])
    return (mapping if cost <= max(reference) else None), {"cost": round(cost, 4), "reference": round(max(reference), 4)}
