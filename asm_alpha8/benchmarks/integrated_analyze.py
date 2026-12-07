"""Gate G65 (0.6.5 Integrated Stage 6 learner) over integrated_battery.py records, as pre-registered
(benchmarks/preregistration/integrated_study.md): paired differences over populations (each averaged over its
conditions and budgets), 95% bootstrap intervals (10,000 resamples, seed 0).
Usage: python benchmarks/integrated_analyze.py <external dir> <lab dir>   (writes <external dir>/gate.json)"""
import glob
import json
import random
import sys

CONDS = ("same,0.0", "same,0.5", "shifted,0.0", "shifted,0.5")


def ci(d):
    rnd, n = random.Random(0), len(d)
    m = sorted(sum(rnd.choice(d) for _ in range(n)) / n for _ in range(10000))
    return round(sum(d) / n, 4), round(m[249], 4), round(m[9749], 4)


def main():
    out, n_pass, n = {}, 0, 0
    for d in sys.argv[1:3]:
        name = d.rstrip("/").rsplit("_", 1)[-1]
        allr = [json.loads(line) for f in sorted(glob.glob(d + "/*.jsonl")) for line in open(f)]
        out[name] = {"populations": len(allr), "criteria": {}, "means": {}}
        avg = lambda R, k, arm, s, c=None: [sum(a[arm][s] for key, a in r["kinds"][k].items() if c is None or key.startswith(c + ","))  # noqa: E731
                                            / sum(1 for key in r["kinds"][k] if c is None or key.startswith(c + ",")) for r in R]
        crit = []
        for sp in ("tight", "loose"):
            R = [r for r in allr if r["spread"] == sp]
            out[name]["means"][sp] = {k: {a: {s: round(sum(avg(R, k, a, s)) / len(R), 4) for s in ("tv", "regret")}
                                          for a in ("default", "integrated", "no_memory")} for k in ("related", "changed", "foreign")}
            crit += [(f"I1 {sp} related tv", avg(R, "related", "default", "tv"), avg(R, "related", "integrated", "tv"), 0.0),
                     (f"I2 {sp} related regret", avg(R, "related", "default", "regret"), avg(R, "related", "integrated", "regret"), 0.0),
                     (f"I3 {sp} changed tv non-inferior", avg(R, "changed", "default", "tv"), avg(R, "changed", "integrated", "tv"), 0.01),
                     (f"I4 {sp} foreign tv non-inferior", avg(R, "foreign", "default", "tv"), avg(R, "foreign", "integrated", "tv"), 0.02),
                     (f"I5 {sp} related tv vs no memory", avg(R, "related", "no_memory", "tv"), avg(R, "related", "integrated", "tv"), 0.0)]
        crit += [(f"I6 related tv {c} non-inferior", avg(allr, "related", "default", "tv", c),
                  avg(allr, "related", "integrated", "tv", c), 0.005) for c in CONDS]
        for label, base, meta, margin in crit:
            m, lo, hi = ci([b - x for b, x in zip(base, meta)])
            ok = lo > -margin if margin else lo > 0
            out[name]["criteria"][label] = {"diff": m, "lo": lo, "hi": hi, "margin": margin, "passed": ok}
            n_pass, n = n_pass + ok, n + 1
            print(name, label, m, [lo, hi], "PASS" if ok else "fail")
    out.update(passed=n_pass == n, criteria_passed=n_pass, criteria=n)
    json.dump(out, open(sys.argv[1] + "/gate.json", "w"), indent=1)
    print(f"G65: {n_pass} of {n}", "PASSED" if n_pass == n else "NOT PASSED")


if __name__ == "__main__":
    main()
