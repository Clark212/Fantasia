"""0.5.4 Intervention Learning battery: how well does ASM learn causal mechanisms from its interventions?

Two world families, each built on 0.5.0's generator:
  additive     the generator as it is: each variable a logistic function of its parents' signs;
  interaction  the same networks, plus one interaction term w * s_a * s_b (w = +-U(1.5, 3)) between two observed parents
               for every variable with at least two (a parent's effect then depends on another parent's value).
Per world: 1000 passive records and 400 samples of 0.5.3's controlled designs (balanced, stratified tests). The same
data then feed four mechanism models (`CausalLayer.mechanism_model`): table (0.5.2-0.5.3's), logistic, select
(cross-validated choice per variable), fused (passive records pooled in where the interventions show no confounding). Scores per world:
  mech_error   mean |learned P(v=1 | do(parents=c)) - true P(v=1 | do(observed parents=c))| over every observed v with an
               observed parent and every configuration c of its true observed parents (learning error alone); also
               over the confounded ones (a hidden parent of v is an ancestor of one of v's observed parents), where
               the passive P(v | parents) is biased;
  cf_mae       0.5.2's counterfactual error on 50 fresh units with the learned graph (all queries; changing queries).
Usage: python benchmarks/causal_intervention_learning.py <out.jsonl> --worlds=a:b --family=additive|interaction
"""
import itertools
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm.causal_layer import CausalLayer  # noqa: E402
from causal_counterfactual import TrueModel, cf_truth  # noqa: E402
from causal_discovery import sample  # noqa: E402
from causal_foundation import world  # noqa: E402

MODELS = ("table", "logistic", "select", "fused")


def make_world(seed: int, family: str) -> dict:
    w = world(seed)
    if family == "interaction":
        rnd, w["interactions"] = random.Random(f"interaction:{seed}"), {}
        for v in w["order"]:
            obs_parents = sorted(p for p in w["parents"][v] if p in w["observed"])
            if len(obs_parents) >= 2:
                a, b = rnd.sample(obs_parents, 2)
                w["interactions"][v] = [[a, b, round(rnd.choice([-1, 1]) * rnd.uniform(1.5, 3.0), 3)]]
    return w


def run_world(seed: int, family: str, n_units: int = 50, n_passive: int = 1000, budget: int = 400, round_size: int = 20) -> dict:
    w = make_world(seed, family)
    obs = w["observed"]
    rnd, coin, layer = random.Random(seed * 7919 + 1), random.Random(seed * 7919 + 3), CausalLayer(controlled=True)
    for _ in range(n_passive):
        layer.observe(sample(w, rnd))
    for _ in range(budget // round_size):  # 0.5.3's controlled designs
        targets, randomized = layer.next_design(obs)
        for setting in CausalLayer.assignments(randomized, round_size, coin):
            rec = sample(w, rnd, setting)
            layer.observe_design(setting, {t: rec[t] for t in targets})
    truth_model, q = TrueModel(w), random.Random(seed * 7919 + 5)
    queries = []
    for _ in range(n_units):
        unit = sample(w, q)
        x, y = q.sample(obs, 2)
        queries.append((unit, x, 1 - unit[x], y, cf_truth(w, unit, x, 1 - unit[x], y)))
    mech_cases = [(v, sorted(p for p in w["parents"][v] if p in obs)) for v in obs]
    mech_cases = [(v, ps) for v, ps in mech_cases if ps]

    def ancestors(v):
        out, stack = set(), list(w["parents"].get(v, {}))
        while stack:
            a = stack.pop()
            if a not in out:
                out.add(a)
                stack += list(w["parents"].get(a, {}))
        return out
    confounded = {v for v, ps in mech_cases  # a hidden parent of v is also an ancestor of one of its observed parents
                  if any(u in w["parents"][v] and any(u in ancestors(p) for p in ps) for u in w["hidden"])}
    out = {}
    for model in MODELS:
        layer.mechanism_model, layer._fits = model, {}
        cases = [(v, abs(layer.mechanism(v, ps, cfg) - truth_model.mechanism(v, ps, cfg)))
                 for v, ps in mech_cases for cfg in (dict(zip(ps, bits)) for bits in itertools.product((0, 1), repeat=len(ps)))]
        errs, conf = [e for _, e in cases], [e for v, e in cases if v in confounded]
        cf = [abs(layer.counterfactual(unit, x, xv, y, obs) - t) for unit, x, xv, y, t in queries]
        chg = [e for e, (unit, _, _, y, t) in zip(cf, queries) if abs(t - unit[y]) >= 0.1]
        out[model] = {"mech_error": round(sum(errs) / len(errs), 5) if errs else None, "n_mech": len(errs),
                      "mech_error_confounded": round(sum(conf) / len(conf), 5) if conf else None, "n_confounded": len(conf),
                      "cf_mae": round(sum(cf) / len(cf), 5),
                      "cf_mae_changing": round(sum(chg) / len(chg), 5) if chg else None, "n_changing": len(chg)}
    return {"world": w, "family": family, "arms": out}


def main():
    out = Path(sys.argv[1])
    arg = lambda k, d: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("worlds", "0:1").split(":"))
    family = arg("family", "additive")
    done = {json.loads(line)["world"]["seed"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for seed in range(a, b):
            if seed not in done:
                fh.write(json.dumps(run_world(seed, family)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
