"""EXT5: the engine's new defaults (2026-12-01: causal memory, meta-learning with the passive bias, precision allocation,
the claim prior) against the old ones, in INT1's agent loop, on worlds cut from an expert network (ASM_EXPERT_NETWORK).
For a population (a base world of the network; systems perturb its tables, `meta_learning.system`), the engine meets
10 earlier systems with a restart after each, then a new system with a small budget and a goal (one intervention).
Arms: defaults = ASMConfig() as it now is; old_defaults = the five options as they were. Both use the Stage 5 stack
(controlled designs, interaction tests, fused mechanisms) and the same data.
Scores: regret of the planned intervention, mae_single on the new system, exact restoration after each restart.
Usage: python benchmarks/ext5_defaults.py <out.jsonl> --populations=a:b --spread=tight|loose
"""
import json
import random
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm import ASMConfig, ASMEngine  # noqa: E402
from causal_planning import actions  # noqa: E402
from causal_world_model import truth_do  # noqa: E402
from int1_agent import learn  # noqa: E402
from meta_learning import SPREAD, system  # noqa: E402

STACK = dict(snapshot_every_events=10 ** 9, causal_controlled=True, causal_interactions=True, causal_mechanism="fused")
OLD = dict(causal_memory=False, causal_meta_learning=False, causal_meta_passive_bias=False, causal_allocation="decision",
           causal_claim_prior=False)
ARMS = {"defaults": ASMConfig(**STACK), "old_defaults": ASMConfig(**STACK, **OLD)}


def run_population(base: int, spread_name: str, n_past: int = 10) -> dict:
    spread, out = SPREAD[spread_name], {"base": base, "spread": spread_name, "arms": {}}
    new = system(base, 800, spread)
    obs = new["observed"]
    goal_y = random.Random(f"ext5:{base}").choice(obs)
    cands = actions(obs, goal_y, 1)
    true = [truth_do(new, s, goal_y) for s in cands]
    queries = [({x: xv}, y) for x in obs for y in obs if x != y for xv in (0, 1)]
    true_q = [truth_do(new, s, y) for s, y in queries]
    for arm, cfg in ARMS.items():
        with tempfile.TemporaryDirectory(prefix="asm_ext5_") as td:
            db, restored = Path(td) / "agent.db", True
            for i in range(n_past):
                e = ASMEngine(db, config=cfg)
                w = system(base, i, spread)
                learn(e, w, base * 1000 + i, 1000, 400)
                e.new_causal_system(w["observed"])
                probe = e.simulate_intervention({obs[0]: 1}, obs[-1], obs)
                e.close()
                e = ASMEngine(db, config=cfg)
                if cfg.causal_memory:
                    restored &= e.simulate_intervention({obs[0]: 1}, obs[-1], obs) == probe
                e.close(save_snapshot=False)
            e = ASMEngine(db, config=cfg)
            learn(e, new, base * 1000 + 800, 100, 40)
            setting, _ = e.plan_causal_intervention(goal_y, obs, max_vars=1, desired=1)
            chosen = next(i for i, s in enumerate(cands) if s == setting)
            mae = sum(abs(e.simulate_intervention(s, y, obs) - t) for (s, y), t in zip(queries, true_q)) / len(queries)
            out["arms"][arm] = {"regret": round(max(true) - true[chosen], 5), "mae_single": round(mae, 5),
                                "restored_exactly": restored, "population_after": e.causal_population.tasks}
            e.close(save_snapshot=False)
    out["observed"] = obs
    return out


def main():
    out = Path(sys.argv[1])
    arg = lambda k, d: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("populations", "0:1").split(":"))
    spread = arg("spread", "tight")
    done = {json.loads(line)["base"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for base in range(a, b):
            if base not in done:
                fh.write(json.dumps(run_population(base, spread)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
