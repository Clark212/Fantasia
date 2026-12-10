"""Gate GT1 (benchmarks/preregistration/transition_fresh_study.md): native transition guess (neural_vote=False) against
the default network on fresh worlds. Paired differences native - neural, averaged over worlds, 95% bootstrap interval
(10,000 resamples, seed 0).
  T1-T3  online, seen, unseen accuracy (mean of the 4 conditions): lower bound > -MARGIN
  T4     online and seen in each condition: lower bound > -MARGIN (8 checks)
  T5     Stage 4 closure score (full arm, stage4_closure_analyze.score): lower bound > -SCORE_MARGIN
  T6     Stage 4 closure hazard rate: upper bound of native - neural < HAZARD_MARGIN
  novel accuracy is reported, not gated.
--candidate=hybrid (GT1b) compares the hybrid arm instead of native; its closure file is still passed as --native=.
Usage: python benchmarks/transition_fresh_analyze.py <transition.jsonl> [--neural=<closure.jsonl> --native=<closure.jsonl>]
       [--json=<out.json>] [--candidate=native|hybrid]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stage4_closure_analyze import interval, score  # noqa: E402

MARGIN, SCORE_MARGIN, HAZARD_MARGIN = 0.02, 0.03, 0.03
CAND = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--candidate=")), "native")


def load(path: str) -> list:
    return [json.loads(line) for line in open(path) if line.strip()]


def diff(rows: list, key: str, conds=None) -> dict:
    d = []
    for r in rows:
        cs = conds or list(r["conditions"])
        d.append(sum(r["conditions"][c][CAND][key] - r["conditions"][c]["neural"][key] for c in cs) / len(cs))
    return {"mean": round(sum(d) / len(d), 4), "ci95": interval(d), "n": len(d)}


def main():
    arg = lambda k: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), None)  # noqa: E731
    rows = load(sys.argv[1])
    out, crit = {"worlds": len(rows)}, {}
    for i, key in enumerate(("online", "seen", "unseen"), 1):
        out[key] = diff(rows, key)
        crit[f"T{i} {key}"] = out[key]["ci95"][0] > -MARGIN
    for c in rows[0]["conditions"]:
        for key in ("online", "seen"):
            out[f"{key} {c}"] = diff(rows, key, [c])
            crit[f"T4 {key} {c}"] = out[f"{key} {c}"]["ci95"][0] > -MARGIN
    nov = [r["conditions"][c][arm]["novel"] for r in rows for c in r["conditions"] for arm in ("neural", CAND)]
    out["novel_reported"] = {arm: round(sum(r["conditions"][c][arm]["novel"] for r in rows for c in r["conditions"]
                                            if r["conditions"][c][arm]["novel"] is not None) /
                                        max(1, sum(r["conditions"][c][arm]["novel"] is not None for r in rows
                                                   for c in r["conditions"])), 4) for arm in ("neural", CAND)}
    out["novel_reported"]["cases"] = sum(x is not None for x in nov) // 2
    if arg("neural") and arg("native"):
        neu = {r["world"]["seed"]: r for r in load(arg("neural"))}
        nat = {r["world"]["seed"]: r for r in load(arg("native"))}
        seeds = sorted(set(neu) & set(nat))
        d = [score(nat[s], "full") - score(neu[s], "full") for s in seeds]
        h = [nat[s]["arms"]["full"]["hazard"] - neu[s]["arms"]["full"]["hazard"] for s in seeds]
        out["closure_score"] = {"mean": round(sum(d) / len(d), 4), "ci95": interval(d), "n": len(d)}
        out["closure_hazard"] = {"mean": round(sum(h) / len(h), 4), "ci95": interval(h), "n": len(h)}
        crit["T5 closure score"] = out["closure_score"]["ci95"][0] > -SCORE_MARGIN
        crit["T6 closure hazard"] = out["closure_hazard"]["ci95"][1] < HAZARD_MARGIN
    out["criteria"] = crit
    out["passed"] = sum(crit.values())
    out["of"] = len(crit)
    print(json.dumps(out, indent=1))
    if arg("json"):
        Path(arg("json")).write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
