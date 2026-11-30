"""Summarise causal_revision.py runs per family and condition (change; no change; all worlds): per arm, mean error on
single and joint queries and mechanism error (changed; unchanged); paired per-world differences (arm - revision:
positive = revision is better), 95% bootstrap (10,000 resamples, seed 0); worlds where revision flagged a change.
--gate evaluates G58.
Usage: python benchmarks/causal_revision_analyze.py <run.jsonl> [...] [--json=<out.json>] [--gate]
"""
import json
import random
import sys
from pathlib import Path

ARMS = ("revision", "no_revision", "recent_only", "oracle_time")
KEYS = ("mae_single", "mae_joint", "mech_changed", "mech_unchanged")


def interval(xs: list, n: int = 10000) -> list:
    rnd, m = random.Random(0), len(xs)
    means = sorted(sum(rnd.choice(xs) for _ in range(m)) / m for _ in range(n))
    return [round(means[int(0.025 * n)], 5), round(means[int(0.975 * n)], 5)]


def summarise(recs: list) -> dict:
    out = {"worlds": len(recs), "flagged_worlds": sum(bool(r["arms"]["revision"]["flagged"]) for r in recs), "arms": {}, "minus_revision": {}}
    for a in ARMS:
        out["arms"][a] = {k: round(sum(r["arms"][a][k] for r in recs if r["arms"][a][k] is not None)
                                   / max(1, sum(1 for r in recs if r["arms"][a][k] is not None)), 5) for k in KEYS}
    for a in ARMS[1:]:
        for k in KEYS:
            d = [r["arms"][a][k] - r["arms"]["revision"][k] for r in recs if r["arms"][a][k] is not None and r["arms"]["revision"][k] is not None]
            if d:
                out["minus_revision"][f"{a}:{k}"] = {"mean": round(sum(d) / len(d), 5), "ci95": interval(d), "worlds": len(d)}
    return out


def gate_g58(res: dict) -> dict:
    """G58 as pre-registered in benchmarks/preregistration/causal_revision_study.md."""
    c = {}
    for fam in ("additive", "interaction"):
        ch, nc, al = res[fam]["change"], res[fam]["no_change"], res[fam]["all"]
        for k in ("mae_single", "mae_joint"):
            c[f"{fam}:change:{k}:beats_no_revision"] = ch["minus_revision"][f"no_revision:{k}"]["ci95"][0] > 0
            c[f"{fam}:no_change:{k}:beats_recent_only"] = nc["minus_revision"][f"recent_only:{k}"]["ci95"][0] > 0
            c[f"{fam}:all:{k}:beats_no_revision"] = al["minus_revision"][f"no_revision:{k}"]["ci95"][0] > 0
            c[f"{fam}:all:{k}:not_worse_than_recent_only_by_0.005"] = al["minus_revision"][f"recent_only:{k}"]["ci95"][0] > -0.005
        c[f"{fam}:change:mech_changed:beats_no_revision"] = ch["minus_revision"]["no_revision:mech_changed"]["ci95"][0] > 0
        c[f"{fam}:change:mae_single:not_worse_than_oracle_time_by_0.01"] = ch["minus_revision"]["oracle_time:mae_single"]["ci95"][0] > -0.01
        c[f"{fam}:no_change:false_alarm_worlds<=10%"] = nc["flagged_worlds"] <= 0.10 * nc["worlds"]
    return {"criteria": c, "passed": all(c.values())}


def main():
    recs = [json.loads(line) for f in sys.argv[1:] if not f.startswith("--") for line in Path(f).open() if line.strip()]
    res = {}
    for fam in sorted({r["family"] for r in recs}):
        rs = sorted((r for r in recs if r["family"] == fam), key=lambda r: r["world"]["seed"])
        res[fam] = {"change": summarise([r for r in rs if r["changes"]]), "no_change": summarise([r for r in rs if not r["changes"]]),
                    "all": summarise(rs)}
    if "--gate" in sys.argv:
        res["gate_g58"] = gate_g58(res)
        print(json.dumps(res["gate_g58"], indent=1), file=sys.stderr)
    print(json.dumps(res, indent=1))
    target = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    if target:
        Path(target).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
