"""0.6.6 Knowledge Consolidation battery, Track 2 (across systems): earlier systems come from two families that
contradict each other, and possibly a corrupted system. Does consolidating them into groups (`asm/meta_learning.py`
ConsolidatedPrior) help a new system more than 0.6.3's one prior over everything, without harming foreign systems?

A population is a base world (CAP1's multi-level worlds: a .bif network, or "lab"). Family A is its systems (0.6.3's
`system`, spread s); family B the same around a copy with every table redrawn. Earlier systems, full budget (1000
passive, 400 design records): `n_a` from A and `n_b` from B, interleaved; with --corrupt, one more A system whose
records were learned in a world with every table redrawn but recorded as A (incorrect knowledge).
New systems, with few records (100 passive; 40 or 80 design), under 0.6.1's four conditions:
  related_a, related_b   another system of A or of B;
  changed                an A system with one variable's tables redrawn;
  foreign                every table redrawn.
Arms, on the same data: own (no prior), single (0.6.3's MultiPopulationPrior over all earlier systems, passive guard),
consolidated (ConsolidatedPrior), family (a MultiPopulationPrior over the new system's own family only: a reference
that knows the families, not a method).
Scores: tv over the clean do-queries and plan regret (CAP1). Also the groups found (as family labels).
Usage: PYTHONHASHSEED=0 python benchmarks/consolidation_battery.py <network.bif | lab> <out.jsonl> --bases=a:b
       [--spread=tight|loose] [--n-a=5] [--n-b=5] [--corrupt] [--max-states=N]
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import multilevel_causal as M  # noqa: E402
from asm.meta_learning import ConsolidatedPrior, MultiPopulationPrior  # noqa: E402
from few_examples import BUDGETS, SPREAD, mixed  # noqa: E402
from priority_battery import regret  # noqa: E402
from strategy_hardening import CONDITIONS, shifted, tv_of  # noqa: E402

KINDS = ("related_a", "related_b", "changed", "foreign")


def run_population(path: str, base: int, spread_name: str, n_a: int, n_b: int, corrupt: bool) -> dict:
    s = SPREAD[spread_name]
    wa = M.lab_world(base) if path == "lab" else M.world(path, base)
    wb = mixed(wa, random.Random(f"cons-b:{base}"), 1.0)
    obs = wa["observed"]
    single, cons = MultiPopulationPrior(passive_guard=True), ConsolidatedPrior()
    fam = {"a": MultiPopulationPrior(passive_guard=True), "b": MultiPopulationPrior(passive_guard=True)}
    order = [("a", i) for i in range(n_a)] + [("b", i) for i in range(n_b)]
    random.Random(f"cons-order:{base}").shuffle(order)
    if corrupt:
        order.insert(len(order) // 2, ("x", 0))
    for f, i in order:
        src = {"a": wa, "b": wb, "x": mixed(wa, random.Random(f"cons-x:{base}"), 1.0)}[f]
        w = mixed(src, random.Random(f"cons:{base}:{f}:{i}"), s)
        layer = M.learn(w, base * 1000 + 100 * "abx".index(f) + i, passive_fusion="safe")
        single.record(layer, obs)
        cons.record(layer, obs, system_id=f"{f}{i}")
        fam["a" if f == "x" else f].record(layer, obs)  # (the corrupted system claims to be A)
    rnd = random.Random(f"cons-new:{base}")
    changed_var = rnd.choice(obs)
    new = {"related_a": mixed(wa, random.Random(f"cons-new:{base}:a"), s),
           "related_b": mixed(wb, random.Random(f"cons-new:{base}:b"), s),
           "changed": mixed(mixed(wa, random.Random(f"cons-new:{base}:c"), s), rnd, 1.0, only={changed_var}),
           "foreign": mixed(wa, random.Random(f"cons-foreign:{base}"), 1.0)}
    out = {"base": base, "spread": spread_name, "network": wa["network"], "observed": obs, "order": order,
           "groups": cons.groups(), "kinds": {}}
    for kind, w in new.items():
        true = {(x, a): M.truth(w, {x: a}) for x in obs for a in range(w["k"][x])}
        own_family = fam["b" if kind == "related_b" else "a"]
        res = {}
        for env, rate in CONDITIONS:
            for rounds in BUDGETS:
                seed = base * 1000 + 900 + KINDS.index(kind)
                layer = M.learn(w, seed, tool=M.tools(w, seed, rate), passive_w=shifted(w, seed) if env == "shifted" else None,
                                rounds=rounds, passive_total=100, passive_fusion="safe")
                arms = {}
                for arm, prior in (("own", None), ("single", single), ("consolidated", cons), ("family", own_family)):
                    layer.population, layer._fits, layer._graphs = prior, {}, {}
                    arms[arm] = {"tv": tv_of(layer, w, true), "regret": round(regret(layer, w, true), 5)}
                    if prior is not None:
                        arms[arm]["borrowed"] = layer._borrowing(obs)[0]
                    if arm == "consolidated" and cons._active is not None:
                        arms[arm]["group"] = next(ids for ids, g in cons._groups if g is cons._active)
                res[f"{env},{rate},{20 * rounds}"] = arms
        out["kinds"][kind] = res
    return out


def main():
    path, out = sys.argv[1], Path(sys.argv[2])
    arg = lambda k, d=None: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("bases", "0:1").split(":"))
    M.MAX_STATES = int(arg("max-states", "4"))
    done = {json.loads(line)["base"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for base in range(a, b):
            if base not in done:
                rec = run_population(path, base, arg("spread", "tight"), int(arg("n-a", "5")), int(arg("n-b", "5")),
                                     "--corrupt" in sys.argv)
                fh.write(json.dumps(rec) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
