"""0.5.8 Causal Knowledge Revision battery: does ASM notice that the world changed, and revise only what changed?

Worlds: 0.5.4's two families. One stream of records, interleaved: rounds of 50 passive records and 20 records of
0.5.3's controlled designs. After 20 rounds the world may change (0.5.6's shift: 1-2 mechanisms redrawn and every hidden
cause's bias moved); 5 more rounds follow (60 passive + 20 design each). Whether the world changes is decided per seed
(2 of 3 change). ASM is not told whether or when. Arms (all with controlled designs, fused mechanisms and interaction
tests, then answering in the world as it is at the end):
  revision      `CausalLayer.revise` before answering (change points per variable);
  no_revision   all records kept;
  recent_only   every variable keeps only the last 25% of the stream (a fixed forgetting window);
  oracle_time   every variable keeps only the records after the true change time (knows when, not what).
Queries: 0.5.5's (every ordered pair, both values; 20 joint settings), exact truth in the final world. Scores: error on
single and joint queries; mechanism error on changed and unchanged variables (true observed parents); variables flagged
as changed.
Usage: python benchmarks/causal_revision.py <out.jsonl> --worlds=a:b --family=additive|interaction
"""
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
from causal_generalization import shifted  # noqa: E402
from causal_intervention_learning import make_world  # noqa: E402
from causal_world_model import truth_do  # noqa: E402

ARMS = ("revision", "no_revision", "recent_only", "oracle_time")


def stream(layer: CausalLayer, worlds: list, rnd, coin) -> int:
    """Feed the stream of (world, rounds, passive records per round); returns the clock when the second world began."""
    starts = []
    for w, rounds, n_passive in worlds:
        starts.append(layer.clock)
        for _ in range(rounds):
            for _ in range(n_passive):
                layer.observe(sample(w, rnd))
            targets, randomized = layer.next_design(w["observed"])
            for setting in CausalLayer.assignments(randomized, 20, coin):
                rec = sample(w, rnd, setting)
                layer.observe_design(setting, {t: rec[t] for t in targets})
    return starts[1]


def run_world(seed: int, family: str, n_joint: int = 20) -> dict:
    w0 = make_world(seed, family)
    changes = random.Random(f"revision:{seed}").random() < 2 / 3
    w1, changed = shifted(w0, seed) if changes else (w0, [])
    obs = w0["observed"]
    q = random.Random(seed * 7919 + 9)
    queries = [({x: xv}, y) for x in obs for y in obs if x != y for xv in (0, 1)]
    for _ in range(n_joint):
        a, b, y = q.sample(obs, 3)
        queries.append(({a: q.randint(0, 1), b: q.randint(0, 1)}, y))
    truth = [truth_do(w1, s, y) for s, y in queries]
    n_single = len(queries) - n_joint
    true_mech, cases = TrueModel(w1), []
    for v in obs:
        ps = sorted(p for p in w1["parents"][v] if p in obs)
        cases += [(v, ps, dict(zip(ps, bits))) for bits in itertools.product((0, 1), repeat=len(ps))] if ps else []
    layer = CausalLayer(controlled=True, mechanism_model="fused", interactions=True)
    change_at = stream(layer, [(w0, 20, 50), (w1, 5, 60)], random.Random(seed * 7919 + 1), random.Random(seed * 7919 + 3))
    out = {}
    for arm in ARMS:
        if arm == "revision":
            flagged = layer.revise(obs)
        else:
            cut = {"no_revision": None, "recent_only": int(layer.clock * 0.75), "oracle_time": change_at if changes else None}[arm]
            layer.since, layer._fits, layer._graphs = ({v: cut for v in obs} if cut is not None else {}), {}, {}
            flagged = {}
        err = [abs(layer.simulate_do(s, y, obs) - t) for (s, y), t in zip(queries, truth)]
        mech = [(v in changed, abs(layer.mechanism(v, ps, cfg) - true_mech.mechanism(v, ps, cfg))) for v, ps, cfg in cases]
        ch, un = [e for c, e in mech if c], [e for c, e in mech if not c]
        out[arm] = {"mae_single": round(sum(err[:n_single]) / n_single, 5), "mae_joint": round(sum(err[n_single:]) / n_joint, 5),
                    "mech_changed": round(sum(ch) / len(ch), 5) if ch else None,
                    "mech_unchanged": round(sum(un) / len(un), 5) if un else None, "flagged": sorted(flagged)}
    return {"world": w1, "source_world": w0, "changes": changes, "changed": changed, "family": family, "arms": out}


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
