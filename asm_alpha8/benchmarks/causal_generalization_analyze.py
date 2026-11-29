"""Summarise causal_generalization.py runs per family: per arm, mean error on single and joint queries and mechanism
error on changed and unchanged variables; paired per-world differences (arm - transfer: positive = transfer is
better), 95% bootstrap (10,000 resamples, seed 0). --gate evaluates G56.
Usage: python benchmarks/causal_generalization_analyze.py <run.jsonl> [...] [--json=<out.json>] [--gate]
"""
import json
import random
import sys
from pathlib import Path

ARMS = ("transfer", "target_only", "source_only", "pooled")
KEYS = ("mae_single", "mae_joint", "mech_changed", "mech_unchanged")


def interval(xs: list, n: int = 10000) -> list:
    rnd, m = random.Random(0), len(xs)
    means = sorted(sum(rnd.choice(xs) for _ in range(m)) / m for _ in range(n))
    return [round(means[int(0.025 * n)], 5), round(means[int(0.975 * n)], 5)]


def summarise(recs: list) -> dict:
    out = {"worlds": len(recs), "arms": {}, "minus_transfer": {}}
    for a in ARMS:
        out["arms"][a] = {k: round(sum(r["arms"][a][k] for r in recs if r["arms"][a][k] is not None)
                                   / max(1, sum(1 for r in recs if r["arms"][a][k] is not None)), 5) for k in KEYS}
    for a in ARMS[1:]:
        for k in KEYS:
            d = [r["arms"][a][k] - r["arms"]["transfer"][k] for r in recs if r["arms"][a][k] is not None and r["arms"]["transfer"][k] is not None]
            out["minus_transfer"][f"{a}:{k}"] = {"mean": round(sum(d) / len(d), 5), "ci95": interval(d), "worlds": len(d),
                                                 "worlds_transfer_better": sum(x > 0 for x in d), "worlds_transfer_worse": sum(x < 0 for x in d)}
    return out


def gate_g56(res: dict) -> dict:
    """G56 as pre-registered in benchmarks/preregistration/causal_generalization_study.md."""
    c = {}
    for fam in ("additive", "interaction"):
        E = res[fam]["minus_transfer"]
        for a in ARMS[1:]:
            for k in ("mae_single", "mae_joint"):
                c[f"{fam}:{k}:beats_{a}"] = E[f"{a}:{k}"]["ci95"][0] > 0
            if a != "target_only":
                c[f"{fam}:mech_changed:beats_{a}"] = E[f"{a}:mech_changed"]["ci95"][0] > 0
        c[f"{fam}:mech_changed:not_worse_than_target_only_by_0.02"] = E["target_only:mech_changed"]["ci95"][0] > -0.02
        c[f"{fam}:mech_unchanged:beats_target_only"] = E["target_only:mech_unchanged"]["ci95"][0] > 0
    return {"criteria": c, "passed": all(c.values())}


def main():
    recs = [json.loads(line) for f in sys.argv[1:] if not f.startswith("--") for line in Path(f).open() if line.strip()]
    res = {fam: summarise(sorted((r for r in recs if r["family"] == fam), key=lambda r: r["world"]["seed"]))
           for fam in sorted({r["family"] for r in recs})}
    if "--gate" in sys.argv:
        res["gate_g56"] = gate_g56(res)
        print(json.dumps(res["gate_g56"], indent=1), file=sys.stderr)
    print(json.dumps(res, indent=1))
    target = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    if target:
        Path(target).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
