"""EXT4: ASM's causal claims on real interventional data (Sachs et al. 2005, flow cytometry; bnlearn's discretized
version: 11 proteins, 3 levels, an INT column naming the intervened protein, 1-based in column order; 0 = observational).

ASM (0.5.0's layer, which takes any discrete values) sees the observational cells passively. Each intervention experiment
on protein x is compared with the observational cells as its control arm: `observe_intervention(x, "intervened", ...)`
and `observe_intervention(x, "control", ...)`. x -> y is claimed when `effect(x, y)` is "causal".
Baselines, on the same candidate pairs (x intervened, y any other protein):
  correlation  claims x -> y for every association in the observational cells (`associated_untested`);
  pc           the PC algorithm on the observational cells (G-tests for discrete values), x -> y when x is an
               ancestor of y in its directed edges.
Scoring: against the consensus network (bnlearn's sachs.bif), x -> y is right when x is an ancestor of y. Precision,
recall, and a bootstrap over cells (200 resamples, seed 0) for ASM's precision.
Usage: python benchmarks/sachs_external.py <data.txt> <consensus.bif> <out.json> [--simulate=N]
  --simulate=N: instead of the data file, N cells per condition sampled from the consensus network with perfect
  interventions (development only; the real data are not read).
"""
import itertools
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm.causal_layer import CausalLayer  # noqa: E402
from causal_discovery import chi2_sf  # noqa: E402
from expert_worlds import ancestors, parse_bif  # noqa: E402

COLUMNS = ["Raf", "Mek", "Plcg", "PIP2", "PIP3", "Erk", "Akt", "PKA", "PKC", "P38", "Jnk"]


def load(path: str) -> list[tuple[str | None, dict]]:
    """[(intervened protein or None, {protein: level})] from bnlearn's sachs.interventional.txt (read as data)."""
    rows = [line.replace('"', "").split() for line in open(path) if line.strip()]
    head, out = rows[0], []
    for r in rows[1:]:
        vals = dict(zip(head, r))
        k = int(vals.pop("INT"))
        out.append((COLUMNS[k - 1] if k else None, {c: int(vals[c]) for c in COLUMNS}))
    return out


def simulate(bif: str, n: int, targets: list[str], seed: int = 0) -> list[tuple[str | None, dict]]:
    """Development data from the consensus network: n observational cells and n per target (perfect do, lowest level)."""
    states, parents, cpt = parse_bif(bif)
    order, rnd, out = [], random.Random(seed), []
    while len(order) < len(states):
        order += sorted(v for v in states if v not in order and all(p in order for p in parents[v]))
    for target in [None] + targets:
        for _ in range(n):
            vals = {}
            for v in order:
                if v == target:
                    vals[v] = 0
                    continue
                probs = cpt[v][tuple(states[p][vals[p]] for p in parents[v])]
                u, acc = rnd.random(), 0.0
                vals[v] = next((i for i, p in enumerate(probs) if (acc := acc + p) >= u), len(probs) - 1)
            out.append((target, {c: vals[c] + 1 for c in COLUMNS}))
    return out


def independent(rows: list, x: str, y: str, given: tuple, alpha: float = 0.01) -> bool:
    """G-test of x _||_ y | given for discrete records."""
    g, df = 0.0, 0
    strata: dict = {}
    for r in rows:
        strata.setdefault(tuple(r[z] for z in given), Counter())[(r[x], r[y])] += 1
    for cell in strata.values():
        xs, ys = sorted({a for a, _ in cell}), sorted({b for _, b in cell})
        if len(xs) < 2 or len(ys) < 2:
            continue
        n = sum(cell.values())
        rx = {a: sum(cell[(a, b)] for b in ys) for a in xs}
        ry = {b: sum(cell[(a, b)] for a in xs) for b in ys}
        g += 2 * sum(o * math.log(o * n / (rx[a] * ry[b])) for (a, b), o in cell.items() if o)
        df += (len(xs) - 1) * (len(ys) - 1)
    return df == 0 or chi2_sf(g, df) > alpha


def pc_ancestors(rows: list, names: list) -> set:
    """x -> y pairs where x is an ancestor of y in PC's directed edges (v-structures and Meek rule 1, sorted order)."""
    adj, sepset = {v: set(names) - {v} for v in names}, {}
    for size in range(3):
        for x in names:
            for y in sorted(adj[x]):
                for given in itertools.combinations(sorted(adj[x] - {y}), size):
                    if independent(rows, x, y, given):
                        adj[x].discard(y), adj[y].discard(x)
                        sepset[frozenset((x, y))] = set(given)
                        break
    directed = set()
    for z in names:
        for x, y in itertools.combinations(sorted(adj[z]), 2):
            if y not in adj[x] and z not in sepset.get(frozenset((x, y)), set()):
                directed |= {(a, z) for a in (x, y) if (z, a) not in directed}
    changed = True
    while changed:
        changed = False
        for a, b in sorted(directed):
            for c in sorted(adj[b] - {a}):
                if c not in adj[a] and (b, c) not in directed and (c, b) not in directed:
                    directed.add((b, c))
                    changed = True
    par = {v: [a for a, b in directed if b == v] for v in names}
    return {(x, y) for y in names for x in ancestors(par, y)}


def claims_asm(data: list) -> set:
    layer, obs = CausalLayer(), [r for t, r in data if t is None]
    for r in obs:
        layer.observe(r)
    targets = sorted({t for t, _ in data if t})
    for t, r in data:
        if t:
            layer.observe_intervention(t, "intervened", {k: v for k, v in r.items() if k != t})
    for t in targets:
        for r in obs:
            layer.observe_intervention(t, "control", {k: v for k, v in r.items() if k != t})
    return {(x, y) for x in targets for y in COLUMNS if y != x and layer.effect(x, y)["status"] == "causal"}


def claims_correlation(data: list, targets: list) -> set:
    layer = CausalLayer()
    for t, r in data:
        if t is None:
            layer.observe(r)
    return {(x, y) for x in targets for y in COLUMNS if y != x and layer.effect(x, y)["status"] == "associated_untested"}


def score(claims: set, truth: set, candidates: set) -> dict:
    tp, real = len(claims & truth), len(truth & candidates)
    return {"claims": len(claims), "correct": tp, "precision": round(tp / len(claims), 4) if claims else None,
            "recall": round(tp / real, 4) if real else None, "true_pairs": real}


def main():
    data_path, bif, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    _, parents, _ = parse_bif(bif)
    sim = next((int(a.split("=", 1)[1]) for a in sys.argv if a.startswith("--simulate=")), 0)
    targets = ["Mek", "PIP2", "Akt", "PKA", "PKC"]
    data = simulate(bif, sim, targets) if sim else load(data_path)
    targets = sorted({t for t, _ in data if t})
    truth = {(x, y) for y in COLUMNS for x in ancestors(parents, y)}
    candidates = {(x, y) for x in targets for y in COLUMNS if y != x}
    obs = [r for t, r in data if t is None]
    arms = {"asm": claims_asm(data), "correlation": claims_correlation(data, targets),
            "pc": pc_ancestors(obs, COLUMNS) & candidates}
    res = {"source": "simulated from the consensus network" if sim else "Sachs et al. data", "cells": len(data),
           "targets": targets, "arms": {a: {**score(c, truth, candidates), "pairs": sorted(c)} for a, c in arms.items()}}
    rnd, prec = random.Random(0), []
    for _ in range(200):  # bootstrap over cells within each condition
        boot = [rnd.choice(group) for t in [None] + targets for group in [[d for d in data if d[0] == t]] for _ in group]
        c = claims_asm(boot)
        if c:
            prec.append(len(c & truth) / len(c))
    prec.sort()
    res["asm_precision_ci95"] = [round(prec[int(0.025 * len(prec))], 4), round(prec[int(0.975 * len(prec)) - 1], 4)] if prec else None
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({a: {k: v for k, v in s.items() if k != "pairs"} for a, s in res["arms"].items()}, indent=1),
          res["asm_precision_ci95"])


if __name__ == "__main__":
    main()
