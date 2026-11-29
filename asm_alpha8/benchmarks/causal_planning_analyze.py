"""Summarise causal_planning.py runs per family: per planner, mean regret on single and joint plans and how often the
best action was chosen; paired per-world regret differences (arm - causal: positive = the causal planner is better),
95% bootstrap (10,000 resamples, seed 0). --gate evaluates G57.
Usage: python benchmarks/causal_planning_analyze.py <run.jsonl> [...] [--json=<out.json>] [--gate]
"""
import json
import random
import sys
from pathlib import Path

ARMS = ("causal", "layer_0_5_0", "passive_model", "correlation", "random")
KEYS = ("regret_single", "regret_joint")


def interval(xs: list, n: int = 10000) -> list:
    rnd, m = random.Random(0), len(xs)
    means = sorted(sum(rnd.choice(xs) for _ in range(m)) / m for _ in range(n))
    return [round(means[int(0.025 * n)], 5), round(means[int(0.975 * n)], 5)]


def summarise(recs: list) -> dict:
    out = {"worlds": len(recs), "arms": {}, "minus_causal": {}}
    for a in ARMS:
        out["arms"][a] = {}
        for k in KEYS:
            goals = [g for r in recs for g in r["arms"][a]["per_goal"][k]]
            out["arms"][a][k] = round(sum(goals) / len(goals), 5)
            out["arms"][a][k + "_best_chosen"] = f"{sum(g < 1e-9 for g in goals)}/{len(goals)}"
    for a in ARMS[1:]:
        for k in KEYS:
            d = [r["arms"][a][k] - r["arms"]["causal"][k] for r in recs]
            out["minus_causal"][f"{a}:{k}"] = {"mean": round(sum(d) / len(d), 5), "ci95": interval(d),
                                               "worlds_causal_better": sum(x > 0 for x in d), "worlds_causal_worse": sum(x < 0 for x in d)}
    return out


def gate_g57(res: dict) -> dict:
    """G57 as pre-registered in benchmarks/preregistration/causal_planning_study.md."""
    c = {}
    for fam in ("additive", "interaction"):
        E, A = res[fam]["minus_causal"], res[fam]["arms"]["causal"]
        for k in KEYS:
            for a in ("passive_model", "random"):
                c[f"{fam}:{k}:beats_{a}"] = E[f"{a}:{k}"]["ci95"][0] > 0
            c[f"{fam}:{k}:not_worse_than_correlation_by_0.02"] = E[f"correlation:{k}"]["ci95"][0] > -0.02
        c[f"{fam}:regret_joint:beats_layer_0_5_0"] = E["layer_0_5_0:regret_joint"]["ci95"][0] > 0
        c[f"{fam}:regret_single:not_worse_than_layer_0_5_0_by_0.01"] = E["layer_0_5_0:regret_single"]["ci95"][0] > -0.01
        c[f"{fam}:regret_single<=0.03"] = A["regret_single"] <= 0.03
        c[f"{fam}:regret_joint<=0.045"] = A["regret_joint"] <= 0.045
    return {"criteria": c, "passed": all(c.values())}


def main():
    recs = [json.loads(line) for f in sys.argv[1:] if not f.startswith("--") for line in Path(f).open() if line.strip()]
    res = {fam: summarise(sorted((r for r in recs if r["family"] == fam), key=lambda r: r["world"]["seed"]))
           for fam in sorted({r["family"] for r in recs})}
    if "--gate" in sys.argv:
        res["gate_g57"] = gate_g57(res)
        print(json.dumps(res["gate_g57"], indent=1), file=sys.stderr)
    print(json.dumps(res, indent=1))
    target = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    if target:
        Path(target).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
