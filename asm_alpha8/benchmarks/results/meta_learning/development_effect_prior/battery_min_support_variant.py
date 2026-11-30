"""0.6.0 Meta-Learning Foundation battery: does a prior learned from earlier tasks make a new task's learning better?

Families of causal worlds, all built on 0.5.0's generator (`causal_foundation.world`):
  standard  the generator as it is;
  sharp     every causal weight doubled (strong effects);
  soft      every causal weight times 0.4 (weak effects);
  rare      every observed variable's bias lowered by 2 (rare events).
Learning a task: the Stage 5 stack (0.5.3's balanced designs and stratified tests, 0.5.7's interaction tests, 0.5.4's
fused mechanisms), in rounds of passive records followed by 20 design records.
Per family, ASM first learns `n_past` earlier tasks with the standard budget (1000 passive, 400 design records) and
records each (its own contrasts) into an `EffectPrior`. A new task of the family is then learned with a small or a
large budget, and the same data are scored under each arm:
  flat                no learned prior (ASM as before: Bonferroni tests);
  meta                the prior learned from the same family's earlier tasks, with the Bayes-factor guard;
  meta_unguarded      the same prior, always used;
  mismatch            the prior learned from another family (MISMATCH), with the guard;
  mismatch_unguarded  that prior, always used;
  oracle_prior        the family's true distribution of design-effect magnitudes (300 other worlds; unstratified,
                      so approximate), always used.
Scores: the learned graph against the true observed direct edges (precision, recall, F1, false claims);
mech_error (|learned - true P(v=1 | do(true observed parents))| over every cell, as 0.5.4); mae_single (0.5.5's
intervention queries through the learned world model: every ordered pair, both values).
Usage: python benchmarks/meta_learning.py <out.jsonl> --tasks=a:b --family=F [--past=a:b] [--budgets=p,d;p,d]
"""
import itertools
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, "/home/user/Fantasia/asm_alpha8")
sys.path.insert(0, "/home/user/Fantasia/asm_alpha8/benchmarks")
import os
MS = int(os.environ.get("MS", "20"))
from asm.causal_layer import CausalLayer  # noqa: E402
from asm.meta_learning import GRID, EffectPrior  # noqa: E402
from causal_counterfactual import TrueModel  # noqa: E402
from causal_discovery import sample  # noqa: E402
from causal_foundation import world  # noqa: E402
from causal_world_model import truth_do  # noqa: E402

FAMILIES = ("standard", "sharp", "soft", "rare")
MISMATCH = {"standard": "soft", "sharp": "soft", "soft": "sharp", "rare": "sharp"}
BUDGETS = ((100, 40), (200, 80), (1000, 400))  # (passive, design) records of the new task


def family_world(seed: int, family: str) -> dict:
    w = world(seed)
    scale = {"sharp": 2.0, "soft": 0.4}.get(family, 1.0)
    w["parents"] = {v: {p: round(wt * scale, 3) for p, wt in ps.items()} for v, ps in w["parents"].items()}
    if family == "rare":
        w["bias"] = {v: round(b - 2.0, 3) if v in w["observed"] else b for v, b in w["bias"].items()}
    return w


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


def learned_prior(family: str, past: range) -> EffectPrior:
    prior = EffectPrior()
    for seed in past:
        w = family_world(seed, family)
        prior.record(learn(w, seed, 1000, 400), w["observed"])
    return prior


class Trusted(EffectPrior):
    """A prior used without the guard."""
    def log_bayes_factor(self, stats):
        return 1.0


def trusted(prior: EffectPrior) -> Trusted:
    t = Trusted(prior.q)
    t.stats, t.tasks, t.weights = prior.stats, prior.tasks, prior.weights
    return t


def oracle_prior(family: str, seeds: range = range(900000, 900300)) -> Trusted:
    """The family's true design-effect magnitudes of every ordered pair: a parent's effect averaged over the other
    parents set at random (0 for every other pair), binned on the grid."""
    counts = [1e-6] * len(GRID)
    for seed in seeds:
        w = family_world(seed, family)
        tm, obs = TrueModel(w), w["observed"]
        for y in obs:
            ps = sorted(p for p in w["parents"][y] if p in obs)
            for x in obs:
                if x == y:
                    continue
                d = 0.0
                if x in ps:
                    rest = [p for p in ps if p != x]
                    for bits in itertools.product((0, 1), repeat=len(rest)):
                        cfg = dict(zip(rest, bits))
                        d += tm.mechanism(y, ps, {**cfg, x: 1}) - tm.mechanism(y, ps, {**cfg, x: 0})
                    d = abs(d) / 2 ** len(rest)
                counts[min(len(GRID) - 1, round(d * 20))] += 1
    prior = Trusted()
    prior.weights, prior.tasks = [c / sum(counts) for c in counts], 1
    return prior


def run_task(seed: int, family: str, priors: dict, budgets=BUDGETS) -> dict:
    w = family_world(seed, family)
    obs, tm = w["observed"], TrueModel(w)
    true_edges = {(p, v) for v in obs for p in w["parents"][v] if p in obs}
    cases = [(v, sorted(p for p in w["parents"][v] if p in obs)) for v in obs]
    cells = [(v, ps, dict(zip(ps, bits))) for v, ps in cases for bits in itertools.product((0, 1), repeat=len(ps))]
    true_cells = [tm.mechanism(v, ps, cfg) for v, ps, cfg in cells]
    queries = [({x: xv}, y) for x in obs for y in obs if x != y for xv in (0, 1)]
    true_q = [truth_do(w, s, y) for s, y in queries]
    arms = {"flat": None, "meta": priors["same"], "meta_unguarded": trusted(priors["same"]),
            "mismatch": priors["other"], "mismatch_unguarded": trusted(priors["other"]), "oracle_prior": priors["oracle"]}
    out = {}
    for n_passive, n_design in budgets:
        layer = learn(w, seed, n_passive, n_design)
        res = {}
        for arm, prior in arms.items():
            layer.effect_prior, layer._fits, layer._graphs = prior, {}, {}
            layer.min_support = 20 if prior is None else MS
            edges = set(layer.causal_graph(obs))
            tp = len(edges & true_edges)
            me = [abs(layer.mechanism(v, ps, cfg) - t) for (v, ps, cfg), t in zip(cells, true_cells)]
            q = [abs(layer.simulate_do(s, y, obs) - t) for (s, y), t in zip(queries, true_q)]
            res[arm] = {"edges": len(edges), "true_positive": tp, "false_claims": len(edges) - tp,
                        "precision": round(tp / len(edges), 4) if edges else None, "recall": round(tp / len(true_edges), 4) if true_edges else None,
                        "f1": round(2 * tp / (len(edges) + len(true_edges)), 4) if edges or true_edges else None,
                        "mech_error": round(sum(me) / len(me), 5) if me else None, "mae_single": round(sum(q) / len(q), 5),
                        "used_prior": bool(prior is not None and layer._meta_trusted())}
        out[f"{n_passive},{n_design}"] = res
    return {"seed": seed, "family": family, "n_true_edges": len(true_edges), "budgets": out}


def main():
    out = Path(sys.argv[1])
    arg = lambda k, d: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("tasks", "0:1").split(":"))
    family = arg("family", "standard")
    pa, pb = (int(x) for x in arg("past", "50000:50020").split(":"))
    budgets = tuple(tuple(int(x) for x in s.split(",")) for s in arg("budgets", ";".join(f"{p},{d}" for p, d in BUDGETS)).split(";"))
    done = {json.loads(line)["seed"] for line in out.open()} if out.exists() else set()
    if all(s in done for s in range(a, b)):
        return
    other = MISMATCH[family]
    priors = {"same": learned_prior(family, range(pa, pb)), "other": learned_prior(other, range(pa + 10000, pb + 10000)),
              "oracle": oracle_prior(family)}
    with out.open("a") as fh:
        for seed in range(a, b):
            if seed not in done:
                fh.write(json.dumps(run_task(seed, family, priors, budgets)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
