"""Summarise causal_closure.py runs per family and condition (all worlds; changed; unchanged): per arm, mean intervention
error (single; joint), counterfactual error on changing queries and plan regret (single; joint); paired per-world
differences (arm - full: positive = the full stack is better), 95% bootstrap (10,000 resamples, seed 0). --gate
evaluates G59.
Usage: python benchmarks/causal_closure_analyze.py <run.jsonl> [...] [--json=<out.json>] [--gate]
"""
import json
import random
import sys
from pathlib import Path

ARMS = ("full", "no_controlled", "no_interactions", "table_mechanisms", "no_revision", "passive_model")
KEYS = ("mae_single", "mae_joint", "cf_changing", "regret_single", "regret_joint")
MARGIN = {"mae_single": .005, "mae_joint": .005, "cf_changing": .05, "regret_single": .01, "regret_joint": .01}


def interval(xs: list, n: int = 10000) -> list:
    rnd, m = random.Random(0), len(xs)
    means = sorted(sum(rnd.choice(xs) for _ in range(m)) / m for _ in range(n))
    return [round(means[int(0.025 * n)], 5), round(means[int(0.975 * n)], 5)]


def summarise(recs: list) -> dict:
    out = {"worlds": len(recs), "arms": {}, "minus_full": {}}
    for a in ARMS:
        out["arms"][a] = {k: round(sum(r["arms"][a][k] for r in recs if r["arms"][a][k] is not None)
                                   / max(1, sum(1 for r in recs if r["arms"][a][k] is not None)), 5) for k in KEYS}
        for k in KEYS:
            d = [r["arms"][a][k] - r["arms"]["full"][k] for r in recs if r["arms"][a][k] is not None and r["arms"]["full"][k] is not None]
            if a != "full" and d:
                out["minus_full"][f"{a}:{k}"] = {"mean": round(sum(d) / len(d), 5), "ci95": interval(d), "worlds": len(d)}
    return out


def gate_g59(res: dict) -> dict:
    """G59 as pre-registered in benchmarks/preregistration/causal_closure_study.md."""
    c = {}
    for fam in ("additive", "interaction"):
        al = res[fam]["all"]
        low = lambda a, k: al["minus_full"][f"{a}:{k}"]["ci95"][0]  # noqa: E731
        for k in KEYS:
            c[f"{fam}:{k}:beats_passive_model"] = low("passive_model", k) > 0
        for k in ("mae_single", "mae_joint", "regret_single", "regret_joint"):
            c[f"{fam}:{k}:beats_no_revision"] = low("no_revision", k) > 0
        for k in ("mae_single", "mae_joint", "cf_changing"):
            c[f"{fam}:{k}:beats_table_mechanisms"] = low("table_mechanisms", k) > 0
        if fam == "interaction":
            for k in ("mae_joint", "cf_changing", "regret_joint"):
                c[f"{fam}:{k}:beats_no_interactions"] = low("no_interactions", k) > 0
        for a in ("no_controlled", "no_interactions", "table_mechanisms", "no_revision"):
            for k in KEYS:
                c[f"{fam}:{k}:not_worse_than_{a}_by_{MARGIN[k]}"] = low(a, k) > -MARGIN[k]
        for k in ("regret_single", "regret_joint"):
            c[f"{fam}:{k}:full<=0.045"] = al["arms"]["full"][k] <= 0.045
    return {"criteria": c, "passed": all(c.values()), "held": sum(c.values()), "of": len(c)}


def main():
    recs = [json.loads(line) for f in sys.argv[1:] if not f.startswith("--") for line in Path(f).open() if line.strip()]
    res = {}
    for fam in sorted({r["family"] for r in recs}):
        rs = sorted((r for r in recs if r["family"] == fam), key=lambda r: r["world"]["seed"])
        res[fam] = {"all": summarise(rs), "change": summarise([r for r in rs if r["changes"]]),
                    "no_change": summarise([r for r in rs if not r["changes"]])}
    if "--gate" in sys.argv:
        res["gate_g59"] = gate_g59(res)
        print(json.dumps(res["gate_g59"], indent=1), file=sys.stderr)
    print(json.dumps(res, indent=1))
    target = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    if target:
        Path(target).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
