"""0.6.1 Learning Strategy Selection: which way of learning a new causal system to trust.

ASM has several (learn alone; transfer from the last related system, 0.5.6; the 0.6.0 population prior; ...). Which
one predicts best depends on the task: how much data the new system has, how much related systems differ, whether the
new one belongs with them. ASM chooses in two steps:
  learned     `StrategySelector` remembers, for earlier tasks, their features (`task_features`) and each strategy's
              loss, and predicts each strategy's loss on a new task from its nearest earlier tasks;
  self-check  `holdout_losses` refits the new task's layer without a quarter of its design records and scores each
              strategy's predictions of those records (squared error of P(target = 1 | do(setting))). The learned
              choice is replaced only by a strategy that beats it there clearly (paired mean minus z standard errors > 0).
A strategy is a function that configures a CausalLayer in place (sets `prior`, `population`, ...). No ground truth is
used anywhere: losses come from held-back records, the new task's or an earlier task's.
"""
from __future__ import annotations

import math
import random

from .causal_layer import CausalLayer


def task_features(layer: CausalLayer, variables: list[str], population=None) -> tuple:
    """(log design records, log passive records, log earlier tasks, mean between-task variance of the population's
    mechanisms, -log10 of the p-value that the task belongs to the population); zeros where there is no population."""
    n_design = sum(len(r) for r in layer.design_rows.values())
    base = (math.log1p(n_design), math.log1p(len(layer.passive_rows)))
    if population is None or not population.tasks:
        return base + (0.0, 0.0, 0.0)
    edges = population.consensus(variables)
    tau = [c[1] for v in variables for parents in [sorted(a for a, b in edges if b == v)]
           for cfg in layer._cells(layer._rows(v), parents) if (c := population.cell(v, parents, cfg)) is not None]
    p = population.misfit(layer, variables)[0]
    return base + (math.log1p(population.tasks), sum(tau) / len(tau) if tau else 0.0, -math.log10(max(p, 1e-12)))


def passive_features(layer: CausalLayer, variables: list[str]) -> tuple:
    """0.6.1 hardening: (log design records, log passive records, mean squared passive-vs-design bias over the
    variables with discovered parents, share of variables a tool pushes without passive support, mean values per
    variable, mean noise-corrected squared distance between each likely root's passive distribution and its own design
    records as a target; a likely root is a variable no randomized variable shifts, even at 5% unadjusted). The bias, the pushes and the root shift are the evidence that passive data or interventions cannot be
    taken at face value."""
    probe = CausalLayer.from_state(layer.state(), passive_fusion="safe", corroborate=True)
    edges = probe.causal_graph(variables)
    bias = []
    for v in variables:
        parents = sorted(a for a, b in edges if b == v)
        if parents:
            probe.mechanism_dist(v, parents, {})
            bias += [f[5] for k, f in probe._fits.items() if k[0] == "mdist" and k[1] == v]
    pushed = sum(bool(probe.pushed.get(v)) for v in variables) / max(1, len(variables))
    shift = []  # squared distance less both sampling variances (as CAP2's bias): zero on average without a shift, for
    for v, design, passive in _likely_roots(layer, variables):  # any number of values or records
        d = {a: design.count(a) / len(design) for a in layer.domain(v)}
        p = {a: passive.count(a) / len(passive) for a in layer.domain(v)}
        shift.append(sum((d[a] - p[a]) ** 2 - d[a] * (1 - d[a]) / (len(design) - 1) - p[a] * (1 - p[a]) / len(passive)
                         for a in d))
    return (math.log1p(sum(len(r) for r in layer.design_rows.values())), math.log1p(len(layer.passive_rows)),
            sum(bias) / len(bias) if bias else 0.0, pushed, sum(len(layer.domain(v)) for v in variables) / max(1, len(variables)),
            sum(shift) / len(shift) if shift else 0.0)


def _likely_roots(layer: CausalLayer, variables: list[str]):
    """(v, its design values as a target, its passive values) for each likely root: a variable every other variable was
    randomized against with enough records to test, none shifting it even at 5% unadjusted (0.6.1 a: the discovered graph, at its family-wise level, misses parents on
    unfamiliar networks, and their randomization then looks like a shift)."""
    for v in variables:
        design = [val for _, val in layer._rows(v)]
        passive = [r[v] for r in layer.passive_rows if v in r]
        moved = any((c := layer._contrast(layer.design, v, u, z=1.96)) is None or c[0] - c[1] > 0  # untestable (too
                    for u in variables if u != v)  # few records per value) counts as possibly moved (0.6.1 c)
        if len(design) > 1 and passive and not moved:
            yield v, design, passive


def _same_dist_p(x: list, y: list, values) -> float | None:
    """The chi-square p-value that samples x and y come from one distribution over `values`; None with under two seen."""
    from .meta_learning import chi2_sf
    stat, vals = 0.0, [a for a in values if x.count(a) + y.count(a)]
    for a in vals:
        tot = x.count(a) + y.count(a)
        for obs, n in ((x.count(a), len(x)), (y.count(a), len(y))):
            e = n * tot / (len(x) + len(y))
            stat += (obs - e) ** 2 / e
    return chi2_sf(stat, len(vals) - 1) if len(vals) > 1 else None


def _bonferroni(ps: list) -> float:
    ps = [p for p in ps if p is not None]
    return min(1.0, min(ps) * len(ps)) if ps else 1.0


def shift_test(layer: CausalLayer, variables: list[str]) -> float:
    """0.6.1 c: the p-value (Bonferroni over the likely roots) that passive records and the task's own design records
    show the same distribution for every likely root; 1.0 without any. A small value says the passive data come from
    another environment, with error control that does not depend on earlier tasks."""
    return _bonferroni([_same_dist_p(design, passive, layer.domain(v)) for v, design, passive in _likely_roots(layer, variables)])


def fresh_test(layer: CausalLayer, variables: list[str], fresh: int) -> float:
    """0.6.1 d: the p-value (Bonferroni over the variables) that the last `fresh` passive records, just taken from the
    current environment, and the earlier passive records show the same distribution for every variable; 1.0 without
    any. Unlike `shift_test` it involves no intervention, so a tool's off-target push cannot look like a shift: a
    small value says the earlier passive data come from another environment."""
    if fresh <= 0 or len(layer.passive_rows) <= fresh:
        return 1.0
    old, new = layer.passive_rows[:-fresh], layer.passive_rows[-fresh:]
    return _bonferroni([_same_dist_p([r[v] for r in old if v in r], [r[v] for r in new if v in r], layer.domain(v))
                        for v in variables])


def holdout_losses(layer: CausalLayer, variables: list[str], strategies: dict, frac: float = 0.25, seed: int = 0,
                   dist: bool = False) -> dict:
    """{strategy: [loss per held-back design outcome]}, every strategy on the same held-back records: squared error of
    P(target = 1 | do(setting)), or with `dist` (any values) the Brier score of P(target | do(setting))."""
    state = layer.state()
    times = sorted({t for rows in state["design"].values() for t, _, _ in rows})
    held = set(random.Random(seed).sample(times, max(1, int(len(times) * frac)))) if times else set()
    train = dict(state, design={y: [r for r in rows if r[0] not in held] for y, rows in state["design"].items()})
    tests = [(y, st, v) for y, rows in state["design"].items() for t, st, v in rows if t in held]
    out = {}
    for name, configure in strategies.items():
        fit = CausalLayer.from_state(train)
        configure(fit)
        if dist:
            out[name] = [sum((q - (a == v)) ** 2 for a, q in fit.simulate_do_dist(st, y, variables).items())
                         for y, st, v in tests]
        else:
            out[name] = [(fit.simulate_do(st, y, variables) - (v == 1)) ** 2 for y, st, v in tests]
    return out


class StrategySelector:
    """Learned + self-check strategy choice (module docstring). `k` nearest earlier tasks; `z` for the override."""

    def __init__(self, k: int = 15, z: float = 2.0) -> None:
        self.k, self.z = int(k), float(z)
        self.memory: list = []  # [(features, {strategy: loss})]

    def state(self) -> dict:
        return {"k": self.k, "z": self.z, "memory": [[list(f), dict(l)] for f, l in self.memory]}

    @classmethod
    def from_state(cls, state: dict) -> StrategySelector:
        sel = cls(state["k"], state["z"])
        sel.memory = [(tuple(f), dict(l)) for f, l in state["memory"]]
        return sel

    def record(self, features: tuple, losses: dict) -> None:
        self.memory.append((tuple(features), dict(losses)))

    def predict(self, features: tuple, names: list[str]) -> dict:
        """{strategy: mean loss over the k nearest earlier tasks (features standardized)}; {} without experience."""
        mem = [(f, l) for f, l in self.memory if all(n in l for n in names)]
        if not mem:
            return {}
        cols = list(zip(*[f for f, _ in mem]))
        sd = [(sum((x - m) ** 2 for x in c) / len(c)) ** 0.5 or 1.0 for c in cols for m in [sum(c) / len(c)]]
        dist = lambda f: sum(((a - b) / s) ** 2 for a, b, s in zip(f, features, sd))  # noqa: E731
        near = sorted(mem, key=lambda m: dist(m[0]))[: self.k]
        return {n: sum(l[n] for _, l in near) / len(near) for n in names}

    def choose(self, features: tuple, names: list[str], check: dict | None = None) -> tuple[str, dict]:
        """(the chosen strategy, {'learned': ..., 'predicted': ..., 'overridden': bool}). Without experience the
        learned choice is the first name; `check` = `holdout_losses` output, or None for learned only."""
        predicted = self.predict(features, names)
        learned = min(names, key=lambda n: (predicted[n], names.index(n))) if predicted else names[0]
        choice = learned
        if check and check.get(learned):
            best = None
            for n in names:
                d = [a - b for a, b in zip(check[learned], check[n])]
                mean = sum(d) / len(d)
                se = (sum((x - mean) ** 2 for x in d) / max(1, len(d) - 1) / len(d)) ** 0.5
                if n != learned and mean - self.z * se > 0 and (best is None or mean > best[1]):
                    best = (n, mean)
            choice = best[0] if best else learned
        return choice, {"learned": learned, "predicted": predicted, "overridden": choice != learned}
