"""Gate G62 (0.6.2 Adaptive Priorities) over priority_battery.py records, as pre-registered
(benchmarks/preregistration/priorities_study.md): paired differences over worlds, 95% bootstrap intervals (10,000
resamples, seed 0). Usage: python benchmarks/priority_analyze.py <external dir> <lab dir> [--arm=value]  (writes <external
dir>/gate.json; 0.6.2 second attempt: `--arm=quality` scores that arm in place of value)"""
import glob
import json
import random
import sys


def ci(d):
    rnd, n = random.Random(0), len(d)
    m = sorted(sum(rnd.choice(d) for _ in range(n)) / n for _ in range(10000))
    return round(sum(d) / n, 4), round(m[249], 4), round(m[9749], 4)


ARM = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--arm=")), "value")
DIRS = [a for a in sys.argv[1:] if not a.startswith("--")]


def main():
    out, n_pass, n = {}, 0, 0
    for d in DIRS[:2]:
        name = d.rstrip("/").rsplit("_", 1)[-1]
        recs = [json.loads(line) for f in sorted(glob.glob(d + "/*.jsonl")) for line in open(f)]
        conds = list(recs[0]["conditions"])
        allc = lambda arm, s: [sum(r["conditions"][c][arm][s] for c in conds) / 4 for r in recs]  # noqa: E731
        cond = lambda c, arm, s: [r["conditions"][c][arm][s] for r in recs]  # noqa: E731
        crit = [("P1 tv vs coverage", allc("coverage", "tv"), allc(ARM, "tv"), 0.0),
                ("P2 regret vs coverage", allc("coverage", "regret"), allc(ARM, "regret"), 0.0),
                ("P3 tv vs random", allc("random", "tv"), allc(ARM, "tv"), 0.0)]
        crit += [(f"P4 tv {c} non-inferior", cond(c, "coverage", "tv"), cond(c, ARM, "tv"), 0.02) for c in conds]
        crit += [(f"P5 regret {c} non-inferior", cond(c, "coverage", "regret"), cond(c, ARM, "regret"), 0.02)
                 for c in conds]
        out[name] = {"worlds": len(recs), "distinct": len({tuple(r["observed"]) for r in recs}),
                     "means": {c: {a: {s: round(sum(cond(c, a, s)) / len(recs), 4) for s in ("tv", "regret")}
                                   for a in ("coverage", "value", "random") + ((ARM,) if ARM != "value" else ())} for c in conds}, "criteria": {}}
        for label, base, val, margin in crit:
            m, lo, hi = ci([b - v for b, v in zip(base, val)])
            ok = lo > -margin if margin else lo > 0
            out[name]["criteria"][label] = {"diff": m, "lo": lo, "hi": hi, "margin": margin, "passed": ok}
            n_pass, n = n_pass + ok, n + 1
            print(name, label, m, [lo, hi], "PASS" if ok else "fail")
    out.update(passed=n_pass == n, criteria_passed=n_pass, criteria=n)
    json.dump(out, open(DIRS[0] + "/gate.json", "w"), indent=1)
    print(f"G62: {n_pass} of {n}", "PASSED" if n_pass == n else "NOT PASSED")


if __name__ == "__main__":
    main()
