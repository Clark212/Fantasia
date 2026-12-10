"""0.6.7 Planning Reliability & Generalization (development battery).

A world (lab family or cut from a .bif network) has 3 planning goals (y, a desired value), drawn as
priority_battery.regret draws them. Per condition (passive data from the same or a shifted environment x perfect or
off-target tools, strategy_hardening.CONDITIONS) and budget (design rounds of 20 records; 100 passive records per round):
  coverage   today's allocation (least-covered first), learned once; every goal is planned from it (the goal is
             revealed after the experiments; the same data also serve the goal-known comparison);
  goal       per goal, its own layer: `next_design(goal=y)` (the goal known before the experiments).
Scores per goal and arm: regret (best true P(y = desired | do(x = a)) over single settings, less the chosen one's),
best (regret ~ 0), `identified` (CausalLayer.plan_report), `cautious` (regret when unidentified plans are not acted
on) and `plannable` (some action beats the no-action baseline by more than .05).
Usage: PYTHONHASHSEED=0 python benchmarks/planning_battery.py <network.bif | lab> <out.jsonl> --bases=a:b
       [--rounds=4,8,16] [--max-states=N]
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import multilevel_causal as M  # noqa: E402
from strategy_hardening import CONDITIONS, shifted  # noqa: E402


def goals(w: dict, n: int = 3) -> list:
    q = random.Random(f"goals:{w['seed']}")
    out = []
    for _ in range(n):
        y = q.choice(w["observed"])
        out.append((y, q.randrange(1, w["k"][y])))
    return out


def score(layer, w: dict, true: dict, y: str, goal: int, base: float) -> dict:
    """regret of the plan; `cautious`: the regret when an unidentified plan is not acted on (doing nothing costs the
    best value less the no-action baseline); `plannable`: some action beats the baseline by more than .05."""
    obs = w["observed"]
    value = {(x, a): true[(x, a)][y][goal] for x in obs if x != y for a in range(w["k"][x])}
    rep = layer.plan_report(y, obs, goal)
    chosen = next(iter(rep["setting"].items()), None)
    top = max(value.values())
    regret = top - value.get(chosen, min(value.values()))
    return {"regret": round(regret, 5), "best": regret < 1e-9, "identified": rep["identified"],
            "cautious": round(regret if rep["identified"] else max(0.0, top - base), 5),
            "plannable": top - base > 0.05}


def run_world(path: str, base: int, rounds_list: list) -> dict:
    w = M.lab_world(base) if path == "lab" else M.world(path, base)
    obs = w["observed"]
    true = {(x, a): M.truth(w, {x: a}) for x in obs for a in range(w["k"][x])}
    seen = M.truth(w, {})
    out = {"base": base, "network": w["network"], "observed": obs, "goals": goals(w), "conditions": {}}
    for env, rate in CONDITIONS:
        kw = {"tool": M.tools(w, base, rate), "passive_w": shifted(w, base) if env == "shifted" else None}
        for rounds in rounds_list:
            common = dict(kw, rounds=rounds, passive_total=100 * rounds, passive_fusion="safe")
            cov = M.learn(w, base, **common)
            res = {"coverage": [score(cov, w, true, y, g, seen[y][g]) for y, g in out["goals"]],
                   "goal": [score(M.learn(w, base, goal=y, **common), w, true, y, g, seen[y][g]) for y, g in out["goals"]]}
            out["conditions"][f"{env},{rate},{rounds}"] = res
    return out


def main():
    path, out = sys.argv[1], Path(sys.argv[2])
    arg = lambda k, d=None: next((x.split("=", 1)[1] for x in sys.argv if x.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("bases", "0:1").split(":"))
    M.MAX_STATES = int(arg("max-states", "4"))
    rounds_list = [int(x) for x in arg("rounds", "4,8,16").split(",")]
    done = {json.loads(line)["base"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for base in range(a, b):
            if base not in done:
                fh.write(json.dumps(run_world(path, base, rounds_list)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
