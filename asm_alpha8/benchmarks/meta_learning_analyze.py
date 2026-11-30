"""Summarise meta_learning.py runs and evaluate gate G60 (benchmarks/preregistration/meta_learning_study.md) or, with
--gate-v2, G60b (benchmarks/preregistration/meta_learning_v2_study.md).
Per spread, kind of new system, budget and arm: mean mae_single, mech_error, F1, false claims, and how often meta
borrowed. Paired differences are over populations, with 95% bootstrap intervals (10,000 resamples, seed 0).
Usage: python benchmarks/meta_learning_analyze.py <run.jsonl> [...] [--gate] [--gate-v2] [--json=<out.json>]
"""
import json
import random
import sys
from pathlib import Path

SMALL, LARGE = ("100,40", "200,80", "400,160"), "1000,400"
ARMS = ("own", "single", "pooled", "meta", "meta_unguarded", "meta_g60")


def interval(xs: list, n: int = 10000) -> list:
    rnd, m = random.Random(0), len(xs)
    means = sorted(sum(rnd.choice(xs) for _ in range(m)) / m for _ in range(n))
    return [round(means[int(0.025 * n)], 5), round(means[int(0.975 * n)], 5)]


def mean(xs: list):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 5) if xs else None


def summarise(recs: list) -> dict:
    out = {}
    for spread in sorted({r["spread"] for r in recs}):
        rs = [r for r in recs if r["spread"] == spread]
        out[spread] = {"populations": len(rs)}
        first = next(iter(next(iter(rs[0]["kinds"].values())).values()))
        arms = [a for a in ARMS if a in first]
        for kind in rs[0]["kinds"]:
            for b in rs[0]["kinds"][kind]:
                cell = [r["kinds"][kind][b] for r in rs]
                s = {a: {m: mean([c[a][m] for c in cell]) for m in ("mae_single", "mech_error", "f1", "false_claims")} for a in arms}
                s["meta_borrowed"] = sum(c["meta"]["borrowed"] for c in cell)
                s["meta_minus"] = {}
                for a in arms:
                    if a != "meta":
                        d = [c["meta"]["mae_single"] - c[a]["mae_single"] for c in cell]
                        s["meta_minus"][a] = {"mean": mean(d), "ci95": interval(d)}
                out[spread][f"{kind} {b}"] = s
    return out


def gate_g60(res: dict) -> dict:
    c = {}
    for sp in ("tight", "loose"):
        r = res[sp]
        d = lambda kind, b, arm: r[f"{kind} {b}"]["meta_minus"][arm]  # noqa: E731
        for b in SMALL:
            c[f"A_{sp}_related_{b}_beats_own"] = d("related", b, "own")["ci95"][1] < 0
            c[f"B1_{sp}_related_{b}_beats_single"] = d("related", b, "single")["ci95"][1] < 0
            c[f"B2_{sp}_related_{b}_pooled_margin"] = d("related", b, "pooled")["mean"] <= 0.005
            if sp == "loose":
                c[f"B3_{sp}_related_{b}_beats_pooled"] = d("related", b, "pooled")["ci95"][1] < 0
        c[f"C_{sp}_related_{LARGE}_no_harm"] = d("related", LARGE, "own")["mean"] <= 0.002
        for b in SMALL + (LARGE,):
            c[f"D1_{sp}_foreign_{b}_margin"] = d("foreign", b, "own")["mean"] <= 0.02
            c[f"D2_{sp}_foreign_{b}_guard_helps"] = d("foreign", b, "meta_unguarded")["ci95"][1] < 0
            c[f"D3_{sp}_changed_{b}_margin"] = d("changed", b, "own")["mean"] <= 0.01
        c[f"D4_{sp}_changed_{LARGE}_guard_helps"] = d("changed", LARGE, "meta_unguarded")["ci95"][1] < 0
    return {"criteria": c, "passed": all(c.values()), "met": sum(c.values()), "of": len(c)}


def gate_g60b(res: dict) -> dict:
    """G60b: G60's 49 criteria unchanged, plus the learned passive bias contributing (E)."""
    g = gate_g60(res)
    c = dict(g["criteria"])
    for sp in ("tight", "loose"):
        d = res[sp]["related 100,40"]["meta_minus"]["meta_g60"]
        c[f"E_{sp}_related_100,40_vs_g60"] = d["ci95"][1] < 0 if sp == "loose" else d["mean"] <= 0.002
    return {"criteria": c, "passed": all(c.values()), "met": sum(c.values()), "of": len(c)}


def main():
    recs = [json.loads(line) for f in sys.argv[1:] if not f.startswith("--") for line in Path(f).open() if line.strip()]
    res = summarise(recs)
    print(json.dumps(res, indent=1))
    if "--gate" in sys.argv:
        res["gate_g60"] = gate_g60(res)
        print(json.dumps(res["gate_g60"], indent=1), file=sys.stderr)
    if "--gate-v2" in sys.argv:
        res["gate_g60b"] = gate_g60b(res)
        print(json.dumps(res["gate_g60b"], indent=1), file=sys.stderr)
    target = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    if target:
        Path(target).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
