"""Gate G66 (0.6.6 Knowledge Consolidation, the one final gate) over consolidation_battery.py records, as pre-registered
(benchmarks/preregistration/consolidation_study.md). Differences are paired over populations (Track 2) or worlds
(Track 1), each averaged over its conditions and budgets; 95% bootstrap intervals (10,000 resamples, seed 0).
Files per data set D (lab, survey, asia) in <dir>: t2_D.jsonl (Track 2, --corrupt), t2c_D.jsonl (Track 2, --corrupt
--combined), t1_D.jsonl (Track 1, --track=1); and <dir>/regression.json ({"suite": bool, "reproduced": bool}).
Usage: python benchmarks/consolidation_analyze.py <dir>   (writes <dir>/gate.json)"""
import json
import sys
from pathlib import Path

CONDS = ("same,0.0", "same,0.5", "shifted,0.0", "shifted,0.5")
SETS = ("lab", "survey", "asia")


def ci(d):
    import random
    rnd, n = random.Random(0), len(d)
    m = sorted(sum(rnd.choice(d) for _ in range(n)) / n for _ in range(10000))
    return round(sum(d) / n, 4), round(m[249], 4), round(m[9749], 4)


def avg(r, kinds, arm, score, cond=None):
    """One population's mean over the kinds' cases (conditions x budgets), optionally one condition."""
    xs = [a[arm][score] for k in kinds for key, a in r["kinds"][k].items() if cond is None or key.startswith(cond + ",")]
    return sum(xs) / len(xs)


def main():
    root = Path(sys.argv[1])
    load = lambda name: [json.loads(line) for line in open(root / name) if line.strip()]  # noqa: E731
    out, crit = {}, []

    def gain(label, base, cand, margin=0.0):  # base - cand (lower error is better): lower bound > -margin
        m, lo, hi = ci([b - c for b, c in zip(base, cand)])
        crit.append((label, {"diff": m, "lo": lo, "hi": hi, "margin": margin, "passed": lo > -margin if margin else lo > 0}))

    def share(label, ok: list, need: float):
        rate = sum(ok) / len(ok)
        crit.append((label, {"rate": round(rate, 4), "need": need, "passed": rate >= need}))

    for d in SETS:
        t2, t2c, t1 = load(f"t2_{d}.jsonl"), load(f"t2c_{d}.jsonl"), load(f"t1_{d}.jsonl")
        out[d] = {"populations": len(t2), "combined": len(t2c), "worlds": len(t1)}
        rel = ("related_a", "related_b")
        f = lambda R, kinds, arm, s="tv", c=None: [avg(r, kinds, arm, s, c) for r in R]  # noqa: E731
        gain(f"{d} C1 related tv vs own", f(t2, rel, "own"), f(t2, rel, "consolidated"))
        gain(f"{d} C2 related tv vs single", f(t2, rel, "single"), f(t2, rel, "consolidated"))
        gain(f"{d} C3 related regret vs own", f(t2, rel, "own", "regret"), f(t2, rel, "consolidated", "regret"))
        for c in CONDS:
            gain(f"{d} C4 related tv vs own, {c}", f(t2, rel, "own", c=c), f(t2, rel, "consolidated", c=c), 0.005)
        gain(f"{d} C5 foreign tv vs own", f(t2, ("foreign",), "own"), f(t2, ("foreign",), "consolidated"), 0.02)
        gain(f"{d} C6 foreign tv vs single", f(t2, ("foreign",), "single"), f(t2, ("foreign",), "consolidated"), 0.015)
        gain(f"{d} C7 changed tv vs own", f(t2, ("changed",), "own"), f(t2, ("changed",), "consolidated"), 0.01)
        fam = lambda g: {x[0] for x in g}  # noqa: E731
        share(f"{d} C8 families never share a group", [not any({"a", "b"} <= fam(g) for g in r["groups"]) for r in t2], 0.9)
        share(f"{d} C9 corrupted system kept apart from A", [not any("x0" in g and "a" in fam(g) for g in r["groups"])
                                                             for r in t2], 0.9)
        share(f"{d} C10 groups partition the systems", [sorted(sum(r["groups"], [])) == sorted(f"{a}{b}" for a, b in r["order"])
                                                        for r in t2 + t2c], 1.0)
        k1 = lambda R, kind, arm, s="tv": [r["kinds"][kind][arm][s] for r in R]  # noqa: E731
        gain(f"{d} C11 stable: no loss against unbounded memory", k1(t1, "stable", "all"), k1(t1, "stable", "consolidated"), 0.005)
        share(f"{d} C12 stable: stores less than unbounded memory",
              [r["kinds"]["stable"]["consolidated"]["stored"] < r["kinds"]["stable"]["all"]["stored"] for r in t1], 1.0)
        gain(f"{d} C13 stable tv vs fifo", k1(t1, "stable", "fifo"), k1(t1, "stable", "consolidated"))
        # (unguarded epochs are lossless, so the unguarded arm equals unbounded memory: C14 is also the guard's test)
        gain(f"{d} C14 changed tv vs unbounded memory", k1(t1, "changed", "all"), k1(t1, "changed", "consolidated"))
        gain(f"{d} C15 changed tv vs fifo", k1(t1, "changed", "fifo"), k1(t1, "changed", "consolidated"))
        share(f"{d} C16 every record accounted for", [r["kinds"][k]["consolidated"]["accounted"] == [800, 320]
                                                      for r in t1 for k in r["kinds"]], 1.0)
        share(f"{d} C17 changed variable found stale", [bool(r["kinds"]["changed"]["consolidated"]["stale"][r["changed_variable"]])
                                                        for r in t1], 0.6)
        false = [bool(s) for r in t1 for s in r["kinds"]["stable"]["consolidated"]["stale"].values()]
        crit.append((f"{d} C18 stable: false stale flags", {"rate": round(sum(false) / len(false), 4), "max": 0.05,
                                                             "passed": sum(false) / len(false) <= 0.05}))
        gain(f"{d} C19 combined: related tv vs own", f(t2c, rel, "own"), f(t2c, rel, "consolidated"))
        gain(f"{d} C20 combined: foreign tv vs own", f(t2c, ("foreign",), "own"), f(t2c, ("foreign",), "consolidated"), 0.02)
    reg = json.loads((root / "regression.json").read_text())
    crit.append(("C21 test suites pass", {"passed": bool(reg["suite"])}))
    crit.append(("C22 0.6.3 and 0.6.5 records reproduce exactly", {"passed": bool(reg["reproduced"])}))
    for label, c in crit:
        print(label, {k: v for k, v in c.items() if k != "passed"}, "PASS" if c["passed"] else "fail")
    n_pass = sum(c["passed"] for _, c in crit)
    out.update(criteria=dict(crit), criteria_passed=n_pass, of=len(crit), passed=n_pass == len(crit))
    (root / "gate.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"G66: {n_pass} of {len(crit)}", "PASSED" if n_pass == len(crit) else "NOT PASSED")


if __name__ == "__main__":
    main()
