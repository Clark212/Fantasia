"""External causal evaluation: worlds cut from published expert Bayesian networks (bnlearn repository, BIF format).

A world is a small part of a real network. Observed: 5-7 binary variables, every non-root ancestor of each observed
variable included, so the hidden variables are the remaining root ancestors. The truth is the network's own
conditional probability tables (CPTs), exactly as the lab worlds' truth is their generator:
  - A hidden root with a single observed child is folded into that child's CPT (summed out exactly), so the hidden
    variables are common causes, as in the lab worlds.
  - The first listed state of a variable is the value 1.
The world dict has the lab worlds' keys (hidden, observed, order, parents; `parents` keeps only the structure) plus
`cpt` ({v: {parent values as a bit string: P(v = 1)}}), which `causal_foundation.p_one` uses when present.

Perturbations for the batteries that change worlds, on the CPTs' logit scale:
  - `shifted` (0.5.6, 0.5.8): 1-2 observed variables' CPTs redrawn, and the hidden roots' logits moved;
  - `perturbed` (0.6.0 systems): every entry plus normal noise;
  - `redrawn` (0.6.0 changed): one variable's CPT redrawn;
  - `scrambled` (0.6.0 foreign): the observed variables' names permuted, so the structure under the same names differs.
The network is chosen with the environment variable ASM_EXPERT_NETWORK (a .bif path); `causal_foundation.world` then
returns `expert_world(network, seed)`. Read the files as untrusted data: they are parsed, never executed.
"""
import copy
import functools
import itertools
import math
import random
import re

MAX_HIDDEN = 6


@functools.lru_cache(maxsize=None)
def parse_bif(path: str) -> tuple[dict, dict, dict]:
    """(states {v: [state names]}, parents {v: [parents]}, cpt {v: {parent state tuple: [probabilities]}})."""
    text = open(path).read()
    states = {v: [s.strip() for s in body.split(",")] for v, body in
              re.findall(r"variable\s+(\S+)\s*\{[^}]*?discrete\s*\[\s*\d+\s*\]\s*\{\s*([^}]*)\}", text)}
    parents, cpt = {}, {}
    for head, body in re.findall(r"probability\s*\(\s*([^)]*)\)\s*\{([^}]*)\}", text):
        child, *rest = [x.strip() for x in head.split("|")]
        parents[child] = [p.strip() for p in rest[0].split(",")] if rest else []
        rows = {}
        for key, probs in re.findall(r"\(([^)]*)\)\s*([^;]*);", body):
            rows[tuple(k.strip() for k in key.split(","))] = [float(x) for x in probs.replace(",", " ").split()]
        table = re.search(r"table\s+([^;]*);", body)
        if table:
            rows[()] = [float(x) for x in table.group(1).replace(",", " ").split()]
        cpt[child] = rows
    return states, parents, cpt


def binary_network(path: str) -> tuple[dict, dict]:
    """(parents, cpt {v: {parent values as a bit string: P(v = 1)}}) over the binary variables with binary ancestors."""
    states, parents, cpt = parse_bif(path)
    ok = {v for v, s in states.items() if len(s) == 2}
    ok = {v for v in ok if all(p in ok for p in parents[v])}
    while True:  # drop variables with a non-binary ancestor
        keep = {v for v in ok if all(p in ok for p in parents[v])}
        if keep == ok:
            break
        ok = keep
    one = lambda v, name: int(states[v].index(name) == 0)  # noqa: E731
    table = {v: {"".join(str(one(p, s)) for p, s in zip(parents[v], key)): probs[0] for key, probs in cpt[v].items()}
             for v in ok}
    return {v: list(parents[v]) for v in ok}, table


def ancestors(parents: dict, v: str) -> set:
    out, stack = set(), list(parents[v])
    while stack:
        a = stack.pop()
        if a not in out:
            out.add(a)
            stack += parents[a]
    return out


def expert_world(path: str, seed: int, sizes=(5, 7)) -> dict:
    parents, table = binary_network(path)
    rnd = random.Random(f"expert:{path.rsplit('/', 1)[-1]}:{seed}")
    nonroot = sorted(v for v in parents if parents[v])
    for _ in range(10000):
        obs = set()
        for t in rnd.sample(nonroot, len(nonroot)):
            grown = obs | {t} | {a for a in ancestors(parents, t) if parents[a]}
            if len(grown) <= sizes[1]:
                obs = grown
            if len(obs) >= sizes[0] and rnd.random() < 0.5:
                break
        roots = sorted({a for v in obs for a in ancestors(parents, v)} - obs)
        rnd.shuffle(roots)
        while len(obs) < sizes[1] and roots and (len(obs) < sizes[0] or rnd.random() < 0.3):
            obs.add(roots.pop())  # an observed root
        hidden = sorted(roots)
        if sizes[0] <= len(obs) <= sizes[1] and len(hidden) <= MAX_HIDDEN:
            break
    else:
        raise ValueError(f"no world of {sizes} observed variables in {path}")
    w = {"seed": seed, "network": path.rsplit("/", 1)[-1], "hidden": hidden, "observed": sorted(obs),
         "order": [v for v in topo(parents, obs)], "parents": {v: {p: 0.0 for p in parents[v]} for v in obs | set(hidden)},
         "cpt": {v: dict(table[v]) for v in obs | set(hidden)}, "bias": {}}
    for h in list(w["hidden"]):  # fold a hidden root with one observed child into that child
        kids = [v for v in w["observed"] if h in w["parents"][v]]
        if len(kids) == 1:
            fold(w, h, kids[0])
    return w


def topo(parents: dict, nodes) -> list:
    order, nodes = [], set(nodes)
    while len(order) < len(nodes):
        order += sorted(v for v in nodes - set(order) if all(p in order or p not in nodes for p in parents[v]))
    return order


def fold(w: dict, h: str, child: str) -> None:
    """Sum the hidden root h out of child's CPT, exactly."""
    ph, ps = w["cpt"][h][""], list(w["parents"][child])
    i, rest = ps.index(h), [p for p in ps if p != h]
    new = {}
    for bits in itertools.product("01", repeat=len(rest)):
        key = "".join(bits)
        full = lambda hv: key[:i] + hv + key[i:]  # noqa: E731
        new[key] = ph * w["cpt"][child][full("1")] + (1 - ph) * w["cpt"][child][full("0")]
    w["cpt"][child], w["parents"][child] = new, {p: 0.0 for p in rest}
    w["hidden"].remove(h)
    del w["cpt"][h], w["parents"][h]


def p_cpt(w: dict, v: str, vals: dict) -> float:
    return w["cpt"][v]["".join(str(vals[p]) for p in w["parents"][v])]


logit = lambda p: math.log(max(p, 1e-6) / max(1 - p, 1e-6))  # noqa: E731
sig = lambda z: 1 / (1 + math.exp(-z))  # noqa: E731


def _redraw(w: dict, v: str, rnd) -> None:
    w["cpt"][v] = {k: round(sig(rnd.uniform(-2.5, 2.5)), 6) for k in w["cpt"][v]}


def shifted(w: dict, seed: int) -> tuple[dict, list]:
    rnd, t = random.Random(f"shift:{seed}"), copy.deepcopy(w)
    changed = rnd.sample(t["observed"], rnd.randint(1, 2))
    for v in changed:
        _redraw(t, v, rnd)
    for u in t["hidden"]:
        t["cpt"][u] = {"": round(sig(logit(t["cpt"][u][""]) + rnd.choice([-1, 1]) * rnd.uniform(0.3, 0.8)), 6)}
    return t, sorted(changed)


def perturbed(w: dict, rnd, spread: float) -> dict:
    t = copy.deepcopy(w)
    t["cpt"] = {v: {k: round(sig(logit(p) + rnd.gauss(0, spread)), 6) for k, p in rows.items()} for v, rows in t["cpt"].items()}
    return t


def redrawn(w: dict, rnd) -> tuple[dict, str]:
    t = copy.deepcopy(w)
    v = rnd.choice(sorted(v for v in t["observed"] if t["parents"][v]) or t["observed"])
    _redraw(t, v, rnd)
    return t, v


def scrambled(w: dict, rnd) -> dict:
    """The same world with the observed variables' names permuted (a derangement when possible)."""
    obs = list(w["observed"])
    perm = obs[:]
    for _ in range(100):
        rnd.shuffle(perm)
        if all(a != b for a, b in zip(obs, perm)):
            break
    m = dict(zip(obs, perm))
    r = lambda v: m.get(v, v)  # noqa: E731
    t = copy.deepcopy(w)
    t["order"] = [r(v) for v in w["order"]]
    t["parents"] = {r(v): {r(p): x for p, x in ps.items()} for v, ps in w["parents"].items()}
    t["cpt"] = {r(v): rows for v, rows in w["cpt"].items()}
    return t
