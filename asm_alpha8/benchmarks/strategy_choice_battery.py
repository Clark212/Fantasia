"""0.6.8 Learned Strategy Choice Across the Stage 6 Toolkit (development battery).

The task is 0.6.7's planning stream (planning_battery.run_stream): per goal variable, goal-directed designs on a layer
consolidated with split=True every session; the world changes after half the stream (default), never (--stable), or
changes and changes back at three quarters (--revert); nothing is announced. At plan time every strategy is built from
the same records (`CausalLayer.view`, every epoch is lossless), so choosing costs no experiment:
  memory   all (every epoch in use), consolidated (0.6.6's test), split (0.6.7's)
  passive  safe (CAP2) or none (0.6.1)
  plan     model (`plan_report`) or mixed (`plan_report(fallback='direct')`, G67d)
Per goal and strategy the record holds the plan, its regret (evaluation only), and `executed`: the successes in N_EXEC
simulated executions of the plan in the final world (the practice signal a selector may learn from; one draw per
distinct setting, so equal plans get equal outcomes). `features` are what ASM sees at plan time (FEATURES).
Usage: PYTHONHASHSEED=0 python3 -P -s benchmarks/strategy_choice_battery.py <network.bif | lab> <out.jsonl> --bases=a:b
       [--stable | --revert]
"""
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import multilevel_causal as M  # noqa: E402
from consolidation_battery import KEEP_DESIGN, KEEP_PASSIVE, SESSIONS  # noqa: E402
from few_examples import mixed  # noqa: E402
from planning_battery import goals, settings  # noqa: E402
from asm.strategy import shift_test  # noqa: E402

N_EXEC = 30
STRATEGIES = [f"{m}/{p}/{q}" for m in ("all", "consolidated", "split") for p in ("safe", "none") for q in ("model", "mixed")]
FEATURES = ("log design records of y", "epochs stale for y", "share of epoch-variables stale", "kept plan identified",
            "kept predicted gain", "distinct plans", "-log10 passive shift p", "levels of y")


def features(layer, obs, y, goal, plans, k) -> list:
    rep = layer.plan_report(y, obs, goal)
    fits = [e.get("fit_design", e.get("fit", {})) for e in layer.epochs]
    stale = [not ok for f in fits for ok in f.values()]
    return [math.log1p(len(layer.design_rows.get(y, []))), sum(not f.get(y, True) for f in fits),
            sum(stale) / len(stale) if stale else 0.0, float(rep["identified"]), rep["p"] - rep["baseline"],
            len({tuple(sorted(s.items())) for s in plans.values()}), -math.log10(max(shift_test(layer, obs), 1e-12)), k]


def run(path: str, base: int, mode: str) -> dict:
    w0 = M.lab_world(base) if path == "lab" else M.world(path, base)
    obs = w0["observed"]
    changed_var = random.Random(f"cons-t1:{base}").choice(obs)
    w1 = w0 if mode == "stable" else mixed(w0, random.Random(f"cons-t1-change:{base}"), 1.0, only={changed_var})
    at = lambda t: w1 if SESSIONS // 2 <= t < (3 * SESSIONS // 4 if mode == "revert" else SESSIONS) else w0  # noqa: E731
    wf = at(SESSIONS - 1)
    true = {s: M.truth(wf, dict(s)) for s in settings(wf)}
    seen = M.truth(wf, {})
    gl = goals(w0)
    out = {"base": base, "network": w0["network"], "mode": mode, "observed": obs, "goals": gl,
           "changed_variable": changed_var, "strategies": STRATEGIES, "features_names": FEATURES, "tasks": []}
    for y in dict.fromkeys(y for y, _ in gl):
        layer = M.CausalLayer(passive_fusion="safe")
        for t in range(SESSIONS):
            M.learn(at(t), base * 1000 + 50 + t, layer=layer, rounds=2, passive_total=100, goal=y)
            layer.consolidate(obs, KEEP_PASSIVE, KEEP_DESIGN, split=True)
        views = {(m, p): layer.view(obs, m, passive_fusion=p) for m in ("all", "consolidated", "split")
                 for p in ("safe", "none")}
        for i, (yy, g) in enumerate(gl):
            if yy != y:
                continue
            value = {tuple(sorted(s)): true[s][y][g] for s in true if all(x != y for x, _ in s)}
            top, low = max(value.values()), min(value.values())
            plans = {}
            for name in STRATEGIES:
                m, p, q = name.split("/")
                plans[name] = views[m, p].plan_report(y, obs, g, fallback="direct" if q == "mixed" else "none")["setting"]
            res = {}
            for name, s in plans.items():
                key = tuple(sorted(s.items()))
                p_true = value.get(key, seen[y][g] if not s else low)
                draw = random.Random(f"exec:{base}:{mode}:{i}:{key}")
                res[name] = {"setting": s, "regret": round(top - value.get(key, low), 5),
                             "executed": sum(draw.random() < p_true for _ in range(N_EXEC))}
            out["tasks"].append({"goal": i, "y": y, "g": g, "plannable": top - seen[y][g] > 0.05,
                                 "features": [round(f, 5) for f in features(layer, obs, y, g, plans, wf["k"][y])],
                                 "results": res})
    return out


def main():
    path, out = sys.argv[1], Path(sys.argv[2])
    a, b = (int(x) for x in next(x.split("=", 1)[1] for x in sys.argv if x.startswith("--bases=")).split(":"))
    mode = "stable" if "--stable" in sys.argv else "revert" if "--revert" in sys.argv else "changed"
    M.MAX_STATES = 4
    done = {json.loads(line)["base"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for base in range(a, b):
            if base not in done:
                fh.write(json.dumps(run(path, base, mode)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
