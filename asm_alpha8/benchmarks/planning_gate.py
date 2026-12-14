"""0.6.7 gate G67 (benchmarks/preregistration/planning_reliability_study.md): applies the pre-registered criteria to
the records of a directory: single_<D>.jsonl, joint_<D>.jsonl and stream_<D>.jsonl for each set D.
Delta = the control's regret less the candidate's, per world (mean over its goals and the conditions in scope); its 95%
bootstrap interval (stage4_closure_analyze.interval). "pooled": the worlds of all sets together.
Usage: python benchmarks/planning_gate.py <dir> <set> [<set> ...] [--json=out.json]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stage4_closure_analyze import interval  # noqa: E402

MARGIN = 0.02  # non-inferiority margin in regret


def mean(x):
    return sum(x) / len(x) if x else 0.0


def deltas(rows, control, cand, keep=lambda c: True):
    for r in rows:  # one score per goal in both arms, in goal order (the G67d fix; see planning_rescore.py)
        for c, res in r["conditions"].items():
            if keep(c) and not len(res[control]) == len(res[cand]) == len(r["goals"]):
                raise ValueError(f"base {r['base']} {c}: {control}/{cand} not one score per goal; re-score the records")
    return [mean([a["regret"] - b["regret"] for c, res in r["conditions"].items() if keep(c)
                  for a, b in zip(res[control], res[cand])]) for r in rows]


def goals(rows, arm, keep=lambda c: True):
    return [x for r in rows for c, res in r["conditions"].items() if keep(c) for x in res[arm]]


def main():
    d = Path(sys.argv[1])
    sets = [a for a in sys.argv[2:] if not a.startswith("--")]
    out_json = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    load = lambda kind, s: [json.loads(line) for line in open(d / f"{kind}_{s}.jsonl")]  # noqa: E731
    data = {s: {k: load(k, s) for k in ("single", "joint", "stream")} for s in sets}
    shifted = lambda c: c.startswith("shifted")  # noqa: E731
    off = lambda c: c.split(",")[1] == "0.5"  # noqa: E731
    checks = []

    def compare(name, kind, control, cand, pooled_rule, keep=lambda c: True, per_set=True):
        per = {s: deltas(data[s][kind], control, cand, keep) for s in sets}
        pool = [x for s in sets for x in per[s]]
        lo, hi = interval(pool)
        ok = lo > 0 if pooled_rule == "better" else (lo > -MARGIN and mean(pool) >= 0)
        checks.append({"check": f"{name}: pooled", "delta": round(mean(pool), 4), "interval": [lo, hi], "pass": ok})
        for s in sets if per_set else []:
            lo, hi = interval(per[s])
            checks.append({"check": f"{name}: {s}", "delta": round(mean(per[s]), 4), "interval": [lo, hi],
                           "pass": lo > -MARGIN})

    compare("C1 goal known, single (coverage - goal)", "single", "coverage", "goal", "better")
    compare("C2 goal known, joint (coverage - goal)", "joint", "coverage", "goal", "better")
    compare("C3 goal revealed, single (topup_coverage - topup_goal)", "single", "topup_coverage", "topup_goal", "better")
    compare("C4 changed, goal known (all - consolidated_goal)", "stream", "all", "consolidated_goal", "better")
    compare("C5 changed, goal revealed (all - consolidated_topup_goal)", "stream", "all", "consolidated_topup_goal",
            "no_loss")
    compare("C6 environmental: shifted passive data (coverage - goal)", "single", "coverage", "goal", "no_loss",
            shifted, per_set=False)
    compare("C7 intervention: off-target tools (coverage - goal)", "single", "coverage", "goal", "no_loss", off,
            per_set=False)
    # C8 negative transfer: goals that are easy (the independent random-experiment arm plans them with regret < .01;
    # selecting on coverage's own regret would favour coverage by regression to the mean) or that no action helps
    for part, sel in (("easy", lambda a, r: r["regret"] < 0.01), ("no headroom", lambda a, r: not a["plannable"])):
        for s in sets:
            trip = [(a, b) for r in data[s]["single"] for res in r["conditions"].values()
                    for a, b, rr in zip(res["coverage"], res["goal"], res["random"]) if sel(a, rr)]
            extra = mean([b["regret"] for _, b in trip]) - mean([a["regret"] for a, _ in trip])
            checks.append({"check": f"C8 negative transfer, {part}: {s}", "n": len(trip),
                           "extra_regret": round(extra, 4), "pass": extra <= 0.01})
    for s in sets:  # C9 calibration: "identified" as a forecast of "best" is no worse than today's
        b = {arm: mean([(x["identified"] - x["best"]) ** 2 for x in goals(data[s]["single"], arm)])
             for arm in ("coverage", "goal")}
        checks.append({"check": f"C9 calibration (Brier): {s}", "coverage": round(b["coverage"], 4),
                       "goal": round(b["goal"], 4), "pass": b["goal"] <= b["coverage"] + MARGIN})
    pl = [x for s in sets for x in goals(data[s]["single"], "goal") if x["plannable"]]
    yes, no = mean([x["best"] for x in pl if x["identified"]]), mean([x["best"] for x in pl if not x["identified"]])
    checks.append({"check": "C10 identified plans are best more often (plannable goals, pooled)",
                   "identified": round(yes, 4), "unidentified": round(no, 4), "pass": yes > no})
    report = {"control_random": {s: [round(mean(deltas(data[s]["single"], "random", "goal")), 4)] for s in sets},
              "checks": checks, "passed": sum(c["pass"] for c in checks), "of": len(checks)}
    for c in checks:
        print(("PASS " if c["pass"] else "FAIL ") + json.dumps(c))
    print(f"G67: {report['passed']} of {report['of']}; random - goal (not gated): {report['control_random']}")
    if out_json:
        Path(out_json).write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main()
