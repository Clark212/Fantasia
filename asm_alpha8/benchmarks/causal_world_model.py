"""0.5.5 Causal World Models battery: does ASM's causal world model answer intervention queries it never ran?

Worlds: 0.5.4's two families (additive; interaction). Every arm gets 1000 passive records and 400 further samples.
  world_model        0.5.3's controlled designs and 0.5.4's fused mechanisms; `CausalLayer.simulate_do` answers every
                     query from the one model;
  layer_0_5_0        0.5.0's single interventions (next_experiment); an untested or unestablished effect gets the
                     no-effect default, and a joint query uses the first set variable with an established effect;
  passive_model      a world model learned without interventions: PC's graph on 1400 passive records (undirected edges
                     oriented by name), passive P(v | parents) tables, the same simulation;
  correlation        P(y = 1 | the set values observed), from 1400 passive records.
Queries per world: every ordered pair (x, y) and both values of x (single), and 20 random joint settings of two
variables with a third as y (joint). The truth is exact (enumeration with the set variables' mechanisms replaced).
Scores: mean absolute error over single queries, single queries whose true effect is at least 0.1, and joint queries.
Usage: python benchmarks/causal_world_model.py <out.jsonl> --worlds=a:b --family=additive|interaction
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
from causal_foundation import p_one  # noqa: E402
from causal_intervention_learning import make_world  # noqa: E402

ARMS = ("world_model", "layer_0_5_0", "passive_model", "correlation")


def truth_do(w: dict, setting: dict, y: str) -> float:
    names, out = w["hidden"] + w["order"], 0.0
    for bits in itertools.product((0, 1), repeat=len(names)):
        vals, pr = dict(zip(names, bits)), 1.0
        for v in names:
            if v in setting:
                pr *= 1.0 if vals[v] == setting[v] else 0.0
            else:
                q = p_one(w, v, vals)
                pr *= q if vals[v] else 1 - q
            if pr == 0.0:
                break
        out += pr * vals[y]
    return out


class PassiveModel(CausalLayer):
    """A world model learned from passive records only: a fixed DAG and P(v | parents) tables."""
    def __init__(self, edges: list, rows: list) -> None:
        super().__init__()
        self.edges = edges
        self.passive_rows = rows

    def causal_graph(self, variables):
        return self.edges

    def mechanism(self, v, parents, config):
        return self._table([(r, r[v]) for r in self.passive_rows], parents)(config)


def run_world(seed: int, family: str, n_passive: int = 1000, budget: int = 400, round_size: int = 20, n_joint: int = 20) -> dict:
    w = make_world(seed, family)
    obs = w["observed"]
    q = random.Random(seed * 7919 + 9)
    singles = [({x: xv}, y) for x in obs for y in obs if x != y for xv in (0, 1)]
    joints = []
    for _ in range(n_joint):
        a, b, y = q.sample(obs, 3)
        joints.append(({a: q.randint(0, 1), b: q.randint(0, 1)}, y))
    truth = {i: truth_do(w, s, y) for i, (s, y) in enumerate(singles + joints)}
    effect = {(x, y): abs(truth_do(w, {x: 1}, y) - truth_do(w, {x: 0}, y)) for x in obs for y in obs if x != y}
    out = {}
    for arm in ARMS:
        rnd, coin = random.Random(seed * 7919 + 1), random.Random(seed * 7919 + 3)
        layer = CausalLayer(controlled=True, mechanism_model="fused") if arm == "world_model" else CausalLayer()
        passive = [sample(w, rnd) for _ in range(n_passive)]
        for r in passive:
            layer.observe(r)
        if arm == "world_model":
            for _ in range(budget // round_size):
                targets, randomized = layer.next_design(obs)
                for setting in CausalLayer.assignments(randomized, round_size, coin):
                    rec = sample(w, rnd, setting)
                    layer.observe_design(setting, {t: rec[t] for t in targets})
            answer = lambda s, y: layer.simulate_do(s, y, obs)  # noqa: E731
        elif arm == "layer_0_5_0":
            for _ in range(budget // round_size):
                x, xv = layer.next_experiment(obs, {v: [0, 1] for v in obs})
                for _ in range(round_size):
                    rec = sample(w, rnd, {x: xv})
                    layer.observe_intervention(x, xv, {k: v for k, v in rec.items() if k != x})

            def answer(s, y):
                est = [x for x in s if layer.effect(x, y)["status"] == "causal"]
                x = est[0] if est else next(iter(s))
                return layer.predict_do(y, x, s[x])["p"].get(1, 0.0)
        else:
            rows = passive + [sample(w, rnd) for _ in range(budget)]
            if arm == "passive_model":
                directed, undirected = pc(rows, obs)
                edges = sorted(directed | {tuple(sorted(e)) for e in undirected})
                answer = lambda s, y, m=PassiveModel(edges, rows): m.simulate_do(s, y, obs)  # noqa: E731
            else:
                def answer(s, y):
                    match = [r[y] for r in rows if all(r[k] == v for k, v in s.items())]
                    return sum(match) / len(match) if match else sum(r[y] for r in rows) / len(rows)
        err = [abs(answer(s, y) - truth[i]) for i, (s, y) in enumerate(singles + joints)]
        single, joint = err[:len(singles)], err[len(singles):]
        eff = [e for e, (s, y) in zip(single, singles) if effect[(next(iter(s)), y)] >= 0.1]
        out[arm] = {"mae_single": round(sum(single) / len(single), 5), "mae_joint": round(sum(joint) / len(joint), 5),
                    "mae_effects": round(sum(eff) / len(eff), 5) if eff else None, "n_effects": len(eff)}
    return {"world": w, "family": family, "arms": out}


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
