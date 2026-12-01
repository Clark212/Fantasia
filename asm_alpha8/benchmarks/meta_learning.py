"""0.6.0 Meta-Learning Foundation battery: does ASM learn a new system faster from a prior it learned on related ones?

A population is a base world from 0.5.0's generator (`causal_foundation.world`). Its systems share the variables, the
hidden causes and the graph; every causal weight and bias of a system is the base value plus normal noise with
standard deviation `spread` (tight .3, loose 1.0), so mechanisms vary from system to system.
ASM first learns `n_past` (20) systems of the population with the standard budget (1000 passive, 400 design records,
the Stage 5 stack: balanced designs, stratified and interaction tests, fused mechanisms) and records each into a
`PopulationPrior`. It then learns a new system with a small or a large budget. Three kinds of new system:
  related   another system of the population;
  changed   a system of the population with one variable's mechanism redrawn from the generator;
  foreign   a system of another population with the same variable names.
The same data are scored under each arm:
  own             no prior (ASM as before);
  single          0.5.6's transfer from the most recent earlier system;
  pooled          complete pooling: the population's mean as if every system were the same (no spread, no guard);
  meta            the learned population prior: random-effects mechanisms, consensus graph, guards, and (0.6.0 b)
                  each variable's passive-data bias learned from the earlier systems;
  meta_unguarded  the same prior without its guards;
  meta_g60        G60's prior (0.6.0's first attempt): without the learned passive bias.
Scores: mae_single (0.5.5's intervention queries through the learned world model, every ordered pair and both
values); mech_error (|learned - true P(v=1 | do(true observed parents))| over every cell, as 0.5.4); the learned graph
against the true observed edges (F1, false claims).
Usage: python benchmarks/meta_learning.py <out.jsonl> --populations=a:b --spread=tight|loose [--budgets=p,d;p,d] [--alpha=A]
(--alpha: the guards' level, .01 by default; for development only)
"""
import itertools
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm.causal_layer import CausalLayer  # noqa: E402
from asm.meta_learning import PopulationPrior, rate  # noqa: E402
from causal_counterfactual import TrueModel  # noqa: E402
from causal_discovery import sample  # noqa: E402
from causal_foundation import world  # noqa: E402
from causal_world_model import truth_do  # noqa: E402

SPREAD = {"tight": 0.3, "loose": 1.0}
BUDGETS = ((100, 40), (200, 80), (400, 160), (1000, 400))  # (passive, design) records of the new system
KINDS = ("related", "changed", "foreign")


def system(base: int, i: int, spread: float) -> dict:
    w, rnd = world(base), random.Random(f"system:{base}:{i}")
    if "cpt" in w:  # an expert-network world: logit noise on every CPT entry
        from expert_worlds import perturbed
        return perturbed(w, rnd, spread)
    w["parents"] = {v: {p: round(wt + rnd.gauss(0, spread), 3) for p, wt in ps.items()} for v, ps in w["parents"].items()}
    w["bias"] = {v: round(b + rnd.gauss(0, spread), 3) for v, b in w["bias"].items()}
    return w


def changed(base: int, i: int, spread: float) -> tuple[dict, str]:
    """A system of the population with one observed variable's mechanism redrawn (it keeps its parents; any variable when none has a parent)."""
    w, rnd = system(base, i, spread), random.Random(f"changed:{base}:{i}")
    if "cpt" in w:
        from expert_worlds import redrawn
        return redrawn(w, rnd)
    v = rnd.choice(sorted(v for v in w["observed"] if w["parents"][v]) or w["observed"])
    w["parents"][v] = {p: round(rnd.choice([-1, 1]) * rnd.uniform(1.0, 2.5), 3) for p in w["parents"][v]}
    w["bias"][v] = round(rnd.uniform(-0.5, 0.5), 3)
    return w, v


def foreign_base(base: int) -> int:
    """The next base world after `base` with the same observed variables."""
    w = world(base)
    if "cpt" in w:  # expert worlds use a scrambled related system instead (run_population)
        return base
    names = w["observed"]
    return next(s for s in range(base + 1, base + 1000) if world(s)["observed"] == names)


def learn(w: dict, seed: int, n_passive: int, n_design: int) -> CausalLayer:
    obs, rounds = w["observed"], max(1, n_design // 20)
    rnd, coin = random.Random(seed * 7919 + 1), random.Random(seed * 7919 + 3)
    layer = CausalLayer(controlled=True, interactions=True, mechanism_model="fused")
    for _ in range(rounds):
        for _ in range(n_passive // rounds):
            layer.observe(sample(w, rnd))
        targets, randomized = layer.next_design(obs)
        for setting in CausalLayer.assignments(randomized, 20, coin):
            rec = sample(w, rnd, setting)
            layer.observe_design(setting, {t: rec[t] for t in targets})
    return layer


class Unguarded(PopulationPrior):
    def misfit(self, layer, variables):
        return 1.0, {v: 1.0 for v in variables}


class Pooled(Unguarded):
    """Complete pooling: one mechanism for all systems (no between-system variance)."""
    def cell(self, v, parents, cfg):
        key = ("cells", v, tuple(parents))
        if key not in self._cache:
            self._cache[key] = [layer._cells(layer._rows(v), parents) for layer in self.layers]
        n = sum(c[0] for cells in self._cache[key] if (c := cells.get(cfg)))
        k = sum(c[1] for cells in self._cache[key] if (c := cells.get(cfg)))
        return (rate(k, n)[0], 0.0, rate(k, n)[1]) if n else None


def run_population(base: int, spread_name: str, n_past: int = 20, budgets=BUDGETS, alpha: float = 0.01) -> dict:
    spread = SPREAD[spread_name]
    priors = {"meta": PopulationPrior(alpha, bias_prior=True), "meta_unguarded": Unguarded(bias_prior=True), "pooled": Pooled(),
              "meta_g60": PopulationPrior(alpha)}
    last = None
    for i in range(n_past):
        w = system(base, i, spread)
        last = learn(w, base * 1000 + i, 1000, 400)
        for p in priors.values():
            p.record(last, w["observed"])
    fb = foreign_base(base)
    cw, changed_var = changed(base, 900, spread)
    new = {"related": system(base, 800, spread), "changed": cw, "foreign": system(fb, 800, spread)}
    if "cpt" in new["related"]:  # expert worlds: the foreign system is a related one with its variables' names scrambled
        from expert_worlds import scrambled
        new["foreign"] = scrambled(system(base, 801, spread), random.Random(f"foreign:{base}"))
    out = {"base": base, "spread": spread_name, "foreign_base": fb, "changed_variable": changed_var, "kinds": {}}
    for kind, w in new.items():
        obs, tm = w["observed"], TrueModel(w)
        true_edges = {(p, v) for v in obs for p in w["parents"][v] if p in obs}
        cases = [(v, sorted(p for p in w["parents"][v] if p in obs)) for v in obs]
        cells = [(v, ps, dict(zip(ps, bits))) for v, ps in cases for bits in itertools.product((0, 1), repeat=len(ps))]
        true_cells = [tm.mechanism(v, ps, cfg) for v, ps, cfg in cells]
        queries = [({x: xv}, y) for x in obs for y in obs if x != y for xv in (0, 1)]
        true_q = [truth_do(w, s, y) for s, y in queries]
        res = {}
        for n_passive, n_design in budgets:
            layer, arms = learn(w, base * 1000 + 800 + KINDS.index(kind), n_passive, n_design), {}
            for arm in ("own", "single", "pooled", "meta", "meta_unguarded", "meta_g60"):
                layer.prior = last if arm == "single" else None
                layer.population = priors.get(arm)
                layer._fits, layer._graphs = {}, {}
                edges = set(layer.causal_graph(obs))
                tp = len(edges & true_edges)
                me = [abs(layer.mechanism(v, ps, cfg) - t) for (v, ps, cfg), t in zip(cells, true_cells)]
                q = [abs(layer.simulate_do(s, y, obs) - t) for (s, y), t in zip(queries, true_q)]
                arms[arm] = {"mae_single": round(sum(q) / len(q), 5), "mech_error": round(sum(me) / len(me), 5) if me else None,
                             "f1": round(2 * tp / (len(edges) + len(true_edges)), 4) if edges or true_edges else None,
                             "false_claims": len(edges) - tp}
                if arm == "meta":
                    belongs, keep = layer._borrowing(sorted(obs))
                    arms[arm].update(borrowed=belongs, kept_own=sorted(keep))
            res[f"{n_passive},{n_design}"] = arms
        out["kinds"][kind] = res
    return out


def main():
    out = Path(sys.argv[1])
    arg = lambda k, d: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("populations", "0:1").split(":"))
    spread = arg("spread", "tight")
    budgets = tuple(tuple(int(x) for x in s.split(",")) for s in arg("budgets", ";".join(f"{p},{d}" for p, d in BUDGETS)).split(";"))
    done = {json.loads(line)["base"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for base in range(a, b):
            if base not in done:
                fh.write(json.dumps(run_population(base, spread, budgets=budgets, alpha=float(arg("alpha", "0.01")))) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
