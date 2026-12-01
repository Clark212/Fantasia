"""0.5.0 Causal Reasoning Foundation battery: does ASM tell seeing from doing?

A world is a random causal network over binary variables: 5-7 observed ones and 1-2 hidden common causes, each
variable a logistic function of its parents. ASM sees passive records of the observed variables, then spends an
intervention budget (rounds of do(X = x), the world sampled with X set), and must predict P(Y = 1 | do(X = x)) for every
ordered pair of observed variables and both values of x (scored over all pairs, and over pairs with a true effect),
and say which links are causal. The truth is exact
(enumeration over the network with X's mechanism replaced).
Arms: asm (ASM's layer, choosing its own experiments); random_experiments (the same layer, random experiments);
passive_only (no interventions); see (the correlation baseline: predicts P(Y | X = x), calls every association causal).
Usage: python benchmarks/causal_foundation.py <out.jsonl> --worlds=a:b [--passive=N] [--budget=B] [--round=R]
       [--allocation=decision|precision] (EXT2: the asm arm's experiment allocation; 'decision' by default)
       [--claim-prior=K] (EXT3: a ClaimPrior learned from K earlier worlds, seeds 900000..900000+K-1, with the asm arm's
       procedure; every arm's layer then uses it) [--claim-q=Q] (its posterior threshold, .05 by default)
"""
import itertools
import json
import math
import os
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from asm.causal_layer import CausalLayer  # noqa: E402

ARMS = ("asm", "random_experiments", "passive_only", "see")
EFFECT, NONE = 0.1, 0.05  # a true effect: |P(y|do x=1) - P(y|do x=0)| >= EFFECT; no effect: below NONE


def world(seed: int) -> dict:
    if os.environ.get("ASM_EXPERT_NETWORK"):  # the external evaluation: a world cut from an expert network
        from expert_worlds import expert_world
        return expert_world(os.environ["ASM_EXPERT_NETWORK"], seed)
    rnd = random.Random(seed)
    hidden = [f"u{i}" for i in range(rnd.randint(1, 2))]
    observed = [f"v{i}" for i in range(rnd.randint(5, 7))]
    rnd.shuffle(observed)
    parents = {}
    for i, v in enumerate(observed):
        pa = [p for p in observed[:i] if rnd.random() < 0.3] + [u for u in hidden if rnd.random() < 0.5]
        parents[v] = {p: round(rnd.choice([-1, 1]) * rnd.uniform(1.0, 2.5), 3) for p in pa}
    bias = {v: round(rnd.uniform(-0.5, 0.5), 3) for v in hidden + observed}
    return {"seed": seed, "hidden": hidden, "observed": sorted(observed), "order": observed, "parents": parents, "bias": bias}


def p_one(w: dict, v: str, vals: dict) -> float:
    if "cpt" in w:  # an expert-network world (expert_worlds.py)
        return w["cpt"][v]["".join(str(vals[p]) for p in w["parents"][v])]
    if v in w["hidden"]:
        return 1 / (1 + math.exp(-w["bias"][v]))
    s = w["bias"][v] + sum(wt * (2 * vals[p] - 1) for p, wt in w["parents"][v].items())
    for a, b, wt in w.get("interactions", {}).get(v, []):  # 0.5.4's interaction worlds; absent elsewhere
        s += wt * (2 * vals[a] - 1) * (2 * vals[b] - 1)
    return 1 / (1 + math.exp(-s))


def sample(w: dict, rnd, do: tuple | None = None) -> dict:
    vals = {}
    for v in w["hidden"] + w["order"]:
        vals[v] = do[1] if do and v == do[0] else int(rnd.random() < p_one(w, v, vals))
    return {v: vals[v] for v in w["observed"]}


def truth(w: dict, x: str, xv: int) -> dict:
    """P(y = 1 | do(x = xv)) for every observed y, by enumeration."""
    names = w["hidden"] + w["order"]
    out = {y: 0.0 for y in w["observed"]}
    for bits in itertools.product((0, 1), repeat=len(names)):
        vals, p = dict(zip(names, bits)), 1.0
        for v in names:
            if v == x:
                p *= 1.0 if vals[v] == xv else 0.0
            else:
                q = p_one(w, v, vals)
                p *= q if vals[v] else 1 - q
            if p == 0.0:
                break
        for y in w["observed"]:
            out[y] += p * vals[y]
    return out


def learn(w: dict, seed: int, layer: CausalLayer, n_passive: int, budget: int, round_size: int) -> CausalLayer:
    """The asm arm's procedure: passive records, then ASM's own experiments (0.5.0)."""
    obs, rnd = w["observed"], random.Random(seed * 7919 + 1)
    for _ in range(n_passive):
        layer.observe(sample(w, rnd))
    for _ in range(budget // round_size):
        x, xv = layer.next_experiment(obs, {v: [0, 1] for v in obs})
        for _ in range(round_size):
            rec = sample(w, rnd, do=(x, xv))
            layer.observe_intervention(x, xv, {k: v for k, v in rec.items() if k != x})
    return layer


def claim_prior(k: int, n_passive: int, budget: int, round_size: int, allocation: str, q: float = 0.05):
    """EXT3: a ClaimPrior from k earlier worlds of the same domain (seeds 900000...)."""
    from asm.meta_learning import ClaimPrior
    prior = ClaimPrior(q)
    for seed in range(900000, 900000 + k):
        w = world(seed)
        prior.record(learn(w, seed, CausalLayer(allocation=allocation), n_passive, budget, round_size), w["observed"])
    return prior


def run_world(seed: int, n_passive: int, budget: int, round_size: int, allocation: str = "decision", prior=None) -> dict:
    w = world(seed)
    obs = w["observed"]
    true = {(x, xv): truth(w, x, xv) for x in obs for xv in (0, 1)}
    effect = {(x, y): abs(true[(x, 1)][y] - true[(x, 0)][y]) for x in obs for y in obs if x != y}
    out = {}
    for arm in ARMS:
        rnd, layer = random.Random(seed * 7919 + 1), CausalLayer(allocation=allocation, claim_prior=prior)  # same passive records
        for _ in range(n_passive):
            layer.observe(sample(w, rnd))
        pick = random.Random(seed * 7919 + 2)
        if arm in ("asm", "random_experiments"):
            for _ in range(budget // round_size):
                x, xv = (layer.next_experiment(obs, {v: [0, 1] for v in obs}) if arm == "asm"
                         else (pick.choice(obs), pick.choice((0, 1))))
                for _ in range(round_size):
                    rec = sample(w, rnd, do=(x, xv))
                    layer.observe_intervention(x, xv, {k: v for k, v in rec.items() if k != x})
        err, err_effect, claims, false_claims, found = [], [], 0, 0, 0
        for x in obs:
            for y in obs:
                if x == y:
                    continue
                for xv in (0, 1):
                    if arm == "see":
                        dist, n = layer.p_see(y, x, xv)
                        pred = dist.get(1, 0.0) if n else layer._dist(layer.marginal[y])[0].get(1, 0.0)
                    else:
                        pred = layer.predict_do(y, x, xv)["p"].get(1, 0.0)
                    err.append(abs(pred - true[(x, xv)][y]))
                    if effect[(x, y)] >= EFFECT:
                        err_effect.append(err[-1])
                status = layer.effect(x, y)["status"]
                claimed = status == "causal" or (arm == "see" and status == "associated_untested")
                claims += claimed
                false_claims += claimed and effect[(x, y)] < NONE
                found += claimed and effect[(x, y)] >= EFFECT
        out[arm] = {"mae": round(sum(err) / len(err), 5), "mae_effects": round(sum(err_effect) / len(err_effect), 5) if err_effect else None,
                    "n_effects": len(err_effect), "claims": claims, "false_claims": false_claims, "found": found}
    out["_world"] = {"true_effects": sum(e >= EFFECT for e in effect.values()), "no_effects": sum(e < NONE for e in effect.values()),
                     "pairs": len(effect)}
    return {"world": w, "arms": out}


def main():
    out = Path(sys.argv[1])
    arg = lambda k, d: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("worlds", "0:1").split(":"))
    n_passive, budget, round_size = int(arg("passive", "1000")), int(arg("budget", "400")), int(arg("round", "20"))
    done = {json.loads(line)["world"]["seed"] for line in out.open()} if out.exists() else set()
    allocation, k = arg("allocation", "decision"), int(arg("claim-prior", "0"))
    prior = claim_prior(k, n_passive, budget, round_size, allocation, float(arg("claim-q", "0.05"))) if k and any(s not in done for s in range(a, b)) else None
    with out.open("a") as fh:
        for seed in range(a, b):
            if seed not in done:
                rec = run_world(seed, n_passive, budget, round_size, allocation, prior)
                fh.write(json.dumps(rec) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
