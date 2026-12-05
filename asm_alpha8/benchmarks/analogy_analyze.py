"""Gate G64 (0.6.4 Analogical Transfer) over analogy_battery.py records, as pre-registered
(benchmarks/preregistration/analogy_study.md): paired differences over populations (each averaged over its conditions
and budgets), 95% bootstrap intervals (10,000 resamples, seed 0).
Usage: python benchmarks/analogy_analyze.py <external dir> <lab dir>   (writes <external dir>/gate.json)"""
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
        avg = lambda R, k, arm, s, c=None: [  # noqa: E731
            sum(a[arm][s] for key, a in r["kinds"][k].items() if c is None or key.startswith(c + ","))
            / sum(1 for key in r["kinds"][k] if c is None or key.startswith(c + ",")) for r in R]
        out[name] = {"populations": len(allr), "criteria": {}, "means": {}, "transfer_rate": {}, "mapping_correct": {}}
        crit = []
        for sp in ("tight", "loose"):
            R = [r for r in allr if r["spread"] == sp]
            out[name]["means"][sp] = {k: {a: round(sum(avg(R, k, a, "tv")) / len(R), 4) for a in ("own", "analogy", "true_map", "random_map")}
                                      for k in ("related", "changed", "foreign")}
            for k in ("related", "changed", "foreign"):
                rows = [a["analogy"] for r in R for a in r["kinds"][k].values()]
                out[name]["transfer_rate"][f"{sp} {k}"] = round(sum(x["transferred"] for x in rows) / len(rows), 3)
                done = [x["correct"] for x in rows if x["transferred"]]
                out[name]["mapping_correct"][f"{sp} {k}"] = round(sum(done) / len(done), 3) if done else None
            crit += [(f"A1 {sp} related tv", avg(R, "related", "own", "tv"), avg(R, "related", "analogy", "tv"), 0.0),
                     (f"A2 {sp} related regret", avg(R, "related", "own", "regret"), avg(R, "related", "analogy", "regret"), 0.0),
                     (f"A3 {sp} foreign tv non-inferior", avg(R, "foreign", "own", "tv"), avg(R, "foreign", "analogy", "tv"), 0.02),
                     (f"A4 {sp} random mapping non-inferior", avg(R, "related", "own", "tv"), avg(R, "related", "random_map", "tv"), 0.02),
                     (f"A5 {sp} changed tv non-inferior", avg(R, "changed", "own", "tv"), avg(R, "changed", "analogy", "tv"), 0.01)]
        crit += [(f"A6 related tv {c} non-inferior", avg(allr, "related", "own", "tv", c), avg(allr, "related", "analogy", "tv", c), 0.005)
                 for c in CONDS]
        for label, base, arm, margin in crit:
            m, lo, hi = ci([b - x for b, x in zip(base, arm)])
            ok = lo > -margin if margin else lo > 0
            out[name]["criteria"][label] = {"diff": m, "lo": lo, "hi": hi, "margin": margin, "passed": ok}
            n_pass, n = n_pass + ok, n + 1
            print(name, label, m, [lo, hi], "PASS" if ok else "fail")
    out.update(passed=n_pass == n, criteria_passed=n_pass, criteria=n)
    json.dump(out, open(sys.argv[1] + "/gate.json", "w"), indent=1)
    print(f"G64: {n_pass} of {n}", "PASSED" if n_pass == n else "NOT PASSED")


if __name__ == "__main__":
    main()
