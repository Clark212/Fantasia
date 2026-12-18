"""Gate G61 (0.6.1) over strategy_hardening.py records, as pre-registered (benchmarks/preregistration/
strategy_hardening_study.md): paired differences over worlds, 95% bootstrap intervals (10,000 resamples, seed 0).
Usage: python benchmarks/strategy_hardening_analyze.py <external dir> <lab dir>   (writes <external dir>/gate.json; the
external set is named by the directory's last _part, e.g. heldout_child -> child)"""
import glob
import json
import random
import sys

FIXED = ["none", "safe", "pool", "none+corrob", "safe+corrob", "pool+corrob"]
ARMS = FIXED + ["select", "select_check", "check_only", "oracle"]
GATED = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--arm=")), "select")  # G61c: select_test; G61d: select_fresh_pass


def ci(d):
    rnd, n = random.Random(0), len(d)
    m = sorted(sum(rnd.choice(d) for _ in range(n)) / n for _ in range(10000))
    return round(sum(d) / n, 4), round(m[249], 4), round(m[9749], 4)


def main():
    out, n_pass, n = {}, 0, 0
    for name, d in ((sys.argv[1].rstrip("/").rsplit("_", 1)[-1], sys.argv[1]), ("lab", sys.argv[2])):  # e.g. child, munin
        recs = [json.loads(line) for f in sorted(glob.glob(d + "/*.jsonl")) for line in open(f)]
        allc = lambda arm: [sum(r["conditions"][c][arm] for c in r["conditions"]) / 4 for r in recs]  # noqa: E731
        cond = lambda c, arm: [r["conditions"][c][arm] for r in recs]  # noqa: E731
        arms = ARMS + ([GATED] if GATED not in ARMS else [])  # G61c: select_test; G61d: select_fresh_pass
        out[name] = {"gated_arm": GATED, "worlds": len(recs), "distinct": len({tuple(r["observed"]) for r in recs}),
                     "means_all": {a: round(sum(allc(a)) / len(recs), 4) for a in arms},
                     "means_by_condition": {c: {a: round(sum(cond(c, a)) / len(recs), 4) for a in arms}
                                            for c in recs[0]["conditions"]}, "criteria": {}}
        g = GATED
        crit = [(f"H1 {f}", allc(f), allc(g), 0.0) for f in FIXED]
        crit += [("H2 clean: safe", cond("same,0.0", "safe"), cond("same,0.0", g), 0.01),
                 ("H3 intervention: safe", cond("same,0.5", "safe"), cond("same,0.5", g), 0.0),
                 ("H4 negative transfer: safe", cond("shifted,0.0", "safe"), cond("shifted,0.0", g), 0.0),
                 ("H4 negative transfer: pool", cond("shifted,0.0", "pool"), cond("shifted,0.0", g), 0.0),
                 ("H5 compositional: safe", cond("shifted,0.5", "safe"), cond("shifted,0.5", g), 0.0)]
        for label, base, sel, margin in crit:
            m, lo, hi = ci([b - s for b, s in zip(base, sel)])
            ok = lo > -margin if margin else lo > 0
            out[name]["criteria"][label] = {"diff": m, "lo": lo, "hi": hi, "margin": margin, "passed": ok}
            n_pass, n = n_pass + ok, n + 1
            print(name, label, m, [lo, hi], "PASS" if ok else "fail")
        print(name, out[name]["means_all"])
    out.update(passed=n_pass == n, criteria_passed=n_pass, criteria=n)
    json.dump(out, open(sys.argv[1] + "/gate.json", "w"), indent=1)
    print(f"G61: {n_pass} of {n}", "PASSED" if n_pass == n else "NOT PASSED")


if __name__ == "__main__":
    main()
