"""Summarise causal_world_model.py runs per family: per arm, mean error on single queries, on single queries with a true
effect (weighted by query) and on joint queries; paired per-world error differences (arm - world_model: positive =
the world model is better), 95% bootstrap (10,000 resamples, seed 0). --gate evaluates G55.
Usage: python benchmarks/causal_world_model_analyze.py <run.jsonl> [...] [--json=<out.json>] [--gate]
"""
import json
import random
import sys
from pathlib import Path

ARMS = ("world_model", "layer_0_5_0", "passive_model", "correlation")
KEYS = ("mae_single", "mae_effects", "mae_joint")


def interval(xs: list, n: int = 10000) -> list:
    rnd, m = random.Random(0), len(xs)
    means = sorted(sum(rnd.choice(xs) for _ in range(m)) / m for _ in range(n))
    return [round(means[int(0.025 * n)], 5), round(means[int(0.975 * n)], 5)]


def summarise(recs: list) -> dict:
    out = {"worlds": len(recs), "arms": {}, "error_minus_world_model": {}}
    for a in ARMS:
        rows = [r["arms"][a] for r in recs]
        eff = [x for x in rows if x["mae_effects"] is not None]
        out["arms"][a] = {"mae_single": round(sum(x["mae_single"] for x in rows) / len(rows), 5),
                          "mae_effects": round(sum(x["mae_effects"] * x["n_effects"] for x in eff) / max(1, sum(x["n_effects"] for x in eff)), 5),
                          "mae_joint": round(sum(x["mae_joint"] for x in rows) / len(rows), 5)}
    for a in ARMS[1:]:
        for k in KEYS:
            d = [r["arms"][a][k] - r["arms"]["world_model"][k] for r in recs if r["arms"][a][k] is not None and r["arms"]["world_model"][k] is not None]
            out["error_minus_world_model"][f"{a}:{k}"] = {"mean": round(sum(d) / len(d), 5), "ci95": interval(d), "worlds": len(d),
                                                         "worlds_wm_better": sum(x > 0 for x in d), "worlds_wm_worse": sum(x < 0 for x in d)}
    return out


def gate_g55(res: dict) -> dict:
    """G55 as pre-registered in benchmarks/preregistration/causal_world_model_study.md."""
    c = {}
    for fam in ("additive", "interaction"):
        E = res[fam]["error_minus_world_model"]
        for a in ARMS[1:]:
            for k in ("mae_single", "mae_joint"):
                c[f"{fam}:{k}:beats_{a}"] = E[f"{a}:{k}"]["ci95"][0] > 0
        c[f"{fam}:mae_effects:beats_layer_0_5_0"] = E["layer_0_5_0:mae_effects"]["ci95"][0] > 0
    return {"criteria": c, "passed": all(c.values())}


def main():
    recs = [json.loads(line) for f in sys.argv[1:] if not f.startswith("--") for line in Path(f).open() if line.strip()]
    res = {fam: summarise(sorted((r for r in recs if r["family"] == fam), key=lambda r: r["world"]["seed"]))
           for fam in sorted({r["family"] for r in recs})}
    if "--gate" in sys.argv:
        res["gate_g55"] = gate_g55(res)
        print(json.dumps(res["gate_g55"], indent=1), file=sys.stderr)
    print(json.dumps(res, indent=1))
    target = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    if target:
        Path(target).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
