"""Summarise causal_counterfactual.py runs: per arm, the mean absolute error of counterfactual predictions (all queries;
changing queries, weighted by query); paired per-world error differences (arm - asm) with a 95% bootstrap interval
(10,000 resamples, seed 0). --gate evaluates G52.
Usage: python benchmarks/causal_counterfactual_analyze.py <run.jsonl> [...] [--json=<out.json>] [--gate]
"""
import json
import random
import sys
from pathlib import Path

ARMS = ("asm", "asm_no_abduction", "true_mechanisms", "conditional", "factual")


def interval(xs: list, n: int = 10000) -> list:
    rnd, m = random.Random(0), len(xs)
    means = sorted(sum(rnd.choice(xs) for _ in range(m)) / m for _ in range(n))
    return [round(means[int(0.025 * n)], 5), round(means[int(0.975 * n)], 5)]


def summarise(recs: list) -> dict:
    out = {"worlds": len(recs), "arms": {}, "error_minus_asm": {}}
    for arm in ARMS:
        a = [r["arms"][arm] for r in recs]
        ch = [x for x in a if x["mae_changing"] is not None]
        out["arms"][arm] = {"mae": round(sum(x["mae"] for x in a) / len(a), 5),
                            "mae_changing": round(sum(x["mae_changing"] * x["n_changing"] for x in ch) / max(1, sum(x["n_changing"] for x in ch)), 5),
                            "changing_queries": sum(x["n_changing"] for x in ch)}
    for arm in ARMS[1:]:
        for key in ("mae", "mae_changing"):
            d = [r["arms"][arm][key] - r["arms"]["asm"][key] for r in recs if r["arms"]["asm"][key] is not None]
            out["error_minus_asm"][f"{arm}:{key}"] = {"mean": round(sum(d) / len(d), 5), "ci95": interval(d), "worlds": len(d),
                                                      "worlds_asm_better": sum(x > 0 for x in d), "worlds_asm_worse": sum(x < 0 for x in d)}
    return out


def gate_g52(res: dict) -> dict:
    """G52 as pre-registered in benchmarks/preregistration/causal_counterfactual_study.md."""
    E = res["error_minus_asm"]
    c = {"A1_beats_factual": E["factual:mae"]["ci95"][0] > 0,
         "A2_beats_no_abduction": E["asm_no_abduction:mae"]["ci95"][0] > 0,
         "A3_beats_conditional": E["conditional:mae"]["ci95"][0] > 0,
         "B_beats_factual_on_changing_queries": E["factual:mae_changing"]["ci95"][0] > 0}
    return {"criteria": c, "passed": all(c.values())}


def main():
    recs = [json.loads(line) for f in sys.argv[1:] if not f.startswith("--") for line in Path(f).open() if line.strip()]
    res = summarise(sorted(recs, key=lambda r: r["world"]["seed"]))
    if "--gate" in sys.argv:
        res["gate_g52"] = gate_g52(res)
        print(json.dumps(res["gate_g52"], indent=1), file=sys.stderr)
    print(json.dumps(res, indent=1))
    target = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    if target:
        Path(target).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
