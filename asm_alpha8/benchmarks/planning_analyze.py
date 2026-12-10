"""0.6.7 planning battery summary (development): per arm, regret, best-action rate and identified rate, overall and per
condition; "best|ident" (how often an identified plan is the best action) and the Brier score of "identified" as a
forecast of "best"; paired differences coverage - goal over worlds with a 95% bootstrap interval (10,000 resamples, seed 0).
Usage: python benchmarks/planning_analyze.py <records.jsonl> [<arm a> <arm b>]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stage4_closure_analyze import interval  # noqa: E402


def mean(x):
    return sum(x) / len(x)


def main():
    rows = [json.loads(line) for line in open(sys.argv[1])]
    a, b = (sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else ("coverage", "goal")
    conds = list(rows[0]["conditions"])
    for c in conds + ["all"]:
        cs = conds if c == "all" else [c]
        line = [f"{c:>18}"]
        for arm in (a, b):
            g = [x for r in rows for k in cs for x in r["conditions"][k][arm]]
            pl = [x for x in g if x["plannable"]]
            ab = [not x["identified"] for x in g if not x["plannable"]]
            idf = [x["best"] for x in g if x["identified"]]
            brier = mean([(x["identified"] - x["best"]) ** 2 for x in g])  # "identified" as a forecast of "best"
            line.append(f"{arm} regret {mean([x['regret'] for x in g]):.4f} cautious {mean([x['cautious'] for x in g]):.4f} "
                        f"best|ident {mean(idf) if idf else 0:.2f} brier {brier:.3f} "
                        f"best|pl {mean([x['best'] for x in pl]) if pl else 0:.2f} ident|pl "
                        f"{mean([x['identified'] for x in pl]) if pl else 0:.2f} abstain|unpl {mean(ab) if ab else 0:.2f}")
        d = [mean([x["regret"] - z["regret"] for k in cs for x, z in zip(r["conditions"][k][a], r["conditions"][k][b])])
             for r in rows]
        line.append(f"{a}-{b} {mean(d):+.4f} {interval(d)}")
        print(" | ".join(line))


if __name__ == "__main__":
    main()
