"""G67b (benchmarks/preregistration/planning_reliability_b_study.md): G67's changed-world checks C4 and C5 again,
with the second attempt's memory (`consolidate(split=True)`), plus a stable-world check. Records per set D in <dir>:
stream_D.jsonl (changed stream) and stable_D.jsonl (`--stable`). Delta = the control's regret less the candidate's per
world, with its 95% bootstrap interval (stage4_closure_analyze.interval); the rules are G67's.
Usage: python benchmarks/planning_gate_b.py <dir> <set> [<set> ...] [--json=out.json]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from planning_gate import MARGIN, deltas, mean  # noqa: E402
from stage4_closure_analyze import interval  # noqa: E402


def main():
    d = Path(sys.argv[1])
    sets = [a for a in sys.argv[2:] if not a.startswith("--")]
    out_json = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    load = lambda kind, s: [json.loads(line) for line in open(d / f"{kind}_{s}.jsonl")]  # noqa: E731
    checks, reference = [], {}

    def compare(name, kind, cand, pooled_rule):
        per = {s: deltas(load(kind, s), "all", cand) for s in sets}
        pool = [x for s in sets for x in per[s]]
        lo, hi = interval(pool)
        ok = lo > 0 if pooled_rule == "better" else (lo > -MARGIN and mean(pool) >= 0)
        checks.append({"check": f"{name}: pooled", "delta": round(mean(pool), 4), "interval": [lo, hi], "pass": ok})
        for s in sets:
            lo, hi = interval(per[s])
            checks.append({"check": f"{name}: {s}", "delta": round(mean(per[s]), 4), "interval": [lo, hi],
                           "pass": lo > -MARGIN})

    compare("C4 changed, goal known (all - split_goal)", "stream", "split_goal", "better")
    compare("C5 changed, goal revealed (all - split_topup_goal)", "stream", "split_topup_goal", "no_loss")
    compare("S stable, goal known (all - split_goal)", "stable", "split_goal", "no_loss")
    for s in sets:  # reported, not gated: G67's candidate and memory without goal-directed designs
        rows = load("stream", s)
        reference[s] = {b: round(mean(deltas(rows, "all", b)), 4) for b in
                        ("consolidated_goal", "consolidated_topup_goal", "split")}
    report = {"checks": checks, "passed": sum(c["pass"] for c in checks), "of": len(checks),
              "reference_all_minus": reference}
    for c in checks:
        print(("PASS " if c["pass"] else "FAIL ") + json.dumps(c))
    print(f"G67b: {report['passed']} of {report['of']}; reference (all - arm, not gated): {reference}")
    if out_json:
        Path(out_json).write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main()
