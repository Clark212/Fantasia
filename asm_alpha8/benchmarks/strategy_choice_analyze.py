"""0.6.8 analysis of strategy_choice_battery records: per strategy, mean regret per goal; the per-goal oracle (a bound,
not a method); and the learned choice, evaluated leave-one-set-out: `StrategySelector` remembers the other sets' goals
(features, loss = 1 - executed successes / N_EXEC, the practice signal; never the regret) and chooses for each goal of
the left-out set. "fixed" = the single strategy with the best practice loss on the other sets.
Usage: python strategy_choice_analyze.py <dir> <set> [<set> ...] [--k=15] [--modes=changed,stable,revert]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm.strategy import StrategySelector  # noqa: E402
from stage4_closure_analyze import interval  # noqa: E402
from strategy_choice_battery import N_EXEC, STRATEGIES  # noqa: E402


def mean(x):
    return sum(x) / len(x) if x else 0.0


def load(d: Path, s: str, modes) -> list:
    """[(world key, task)] of a set, every mode."""
    return [((m, r["base"]), t) for m in modes for line in open(d / f"{m}_{s}.jsonl") for r in [json.loads(line)]
            for t in r["tasks"]]


def loss(t, n):
    return 1 - t["results"][n]["executed"] / N_EXEC


def choose_all(train, test, k):
    sel = StrategySelector(k=k)
    for _, t in train:
        sel.record(t["features"], {n: loss(t, n) for n in STRATEGIES})
    return [sel.choose(t["features"], STRATEGIES)[0] for _, t in test]


def per_world(tasks, pick):
    """mean regret per world of the strategy `pick(i, task)` chose."""
    w = {}
    for i, (key, t) in enumerate(tasks):
        w.setdefault(key, []).append(t["results"][pick(i, t)]["regret"])
    return [mean(v) for v in w.values()]


def main():
    d = Path(sys.argv[1])
    sets = [a for a in sys.argv[2:] if not a.startswith("--")]
    arg = lambda k, v: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), v)  # noqa: E731
    k, modes = int(arg("k", "15")), arg("modes", "changed,stable,revert").split(",")
    data = {s: load(d, s, modes) for s in sets}
    rows, pooled = [], {"chosen": [], "fixed": [], "oracle": [], "all/safe/model": [], "split/safe/mixed": []}
    for s in sets:
        train = [x for o in sets if o != s for x in data[o]]
        test = data[s]
        fixed = min(STRATEGIES, key=lambda n: mean([loss(t, n) for _, t in train]))
        chosen = choose_all(train, test, k)
        res = {"chosen": per_world(test, lambda i, t: chosen[i]), "fixed": per_world(test, lambda i, t: fixed),
               "oracle": per_world(test, lambda i, t: min(STRATEGIES, key=lambda n: t["results"][n]["regret"]))}
        for n in ("all/safe/model", "split/safe/mixed"):
            res[n] = per_world(test, lambda i, t, n=n: n)
        each = {n: mean(per_world(test, lambda i, t, n=n: n)) for n in STRATEGIES}
        best = min(each, key=each.get)
        for key in pooled:
            pooled[key] += res[key]
        gain = [a - b for a, b in zip(res["fixed"], res["chosen"])]
        rows.append(f"{s:11s} worlds {len(res['chosen']):3d} | chosen {mean(res['chosen']):.4f} fixed({fixed}) "
                    f"{mean(res['fixed']):.4f} oracle {mean(res['oracle']):.4f} | default all/safe/model "
                    f"{mean(res['all/safe/model']):.4f} G67d split/safe/mixed {mean(res['split/safe/mixed']):.4f} | best "
                    f"in hindsight {best} {each[best]:.4f} | fixed-chosen {mean(gain):+.4f} [{interval(gain)[0]:+.4f}]")
    print("\n".join(rows))
    for ref in ("fixed", "all/safe/model", "split/safe/mixed"):
        g = [a - b for a, b in zip(pooled[ref], pooled["chosen"])]
        lo, hi = interval(g)
        print(f"POOLED {ref:17s} - chosen {mean(g):+.4f} [{lo:+.4f}, {hi:+.4f}]  ({len(g)} worlds)")
    print(f"POOLED regret: chosen {mean(pooled['chosen']):.4f}, fixed {mean(pooled['fixed']):.4f}, "
          f"oracle {mean(pooled['oracle']):.4f}")


if __name__ == "__main__":
    main()
