"""Gates CAP1 and CAP2 over multilevel_causal.py records: paired differences (arm - asm arm) over worlds, 95% bootstrap
intervals (10,000 resamples, seed 0).
Usage: python benchmarks/multilevel_causal_analyze.py <records dir>                     (CAP1, writes summary.json)
       python benchmarks/multilevel_causal_analyze.py --cap2 <network dir> <lab dir>    (CAP2, writes <network dir>/gate.json)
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


def main():
    if sys.argv[1] == "--cap2":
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
