"""Gates CAP1 and CAP2 over multilevel_causal.py records: paired differences (arm - asm arm) over worlds, 95% bootstrap
intervals (10,000 resamples, seed 0).
Usage: python benchmarks/multilevel_causal_analyze.py <records dir>                     (CAP1, writes summary.json)
       python benchmarks/multilevel_causal_analyze.py --cap2 <network dir> <lab dir>    (CAP2, writes <network dir>/gate.json)
       python benchmarks/multilevel_causal_analyze.py --cap3 <network rate .5 dir> <lab rate .5 dir> <network rate 0 dir>
                                                                                  (CAP3, writes <first dir>/gate.json)
"""
import glob
import json
import random
import sys


def load(d):
    return [json.loads(line) for f in sorted(glob.glob(d + "/*.jsonl")) for line in open(f)]


def ci(d):
    rnd, n = random.Random(0), len(d)
    m = sorted(sum(rnd.choice(d) for _ in range(n)) / n for _ in range(10000))
    return sum(d) / n, m[249], m[9749]


def criterion(recs, score, arm, base, margin=0.0):
    """arm - base on score; passed when the interval's lower end is above -margin (0: base strictly better)."""
    m, lo, hi = ci([r["arms"][arm][score] - r["arms"][base][score] for r in recs])
    return dict(score=score, arm=arm, base=base, diff=round(m, 4), lo=round(lo, 4), hi=round(hi, 4),
                passed=lo > -margin if margin else lo > 0)


def show(recs, name):
    print(name, len(recs), "worlds; distinct", len({tuple(r["observed"]) for r in recs}))
    for s in ("tv", "regret", "tv_pair"):
        if s in recs[0]["arms"]["asm"]:
            print(" ", s, {a: round(sum(r["arms"][a][s] for r in recs) / len(recs), 4) for a in recs[0]["arms"]})


def cap3(recs):
    """Per-world false claims and recall (worlds with true edges only, as None otherwise) for the CAP3 records."""
    for r in recs:
        for a in r["arms"].values():
            a["false"] = a["claims"] - a["correct"]
    return recs


def main():
    if sys.argv[1] == "--cap3":
        off, lab, clean = (cap3(load(d)) for d in sys.argv[2:5])
        for recs, d in ((off, sys.argv[2]), (lab, sys.argv[3]), (clean, sys.argv[4])):
            print(d, len(recs), "worlds; distinct", len({tuple(r["observed"]) for r in recs}),
                  {a: {s: round(sum(r["arms"][a][s] or 0 for r in recs) / len(recs), 4) for s in ("tv", "false", "recall")}
                   for a in recs[0]["arms"]})
        rec = lambda rs: [r for r in rs if r["true_edges"]]  # noqa: E731
        # (records, score, arm, base[, margin]): arm - base must lie above 0 (or above -margin)
        crit = [(off, "false", "asm_safe", "asm_corrob"), (rec(off), "recall", "asm_corrob", "asm_safe", 0.05),
                (off, "tv", "asm_safe", "asm_corrob"), (lab, "false", "asm_safe", "asm_corrob"),
                (lab, "tv", "asm_safe", "asm_corrob"), (clean, "tv", "asm_safe", "asm_corrob", 0.005),
                (rec(clean), "recall", "asm_corrob", "asm_safe", 0.05)]
        out = {f"T{i}": criterion(recs, s, arm, base, *m) for i, (recs, s, arm, base, *m) in enumerate(crit, 1)}
        path = sys.argv[2] + "/gate.json"
    elif sys.argv[1] == "--cap2":
        net, lab = load(sys.argv[2]), load(sys.argv[3])
        show(net, sys.argv[2]), show(lab, sys.argv[3])
        crit = [(net, "tv", "asm"), (net, "tv", "marginal"), (net, "tv", "binarized"), (net, "tv", "correlation"),
                (net, "regret", "asm", 0.01), (lab, "tv_pair", "asm_pool"), (lab, "tv", "asm")]
        out = {f"S{i}": criterion(recs, s, arm, "asm_safe", *m) for i, (recs, s, arm, *m) in enumerate(crit, 1)}
        out["not_gated_pool_vs_safe_tv"] = criterion(net, "tv", "asm_pool", "asm_safe")
        path = sys.argv[2] + "/gate.json"
    else:
        net = load(sys.argv[1])
        show(net, sys.argv[1])
        crit = [("tv", "binarized"), ("tv", "marginal"), ("tv", "correlation"), ("regret", "binarized"),
                ("regret", "marginal")]
        out = {f"C{i}": criterion(net, s, arm, "asm") for i, (s, arm) in enumerate(crit, 1)}
        path = sys.argv[1] + "/summary.json"
    for k, v in out.items():
        print(k, v)
    out["passed"] = all(v["passed"] for k, v in out.items() if k[0] in "CS")
    json.dump(out, open(path, "w"), indent=1)
    print("PASSED", out["passed"])


if __name__ == "__main__":
    main()
