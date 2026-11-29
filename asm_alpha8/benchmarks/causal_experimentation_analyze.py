"""Summarise causal_experimentation.py runs: per arm, pooled directed precision and recall, mean F1, counterfactual error
(all queries; changing queries, weighted by query); paired per-world gains of each arm over designs_0_5_1 (F1 and
recall higher, errors lower; positive = better), 95% bootstrap (10,000 resamples, seed 0). --gate evaluates G53.
Usage: python benchmarks/causal_experimentation_analyze.py <run.jsonl> [...] [--json=<out.json>] [--gate]
"""
import json
import random
import sys
from pathlib import Path

BASE = "designs_0_5_1"


def interval(xs: list, n: int = 10000) -> list:
    rnd, m = random.Random(0), len(xs)
    means = sorted(sum(rnd.choice(xs) for _ in range(m)) / m for _ in range(n))
    return [round(means[int(0.025 * n)], 5), round(means[int(0.975 * n)], 5)]


def summarise(recs: list) -> dict:
    arms = list(recs[0]["arms"])
    out = {"worlds": len(recs), "arms": {}, "gain_over_0_5_1": {}}
    for arm in arms:
        a = [r["arms"][arm] for r in recs]
        tp, cl, real = (sum(x[k] for x in a) for k in ("tp", "claimed", "real"))
        ch = [x for x in a if x["cf_mae_changing"] is not None]
        out["arms"][arm] = {"precision": round(tp / cl, 4), "recall": round(tp / real, 4), "f1": round(sum(x["f1"] for x in a) / len(a), 4),
                            "cf_mae": round(sum(x["cf_mae"] for x in a) / len(a), 5),
                            "cf_mae_changing": round(sum(x["cf_mae_changing"] * x["n_changing"] for x in ch) / sum(x["n_changing"] for x in ch), 5)}
    measures = {"f1": lambda x, b: x["f1"] - b["f1"],
                "recall": lambda x, b: x["tp"] / max(1, x["real"]) - b["tp"] / max(1, b["real"]),
                "cf_mae": lambda x, b: b["cf_mae"] - x["cf_mae"],
                "cf_mae_changing": lambda x, b: None if x["cf_mae_changing"] is None or b["cf_mae_changing"] is None
                else b["cf_mae_changing"] - x["cf_mae_changing"]}
    for arm in arms:
        if arm == BASE:
            continue
        for key, f in measures.items():
            d = [v for r in recs if (v := f(r["arms"][arm], r["arms"][BASE])) is not None]
            out["gain_over_0_5_1"][f"{arm}:{key}"] = {"mean": round(sum(d) / len(d), 5), "ci95": interval(d), "worlds": len(d)}
    return out


def gate_g53(res: dict) -> dict:
    """G53 as pre-registered in benchmarks/preregistration/causal_experimentation_study.md."""
    G = res["gain_over_0_5_1"]
    c = {"A1_f1_gain": G["controlled:f1"]["ci95"][0] > 0,
         "A2_counterfactual_gain_all": G["controlled:cf_mae"]["ci95"][0] > 0,
         "A3_counterfactual_gain_changing": G["controlled:cf_mae_changing"]["ci95"][0] > 0,
         "B_precision>=0.95": res["arms"]["controlled"]["precision"] >= 0.95}
    return {"criteria": c, "passed": all(c.values())}


def main():
    recs = [json.loads(line) for f in sys.argv[1:] if not f.startswith("--") for line in Path(f).open() if line.strip()]
    res = summarise(sorted(recs, key=lambda r: r["world"]["seed"]))
    if "--gate" in sys.argv:
        res["gate_g53"] = gate_g53(res)
        print(json.dumps(res["gate_g53"], indent=1), file=sys.stderr)
    print(json.dumps(res, indent=1))
    target = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    if target:
        Path(target).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
