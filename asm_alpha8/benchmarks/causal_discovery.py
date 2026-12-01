"""0.5.1 Causal Relationship Discovery battery: does ASM find the direct causal edges among observed variables?

Worlds are 0.5.0's (causal_foundation.world): 5-7 observed binary variables and 1-2 hidden common causes. The truth is
the generator's direct edges between observed variables. Every arm gets the same 1000 passive records and 400 further
samples:
  asm                  ASM's randomized designs (CausalLayer.next_design: several mutually unassociated targets per
                       design, everything else randomized), in rounds of 20 samples;
  asm_single_target    the same, one target per design (ablation of the passive-data guidance);
  layer_0_5_0          0.5.0's single interventions (next_experiment); its causal claims (total effects) as edges;
  pc                   the PC algorithm on 1400 passive records (G-tests, alpha 0.01, conditioning sets up to 2,
                       v-structures and Meek's first rule; p-values by the Wilson-Hilferty approximation);
  correlation          every association on 1400 passive records (0.5.0's test) as an undirected edge.
Scores per world: directed edges (precision, recall, F1; an unoriented edge is no directed claim) and the skeleton
(unordered pairs).
Usage: python benchmarks/causal_discovery.py <out.jsonl> --worlds=a:b [--passive=N] [--budget=B] [--round=R]
"""
import itertools
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path
from statistics import NormalDist

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm.causal_layer import CausalLayer  # noqa: E402
from causal_foundation import p_one, world  # noqa: E402

ARMS = ("asm", "asm_single_target", "layer_0_5_0", "pc", "correlation")


def sample(w: dict, rnd, setting: dict | None = None) -> dict:
    """One record of the observed variables, with the variables in `setting` set (do) instead of generated."""
    vals = {}
    for v in w["hidden"] + w["order"]:
        vals[v] = setting[v] if setting and v in setting else int(rnd.random() < p_one(w, v, vals))
    return {v: vals[v] for v in w["observed"]}


def chi2_sf(x: float, k: int) -> float:
    """P(chi2_k > x), Wilson-Hilferty."""
    if x <= 0:
        return 1.0
    z = ((x / k) ** (1 / 3) - (1 - 2 / (9 * k))) / math.sqrt(2 / (9 * k))
    return 1 - NormalDist().cdf(z)


def independent(data: list, x: str, y: str, given: tuple, alpha: float = 0.01) -> bool:
    """G-test of x _||_ y | given on binary records."""
    g, df = 0.0, 0
    strata = Counter((tuple(r[z] for z in given), r[x], r[y]) for r in data)
    for s in {k[0] for k in strata}:
        cell = {(a, b): strata.get((s, a, b), 0) for a in (0, 1) for b in (0, 1)}
        n = sum(cell.values())
        if n == 0:
            continue
        rows = {a: cell[(a, 0)] + cell[(a, 1)] for a in (0, 1)}
        cols = {b: cell[(0, b)] + cell[(1, b)] for b in (0, 1)}
        if min(rows.values()) == 0 or min(cols.values()) == 0:
            continue
        df += 1
        g += 2 * sum(o * math.log(o * n / (rows[a] * cols[b])) for (a, b), o in cell.items() if o)
    return df == 0 or chi2_sf(g, df) > alpha


def pc(data: list, names: list) -> tuple[set, set]:
    """(directed edges, undirected pairs) from the PC algorithm."""
    adj = {v: set(names) - {v} for v in names}
    sepset = {}
    for size in range(3):
        for x in names:
            for y in sorted(adj[x]):
                for given in itertools.combinations(sorted(adj[x] - {y}), size):
                    if independent(data, x, y, given):
                        adj[x].discard(y), adj[y].discard(x)
                        sepset[frozenset((x, y))] = set(given)
                        break
    directed = set()
    for z in names:  # v-structures x -> z <- y
        for x, y in itertools.combinations(sorted(adj[z]), 2):
            if y not in adj[x] and z not in sepset.get(frozenset((x, y)), set()):
                for a in (x, y):
                    if (z, a) not in directed:
                        directed.add((a, z))
    changed = True
    while changed:  # Meek R1: a -> b - c, a and c nonadjacent: b -> c
        changed = False
        for a, b in sorted(directed):  # sorted: set order follows Python's hash seed (EXT2 fix)
            for c in sorted(adj[b] - {a}):
                if c not in adj[a] and (b, c) not in directed and (c, b) not in directed:
                    directed.add((b, c))
                    changed = True
    undirected = {frozenset((x, y)) for x in names for y in adj[x]
                  if (x, y) not in directed and (y, x) not in directed}
    return directed, undirected


def score(directed: set, undirected: set, truth: set) -> dict:
    skel_truth = {frozenset(e) for e in truth}
    skel = {frozenset(e) for e in directed} | set(undirected)
    tp, stp = len(directed & truth), len(skel & skel_truth)
    f1 = lambda tp, claimed, real: 2 * tp / (claimed + real) if claimed + real else 1.0  # noqa: E731
    return {"claimed": len(directed), "tp": tp, "real": len(truth), "f1": round(f1(tp, len(directed), len(truth)), 4),
            "skel_claimed": len(skel), "skel_tp": stp, "skel_f1": round(f1(stp, len(skel), len(skel_truth)), 4)}


def run_world(seed: int, n_passive: int, budget: int, round_size: int) -> dict:
    w = world(seed)
    obs = w["observed"]
    truth = {(p, v) for v in obs for p in w["parents"][v] if p in obs}
    out = {}
    for arm in ARMS:
        rnd, layer = random.Random(seed * 7919 + 1), CausalLayer()  # the same passive records for every arm
        passive = [sample(w, rnd) for _ in range(n_passive)]
        for r in passive:
            layer.observe(r)
        coin = random.Random(seed * 7919 + 3)  # ASM's random assignments
        if arm in ("asm", "asm_single_target"):
            for _ in range(budget // round_size):
                targets, randomized = layer.next_design(obs)
                if arm == "asm_single_target":
                    targets, randomized = targets[:1], [v for v in obs if v != targets[0]]
                for _ in range(round_size):
                    setting = {v: coin.randint(0, 1) for v in randomized}
                    rec = sample(w, rnd, setting)
                    layer.observe_design(setting, {t: rec[t] for t in targets})
            directed, undirected = set(layer.causal_graph(obs)), set()
        elif arm == "layer_0_5_0":
            for _ in range(budget // round_size):
                x, xv = layer.next_experiment(obs, {v: [0, 1] for v in obs})
                for _ in range(round_size):
                    rec = sample(w, rnd, {x: xv})
                    layer.observe_intervention(x, xv, {k: v for k, v in rec.items() if k != x})
            directed = {(x, y) for x in obs for y in obs if x != y and layer.effect(x, y)["status"] == "causal"}
            undirected = set()
        else:
            data = passive + [sample(w, rnd) for _ in range(budget)]
            if arm == "pc":
                directed, undirected = pc(data, obs)
            else:
                layer2 = CausalLayer()
                for r in data:
                    layer2.observe(r)
                directed = set()
                undirected = {frozenset((x, y)) for x, y in itertools.combinations(obs, 2)
                              if layer2.effect(x, y)["status"] == "associated_untested"}
        out[arm] = score(directed, undirected, truth)
    return {"world": w, "truth": sorted(truth), "arms": out}


def main():
    out = Path(sys.argv[1])
    arg = lambda k, d: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("worlds", "0:1").split(":"))
    n_passive, budget, round_size = int(arg("passive", "1000")), int(arg("budget", "400")), int(arg("round", "20"))
    done = {json.loads(line)["world"]["seed"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for seed in range(a, b):
            if seed not in done:
                fh.write(json.dumps(run_world(seed, n_passive, budget, round_size)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
