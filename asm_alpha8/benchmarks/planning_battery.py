"""0.6.7 Planning Reliability & Generalization (development battery).

A world (lab family or cut from a .bif network) has 3 planning goals (y, a desired value), drawn as
priority_battery.regret draws them. Per condition (passive data from the same or a shifted environment x perfect or
off-target tools, strategy_hardening.CONDITIONS) and budget (design rounds of 20 records; 100 passive records per round):
  coverage   today's allocation (least-covered first), learned once; every goal is planned from it (the goal is
             revealed after the experiments; the same data also serve the goal-known comparison);
  goal       per goal, its own layer: `next_design(goal=y)` (the goal known before the experiments);
  random     a control: each round's target drawn at random (learned once, as coverage);
  *_lc       the same with CausalLayer(level_correction=True) (Bonferroni over a pair's level pairs and values).
Scores per goal and arm: regret (best true P(y = desired | do(x = a)) over single settings, less the chosen one's),
best (regret ~ 0), `identified` (CausalLayer.plan_report), `cautious` (regret when unidentified plans are not acted
on) and `plannable` (some action beats the no-action baseline by more than .05).
Usage: PYTHONHASHSEED=0 python benchmarks/planning_battery.py <network.bif | lab> <out.jsonl> --bases=a:b
       [--rounds=4,8,16] [--max-states=N] [--arms=coverage,goal]
--stream: instead, 0.6.6 Track 1's changed stream (`run_stream`, arms STREAM_ARMS), e.g. --arms=all,consolidated
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import multilevel_causal as M  # noqa: E402
from consolidation_battery import KEEP_DESIGN, KEEP_PASSIVE, SESSIONS  # noqa: E402
from few_examples import mixed  # noqa: E402
from strategy_hardening import CONDITIONS, shifted  # noqa: E402


# arm -> (design choice: coverage | goal | random, CausalLayer options switched on)
ARMS = {"coverage": ("coverage", ()), "goal": ("goal", ()), "random": ("random", ()),
        "coverage_lc": ("coverage", ("level_correction",)), "goal_lc": ("goal", ("level_correction",))}


# --stream: arm -> (memory: all | consolidated, design: coverage | goal, CausalLayer options switched on)
STREAM_ARMS = {"all": ("all", "coverage", ()), "consolidated": ("consolidated", "coverage", ()),
               "all_goal": ("all", "goal", ()), "consolidated_goal": ("consolidated", "goal", ()),
               "consolidated_goal_lc": ("consolidated", "goal", ("level_correction",))}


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


def run_world(path: str, base: int, rounds_list: list, arms=("coverage", "goal")) -> dict:
    w = M.lab_world(base) if path == "lab" else M.world(path, base)
    obs = w["observed"]
    true = {(x, a): M.truth(w, {x: a}) for x in obs for a in range(w["k"][x])}
    seen = M.truth(w, {})
    out = {"base": base, "network": w["network"], "observed": obs, "goals": goals(w), "conditions": {}}
    for env, rate in CONDITIONS:
        kw = {"tool": M.tools(w, base, rate), "passive_w": shifted(w, base) if env == "shifted" else None}
        for rounds in rounds_list:
            common = dict(kw, rounds=rounds, passive_total=100 * rounds, passive_fusion="safe")
            res = {}
            for arm in arms:
                opts = {o: True for o in ARMS[arm][1]}
                if ARMS[arm][0] == "goal":
                    res[arm] = [score(M.learn(w, base, goal=y, **common, **opts), w, true, y, g, seen[y][g])
                                for y, g in out["goals"]]
                else:
                    layer = M.learn(w, base, design=ARMS[arm][0], **common, **opts)
                    res[arm] = [score(layer, w, true, y, g, seen[y][g]) for y, g in out["goals"]]
            out["conditions"][f"{env},{rate},{rounds}"] = res
    return out


def run_stream(path: str, base: int, arms) -> dict:
    """0.6.6 Track 1's changed stream (the same worlds and seeds): SESSIONS sessions of 100 passive and 40 design
    records, one observed variable's tables redrawn after half; plans scored against the final world."""
    w0 = M.lab_world(base) if path == "lab" else M.world(path, base)
    obs = w0["observed"]
    changed_var = random.Random(f"cons-t1:{base}").choice(obs)
    w1 = mixed(w0, random.Random(f"cons-t1-change:{base}"), 1.0, only={changed_var})
    true = {(x, a): M.truth(w1, {x: a}) for x in obs for a in range(w1["k"][x])}
    seen = M.truth(w1, {})
    out = {"base": base, "network": w0["network"], "observed": obs, "goals": goals(w0), "changed_variable": changed_var,
           "conditions": {"changed": {}}}
    for arm in arms:
        memory, design, opts = STREAM_ARMS[arm]
        res = []
        for y, g in out["goals"] if design == "goal" else [(None, None)]:
            layer = M.CausalLayer(passive_fusion="safe", **{o: True for o in opts})
            for t in range(SESSIONS):
                M.learn(w1 if t >= SESSIONS // 2 else w0, base * 1000 + 50 + t, layer=layer, rounds=2, passive_total=100,
                        goal=y)
                if memory == "consolidated":
                    layer.consolidate(obs, KEEP_PASSIVE, KEEP_DESIGN)
            res += [score(layer, w1, true, yy, gg, seen[yy][gg]) for yy, gg in out["goals"] if y in (None, yy)]
        out["conditions"]["changed"][arm] = res
    return out


def main():
    path, out = sys.argv[1], Path(sys.argv[2])
    arg = lambda k, d=None: next((x.split("=", 1)[1] for x in sys.argv if x.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("bases", "0:1").split(":"))
    M.MAX_STATES = int(arg("max-states", "4"))
    rounds_list = [int(x) for x in arg("rounds", "4,8,16").split(",")]
    arms = tuple(arg("arms", "coverage,goal").split(","))
    done = {json.loads(line)["base"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for base in range(a, b):
            if base not in done:
                rec = run_stream(path, base, arms) if "--stream" in sys.argv else run_world(path, base, rounds_list, arms)
                fh.write(json.dumps(rec) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
