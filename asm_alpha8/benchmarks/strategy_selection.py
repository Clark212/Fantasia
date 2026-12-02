"""0.6.1 Learning Strategy Selection battery: does ASM choose well among its ways of learning a new causal system?

Populations, systems, budgets and the three kinds of new system (related, changed, foreign) are 0.6.0's
(`meta_learning.py`; lab worlds, or expert-network worlds with ASM_EXPERT_NETWORK). The strategies:
  own     no prior;  single  0.5.6 transfer from the last earlier system;
  pooled  complete pooling;  meta  0.6.0's population prior (guards, passive bias).
ASM learns the population's 20 earlier systems (1000 passive, 400 design records each). From the 13th on, before it
records a system, it gains experience from it: for every budget it learns that system again with the small budget
and scores each strategy against ASM's own full-budget model of that system (no truth), storing (features, losses) in
a `StrategySelector` (asm/strategy.py). The new systems are then learned with each budget, and arms are scored by the
true intervention-query error (mae_single, as 0.5.5/0.6.0):
  own, single, pooled, meta         each strategy always;
  select                            learned + self-check (`StrategySelector.choose` with `holdout_losses`);
  learned_only                      the learned choice without the self-check;
  check_only                        the strategy with the lowest held-back loss, no experience;
  oracle                            the best strategy in hindsight (truth; a reference, not ASM).
Usage: python benchmarks/strategy_selection.py <out.jsonl> --populations=a:b --spread=tight|loose
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm.meta_learning import PopulationPrior  # noqa: E402
from asm.strategy import StrategySelector, holdout_losses, task_features  # noqa: E402
from causal_world_model import truth_do  # noqa: E402
from meta_learning import BUDGETS, KINDS, SPREAD, Pooled, changed, foreign_base, learn, system  # noqa: E402

NAMES = ["own", "single", "pooled", "meta"]


def strategies(last, pooled, meta) -> dict:
    def use(prior=None, population=None):
        def configure(layer):
            layer.prior, layer.population, layer._fits, layer._graphs = prior, population, {}, {}
        return configure
    return {"own": use(), "single": use(prior=last), "pooled": use(population=pooled), "meta": use(population=meta)}


def experience_losses(small, full, obs, strats) -> dict:
    """Each strategy's mean distance, over every single-variable intervention query, from ASM's own full-budget model
    of the same system (no truth): what the strategy would have got right with the small budget."""
    queries = [({x: xv}, y) for x in obs for y in obs if x != y for xv in (0, 1)]
    ref = [full.simulate_do(s, y, obs) for s, y in queries]
    out = {}
    for name, configure in strats.items():
        configure(small)
        out[name] = sum(abs(small.simulate_do(s, y, obs) - r) for (s, y), r in zip(queries, ref)) / len(queries)
    return out


def run_population(base: int, spread_name: str, n_past: int = 20, start: int = 12) -> dict:
    spread, meta, pooled, sel, last = SPREAD[spread_name], PopulationPrior(bias_prior=True), Pooled(), StrategySelector(), None
    for i in range(n_past):
        w = system(base, i, spread)
        full = learn(w, base * 1000 + i, 1000, 400)
        if i >= start:  # experience: this system at small budgets, scored against its own full records
            for j, (n_p, n_d) in enumerate(BUDGETS):
                small = learn(w, base * 1000 + 500 + i * 10 + j, n_p, n_d)
                strats = strategies(last, pooled, meta)
                feats = task_features(small, w["observed"], meta)
                sel.record(feats, experience_losses(small, full, w["observed"], strats))
        meta.record(full, w["observed"])
        pooled.record(full, w["observed"])
        last = full
    fb = foreign_base(base)
    cw, _ = changed(base, 900, spread)
    new = {"related": system(base, 800, spread), "changed": cw, "foreign": system(fb, 800, spread)}
    if "cpt" in new["related"]:
        from expert_worlds import scrambled
        new["foreign"] = scrambled(system(base, 801, spread), random.Random(f"foreign:{base}"))
    out = {"base": base, "spread": spread_name, "experience": len(sel.memory), "kinds": {}}
    for kind, w in new.items():
        obs = w["observed"]
        queries = [({x: xv}, y) for x in obs for y in obs if x != y for xv in (0, 1)]
        true_q = [truth_do(w, s, y) for s, y in queries]
        res = {}
        for n_p, n_d in BUDGETS:
            layer = learn(w, base * 1000 + 800 + KINDS.index(kind), n_p, n_d)
            strats = strategies(last, pooled, meta)
            mae = {}
            for name, configure in strats.items():
                configure(layer)
                mae[name] = round(sum(abs(layer.simulate_do(s, y, obs) - t) for (s, y), t in zip(queries, true_q)) / len(queries), 5)
            feats = task_features(layer, obs, meta)
            check = holdout_losses(layer, obs, strats, seed=base)
            chosen, info = sel.choose(feats, NAMES, check)
            learned = info["learned"]
            check_best = min(NAMES, key=lambda n: (sum(check[n]) / max(1, len(check[n])), NAMES.index(n)))
            res[f"{n_p},{n_d}"] = {**mae, "select": mae[chosen], "learned_only": mae[learned], "check_only": mae[check_best],
                                   "oracle": min(mae.values()), "chosen": chosen, "learned": learned, "check_best": check_best,
                                   "overridden": info["overridden"], "held_back": len(check["own"])}
        out["kinds"][kind] = res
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
