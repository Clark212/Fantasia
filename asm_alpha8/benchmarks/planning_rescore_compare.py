"""Re-scores every record file of a planning results directory (and its subdirectories) into <dir>/rescored/ with
planning_rescore.rescore, then prints, per file and arm, the control-less-arm delta as first computed (lists paired by
position, extra scores dropped) and after re-scoring. Pooled lines combine the files given with --pool=a,b,...
Usage: python planning_rescore_compare.py <dir> [--control=all] [--pool=f1,f2,...]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from planning_gate import mean  # noqa: E402
from planning_rescore import rescore  # noqa: E402
from stage4_closure_analyze import interval  # noqa: E402


def per_world(rows, control, arm):
    return [mean([a["regret"] - b["regret"] for res in r["conditions"].values()
                  for a, b in zip(res[control], res[arm])]) for r in rows]


def main():
    d = Path(sys.argv[1])
    control = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--control=")), "all")
    pool = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--pool=")), [])
    pooled = {}
    for f in sorted(p for p in d.rglob("*.jsonl") if "rescored" not in p.parts):
        old = [json.loads(x) for x in open(f)]
        new = [rescore(json.loads(x)) for x in open(f)]
        out = d / "rescored" / f.relative_to(d)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("".join(json.dumps(r) + "\n" for r in new))
        arms = [a for a in next(iter(new[0]["conditions"].values())) if a != control]
        if control not in next(iter(new[0]["conditions"].values())):
            continue
        for a in arms:
            o, n = per_world(old, control, a), per_world(new, control, a)
            changed = "" if o == n else "  CHANGED"
            print(f"{str(f.relative_to(d)):40s} {a:24s} first {mean(o):+.4f}  re-scored {mean(n):+.4f} "
                  f"[{interval(n)[0]:+.4f}, {interval(n)[1]:+.4f}]{changed}")
            if f.name in pool:
                pooled.setdefault(a, ([], []))
                pooled[a][0].extend(o)
                pooled[a][1].extend(n)
    for a, (o, n) in pooled.items():
        print(f"POOLED {a:24s} first {mean(o):+.4f} [{interval(o)[0]:+.4f}, {interval(o)[1]:+.4f}]  re-scored "
              f"{mean(n):+.4f} [{interval(n)[0]:+.4f}, {interval(n)[1]:+.4f}]  ({len(n)} worlds)")


if __name__ == "__main__":
    main()
