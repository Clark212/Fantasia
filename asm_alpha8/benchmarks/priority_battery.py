"""0.6.2 Adaptive Priorities battery: does ASM learn more from the same experiment budget by choosing where its next
experiments go by their value (`CausalLayer(design_priority='value')`, asm/causal_layer.py `design_values`)?

Worlds: CAP1's multi-level worlds (a .bif network, or "lab"), each under 0.6.1's four conditions (passive data same or
shifted x tools perfect or off-target; `strategy_hardening.shifted`, `multilevel_causal.tools`). ASM sees 1000 passive
records and 200 design records (10 rounds of 20), with 'safe' passive fusion (the engine default). Arms, on the same
world, condition and random streams:
  coverage  today's rule: the least-covered variable first;
  value     0.6.2: the design choice uses half of min_support; once every variable has that many design records, the
            most valuable variable first;
  random    a random first target each round (a reference).
Scores: tv over the clean do-queries (CAP1) and the regret of single-variable plans for 3 goals (CAP1).
0.6.2 second attempt: `--rounds=N` and `--per-round=N` set the design budget
(default 10 rounds of 20, G62's); `--arms=coverage,value,random,quality`
adds 'quality' (`design_priority='quality'`: experiment value weighted by evidence quality).
Usage: PYTHONHASHSEED=0 python benchmarks/priority_battery.py <network.bif | lab> <out.jsonl> --worlds=a:b [--max-states=N]
         [--rounds=N] [--per-round=N] [--arms=a,b,...]
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import multilevel_causal as M  # noqa: E402
from asm.causal_layer import CausalLayer  # noqa: E402
from strategy_hardening import CONDITIONS, shifted, tv_of  # noqa: E402

ARMS = ("coverage", "value", "random")  # default; `--arms=` adds 'quality' (0.6.2 second attempt)


class RandomPriority(CausalLayer):
    def __init__(self, seed: int, **kw):
        super().__init__(**kw)
        self._rnd = random.Random(f"priority:{seed}")

    def next_design(self, variables):
        first = self._rnd.choice(sorted(variables))
        targets, randomized = super().next_design(variables)
        return ([first], [v for v in variables if v != first]) if first not in targets else (targets, randomized)


def regret(layer, w, true, n_goals: int = 3) -> float:
    obs, q, out = w["observed"], random.Random(f"goals:{w['seed']}"), []
    for _ in range(n_goals):
        y = q.choice(obs)
        goal = q.randrange(1, w["k"][y])
        value = {(x, a): true[(x, a)][y][goal] for x in obs if x != y for a in range(w["k"][x])}
        setting, _ = layer.plan_dist(y, obs, goal)
        chosen = next(iter(setting.items()), None)
        out.append(max(value.values()) - value.get(chosen, min(value.values())))
    return sum(out) / len(out)


def run_world(path: str, seed: int, rounds: int = 10, arms=ARMS, per_round: int = 20) -> dict:
    w = M.lab_world(seed) if path == "lab" else M.world(path, seed)
    obs = w["observed"]
    true = {(x, a): M.truth(w, {x: a}) for x in obs for a in range(w["k"][x])}
    out = {"world": seed, "network": w["network"], "observed": obs, "conditions": {}}
    for env, rate in CONDITIONS:
        rec = {}
        for arm in arms:
            layer = RandomPriority(seed, passive_fusion="safe") if arm == "random" else \
                CausalLayer(passive_fusion="safe", design_priority=arm)
            M.learn(w, seed, tool=M.tools(w, seed, rate), passive_w=shifted(w, seed) if env == "shifted" else None,
                    rounds=rounds, layer=layer, per_round=per_round)
            rec[arm] = {"tv": tv_of(layer, w, true), "regret": round(regret(layer, w, true), 5),
                        "designs": {v: layer.design_n[v] for v in obs}}
        out["conditions"][f"{env},{rate}"] = rec
    return out


def main():
    path, out = sys.argv[1], Path(sys.argv[2])
    arg = lambda k, d=None: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("worlds", "0:1").split(":"))
    M.MAX_STATES = int(arg("max-states", "4"))
    rounds, arms, per_round = int(arg("rounds", "10")), tuple(arg("arms", ",".join(ARMS)).split(",")), int(arg("per-round", "20"))
    done = {json.loads(line)["world"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for seed in range(a, b):
            if seed not in done:
                fh.write(json.dumps(run_world(path, seed, rounds, arms, per_round)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
