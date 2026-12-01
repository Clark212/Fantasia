"""INT1: one agent loop through ASMEngine that connects causal learning, memory, meta-learning and planning.

A population of related systems (0.6.0's generator, `meta_learning.system`). The agent, one ASMEngine on one database,
meets them one after another, and the process is restarted (the engine closed and reopened) after every system:
  1. earlier systems (n_past): passive records and its own designs (Stage 5 stack), then `new_causal_system`;
  2. a new system with a small budget, then a goal: make y = 1 as likely as possible with at most one intervention.
It chooses with `plan_causal_intervention` (the causal world model, 0.5.5/0.5.7). Score: regret = the best action's
true P(y = 1) - the chosen action's; and the queries' error (0.5.5's mae_single) on the new system.
Arms (each on its own database):
  full         causal_memory, causal_meta_learning (+ passive bias), planning;
  no_memory    causal knowledge not kept across restarts (the population is lost at each restart);
  no_meta      memory, but no population prior;
  no_planning  full, but the intervention is chosen at random.
Also recorded: whether the restored engine answers exactly as before the restart (full arm).
Usage: python benchmarks/int1_agent.py <out.jsonl> --populations=a:b --spread=tight|loose [--past=N]
"""
import json
import random
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm import ASMConfig, ASMEngine  # noqa: E402
from asm.causal_layer import CausalLayer  # noqa: E402
from causal_discovery import sample  # noqa: E402
from causal_planning import actions  # noqa: E402
from causal_world_model import truth_do  # noqa: E402
from meta_learning import SPREAD, system  # noqa: E402

ARMS = {"full": dict(memory=True, meta=True, plan=True), "no_memory": dict(memory=False, meta=True, plan=True),
        "no_meta": dict(memory=True, meta=False, plan=True), "no_planning": dict(memory=True, meta=True, plan=False)}


def config(memory: bool, meta: bool) -> ASMConfig:
    return ASMConfig(snapshot_every_events=10 ** 9, causal_memory=memory, causal_meta_learning=meta,
                     causal_meta_passive_bias=meta, causal_controlled=True, causal_interactions=True, causal_mechanism="fused")


def learn(e: ASMEngine, w: dict, seed: int, n_passive: int, n_design: int) -> None:
    obs, rounds = w["observed"], max(1, n_design // 20)
    rnd, coin = random.Random(seed * 7919 + 1), random.Random(seed * 7919 + 3)
    for _ in range(rounds):
        for _ in range(n_passive // rounds):
            e.observe_variables(sample(w, rnd))
        targets, randomized = e.next_causal_design(obs)
        for s in CausalLayer.assignments(randomized, 20, coin):
            rec = sample(w, rnd, s)
            e.observe_design(s, {t: rec[t] for t in targets})


def run_population(base: int, spread_name: str, n_past: int = 10) -> dict:
    spread, out = SPREAD[spread_name], {"base": base, "spread": spread_name, "arms": {}}
    new = system(base, 800, spread)
    obs = new["observed"]
    goal_y = random.Random(f"int1:{base}").choice(obs)
    cands = actions(obs, goal_y, 1)
    true = [truth_do(new, s, goal_y) for s in cands]
    queries = [({x: xv}, y) for x in obs for y in obs if x != y for xv in (0, 1)]
    true_q = [truth_do(new, s, y) for s, y in queries]
    for arm, o in ARMS.items():
        with tempfile.TemporaryDirectory(prefix="asm_int1_") as td:
            db, cfg = Path(td) / "agent.db", config(o["memory"], o["meta"])
            restored_ok = True
            for i in range(n_past):
                e = ASMEngine(db, config=cfg)
                w = system(base, i, spread)
                learn(e, w, base * 1000 + i, 1000, 400)
                e.new_causal_system(w["observed"])
                probe = e.simulate_intervention({obs[0]: 1}, obs[-1], obs) if e.causal.design_rows else None
                e.close()
                e = ASMEngine(db, config=cfg)  # restart
                if o["memory"] and probe is not None:
                    restored_ok &= e.simulate_intervention({obs[0]: 1}, obs[-1], obs) == probe
                e.close(save_snapshot=False)
            e = ASMEngine(db, config=cfg)
            learn(e, new, base * 1000 + 800, 100, 40)
            if o["plan"]:
                setting, _ = e.plan_causal_intervention(goal_y, obs, max_vars=1, desired=1)
            else:
                setting = random.Random(f"int1-random:{base}").choice(cands)
            chosen = next(i for i, s in enumerate(cands) if s == setting)
            mae = sum(abs(e.simulate_intervention(s, y, obs) - t) for (s, y), t in zip(queries, true_q)) / len(queries)
            out["arms"][arm] = {"regret": round(max(true) - true[chosen], 5), "mae_single": round(mae, 5),
                                "population_after": e.causal_population.tasks, "restored_exactly": restored_ok}
            e.close(save_snapshot=False)
    return out


def main():
    out = Path(sys.argv[1])
    arg = lambda k, d: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("populations", "0:1").split(":"))
    spread, n_past = arg("spread", "tight"), int(arg("past", "10"))
    done = {json.loads(line)["base"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for base in range(a, b):
            if base not in done:
                fh.write(json.dumps(run_population(base, spread, n_past)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
