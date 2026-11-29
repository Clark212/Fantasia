"""0.5.3 Controlled Experimentation battery: does controlled experimentation find more of the causal structure, and
answer counterfactuals better, than 0.5.1's designs with the same budget?

Worlds are 0.5.0's (5-7 observed binary variables, 1-2 hidden common causes). Every arm gets the same 1000 passive
records and 400 design samples in rounds of 20 (0.5.1's `next_design`), and differs only in how it assigns the
randomized values and how it tests:
  designs_0_5_1   coin-flip assignments, unstratified tests (0.5.1 exactly);
  controlled      balanced assignments (`CausalLayer.assignments`) and tests stratified on the causes already found;
  stratified_only coin flips, stratified tests (ablation);
  balanced_only   balanced assignments, unstratified tests (ablation).
Scores per world: directed edges against the true direct observed edges (precision, recall, F1); counterfactual error
on 50 fresh units (0.5.2's queries and exact truth), over all queries and over changing queries.
Usage: python benchmarks/causal_experimentation.py <out.jsonl> --worlds=a:b
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm.causal_layer import CausalLayer  # noqa: E402
from causal_counterfactual import cf_truth  # noqa: E402
from causal_discovery import sample, score  # noqa: E402
from causal_foundation import world  # noqa: E402

ARMS = {"designs_0_5_1": (False, False), "controlled": (True, True), "stratified_only": (False, True),
        "balanced_only": (True, False)}  # arm -> (balanced assignments, stratified tests)


def run_world(seed: int, n_units: int = 50, n_passive: int = 1000, budget: int = 400, round_size: int = 20) -> dict:
    w = world(seed)
    obs = w["observed"]
    truth = {(p, v) for v in obs for p in w["parents"][v] if p in obs}
    q = random.Random(seed * 7919 + 5)
    queries = []
    for _ in range(n_units):
        unit = sample(w, q)
        x, y = q.sample(obs, 2)
        queries.append((unit, x, 1 - unit[x], y, cf_truth(w, unit, x, 1 - unit[x], y)))
    out = {}
    for arm, (balanced, stratified) in ARMS.items():
        rnd, coin, layer = random.Random(seed * 7919 + 1), random.Random(seed * 7919 + 3), CausalLayer(controlled=stratified)
        for _ in range(n_passive):
            layer.observe(sample(w, rnd))
        for _ in range(budget // round_size):
            targets, randomized = layer.next_design(obs)
            settings = (CausalLayer.assignments(randomized, round_size, coin) if balanced
                        else [{v: coin.randint(0, 1) for v in randomized} for _ in range(round_size)])
            for setting in settings:
                rec = sample(w, rnd, setting)
                layer.observe_design(setting, {t: rec[t] for t in targets})
        res = score(set(layer.causal_graph(obs)), set(), truth)
        err = [abs(layer.counterfactual(unit, x, xv, y, obs) - t) for unit, x, xv, y, t in queries]
        chg = [e for e, (unit, _, _, y, t) in zip(err, queries) if abs(t - unit[y]) >= 0.1]
        out[arm] = {**res, "cf_mae": round(sum(err) / len(err), 5),
                    "cf_mae_changing": round(sum(chg) / len(chg), 5) if chg else None, "n_changing": len(chg)}
    return {"world": w, "truth": sorted(truth), "arms": out}


def main():
    out = Path(sys.argv[1])
    a, b = (int(x) for x in next((s.split("=", 1)[1] for s in sys.argv if s.startswith("--worlds=")), "0:1").split(":"))
    done = {json.loads(line)["world"]["seed"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for seed in range(a, b):
            if seed not in done:
                fh.write(json.dumps(run_world(seed)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
