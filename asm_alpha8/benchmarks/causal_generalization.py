"""0.5.6 Causal Generalization battery: can ASM carry a causal model to a related system?

A source world (0.5.4's families: additive, interaction) and a target world made from it: the same variables and
graph, 1-2 observed variables with redrawn mechanisms (new weights, bias, interaction weight), and every hidden cause's
bias shifted by +-U(0.3, 0.8) (a changed background, which also changes the mechanisms of the hidden causes' children).
ASM learns the source with 1000 passive records and 400 controlled design samples (0.5.3, fused mechanisms 0.5.4), then
gets only 300 passive records and 100 design samples in the target. Arms, all answering in the target:
  transfer     the target's model started from the source's (`CausalLayer.transfer_from`);
  target_only  the target's data alone (0.5.5's world model);
  source_only  the source's model, unchanged;
  pooled       one model from the source's and the target's data together (transfer without change detection).
Queries: 0.5.5's (every ordered pair and both values; 20 joint settings of two variables), exact truth in the target.
Scores: mean absolute error on single and joint queries; mechanism error (true observed parents, every configuration)
on the changed variables and on the unchanged ones.
Usage: python benchmarks/causal_generalization.py <out.jsonl> --worlds=a:b --family=additive|interaction
"""
import copy
import itertools
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm.causal_layer import CausalLayer  # noqa: E402
from causal_counterfactual import TrueModel  # noqa: E402
from causal_discovery import sample  # noqa: E402
from causal_intervention_learning import make_world  # noqa: E402
from causal_world_model import truth_do  # noqa: E402

ARMS = ("transfer", "target_only", "source_only", "pooled")


def shifted(w: dict, seed: int) -> tuple[dict, list]:
    if "cpt" in w:  # an expert-network world: its CPTs are changed instead
        from expert_worlds import shifted as shifted_cpt
        return shifted_cpt(w, seed)
    rnd, t = random.Random(f"shift:{seed}"), copy.deepcopy(w)
    changed = rnd.sample(t["observed"], rnd.randint(1, 2))
    for v in changed:
        t["parents"][v] = {p: round(rnd.choice([-1, 1]) * rnd.uniform(1.0, 2.5), 3) for p in t["parents"][v]}
        t["bias"][v] = round(rnd.uniform(-0.5, 0.5), 3)
        for term in t.get("interactions", {}).get(v, []):
            term[2] = round(rnd.choice([-1, 1]) * rnd.uniform(1.5, 3.0), 3)
    for u in t["hidden"]:
        t["bias"][u] = round(t["bias"][u] + rnd.choice([-1, 1]) * rnd.uniform(0.3, 0.8), 3)
    return t, sorted(changed)


def learn(layer: CausalLayer, w: dict, rnd, coin, n_passive: int, budget: int, round_size: int = 20) -> CausalLayer:
    obs = w["observed"]
    for _ in range(n_passive):
        layer.observe(sample(w, rnd))
    for _ in range(budget // round_size):
        targets, randomized = layer.next_design(obs)
        for setting in CausalLayer.assignments(randomized, round_size, coin):
            rec = sample(w, rnd, setting)
            layer.observe_design(setting, {t: rec[t] for t in targets})
    return layer


def run_world(seed: int, family: str, n_joint: int = 20) -> dict:
    src_w = make_world(seed, family)
    tgt_w, changed = shifted(src_w, seed)
    obs = src_w["observed"]
    source = learn(CausalLayer(controlled=True, mechanism_model="fused"), src_w,
                   random.Random(seed * 7919 + 1), random.Random(seed * 7919 + 3), 1000, 400)
    q = random.Random(seed * 7919 + 9)
    queries = [({x: xv}, y) for x in obs for y in obs if x != y for xv in (0, 1)]
    for _ in range(n_joint):
        a, b, y = q.sample(obs, 3)
        queries.append(({a: q.randint(0, 1), b: q.randint(0, 1)}, y))
    truth = [truth_do(tgt_w, s, y) for s, y in queries]
    n_single = len(queries) - n_joint
    true_mech, cases = TrueModel(tgt_w), []
    for v in obs:
        ps = sorted(p for p in tgt_w["parents"][v] if p in obs)
        cases += [(v, ps, dict(zip(ps, bits))) for bits in itertools.product((0, 1), repeat=len(ps))] if ps else []
    out = {}
    for arm in ARMS:
        rnd, coin = random.Random(seed * 7919 + 11), random.Random(seed * 7919 + 13)  # the same target data for every arm
        if arm == "source_only":
            model = source
        else:
            model = CausalLayer(controlled=True, mechanism_model="fused")
            if arm == "transfer":
                model.transfer_from(source)
            if arm == "pooled":
                model.passive_rows = list(source.passive_rows)
                for k, rows in source.design_rows.items():
                    for st, val in rows:
                        model.observe_design(st, {k: val})
            learn(model, tgt_w, rnd, coin, 300, 100)
        err = [abs(model.simulate_do(s, y, obs) - t) for (s, y), t in zip(queries, truth)]
        mech = [(v in changed, abs(model.mechanism(v, ps, cfg) - true_mech.mechanism(v, ps, cfg))) for v, ps, cfg in cases]
        ch, un = [e for c, e in mech if c], [e for c, e in mech if not c]
        out[arm] = {"mae_single": round(sum(err[:n_single]) / n_single, 5), "mae_joint": round(sum(err[n_single:]) / n_joint, 5),
                    "mech_changed": round(sum(ch) / len(ch), 5) if ch else None,
                    "mech_unchanged": round(sum(un) / len(un), 5) if un else None}
    return {"world": tgt_w, "source_world": src_w, "changed": changed, "family": family, "arms": out}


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
