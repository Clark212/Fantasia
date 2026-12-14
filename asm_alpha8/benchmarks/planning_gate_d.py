"""0.6.7 gate G67d (benchmarks/preregistration/planning_direct_study.md): G67's C4 and C5 rules, plus revert and stable
safety checks, for split memory with mixed planning (`plan_report(fallback='direct')`) against unbounded memory.
Records per set D: stream_D, topup_D, revert_D, stable_D (.jsonl). Delta = control regret less the candidate's, per
world; 95% bootstrap interval (stage4_closure_analyze.interval). Usage: python planning_gate_d.py <dir> <set>... [--json=f]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from planning_gate import MARGIN, deltas, mean  # noqa: E402
from stage4_closure_analyze import interval  # noqa: E402

CHECKS = [("D1 changed, goal known (all - split_goal_mixed)", "stream", "split_goal_mixed", "better"),
          ("D2 changed, goal revealed (all - split_topup_goal_mixed)", "topup", "split_topup_goal_mixed", "no_loss"),
          ("D3 changed then reverted (all - split_goal_mixed)", "revert", "split_goal_mixed", "no_loss"),
          ("D4 stable world (all - split_goal_mixed)", "stable", "split_goal_mixed", "no_loss")]
REFERENCE = {"stream": ["split_goal", "consolidated_goal"], "topup": ["split_topup_goal"], "revert": ["split_goal"],
             "stable": ["split_goal"]}  # reported, not gated


def main():
    d, sets = Path(sys.argv[1]), [a for a in sys.argv[2:] if not a.startswith("--")]
    out_json = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    data = {(k, s): [json.loads(x) for x in open(d / f"{k}_{s}.jsonl")] for k in REFERENCE for s in sets}
    checks, reference = [], {}
    for name, kind, cand, rule in CHECKS:
        per = {s: deltas(data[kind, s], "all", cand) for s in sets}
        pool = [x for s in sets for x in per[s]]
        lo, hi = interval(pool)
        checks.append({"check": f"{name}: pooled", "n": len(pool), "delta": round(mean(pool), 4), "interval": [lo, hi],
                       "pass": lo > 0 if rule == "better" else (lo > -MARGIN and mean(pool) >= 0)})
        for s in sets:
            lo, hi = interval(per[s])
            checks.append({"check": f"{name}: {s}", "n": len(per[s]), "delta": round(mean(per[s]), 4),
                           "interval": [lo, hi], "pass": lo > -MARGIN})
        for ref in REFERENCE[kind]:  # the candidate against G67b's split and G67's consolidation, paired
            if all(ref in r["conditions"]["changed"] for s in sets for r in data[kind, s]):
                pool = [x for s in sets for x in deltas(data[kind, s], ref, cand)]
                reference[f"{kind}: {ref} - {cand}"] = [round(mean(pool), 4), interval(pool)]
        fb = [x["identified"] for s in sets for r in data[kind, s] for x in r["conditions"]["changed"][cand]]
        reference[f"{kind}: share of plans unidentified (direct fallback eligible)"] = round(1 - mean(fb), 4)
    report = {"checks": checks, "reference": reference, "passed": sum(c["pass"] for c in checks), "of": len(checks)}
    for c in checks:
        print(("PASS " if c["pass"] else "FAIL ") + json.dumps(c))
    for k, v in reference.items():
        print(f"reference {k}: {v}")
    print(f"G67d: {report['passed']} of {report['of']}")
    if out_json:
        Path(out_json).write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main()
