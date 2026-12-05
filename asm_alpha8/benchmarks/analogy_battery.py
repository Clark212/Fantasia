"""0.6.4 Analogical Transfer battery: can ASM carry what it learned about a population of systems to a new system whose
variables have other names, in another order (asm/analogy.py)?

Populations are 0.6.3's (`few_examples.system`: a base multi-level world, tables mixed with random ones by the spread).
ASM learns 10 earlier systems with their own names (full budget). A new system's observed variables are then renamed
(Q0, Q1, ... in a random order) and it is learned with few records (100 passive, 40 or 80 design records), under
0.6.1's four conditions. Kinds: related, changed (one variable redrawn), foreign (every table redrawn).
Arms, on the same data:
  own          no transfer;
  analogy      `transfer_mapping` (behaviour, not names; calibrated refusal) maps the new variables to the known ones;
               the population is renamed through the mapping and lent by 0.6.3's guarded MultiPopulationPrior;
  analogy_b    (0.6.4 b) the same, but the mapping is chosen among the 5 cheapest by how well the new system, renamed
               into the population's names, fits the population's guarded prior;
  true_map     the same with the true mapping (a reference);
  random_map   the same with a random mapping among variables with matching value counts (the guards must refuse).
Scores: tv and plan regret (CAP1) against the new system's truth; the share of variables mapped correctly.
Usage: PYTHONHASHSEED=0 python benchmarks/analogy_battery.py <network.bif | lab> <out.jsonl> --bases=a:b
       --spread=tight|loose [--max-states=N]
"""
import copy
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import multilevel_causal as M  # noqa: E402
from asm.analogy import renamed_layer, transfer_mapping  # noqa: E402
from asm.meta_learning import MultiPopulationPrior  # noqa: E402
from few_examples import BUDGETS, KINDS, SPREAD, mixed, system  # noqa: E402
from priority_battery import regret  # noqa: E402
from strategy_hardening import CONDITIONS, shifted, tv_of  # noqa: E402


def renamed_world(w: dict, names: dict) -> dict:
    """w with its observed variables renamed (names: old -> new); hidden variables keep their names."""
    r = lambda v: names.get(v, v)  # noqa: E731
    out = copy.deepcopy(w)
    out["observed"] = sorted(r(v) for v in w["observed"])
    out["order"] = [r(v) for v in w["order"]]
    out["k"] = {r(v): k for v, k in w["k"].items()}
    out["parents"] = {r(v): [r(p) for p in ps] for v, ps in w["parents"].items()}
    out["cpt"] = {r(v): t for v, t in w["cpt"].items()}
    return out


def run_population(path: str, base: int, spread_name: str, n_past: int = 10) -> dict:
    spread = SPREAD[spread_name]
    bw = M.lab_world(base) if path == "lab" else M.world(path, base)
    obs = bw["observed"]
    past = [M.learn(system(bw, base, i, spread), base * 1000 + i, passive_fusion="safe") for i in range(n_past)]
    base_prior = MultiPopulationPrior(passive_guard=True)  # 0.6.4 b: the population in its own names, for ranking
    for lay in past:
        base_prior.record(lay, obs)
    rnd = random.Random(f"analogy:{base}")
    new_names = [f"Q{i}" for i in range(len(obs))]
    rnd.shuffle(new_names)
    names = dict(zip(obs, new_names))  # old -> new
    truth_map = {n: o for o, n in names.items()}  # new -> old
    changed_var = rnd.choice(obs)
    worlds = {"related": system(bw, base, 800, spread),
              "changed": mixed(system(bw, base, 801, spread), rnd, 1.0, only={changed_var}),
              "foreign": mixed(bw, random.Random(f"few-foreign:{base}"), 1.0)}
    priors: dict = {}

    def prior_for(mapping: dict) -> MultiPopulationPrior:
        key = tuple(sorted(mapping.items()))
        if key not in priors:
            inverse = {o: n for n, o in mapping.items()}
            p = MultiPopulationPrior(passive_guard=True)
            for lay in past:
                p.record(renamed_layer(lay, inverse), sorted(mapping))
            priors[key] = p
        return priors[key]
    out = {"base": base, "spread": spread_name, "network": bw["network"], "observed": obs, "kinds": {}}
    for kind, w0 in worlds.items():
        w = renamed_world(w0, names)
        nobs = w["observed"]
        true = {(x, a): M.truth(w, {x: a}) for x in nobs for a in range(w["k"][x])}
        res = {}
        for env, rate in CONDITIONS:
            for rounds in BUDGETS:
                seed = base * 1000 + 900 + KINDS.index(kind)
                layer = M.learn(w, seed, tool=M.tools(w, seed, rate), passive_w=shifted(w, seed) if env == "shifted" else None,
                                rounds=rounds, passive_total=100, passive_fusion="safe")
                est, info = transfer_mapping(layer, nobs, past, obs, seed=seed + rounds)
                est_b, info_b = transfer_mapping(layer, nobs, past, obs, seed=seed + rounds, prior=base_prior)
                pool = [o for o in obs]
                rmap = None
                for _ in range(50):  # a random mapping that respects value counts
                    random.Random(f"rmap:{base}:{kind}:{env}:{rate}:{rounds}:{_}").shuffle(pool)
                    cand = dict(zip(nobs, pool))
                    if all(w["k"][t] <= bw["k"][s] for t, s in cand.items()):
                        rmap = cand
                        break
                arms = {}
                for arm, mapping in (("own", None), ("analogy", est), ("analogy_b", est_b), ("true_map", truth_map),
                                     ("random_map", rmap)):
                    layer.population, layer._fits, layer._graphs = (prior_for(mapping) if mapping else None), {}, {}
                    arms[arm] = {"tv": tv_of(layer, w, true), "regret": round(regret(layer, w, true), 5)}
                    if arm == "analogy":
                        arms[arm].update(transferred=est is not None, **info)
                    if arm == "analogy_b":
                        arms[arm].update(transferred=est_b is not None, **info_b)
                    if mapping:
                        arms[arm]["correct"] = round(sum(mapping[t] == truth_map[t] for t in nobs) / len(nobs), 3)
                        arms[arm]["borrowed"] = layer._borrowing(nobs)[0]
                res[f"{env},{rate},{20 * rounds}"] = arms
        out["kinds"][kind] = res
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
