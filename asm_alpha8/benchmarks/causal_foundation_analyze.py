"""Summarise causal_foundation.py runs: per arm, the mean absolute error of P(y | do(x)) predictions, causal claims,
false claims (claimed where the true effect is below 0.05) and true effects found (>= 0.1). The error is reported over
all pairs and over pairs with a true effect (`mae_effects`, weighted by pairs). Paired differences of each error (arm - asm) are averaged over worlds with a 95% bootstrap interval (10,000 resamples, seed 0).
--gate evaluates G50.
Usage: python benchmarks/causal_foundation_analyze.py <run.jsonl> [...] [--json=<out.json>] [--gate]
"""
import json
import random
import sys
from pathlib import Path

ARMS = ("asm", "random_experiments", "passive_only", "see")


def interval(xs: list, n: int = 10000) -> list:
    rnd, m = random.Random(0), len(xs)
    means = sorted(sum(rnd.choice(xs) for _ in range(m)) / m for _ in range(n))
    return [round(means[int(0.025 * n)], 5), round(means[int(0.975 * n)], 5)]


def summarise(recs: list) -> dict:
    tot = {k: sum(r["arms"]["_world"][k] for r in recs) for k in ("true_effects", "no_effects", "pairs")}
    out = {"worlds": len(recs), **tot, "arms": {}, "error_minus_asm": {}}
    for arm in ARMS:
        a = [r["arms"][arm] for r in recs]
        claims, false = sum(x["claims"] for x in a), sum(x["false_claims"] for x in a)
        eff = [x for x in a if x.get("mae_effects") is not None]
        out["arms"][arm] = {"mae": round(sum(x["mae"] for x in a) / len(a), 5),
                            "mae_effects": round(sum(x["mae_effects"] * x["n_effects"] for x in eff) / max(1, sum(x["n_effects"] for x in eff)), 5),
                            "claims": claims, "false_claims": false,
                            "false_claim_rate": round(false / claims, 4) if claims else 0.0,
                            "found": sum(x["found"] for x in a), "recall": round(sum(x["found"] for x in a) / max(1, tot["true_effects"]), 4)}
    for arm in ARMS[1:]:
        for key, name in (("mae", "error_minus_asm"), ("mae_effects", "effect_error_minus_asm")):
            d = [r["arms"][arm][key] - r["arms"]["asm"][key] for r in recs if r["arms"]["asm"].get(key) is not None]
            out.setdefault(name, {})[arm] = {"mean": round(sum(d) / len(d), 5), "ci95": interval(d), "worlds": len(d),
                                             "worlds_asm_better": sum(x > 0 for x in d), "worlds_asm_worse": sum(x < 0 for x in d)}
    return out


def gate_g50(res: dict) -> dict:
    """G50 as pre-registered in benchmarks/preregistration/causal_foundation_study.md."""
    A, E = res["arms"], res["error_minus_asm"]
    c = {"A1_beats_correlation": E["see"]["ci95"][0] > 0,
         "A2_interventions_help": E["passive_only"]["ci95"][0] > 0,
         "B1_no_claims_from_passive_data": A["passive_only"]["claims"] == 0,
         "B2_false_claim_rate<=0.05": A["asm"]["false_claim_rate"] <= 0.05,
         "C_recall>=0.40": A["asm"]["recall"] >= 0.40}
    return {"criteria": c, "passed": all(c.values())}


def main():
    recs = [json.loads(line) for f in sys.argv[1:] if not f.startswith("--") for line in Path(f).open() if line.strip()]
    res = summarise(sorted(recs, key=lambda r: r["world"]["seed"]))
    if "--gate" in sys.argv:
        res["gate_g50"] = gate_g50(res)
        print(json.dumps(res["gate_g50"], indent=1), file=sys.stderr)
    print(json.dumps(res, indent=1))
    target = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    if target:
        Path(target).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
