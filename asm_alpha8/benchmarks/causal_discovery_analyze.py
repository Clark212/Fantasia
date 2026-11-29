"""Summarise causal_discovery.py runs: per arm, pooled precision and recall of directed edges and of the skeleton, and
mean per-world F1; paired F1 differences (asm - arm) over worlds with a 95% bootstrap interval (10,000 resamples, seed 0).
--gate evaluates G51.
Usage: python benchmarks/causal_discovery_analyze.py <run.jsonl> [...] [--json=<out.json>] [--gate]
"""
import json
import random
import sys
from pathlib import Path

ARMS = ("asm", "asm_single_target", "layer_0_5_0", "pc", "correlation")


def interval(xs: list, n: int = 10000) -> list:
    rnd, m = random.Random(0), len(xs)
    means = sorted(sum(rnd.choice(xs) for _ in range(m)) / m for _ in range(n))
    return [round(means[int(0.025 * n)], 4), round(means[int(0.975 * n)], 4)]


def summarise(recs: list) -> dict:
    out = {"worlds": len(recs), "true_edges": sum(r["arms"]["asm"]["real"] for r in recs), "arms": {}, "f1_asm_minus": {}}
    for arm in ARMS:
        a = [r["arms"][arm] for r in recs]
        tot = {k: sum(x[k] for x in a) for k in ("claimed", "tp", "real", "skel_claimed", "skel_tp")}
        out["arms"][arm] = {"precision": round(tot["tp"] / tot["claimed"], 4) if tot["claimed"] else None,
                            "recall": round(tot["tp"] / tot["real"], 4), "f1": round(sum(x["f1"] for x in a) / len(a), 4),
                            "skel_precision": round(tot["skel_tp"] / tot["skel_claimed"], 4) if tot["skel_claimed"] else None,
                            "skel_recall": round(tot["skel_tp"] / tot["real"], 4),
                            "skel_f1": round(sum(x["skel_f1"] for x in a) / len(a), 4), **tot}
    for arm in ARMS[1:]:
        for key in ("f1", "skel_f1"):
            d = [r["arms"]["asm"][key] - r["arms"][arm][key] for r in recs]
            out["f1_asm_minus"][f"{arm}:{key}"] = {"mean": round(sum(d) / len(d), 4), "ci95": interval(d),
                                                   "worlds_asm_better": sum(x > 0 for x in d), "worlds_asm_worse": sum(x < 0 for x in d)}
    return out


def gate_g51(res: dict) -> dict:
    """G51 as pre-registered in benchmarks/preregistration/causal_discovery_study.md."""
    A, F = res["arms"]["asm"], res["f1_asm_minus"]
    c = {"A1_directed_f1_beats_pc": F["pc:f1"]["ci95"][0] > 0,
         "A2_skeleton_f1_beats_pc": F["pc:skel_f1"]["ci95"][0] > 0,
         "A3_skeleton_f1_beats_correlation": F["correlation:skel_f1"]["ci95"][0] > 0,
         "B_precision>=0.95": (A["precision"] or 0) >= 0.95,
         "C_recall>=0.50": A["recall"] >= 0.50}
    return {"criteria": c, "passed": all(c.values())}


def main():
    recs = [json.loads(line) for f in sys.argv[1:] if not f.startswith("--") for line in Path(f).open() if line.strip()]
    res = summarise(sorted(recs, key=lambda r: r["world"]["seed"]))
    if "--gate" in sys.argv:
        res["gate_g51"] = gate_g51(res)
        print(json.dumps(res["gate_g51"], indent=1), file=sys.stderr)
    print(json.dumps(res, indent=1))
    target = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    if target:
        Path(target).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
