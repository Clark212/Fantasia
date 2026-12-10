"""Native or neural transition guess on fresh worlds (the owner's decision A, 2026-12-09): does
LocalRecurrentTransitionMechanism(neural_vote=False), where native counts replace the network's guess, predict as well
as the default network on worlds no benchmark has used, including inputs never seen in training?

A world (seed): 4 state features with 3 values each and 3 actions. The outcome {"out": v} (one of `n_out` values)
depends on 2 relevant features and the action through a random table; the other 2 features are nuisance. Training
shows a random 60% of the 243 inputs; each transition is drawn from those, with the outcome replaced by a random one
with probability `noise`. With `drift`, the table is redrawn for a third of the relevant cells halfway through
training (the test uses the new table). Both arms see the same stream, each in its own mechanism (train_steps 6, the
default seed).
Scores per arm:
  online       accuracy of the prediction made before each training transition is learned;
  seen         accuracy on held-back draws from inputs shown in training (scored against the noise-free table);
  unseen       accuracy on inputs never shown, whose relevant cell was shown with other nuisance values;
  novel        accuracy on inputs whose relevant cell was never shown (no learner can know; chance is 1/n_out).
Arms (--arms=, default neural,native, as GT1): neural, native (neural_vote=False), hybrid (hybrid_vote=True: the
input's own counts when it has any, else the network; GT1b).
Usage: PYTHONHASHSEED=0 python benchmarks/transition_fresh.py <out.jsonl> --worlds=a:b [--train=N] [--arms=...]
"""
import itertools
import json
import os
import random
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from asm.transition_mechanism import LocalRecurrentTransitionMechanism  # noqa: E402

FEATURES, VALUES, ACTIONS = ("a", "b", "c", "d"), (0, 1, 2), ("push", "pull", "wait")
CONDITIONS = ((0.0, False), (0.1, False), (0.0, True), (0.1, True))  # (noise, drift)
ARMS = {"neural": {}, "native": {"neural_vote": False}, "hybrid": {"hybrid_vote": True}}


def world(seed: int) -> dict:
    rnd = random.Random(f"transition-fresh:{seed}")
    relevant = rnd.sample(FEATURES, 2)
    n_out = rnd.choice((3, 4, 5))
    cells = list(itertools.product(VALUES, VALUES, ACTIONS))
    table = {c: rnd.randrange(n_out) for c in cells}
    drifted = dict(table)
    for c in rnd.sample(cells, len(cells) // 3):
        drifted[c] = rnd.choice([v for v in range(n_out) if v != table[c]])
    inputs = [(dict(zip(FEATURES, vals)), act) for vals in itertools.product(VALUES, repeat=4) for act in ACTIONS]
    rnd.shuffle(inputs)
    shown = inputs[: int(0.6 * len(inputs))]
    return {"relevant": relevant, "n_out": n_out, "table": table, "drifted": drifted, "shown": shown,
            "hidden": inputs[len(shown):]}


def cell(w: dict, state: dict, action: str) -> tuple:
    return (state[w["relevant"][0]], state[w["relevant"][1]], action)


def run_world(seed: int, n_train: int, arm_names=("neural", "native")) -> dict:
    w = world(seed)
    shown_cells = {cell(w, s, a) for s, a in w["shown"]}
    out = {"world": seed, "n_out": w["n_out"], "relevant": w["relevant"], "conditions": {}}
    for noise, drift in CONDITIONS:
        rnd = random.Random(f"stream:{seed}:{noise}:{drift}")
        arms = {name: LocalRecurrentTransitionMechanism(f"fresh{seed}", **ARMS[name]) for name in arm_names}
        online = {name: 0 for name in arms}
        for t in range(n_train):
            table = w["drifted"] if drift and t >= n_train // 2 else w["table"]
            s, a = rnd.choice(w["shown"])
            v = rnd.randrange(w["n_out"]) if rnd.random() < noise else table[cell(w, s, a)]
            for name, m in arms.items():
                r = m.observe(entity_id="e", state=s, action=a, after_state={"out": v})
                online[name] += bool(r.get("correct_before_learning"))
        final = w["drifted"] if drift else w["table"]
        sets = {"seen": rnd.sample(w["shown"], 60),
                "unseen": [x for x in w["hidden"] if cell(w, *x) in shown_cells][:60],
                "novel": [x for x in w["hidden"] if cell(w, *x) not in shown_cells][:60]}
        res = {}
        for name, m in arms.items():
            res[name] = {"online": round(online[name] / n_train, 4)}
            for key, items in sets.items():
                hits = [m.predict(entity_id="probe", state=s, action=a).predicted_state == {"out": final[cell(w, s, a)]}
                        for s, a in items]
                res[name][key] = round(sum(hits) / len(hits), 4) if hits else None
        out["conditions"][f"{noise},{int(drift)}"] = res
    return out


def main():
    path = Path(sys.argv[1])
    arg = lambda k, d=None: next((x.split("=", 1)[1] for x in sys.argv if x.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("worlds", "0:1").split(":"))
    n_train = int(arg("train", "300"))
    arm_names = tuple(arg("arms", "neural,native").split(","))
    done = {json.loads(line)["world"] for line in path.open()} if path.exists() else set()
    with path.open("a") as fh:
        for seed in range(a, b):
            if seed not in done:
                fh.write(json.dumps(run_world(seed, n_train, arm_names)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
