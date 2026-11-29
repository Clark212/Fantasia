"""0.5.2 Counterfactual Reasoning battery: for one unit, what would Y have been had X been different?

Worlds are 0.5.0's (5-7 observed binary variables, 1-2 hidden common causes). Each variable is v = [u_v < p(parents)]
with uniform noise u_v. Every arm learns from the same 1000 passive records and 400 samples of 0.5.1's randomized
designs. Then 50 fresh units per world are drawn, each with one query: X and Y at random (X != Y), x' = 1 - X's value.
The truth is exact: the hidden causes are inferred from the unit (posterior over their values), every noise interval
is kept, X is set to x', and everything downstream is recomputed.
Arms: asm (ASM's discovered graph and learned mechanisms, abduction-action-prediction); asm_no_abduction (the same
model, fresh noise downstream: the interventional answer); true_mechanisms (exploratory: the true observed graph and
true mechanisms marginalised over the hidden causes, same abduction; what this method reaches without learning error);
conditional (passive P(Y = 1 | X = x')); factual (Y keeps its observed value).
Scores per world: mean absolute error over all queries, and over changing queries (truth differs from the factual value
by at least 0.1).
Usage: python benchmarks/causal_counterfactual.py <out.jsonl> --worlds=a:b [--units=U]
"""
import itertools
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm.causal_layer import CausalLayer  # noqa: E402
from causal_discovery import sample  # noqa: E402
from causal_foundation import p_one, world  # noqa: E402

ARMS = ("asm", "asm_no_abduction", "true_mechanisms", "conditional", "factual")


def hidden_prior(w: dict):
    for hb in itertools.product((0, 1), repeat=len(w["hidden"])):
        h, pr = dict(zip(w["hidden"], hb)), 1.0
        for u in w["hidden"]:
            pr *= p_one(w, u, {}) if h[u] else 1 - p_one(w, u, {})
        yield h, pr


def cf_truth(w: dict, unit: dict, x: str, xv: int, y: str) -> float:
    num = tot = 0.0
    for h, prior in hidden_prior(w):
        vals, weight, band = {**h, **unit}, prior, {}
        for v in w["order"]:
            pf = p_one(w, v, vals)
            weight *= pf if unit[v] else 1 - pf
            band[v] = (0.0, pf) if unit[v] else (pf, 1.0)
        if weight == 0:
            continue
        branches = [({**h, **unit, x: xv}, 1.0)]
        for v in w["order"]:
            if v == x:
                continue
            lo, hi = band[v]
            grown = []
            for vals2, wt in branches:
                pc = p_one(w, v, vals2)
                q = max(0.0, min(hi, pc) - lo) / (hi - lo) if hi > lo else float(unit[v])
                grown += [({**vals2, v: val}, wt * pr) for val, pr in ((1, q), (0, 1 - q)) if pr > 0]
            branches = grown
        tot += weight
        num += weight * sum(wt for vals2, wt in branches if vals2[y] == 1)
    return num / tot


class TrueModel(CausalLayer):
    """The true observed graph and mechanisms P(v = 1 | do(observed parents)), marginalised over the hidden causes."""
    def __init__(self, w: dict) -> None:
        super().__init__()
        self.w = w

    def causal_graph(self, variables):
        return [(p, v) for v in variables for p in self.w["parents"][v] if p in variables]

    def mechanism(self, v, parents, config):
        return sum(pr * p_one(self.w, v, {**config, **h}) for h, pr in hidden_prior(self.w))


def run_world(seed: int, n_units: int, n_passive: int = 1000, budget: int = 400, round_size: int = 20) -> dict:
    w = world(seed)
    obs = w["observed"]
    rnd, coin, layer = random.Random(seed * 7919 + 1), random.Random(seed * 7919 + 3), CausalLayer()
    for _ in range(n_passive):
        layer.observe(sample(w, rnd))
    for _ in range(budget // round_size):  # 0.5.1's designs
        targets, randomized = layer.next_design(obs)
        for _ in range(round_size):
            setting = {v: coin.randint(0, 1) for v in randomized}
            rec = sample(w, rnd, setting)
            layer.observe_design(setting, {t: rec[t] for t in targets})
    true_model, q = TrueModel(w), random.Random(seed * 7919 + 5)
    err = {arm: [] for arm in ARMS}
    changing = {arm: [] for arm in ARMS}
    for _ in range(n_units):
        unit = sample(w, q)
        x, y = q.sample(obs, 2)
        xv = 1 - unit[x]
        truth = cf_truth(w, unit, x, xv, y)
        see, n = layer.p_see(y, x, xv)
        pred = {"asm": layer.counterfactual(unit, x, xv, y, obs),
                "asm_no_abduction": layer.counterfactual(unit, x, xv, y, obs, abduction=False),
                "true_mechanisms": true_model.counterfactual(unit, x, xv, y, obs),
                "conditional": see.get(1, 0.0) if n else layer._dist(layer.marginal[y])[0].get(1, 0.0),
                "factual": float(unit[y])}
        for arm in ARMS:
            err[arm].append(abs(pred[arm] - truth))
            if abs(truth - unit[y]) >= 0.1:
                changing[arm].append(abs(pred[arm] - truth))
    out = {arm: {"mae": round(sum(err[arm]) / len(err[arm]), 5),
                 "mae_changing": round(sum(changing[arm]) / len(changing[arm]), 5) if changing[arm] else None,
                 "n_changing": len(changing[arm])} for arm in ARMS}
    return {"world": w, "arms": out}


def main():
    out = Path(sys.argv[1])
    arg = lambda k, d: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("worlds", "0:1").split(":"))
    n_units = int(arg("units", "50"))
    done = {json.loads(line)["world"]["seed"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for seed in range(a, b):
            if seed not in done:
                fh.write(json.dumps(run_world(seed, n_units)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
