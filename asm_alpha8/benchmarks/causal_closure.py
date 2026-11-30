"""0.5.9 Causal Stage Closure battery: do the Stage 5 components work together?

One agent, one stream, all of Stage 5: 20 rounds of 50 passive records and 20 records of randomized designs in a world
(0.5.4's families); in 2 of 3 worlds (per seed) the world then changes (0.5.6's shift); 5 more rounds follow (60 + 20).
The agent never learns whether or when. In the final world it answers:
  - intervention queries (0.5.5): every ordered pair and both values (single), 20 joint settings of two variables;
  - counterfactuals (0.5.2): 50 fresh units, one query each (error over the changing queries);
  - planning goals (0.5.7): 3 goals, single and joint plans (regret).
Arms (each removes one Stage 5 component from the full stack, except passive_model):
  full              controlled balanced designs (0.5.3), interaction tests (0.5.7 b), fused mechanisms (0.5.4),
                    revision (0.5.8), the world model (0.5.5) for every answer;
  no_controlled     0.5.1's designs: coin-flip assignments, unstratified tests;
  no_interactions   without the interaction tests;
  table_mechanisms  table mechanisms instead of fused;
  no_revision       without revision;
  passive_model     no experiments: PC's graph and passive tables on the same number of records, all passive.
The truth is exact in the final world.
Usage: python benchmarks/causal_closure.py <out.jsonl> --worlds=a:b --family=additive|interaction
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm.causal_layer import CausalLayer  # noqa: E402
from causal_counterfactual import cf_truth  # noqa: E402
from causal_discovery import pc, sample  # noqa: E402
from causal_generalization import shifted  # noqa: E402
from causal_intervention_learning import make_world  # noqa: E402
from causal_planning import actions  # noqa: E402
from causal_world_model import PassiveModel, truth_do  # noqa: E402

ARMS = {"full": {}, "no_controlled": {"controlled": False, "balanced": False}, "no_interactions": {"interactions": False},
        "table_mechanisms": {"mechanism_model": "table"}, "no_revision": {"revise": False}, "passive_model": {"passive": True}}
FULL = {"controlled": True, "balanced": True, "interactions": True, "mechanism_model": "fused", "revise": True, "passive": False}


def run_world(seed: int, family: str, n_joint: int = 20, n_units: int = 50, n_goals: int = 3) -> dict:
    w0 = make_world(seed, family)
    changes = random.Random(f"closure:{seed}").random() < 2 / 3
    w1 = shifted(w0, seed)[0] if changes else w0
    obs = w0["observed"]
    q = random.Random(seed * 7919 + 9)
    queries = [({x: xv}, y) for x in obs for y in obs if x != y for xv in (0, 1)]
    for _ in range(n_joint):
        a, b, y = q.sample(obs, 3)
        queries.append(({a: q.randint(0, 1), b: q.randint(0, 1)}, y))
    truth = [truth_do(w1, s, y) for s, y in queries]
    n_single = len(queries) - n_joint
    units = []
    for _ in range(n_units):
        unit = sample(w1, q)
        x, y = q.sample(obs, 2)
        t = cf_truth(w1, unit, x, 1 - unit[x], y)
        if abs(t - unit[y]) >= 0.1:
            units.append((unit, x, 1 - unit[x], y, t))
    goals = [(y, q.randint(0, 1)) for y in q.sample(obs, n_goals)]
    plans = {}
    for y, desired in goals:
        for max_vars in (1, 2):
            cands = actions(obs, y, max_vars)
            plans[(y, desired, max_vars)] = (cands, [truth_do(w1, s, y) if desired == 1 else 1 - truth_do(w1, s, y) for s in cands])
    out = {}
    for arm, changes_to in ARMS.items():
        o = {**FULL, **changes_to}
        rnd, coin = random.Random(seed * 7919 + 1), random.Random(seed * 7919 + 3)
        layer = CausalLayer(controlled=o["controlled"], mechanism_model=o["mechanism_model"], interactions=o["interactions"])
        rows = []
        for w, rounds, n_passive in ((w0, 20, 50), (w1, 5, 60)):
            for _ in range(rounds):
                for _ in range(n_passive):
                    r = sample(w, rnd)
                    layer.observe(r)
                    rows.append(r)
                if o["passive"]:
                    rows += [sample(w, rnd) for _ in range(20)]
                    continue
                targets, randomized = layer.next_design(obs)
                settings = (CausalLayer.assignments(randomized, 20, coin) if o["balanced"]
                            else [{v: coin.randint(0, 1) for v in randomized} for _ in range(20)])
                for setting in settings:
                    rec = sample(w, rnd, setting)
                    layer.observe_design(setting, {t: rec[t] for t in targets})
        if o["passive"]:
            directed, undirected = pc(rows, obs)
            layer = PassiveModel(sorted(directed | {tuple(sorted(e)) for e in undirected}), rows)
        elif o["revise"]:
            layer.revise(obs)
        err = [abs(layer.simulate_do(s, y, obs) - t) for (s, y), t in zip(queries, truth)]
        cf = [abs(layer.counterfactual(u, x, xv, y, obs) - t) for u, x, xv, y, t in units]
        regret = {1: [], 2: []}
        for (y, desired, max_vars), (cands, true) in plans.items():
            est = [layer.simulate_do(s, y, obs) for s in cands]
            est = est if desired == 1 else [1 - e for e in est]
            i = max(range(len(cands)), key=lambda j: est[j] - 1e-12 * j)
            regret[max_vars].append(max(true) - true[i])
        out[arm] = {"mae_single": round(sum(err[:n_single]) / n_single, 5), "mae_joint": round(sum(err[n_single:]) / n_joint, 5),
                    "cf_changing": round(sum(cf) / len(cf), 5) if cf else None, "n_cf": len(cf),
                    "regret_single": round(sum(regret[1]) / len(regret[1]), 5), "regret_joint": round(sum(regret[2]) / len(regret[2]), 5)}
    return {"world": w1, "changes": changes, "family": family, "arms": out}


def main():
    out = Path(sys.argv[1])
    arg = lambda k, d: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("worlds", "0:1").split(":"))
    family = arg("family", "additive")
    done = {json.loads(line)["world"]["seed"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for seed in range(a, b):
            if seed not in done:
                fh.write(json.dumps(run_world(seed, family)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
