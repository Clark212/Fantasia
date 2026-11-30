"""0.5.7 Causal Planning battery: does ASM choose interventions that achieve a goal?

Worlds: 0.5.4's two families. Every planner gets 1000 passive records and 400 further samples (as in 0.5.5). Per world,
3 goals: a target y and a desired value, both drawn at random. A planner picks an action among every setting of one
other variable (single plans) or of at most two (joint plans); the score of an action is the true P(y = desired |
do(action)) (exact enumeration). Regret = the best action's true score - the chosen action's true score.
Planners (each picks the action its own estimate scores highest; ties go to fewer variables, then name order):
  causal          ASM's world model (0.5.3 designs, 0.5.4 fused mechanisms, 0.5.5 simulate_do) via `CausalLayer.plan`;
  layer_0_5_0     0.5.0's single interventions; an action's estimate as in 0.5.5's layer arm;
  passive_model   PC's graph on 1400 passive records with passive tables, simulated (0.5.5's arm);
  correlation     P(y = desired | the action's values observed) on 1400 passive records;
  random          a uniformly random action.
--interaction-tests: the causal planner's layer uses 0.5.7's second-attempt interaction tests (`interactions=True`).
Usage: python benchmarks/causal_planning.py <out.jsonl> --worlds=a:b --family=additive|interaction [--interaction-tests]
"""
import itertools
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm.causal_layer import CausalLayer  # noqa: E402
from causal_discovery import pc, sample  # noqa: E402
from causal_intervention_learning import make_world  # noqa: E402
from causal_world_model import PassiveModel, truth_do  # noqa: E402

ARMS = ("causal", "layer_0_5_0", "passive_model", "correlation", "random")


def actions(obs: list, y: str, max_vars: int) -> list:
    others = [v for v in obs if v != y]
    return [dict(zip(xs, vals)) for k in range(1, max_vars + 1)
            for xs in itertools.combinations(others, k) for vals in itertools.product((0, 1), repeat=k)]


def run_world(seed: int, family: str, n_goals: int = 3, n_passive: int = 1000, budget: int = 400, round_size: int = 20,
              interaction_tests: bool = False) -> dict:
    w = make_world(seed, family)
    obs = w["observed"]
    g = random.Random(seed * 7919 + 17)
    goals = [(y, g.randint(0, 1)) for y in g.sample(obs, n_goals)]
    estimators = {}
    for arm in ARMS:
        rnd, coin = random.Random(seed * 7919 + 1), random.Random(seed * 7919 + 3)
        layer = CausalLayer(controlled=True, mechanism_model="fused", interactions=interaction_tests) if arm == "causal" else CausalLayer()
        passive = [sample(w, rnd) for _ in range(n_passive)]
        for r in passive:
            layer.observe(r)
        if arm == "causal":
            for _ in range(budget // round_size):
                targets, randomized = layer.next_design(obs)
                for setting in CausalLayer.assignments(randomized, round_size, coin):
                    rec = sample(w, rnd, setting)
                    layer.observe_design(setting, {t: rec[t] for t in targets})
            estimators[arm] = lambda s, y, L=layer: L.simulate_do(s, y, obs)
        elif arm == "layer_0_5_0":
            for _ in range(budget // round_size):
                x, xv = layer.next_experiment(obs, {v: [0, 1] for v in obs})
                for _ in range(round_size):
                    rec = sample(w, rnd, {x: xv})
                    layer.observe_intervention(x, xv, {k: v for k, v in rec.items() if k != x})

            def est(s, y, L=layer):
                found = [x for x in s if L.effect(x, y)["status"] == "causal"]
                x = found[0] if found else next(iter(s))
                return L.predict_do(y, x, s[x])["p"].get(1, 0.0)
            estimators[arm] = est
        elif arm in ("passive_model", "correlation"):
            rows = passive + [sample(w, rnd) for _ in range(budget)]
            if arm == "passive_model":
                directed, undirected = pc(rows, obs)
                model = PassiveModel(sorted(directed | {tuple(sorted(e)) for e in undirected}), rows)
                estimators[arm] = lambda s, y, M=model: M.simulate_do(s, y, obs)
            else:
                def corr(s, y, R=rows):
                    match = [r[y] for r in R if all(r[k] == v for k, v in s.items())]
                    return sum(match) / len(match) if match else sum(r[y] for r in R) / len(R)
                estimators[arm] = corr
    pick = random.Random(seed * 7919 + 19)
    out = {arm: {"regret_single": [], "regret_joint": []} for arm in ARMS}
    for y, desired in goals:
        for max_vars, key in ((1, "regret_single"), (2, "regret_joint")):
            cands = actions(obs, y, max_vars)
            true = [truth_do(w, s, y) if desired == 1 else 1 - truth_do(w, s, y) for s in cands]
            best = max(true)
            for arm in ARMS:
                if arm == "random":
                    i = pick.randrange(len(cands))
                else:
                    est = [estimators[arm](s, y) for s in cands]
                    est = est if desired == 1 else [1 - e for e in est]
                    i = max(range(len(cands)), key=lambda j: (est[j] - 1e-12 * j))  # first best = fewest variables, name order
                out[arm][key].append(round(best - true[i], 5))
    return {"world": w, "family": family, "goals": goals, "interaction_tests": interaction_tests,
            "arms": {arm: {k: round(sum(v) / len(v), 5) for k, v in d.items()} | {"per_goal": d} for arm, d in out.items()}}


def main():
    out = Path(sys.argv[1])
    arg = lambda k, d: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("worlds", "0:1").split(":"))
    family = arg("family", "additive")
    done = {json.loads(line)["world"]["seed"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for seed in range(a, b):
            if seed not in done:
                fh.write(json.dumps(run_world(seed, family, interaction_tests="--interaction-tests" in sys.argv)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
