"""0.6.3 Learning From Few Examples battery: does a prior learned from earlier related systems let ASM learn a new
multi-level system from few records (`asm/meta_learning.py` MultiPopulationPrior)?

A population is a base world (CAP1's multi-level worlds: a .bif network, or "lab"); its systems mix every table row with a
random distribution by the weight `spread` (tight .15, loose .4). ASM learns 10 earlier systems with the full
budget (1000 passive, 400 design records; 'safe' passive fusion) and records them. A new system is then learned with
few records: 100 passive and 40 or 80 design records. Kinds of new system:
  related   another system of the population;
  changed   one observed variable's tables redrawn (that knowledge is now wrong);
  foreign   every table redrawn (the population's knowledge is harmful).
Each under 0.6.1's four conditions (passive data same or shifted; tools perfect or off-target).
Arms, on the same data: own (no prior), meta (the prior with its guards, the passive guard on), pooled (the prior
without guards).
Scores: tv over the clean do-queries and plan regret (CAP1), against the new system's truth.
Usage: PYTHONHASHSEED=0 python benchmarks/few_examples.py <network.bif | lab> <out.jsonl> --bases=a:b --spread=tight|loose
       [--max-states=N]
"""
import copy
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import multilevel_causal as M  # noqa: E402
from asm.causal_layer import CausalLayer  # noqa: E402
from asm.meta_learning import MultiPopulationPrior  # noqa: E402
from priority_battery import regret  # noqa: E402
from strategy_hardening import CONDITIONS, shifted, tv_of  # noqa: E402

SPREAD = {"tight": 0.15, "loose": 0.4}
BUDGETS = (2, 4)  # rounds of 20 design records: 40 and 80
KINDS = ("related", "changed", "foreign")


def mixed(w: dict, rnd, s: float, only=None) -> dict:
    out = copy.deepcopy(w)
    for v, table in out["cpt"].items():
        if only is None or v in only:
            for key, probs in table.items():
                g = [rnd.gammavariate(1.0, 1.0) + 1e-9 for _ in probs]
                table[key] = [(1 - s) * p + s * x / sum(g) for p, x in zip(probs, g)]
    return out


def system(base_w: dict, base: int, i: int, spread: float) -> dict:
    return mixed(base_w, random.Random(f"few:{base}:{i}"), spread)


def run_population(path: str, base: int, spread_name: str, n_past: int = 10) -> dict:
    spread = SPREAD[spread_name]
    bw = M.lab_world(base) if path == "lab" else M.world(path, base)
    obs = bw["observed"]
    meta, pooled = MultiPopulationPrior(passive_guard=True), MultiPopulationPrior(guards=False)
    for i in range(n_past):
        w = system(bw, base, i, spread)
        layer = M.learn(w, base * 1000 + i, passive_fusion="safe")
        meta.record(layer, obs)
        pooled.record(layer, obs)
    rnd = random.Random(f"few-new:{base}")
    changed_var = rnd.choice(obs)
    new = {"related": system(bw, base, 800, spread),
           "changed": mixed(system(bw, base, 801, spread), rnd, 1.0, only={changed_var}),
           "foreign": mixed(bw, random.Random(f"few-foreign:{base}"), 1.0)}
    out = {"base": base, "spread": spread_name, "network": bw["network"], "observed": obs, "changed_variable": changed_var,
           "kinds": {}}
    for kind, w in new.items():
        true = {(x, a): M.truth(w, {x: a}) for x in obs for a in range(w["k"][x])}
        res = {}
        for env, rate in CONDITIONS:
            for rounds in BUDGETS:
                seed = base * 1000 + 900 + KINDS.index(kind)
                layer = M.learn(w, seed, tool=M.tools(w, seed, rate), passive_w=shifted(w, seed) if env == "shifted" else None,
                                rounds=rounds, passive_total=100, passive_fusion="safe")
                arms = {}
                for arm, prior in (("own", None), ("meta", meta), ("pooled", pooled)):
                    layer.population, layer._fits, layer._graphs = prior, {}, {}
                    arms[arm] = {"tv": tv_of(layer, w, true), "regret": round(regret(layer, w, true), 5)}
                    if arm == "meta":
                        arms[arm]["borrowed"] = layer._borrowing(obs)[0]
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
