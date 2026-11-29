"""Summarise causal_intervention_learning.py runs per world family: per mechanism model, mean mechanism error (all; the
confounded ones) and counterfactual error (all; changing queries, weighted by query); paired per-world gains of each
model over `table` (table's error minus the model's: positive = better), 95% bootstrap (10,000 resamples, seed 0).
--gate evaluates G54.
Usage: python benchmarks/causal_intervention_learning_analyze.py <run.jsonl> [...] [--json=<out.json>] [--gate]
"""
import json
import random
import sys
from pathlib import Path

MODELS = ("table", "logistic", "select", "fused")
KEYS = ("mech_error", "mech_error_confounded", "cf_mae", "cf_mae_changing")


def interval(xs: list, n: int = 10000) -> list:
    rnd, m = random.Random(0), len(xs)
    means = sorted(sum(rnd.choice(xs) for _ in range(m)) / m for _ in range(n))
    return [round(means[int(0.025 * n)], 5), round(means[int(0.975 * n)], 5)]


def summarise(recs: list) -> dict:
    out = {"worlds": len(recs), "models": {}, "gain_over_table": {}}
    weight = {"mech_error": "n_mech", "mech_error_confounded": "n_confounded", "cf_mae_changing": "n_changing"}
    for m in MODELS:
        out["models"][m] = {}
        for k in KEYS:
            rows = [r["arms"][m] for r in recs if r["arms"][m][k] is not None]
            wk = weight.get(k)
            out["models"][m][k] = round(sum(x[k] * (x[wk] if wk else 1) for x in rows) / max(1, sum(x[wk] if wk else 1 for x in rows)), 5)
    for m in MODELS[1:]:
        for k in KEYS:
            d = [r["arms"]["table"][k] - r["arms"][m][k] for r in recs if r["arms"][m][k] is not None and r["arms"]["table"][k] is not None]
            out["gain_over_table"][f"{m}:{k}"] = {"mean": round(sum(d) / len(d), 5), "ci95": interval(d), "worlds": len(d)}
    return out


def gate_g54(res: dict) -> dict:
    """G54 as pre-registered in benchmarks/preregistration/causal_intervention_learning_study.md."""
    A, B = res["additive"]["gain_over_table"], res["interaction"]["gain_over_table"]
    c = {"A1_additive_mechanism_gain": A["fused:mech_error"]["ci95"][0] > 0,
         "A2_additive_confounded_mechanism_gain": A["fused:mech_error_confounded"]["ci95"][0] > 0,
         "A3_additive_counterfactual_changing_gain": A["fused:cf_mae_changing"]["ci95"][0] > 0,
         "B1_interaction_mechanism_gain": B["fused:mech_error"]["ci95"][0] > 0,
         "B2_interaction_counterfactual_not_worse_by_0.01": B["fused:cf_mae_changing"]["ci95"][0] > -0.01}
    return {"criteria": c, "passed": all(c.values())}


def main():
    recs = [json.loads(line) for f in sys.argv[1:] if not f.startswith("--") for line in Path(f).open() if line.strip()]
    res = {fam: summarise(sorted((r for r in recs if r["family"] == fam), key=lambda r: r["world"]["seed"]))
           for fam in sorted({r["family"] for r in recs})}
    if "--gate" in sys.argv:
        res["gate_g54"] = gate_g54(res)
        print(json.dumps(res["gate_g54"], indent=1), file=sys.stderr)
    print(json.dumps(res, indent=1))
    target = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    if target:
        Path(target).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
