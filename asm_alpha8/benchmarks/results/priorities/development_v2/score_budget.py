"""0.6.2 second attempt, development: the same 100 design records split as 5x20, 10x10 and 20x5 (rounds x records per
round), with G62's 10x20 (200 records) for reference, on 30 worlds of lab, alarm, munin, hepar2 and andes. Per network
and configuration: coverage's tv and regret (headroom), how often an arm's experiment allocation differs from coverage's
(share of world-conditions with different design counts per variable), and G62's 11 criteria for value and quality.
Usage (from asm_alpha8): python3 -P -s benchmarks/results/priorities/development_v2/score_budget.py"""
import glob
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from priority_analyze import ci  # noqa: E402

NETS = {"lab": range(100, 130), "alarm": range(100, 130), "munin": range(200, 230), "hepar2": range(200, 230),
        "andes": range(0, 30)}


def merge(dst, files, net):
    for f in files:
        for line in open(f):
            r = json.loads(line)
            if r["world"] in NETS[net]:
                old = dst.setdefault(r["world"], r)
                if old is not r:
                    for c, rec in r["conditions"].items():
                        old["conditions"][c].update(rec)


def configs():
    out = defaultdict(dict)
    for net in NETS:
        ten = f"{HERE.parent}/heldout_andes/andes_0_50.jsonl" if net == "andes" else f"{HERE.parent}/development/dev_{net}.jsonl"
        merge(out[("10x20", net)], [ten], net)
        merge(out[("5x20", net)], sorted(glob.glob(f"{HERE}/parts/*_{net}_*.jsonl")), net)
        for rp in ("10x10", "20x5"):
            merge(out[(rp, net)], sorted(glob.glob(f"{HERE}/budget/*_{net}_{rp}.jsonl")), net)
    return out


def main():
    for (rp, net), rs in sorted(configs().items(), key=lambda kv: (kv[0][1], kv[0][0])):
        recs = [rs[w] for w in sorted(rs)]
        if not recs:
            continue
        conds = list(recs[0]["conditions"])
        arms = [a for a in ("value", "quality") if all(a in r["conditions"][c] for r in recs for c in conds)]
        allc = lambda a, s: [sum(r["conditions"][c][a][s] for c in conds) / 4 for r in recs]  # noqa: E731
        cond = lambda c, a, s: [r["conditions"][c][a][s] for r in recs]  # noqa: E731
        diff = {a: sum(r["conditions"][c][a]["designs"] != r["conditions"][c]["coverage"]["designs"]
                       for r in recs for c in conds) / (len(recs) * len(conds)) for a in arms + ["random"]}
        print(f"{net:7s} {rp:6s} n={len(recs)} coverage tv {sum(allc('coverage', 'tv')) / len(recs):.4f} "
              f"regret {sum(allc('coverage', 'regret')) / len(recs):.4f}  allocation differs: "
              + " ".join(f"{a} {v:.2f}" for a, v in diff.items()))
        for arm in arms:
            crit = [("P1", allc("coverage", "tv"), allc(arm, "tv"), 0.0), ("P2", allc("coverage", "regret"), allc(arm, "regret"), 0.0),
                    ("P3", allc("random", "tv"), allc(arm, "tv"), 0.0)]
            crit += [(f"P4 {c}", cond(c, "coverage", "tv"), cond(c, arm, "tv"), 0.02) for c in conds]
            crit += [(f"P5 {c}", cond(c, "coverage", "regret"), cond(c, arm, "regret"), 0.02) for c in conds]
            res = []
            for label, base, val, margin in crit:
                mean, lo, _ = ci([b - v for b, v in zip(base, val)])
                res.append((label, mean, lo, lo > -margin if margin else lo > 0))
            print(f"    {arm:8s} {sum(r[3] for r in res)}/11  " + "  ".join(
                f"{lab} {mean:+.4f}[{lo:+.4f}]" for lab, mean, lo, ok in res if lab in ("P1", "P2", "P3") or not ok))


if __name__ == "__main__":
    main()
