"""0.6.1 d (G61d) development: score the learned-choice arms on practice-mode records, leave one network out.
Each network's records are scored by a selector built from every other network's records; the arms
  select             the learned choice;
  select_test        G61c: restricted to the no-passive strategies when `shift_test` rejects at .01;
  select_fresh       restricted to them when `fresh_test` (fresh passive records) rejects at .01;
  select_fresh_pass  as select_fresh, but restricted to the passive-using strategies when it does not reject;
and G61's criteria (H1-H5, as `strategy_hardening_analyze.py`) are printed per network for each arm.
Usage: python benchmarks/strategy_hardening_dev.py <records dir> [--alpha=0.01]   (files named <network>_<a>.jsonl)"""
import glob
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from strategy_hardening import NAMES, build_selector  # noqa: E402
from strategy_hardening_analyze import FIXED, ci  # noqa: E402

ALPHA = float(next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--alpha=")), "0.01"))
ARMS = ["select", "select_test", "select_fresh", "select_fresh_pass"]
NO_P = [n for n in NAMES if n.startswith("none")]


def choose(sel, c: dict) -> dict:
    f, learned = c["features"], sel.choose(c["features"], NAMES)[0]
    only = lambda names: sel.choose(f, names)[0]  # noqa: E731
    fresh = c["fresh_p"] < ALPHA
    return {"select": learned, "select_test": only(NO_P) if c["shift_p"] < ALPHA else learned,
            "select_fresh": only(NO_P) if fresh else learned,
            "select_fresh_pass": only(NO_P if fresh else [n for n in NAMES if n not in NO_P])}


def main():
    sets = defaultdict(list)
    for f in sorted(glob.glob(sys.argv[1].rstrip("/") + "/*.jsonl")):
        sets[Path(f).stem.rsplit("_", 1)[0]] += [json.loads(line) for line in open(f)]
    for name, recs in sets.items():
        sel = build_selector([r for n, rs in sets.items() if n != name for r in rs])
        for r in recs:
            for c in r["conditions"].values():
                for arm, n in choose(sel, c).items():
                    c[arm], c["chosen_" + arm] = c[n], n
        allc = lambda arm: [sum(c[arm] for c in r["conditions"].values()) / 4 for r in recs]  # noqa: E731
        cond = lambda k, arm: [r["conditions"][k][arm] for r in recs]  # noqa: E731
        print(f"\n== {name}: {len(recs)} worlds; means over all conditions")
        print("  " + "  ".join(f"{a} {sum(allc(a)) / len(recs):.4f}" for a in FIXED + ARMS + ["oracle"]))
        for k in recs[0]["conditions"]:
            rej = sum(r["conditions"][k]["fresh_p"] < ALPHA for r in recs), sum(r["conditions"][k]["shift_p"] < ALPHA for r in recs)
            print(f"  {k}: fresh/shift test rejects {rej[0]}/{rej[1]}; " + "  ".join(
                f"{a} {sum(cond(k, a)) / len(recs):.4f}" for a in ["none", "safe", "pool", "pool+corrob"] + ARMS + ["oracle"]))
        for arm in ARMS:
            crit = [(f"H1 {f}", allc(f), allc(arm), 0.0) for f in FIXED]
            crit += [("H2 safe", cond("same,0.0", "safe"), cond("same,0.0", arm), 0.01),
                     ("H3 safe", cond("same,0.5", "safe"), cond("same,0.5", arm), 0.0),
                     ("H4 safe", cond("shifted,0.0", "safe"), cond("shifted,0.0", arm), 0.0),
                     ("H4 pool", cond("shifted,0.0", "pool"), cond("shifted,0.0", arm), 0.0),
                     ("H5 safe", cond("shifted,0.5", "safe"), cond("shifted,0.5", arm), 0.0)]
            res = []
            for label, base, s, margin in crit:
                m, lo, hi = ci([b - x for b, x in zip(base, s)])
                res.append((label, m, lo, lo > -margin if margin else lo > 0))
            print(f"  {arm:18s} {sum(r[3] for r in res)}/11  " + "  ".join(
                f"{lab} {m:+.4f}[{lo:+.4f}]{'' if ok else '*'}" for lab, m, lo, ok in res))


if __name__ == "__main__":
    main()
