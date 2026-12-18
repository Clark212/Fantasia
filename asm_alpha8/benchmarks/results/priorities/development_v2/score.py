"""0.6.2 second attempt, development scoring: G62's criteria per network (as benchmarks/priority_analyze.py) for each
arm against coverage, at 5 rounds, and headroom (coverage tv and regret at 5 rounds vs G62's 10-round records of the
same worlds). Usage (from asm_alpha8): python3 -P -s benchmarks/results/priorities/development_v2/score.py"""
import glob
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from priority_analyze import ci  # noqa: E402

TEN = {n: f"{HERE.parent}/development/dev_{n}.jsonl" for n in
       ("lab", "alarm", "water", "pigs", "hailfinder", "child", "munin", "hepar2")}
TEN["andes"] = f"{HERE.parent}/heldout_andes/andes_0_50.jsonl"


def load(pattern):
    recs = defaultdict(dict)
    for f in sorted(glob.glob(pattern)):
        net = Path(f).stem.split("_")[1]
        for line in open(f):
            r = json.loads(line)
            recs[net][r["world"]] = r
    return recs


def main():
    five = load(f"{HERE}/parts/coverage-value-random_*.jsonl")
    for net, rs in load(f"{HERE}/parts/quality_*.jsonl").items():
        for w, r in rs.items():
            for c, rec in r["conditions"].items():
                five[net][w]["conditions"][c].update(rec)
    arms = [a for a in ("value", "quality") if all(a in c for rs in five.values() for r in rs.values()
                                                    for c in r["conditions"].values())]
    print("headroom: coverage tv / regret over all conditions, 10 rounds (G62 records) -> 5 rounds")
    for net, rs in five.items():
        ten = {r["world"]: r for line in open(TEN[net]) for r in [json.loads(line)] if r["world"] in rs}
        m = lambda recs, s: sum(sum(c["coverage"][s] for c in r["conditions"].values()) / 4 for r in recs) / len(recs)  # noqa: E731
        print(f"  {net:10s} n={len(rs)}  tv {m(ten.values(), 'tv'):.4f} -> {m(rs.values(), 'tv'):.4f}   "
              f"regret {m(ten.values(), 'regret'):.4f} -> {m(rs.values(), 'regret'):.4f}")
    for arm in arms:
        print(f"\n== {arm} vs coverage at 5 rounds (G62 criteria; * = fails)")
        for net, rs in five.items():
            recs = [rs[w] for w in sorted(rs)]
            conds = list(recs[0]["conditions"])
            allc = lambda a, s: [sum(r["conditions"][c][a][s] for c in conds) / 4 for r in recs]  # noqa: E731
            cond = lambda c, a, s: [r["conditions"][c][a][s] for r in recs]  # noqa: E731
            crit = [("P1", allc("coverage", "tv"), allc(arm, "tv"), 0.0), ("P2", allc("coverage", "regret"), allc(arm, "regret"), 0.0),
                    ("P3", allc("random", "tv"), allc(arm, "tv"), 0.0)]
            crit += [(f"P4 {c}", cond(c, "coverage", "tv"), cond(c, arm, "tv"), 0.02) for c in conds]
            crit += [(f"P5 {c}", cond(c, "coverage", "regret"), cond(c, arm, "regret"), 0.02) for c in conds]
            res = []
            for label, base, val, margin in crit:
                mean, lo, _ = ci([b - v for b, v in zip(base, val)])
                res.append((label, mean, lo, lo > -margin if margin else lo > 0))
            print(f"  {net:10s} {sum(r[3] for r in res)}/11  " + "  ".join(
                f"{lab} {mean:+.4f}[{lo:+.4f}]{'' if ok else '*'}" for lab, mean, lo, ok in res))


if __name__ == "__main__":
    main()
