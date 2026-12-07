"""0.6.5 Integrated Stage 6 learner battery: does ASM's engine, with the Stage 6 abilities together (0.6.3's prior from
past systems, 0.6.2's experiment priorities, CAP2's safe passive data, causal memory across restarts), learn new
systems from few records better than its current defaults, on unfamiliar systems and conditions?

Populations are 0.6.3's (`few_examples.system`, a base multi-level world of a .bif network or "lab"). For each arm the
engine (`ASMEngine`) learns 10 earlier systems of the population (1000 passive, 400 design records each), restarting
after each (close and reopen: what it keeps must survive in memory). A new system (related, changed or foreign) is
then learned by a reopened copy of that engine with few records (100 passive, 40 or 80 design records) under 0.6.1's
four conditions (passive data same or shifted; tools perfect or off-target), and scored through the engine's model.
Arms (ASMConfig):
  integrated  causal_multi_prior=True, causal_design_priority='value' (other defaults: memory, safe passive data);
  default     today's defaults;
  no_memory   integrated with causal_memory=False (the restarts lose the earlier systems).
Scores: tv over the clean do-queries and plan regret (CAP1); whether the engine borrowed.
Usage: PYTHONHASHSEED=0 python benchmarks/integrated_battery.py <network.bif | lab> <out.jsonl> --bases=a:b
       --spread=tight|loose [--max-states=N]
"""
import json
import random
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import multilevel_causal as M  # noqa: E402
from asm import ASMConfig, ASMEngine  # noqa: E402
from few_examples import BUDGETS, KINDS, SPREAD, mixed, system  # noqa: E402
from priority_battery import regret  # noqa: E402
from strategy_hardening import CONDITIONS, shifted, tv_of  # noqa: E402

BASE = dict(snapshot_every_events=10 ** 9)
ARMS = {"integrated": ASMConfig(**BASE, causal_multi_prior=True, causal_design_priority="value"),
        "default": ASMConfig(**BASE),
        "no_memory": ASMConfig(**BASE, causal_multi_prior=True, causal_design_priority="value", causal_memory=False)}


class EngineFeed:
    """multilevel_causal.learn's layer interface, through the engine's own methods."""
    def __init__(self, engine):
        self.e = engine

    def observe(self, values):
        self.e.observe_variables(values)

    def next_design(self, variables):
        return self.e.next_causal_design(variables)

    def observe_design(self, randomized, values):
        self.e.observe_design(randomized, values)


def run_population(path: str, base: int, spread_name: str, n_past: int = 10) -> dict:
    spread = SPREAD[spread_name]
    bw = M.lab_world(base) if path == "lab" else M.world(path, base)
    obs = bw["observed"]
    rnd = random.Random(f"integrated:{base}")
    changed_var = rnd.choice(obs)
    worlds = {"related": system(bw, base, 800, spread),
              "changed": mixed(system(bw, base, 801, spread), rnd, 1.0, only={changed_var}),
              "foreign": mixed(bw, random.Random(f"few-foreign:{base}"), 1.0)}
    truths = {k: {(x, a): M.truth(w, {x: a}) for x in obs for a in range(w["k"][x])} for k, w in worlds.items()}
    out = {"base": base, "spread": spread_name, "network": bw["network"], "observed": obs, "kinds": {}}
    with tempfile.TemporaryDirectory(prefix="asm_065_") as td:
        for arm, cfg in ARMS.items():
            db = Path(td) / f"{arm}.db"
            for i in range(n_past):
                e = ASMEngine(db, config=cfg)
                M.learn(system(bw, base, i, spread), base * 1000 + i, layer=EngineFeed(e))
                e.new_causal_system(obs)
                e.close()
            for kind, w in worlds.items():
                for env, rate in CONDITIONS:
                    for rounds in BUDGETS:
                        copy = Path(td) / f"{arm}_case.db"
                        for suffix in ("", "-wal", "-shm"):
                            if Path(str(db) + suffix).exists():
                                shutil.copy(str(db) + suffix, str(copy) + suffix)
                        e = ASMEngine(copy, config=cfg)
                        seed = base * 1000 + 900 + KINDS.index(kind)
                        M.learn(w, seed, tool=M.tools(w, seed, rate), passive_w=shifted(w, seed) if env == "shifted" else None,
                                rounds=rounds, passive_total=100, layer=EngineFeed(e))
                        res = {"tv": tv_of(e.causal, w, truths[kind]), "regret": round(regret(e.causal, w, truths[kind]), 5),
                               "borrowed": bool(e.causal.population is not None and getattr(e.causal.population, "tasks", 0)
                                                and e.causal._borrowing(obs)[0])}
                        out["kinds"].setdefault(kind, {}).setdefault(f"{env},{rate},{20 * rounds}", {})[arm] = res
                        e.close(save_snapshot=False)
                        for suffix in ("", "-wal", "-shm"):
                            Path(str(copy) + suffix).unlink(missing_ok=True)
    return out


def main():
    path, out = sys.argv[1], Path(sys.argv[2])
    arg = lambda k, d=None: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("bases", "0:1").split(":"))
    M.MAX_STATES = int(arg("max-states", "4"))
    spread = arg("spread", "tight")
    done = {json.loads(line)["base"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for base in range(a, b):
            if base not in done:
                fh.write(json.dumps(run_population(path, base, spread)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
