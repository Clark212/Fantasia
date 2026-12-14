"""0.6.7 Planning Reliability & Generalization (development battery).

A world (lab family or cut from a .bif network) has 3 planning goals (y, a desired value), drawn as
priority_battery.regret draws them. Per condition (passive data from the same or a shifted environment x perfect or
off-target tools, strategy_hardening.CONDITIONS) and budget (design rounds of 20 records; 100 passive records per round):
  coverage   today's allocation (least-covered first), learned once; every goal is planned from it (the goal is
             revealed after the experiments; the same data also serve the goal-known comparison);
  goal       per goal, its own layer: `next_design(goal=y)` (the goal known before the experiments);
  random     a control: each round's target drawn at random (learned once, as coverage);
  *_lc       the same with CausalLayer(level_correction=True) (Bonferroni over a pair's level pairs and values);
  topup_*    the goal revealed after coverage's experiments, then one more round: topup_coverage (a control: always,
             today's choice) or topup_goal (only for an unidentified plan, goal-directed); see `topup`.
Scores per goal and arm: regret (best true P(y = desired | do(x = a)) over single settings, less the chosen one's),
best (regret ~ 0), `identified` (CausalLayer.plan_report), `cautious` (regret when unidentified plans are not acted
on) and `plannable` (some action beats the no-action baseline by more than .05).
Usage: PYTHONHASHSEED=0 python benchmarks/planning_battery.py <network.bif | lab> <out.jsonl> --bases=a:b
       [--rounds=4,8,16] [--max-states=N] [--arms=coverage,goal]
--joint: plans of up to two variables (`plan_report(max_vars=2)`), regret against the best single or joint setting.
--stable (with --stream): the same stream without the change (a safety check).
--revert (with --stream): the change undone after three quarters of the stream; plans scored against the first world
             (G67c: archived memories should come back).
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
        "coverage_lc": ("coverage", ("level_correction",)), "goal_lc": ("goal", ("level_correction",)),
        "topup_coverage": ("coverage", ()), "topup_goal": ("coverage", ())}


# --stream: arm -> (memory: all | consolidated, design: coverage | goal, CausalLayer options switched on)
STREAM_ARMS = {"all": ("all", "coverage", ()), "consolidated": ("consolidated", "coverage", ()),
               "all_goal": ("all", "goal", ()), "consolidated_goal": ("consolidated", "goal", ()),
               "consolidated_goal_lc": ("consolidated", "goal", ("level_correction",)),
               # the goal revealed at the end, then `topup` (its seeds, against the final world)
               "all_topup_coverage": ("all", "coverage", ()), "consolidated_topup_coverage": ("consolidated", "coverage", ()),
               "consolidated_topup_goal": ("consolidated", "coverage", ()),
               # G67b: consolidate(split=True), design and passive records judged apart
               "split": ("split", "coverage", ()), "split_goal": ("split", "goal", ()),
               "split_topup_goal": ("split", "coverage", ()),
               "projected_goal": ("projected", "goal", ()), "projected_topup_goal": ("projected", "coverage", ()),
               # split with a more lenient design-record test (design_alpha .01 or .05)
               "split01_goal": ("split01", "goal", ()), "split01_topup_goal": ("split01", "coverage", ()),
               "split05_goal": ("split05", "goal", ()), "split05_topup_goal": ("split05", "coverage", ()),
               # G67c: consolidate(adaptive=True), epochs kept active while they help predict recent records
               "adaptive": ("adaptive", "coverage", ()), "adaptive_goal": ("adaptive", "goal", ()),
               "adaptive_topup_goal": ("adaptive", "coverage", ()),
               # after G67c (development): planning from the goal's own experiments (`direct_plan`), alone or when
               # the model's plan is unidentified; suffixes on any memory/design arm
               **{f"{a}_{p}": (*v, ) for a, v in (("all", ("all", "coverage", ())), ("all_goal", ("all", "goal", ())),
                                                   ("split_goal", ("split", "goal", ())),
                                                   ("split_topup_goal", ("split", "coverage", ())))
                  for p in ("direct", "mixed")},
               # the same, archiving only past a held-out log-likelihood loss of 2 or 5 nats (`help_margin`)
               **{f"adaptive{m}{s}": (f"adaptive{m}", d, ()) for m in (2, 5)
                  for s, d in (("_goal", "goal"), ("_topup_goal", "coverage"))}}


JOINT = "--joint" in sys.argv  # plans of up to two variables, scored against the best single or joint setting


TOPUP = ("topup_coverage", "topup_goal")


def topup(layer, w: dict, base: int, y: str, g: int, arm: str):
    """A copy of the layer after one more round (100 passive, 20 design records): the control `topup_coverage` always
    spends it on today's coverage choice; `topup_goal` only when the plan is not identified, on a goal-directed
    design (asking for more data); otherwise the layer is used as it is."""
    if arm == "topup_goal" and layer.plan_report(y, w["observed"], g, max_vars=2 if JOINT else 1)["identified"]:
        return layer
    more = M.CausalLayer.from_state(layer.state())
    return M.learn(w, base * 1000 + 777, layer=more, rounds=1, passive_total=100, goal=y if arm == "topup_goal" else None)


def goals(w: dict, n: int = 3) -> list:
    q = random.Random(f"goals:{w['seed']}")
    out = []
    for _ in range(n):
        y = q.choice(w["observed"])
        out.append((y, q.randrange(1, w["k"][y])))
    return out


def settings(w: dict) -> list:
    """The candidate actions: every single setting, and with --joint every setting of two variables too."""
    obs = w["observed"]
    out = [((x, a),) for x in obs for a in range(w["k"][x])]
    if JOINT:
        out += [((x, a), (z, b)) for i, x in enumerate(obs) for z in obs[i + 1:] for a in range(w["k"][x])
                for b in range(w["k"][z])]
    return out


def direct_plan(layer, y: str, goal: int) -> dict:
    """Development (after G67c): the single setting with the highest P(y = goal | do(x = a)) read straight from the
    layer's active design records with y as the target (every other variable randomized there), add-half smoothed."""
    n, hit = {}, {}
    for s_, v in layer.design_rows.get(y, []):
        for x, a in s_.items():
            if x != y:
                n[(x, a)] = n.get((x, a), 0) + 1
                hit[(x, a)] = hit.get((x, a), 0) + (v == goal)
    return dict([max(n, key=lambda k: ((hit[k] + 0.5) / (n[k] + 1), k))]) if n else {}


def score(layer, w: dict, true: dict, y: str, goal: int, base: float, plan: str = "model") -> dict:
    """regret of the plan; `cautious`: the regret when an unidentified plan is not acted on (doing nothing costs the
    best value less the no-action baseline); `plannable`: some action beats the baseline by more than .05.
    `plan`: model (plan_report), direct (`direct_plan`), or mixed (the model's plan when identified, else direct)."""
    value = {tuple(sorted(s)): true[s][y][goal] for s in true if all(x != y for x, _ in s)}
    rep = layer.plan_report(y, w["observed"], goal, max_vars=2 if JOINT else 1)
    if plan == "direct" or (plan == "mixed" and not rep["identified"]):
        rep = {**rep, "setting": direct_plan(layer, y, goal) or rep["setting"]}
    chosen = tuple(sorted(rep["setting"].items()))
    top = max(value.values())
    regret = top - value.get(chosen, min(value.values()))
    return {"regret": round(regret, 5), "best": regret < 1e-9, "identified": rep["identified"],
            "cautious": round(regret if rep["identified"] else max(0.0, top - base), 5),
            "plannable": top - base > 0.05}


def run_world(path: str, base: int, rounds_list: list, arms=("coverage", "goal")) -> dict:
    w = M.lab_world(base) if path == "lab" else M.world(path, base)
    obs = w["observed"]
    true = {s: M.truth(w, dict(s)) for s in settings(w)}
    seen = M.truth(w, {})
    out = {"base": base, "network": w["network"], "observed": obs, "goals": goals(w), "joint": JOINT, "conditions": {}}
    for env, rate in CONDITIONS:
        kw = {"tool": M.tools(w, base, rate), "passive_w": shifted(w, base) if env == "shifted" else None}
        for rounds in rounds_list:
            common = dict(kw, rounds=rounds, passive_total=100 * rounds, passive_fusion="safe")
            res = {}
            for arm in arms:
                opts = {o: True for o in ARMS[arm][1]}
                if arm in TOPUP:  # the goal revealed after the experiments; then one more round of 20 design records
                    layer = M.learn(w, base, **common)
                    res[arm] = [score(topup(layer, w, base, y, g, arm), w, true, y, g, seen[y][g]) for y, g in out["goals"]]
                elif ARMS[arm][0] == "goal":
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
    w1 = w0 if "--stable" in sys.argv else mixed(w0, random.Random(f"cons-t1-change:{base}"), 1.0, only={changed_var})
    revert = "--revert" in sys.argv
    at = lambda t: w1 if SESSIONS // 2 <= t < (3 * SESSIONS // 4 if revert else SESSIONS) else w0  # noqa: E731
    wf = at(SESSIONS - 1)
    true = {s: M.truth(wf, dict(s)) for s in settings(wf)}
    seen = M.truth(wf, {})
    out = {"base": base, "network": w0["network"], "observed": obs, "goals": goals(w0), "joint": JOINT,
           "changed_variable": changed_var, "revert": revert,
           "conditions": {"changed": {}}}
    for arm in arms:
        memory, design, opts = STREAM_ARMS[arm]
        res = []
        for y, g in out["goals"] if design == "goal" else [(None, None)]:
            layer = M.CausalLayer(passive_fusion="safe", **{o: True for o in opts})
            for t in range(SESSIONS):
                M.learn(at(t), base * 1000 + 50 + t, layer=layer, rounds=2, passive_total=100,
                        goal=y)
                if memory != "all":
                    layer.consolidate(obs, KEEP_PASSIVE, KEEP_DESIGN, split=memory.startswith("split"),
                                      project=memory == "projected",
                                      design_alpha={"split01": 0.01, "split05": 0.05}.get(memory),
                                      adaptive=memory.startswith("adaptive"),
                                      help_margin=float(memory[8:] or 0) if memory.startswith("adaptive") else 0.0)
            more = (lambda yy, gg: topup(layer, wf, base, yy, gg, arm.split("_", 1)[1].removesuffix("_mixed")
                                         .removesuffix("_direct"))) if "topup" in arm else \
                (lambda yy, gg: layer)  # noqa: E731
            plan = arm.rsplit("_", 1)[1] if arm.endswith(("_direct", "_mixed")) else "model"
            res += [score(more(yy, gg), wf, true, yy, gg, seen[yy][gg], plan) for yy, gg in out["goals"] if y in (None, yy)]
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
