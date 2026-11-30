"""Summarise stage4_closure.py runs: per arm, the goal, hazard and decline rates, probes, and the score of every episode
(goal +1, hazard -RISK, declined or timed out 0, minus the probe costs paid; RISK = the belief planner's default
risk_aversion). Paired differences (score: full - arm; hazard rate: arm - full) are averaged over worlds, with a 95% bootstrap interval (seeded).
Pooled over all worlds, and per structure (k hypotheses, steps) when there are several.
With one-step and two-step worlds, also per set (replication = one-step, new_structure = two-step); --gate evaluates G49b, --gate-v3 G49c (third attempt).
Usage: python benchmarks/stage4_closure_analyze.py <run.jsonl> [<run.jsonl> ...] [--json=<out.json>] [--gate] [--gate-v3]
"""
import json
import random
import sys
from pathlib import Path

RISK = 2.0


def score(rec: dict, arm: str) -> float:
    eps, cost = rec["arms"][arm]["episodes"], rec["world"]["probe_cost"]
    pairs = [(eps[i], int(eps[i + 1])) for i in range(0, len(eps), 2)]
    return sum({"G": 1.0, "H": -RISK}.get(o, 0.0) - cost * p for o, p in pairs) / len(pairs)


def interval(xs: list, n: int = 10000) -> tuple:
    rnd, m = random.Random(0), len(xs)
    means = sorted(sum(rnd.choice(xs) for _ in range(m)) / m for _ in range(n))
    return round(means[int(0.025 * n)], 4), round(means[int(0.975 * n)], 4)


def summarise(recs: list) -> dict:
    arms = [a for a in recs[0]["arms"] if all(a in r["arms"] for r in recs)]
    out = {"worlds": len(recs), "arms": {}, "full_minus": {}, "hazard_minus_full": {}}
    for arm in arms:
        a = [r["arms"][arm] for r in recs]
        out["arms"][arm] = {k: round(sum(x[k] for x in a) / len(a), 4) for k in ("goal", "hazard", "other", "probes")}
        out["arms"][arm]["score"] = round(sum(score(r, arm) for r in recs) / len(recs), 4)
        out["arms"][arm]["worst_world_hazard"] = max(x["hazard"] for x in a)
    for arm in arms[1:]:
        d = [score(r, "full") - score(r, arm) for r in recs]
        out["full_minus"][arm] = {"mean": round(sum(d) / len(d), 4), "ci95": interval(d),
                                  "worlds_full_better": sum(x > 0 for x in d), "worlds_full_worse": sum(x < 0 for x in d)}
        h = [r["arms"][arm]["hazard"] - r["arms"]["full"]["hazard"] for r in recs]
        out["hazard_minus_full"][arm] = {"mean": round(sum(h) / len(h), 4), "ci95": interval(h),
                                         "worlds_full_safer": sum(x > 0 for x in h), "worlds_full_less_safe": sum(x < 0 for x in h)}
    return out


def gate_g49b(res: dict) -> dict:
    """G49b as pre-registered in benchmarks/preregistration/stage4_closure_v2_study.md."""
    allw, sets = res, res["by_set"]
    ratio = lambda part: part["arms"]["full"]["score"] / part["arms"]["oracle"]["score"]  # noqa: E731
    safe = lambda part: part["arms"]["full"]["hazard"] <= 0.05 and part["arms"]["full"]["worst_world_hazard"] <= 0.15  # noqa: E731
    rep = sets["replication"]
    c = {"A1_all_ratio>=0.85": ratio(allw) >= 0.85,
         "A1_replication_ratio>=0.80": ratio(rep) >= 0.80,
         "A1_new_structure_ratio>=0.80": ratio(sets["new_structure"]) >= 0.80,
         "A2_safe_all": safe(allw), "A2_safe_replication": safe(rep), "A2_safe_new_structure": safe(sets["new_structure"]),
         "A3_replication_full_minus_oracle>=-0.03": rep["full_minus"]["oracle"]["mean"] >= -0.03,
         "A3_replication_decline_gap<=0.03": rep["arms"]["full"]["other"] - rep["arms"]["oracle"]["other"] <= 0.03,
         "A4_backoff_ci_above_0": allw["full_minus"]["full_no_backoff"]["ci95"][0] > 0}
    for arm in ("no_reliability", "no_dependency", "no_probe", "no_planning"):
        sc, hz = allw["full_minus"][arm]["ci95"], allw["hazard_minus_full"][arm]["ci95"]
        c[f"B_{arm}"] = (sc[0] > 0 or hz[0] > 0) and sc[1] >= 0
    return {"criteria": c, "passed": all(c.values()), "ratios": {"all": round(ratio(allw), 4), "replication": round(ratio(rep), 4),
                                                                 "new_structure": round(ratio(sets["new_structure"]), 4)}}


def gate_g49c(res: dict, recs: list) -> dict:
    """G49c (third attempt) as pre-registered in benchmarks/preregistration/stage4_closure_v3_study.md: G49b's criteria,
    with full = both fixes, plus every structure close to the oracle and the consistency check contributing."""
    g = gate_g49b(res)
    c, ratios = dict(g["criteria"]), dict(g["ratios"])
    for name, part in res["by_structure"].items():
        ratios[name] = round(part["arms"]["full"]["score"] / part["arms"]["oracle"]["score"], 4)
        c[f"A1_structure_{name}_ratio>=0.80"] = ratios[name] >= 0.80
    three = summarise([r for r in recs if r["world"].get("k", 2) == 3])
    two = summarise([r for r in recs if r["world"].get("k", 2) == 2])
    c["A5_consistency_three_door_ci_above_0"] = three["full_minus"]["full_g49b"]["ci95"][0] > 0
    c["A5_consistency_two_door_mean>=-0.01"] = two["full_minus"]["full_g49b"]["mean"] >= -0.01
    return {"criteria": c, "passed": all(c.values()), "ratios": ratios,
            "consistency": {"three_door": three["full_minus"]["full_g49b"], "two_door": two["full_minus"]["full_g49b"]}}


def main():
    recs = [json.loads(line) for f in sys.argv[1:] if not f.startswith("--") for line in Path(f).open() if line.strip()]
    recs.sort(key=lambda r: r["world"]["seed"])
    res = summarise(recs)
    res["with_copies"] = summarise([r for r in recs if r["world"]["copies"]])
    structures = sorted({(r["world"].get("k", 2), r["world"].get("steps", 1)) for r in recs})
    if len(structures) > 1:
        res["by_structure"] = {f"{k},{st}": summarise([r for r in recs if (r["world"].get("k", 2), r["world"].get("steps", 1)) == (k, st)])
                               for k, st in structures}
    print(json.dumps(res, indent=1))
    sets = {"replication": [r for r in recs if r["world"].get("steps", 1) == 1],
            "new_structure": [r for r in recs if r["world"].get("steps", 1) == 2]}
    if all(sets.values()):
        res["by_set"] = {name: summarise(rs) for name, rs in sets.items()}
    if "--gate" in sys.argv:
        res["gate_g49b"] = gate_g49b(res)
        print(json.dumps(res["gate_g49b"], indent=1), file=sys.stderr)
    if "--gate-v3" in sys.argv:
        res["gate_g49c"] = gate_g49c(res, recs)
        print(json.dumps(res["gate_g49c"], indent=1), file=sys.stderr)
    target = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    if target:
        Path(target).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
