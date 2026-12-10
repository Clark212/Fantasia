"""G67c development summary: per kind (stream, revert, stable) and arm, all - arm regret per set and pooled, with the
95% bootstrap interval. Usage: python summary.py <dir> <set> [<set> ...]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from planning_gate import deltas, mean  # noqa: E402
from stage4_closure_analyze import interval  # noqa: E402

d, sets = Path(sys.argv[1]), sys.argv[2:]
for kind in ("stream", "margin", "revert", "stable"):
    rows = {s: [json.loads(x) for x in open(d / f"{kind}_{s}.jsonl")] for s in sets if (d / f"{kind}_{s}.jsonl").exists()}
    if not rows:
        continue
    arms = [a for a in next(iter(rows.values()))[0]["conditions"]["changed"] if a != "all"]
    for a in arms:
        per = {s: deltas(r, "all", a) for s, r in rows.items()}
        pool = [x for v in per.values() for x in v]
        cells = " ".join(f"{s} {mean(v):+.4f} [{interval(v)[0]:+.3f}]" for s, v in per.items())
        print(f"{kind:6s} {a:22s} pooled {mean(pool):+.4f} [{interval(pool)[0]:+.3f}, {interval(pool)[1]:+.3f}] | {cells}")
