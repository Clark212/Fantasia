"""0.6.1 Learning Strategy Selection + Generalization Hardening: does ASM choose, per task, how far to trust its passive
data and its interventions, across conditions that change which choice is right?

Worlds: CAP1's multi-level worlds (`multilevel_causal.world`, a .bif network; or `lab_world`, "lab"). Every world is
run under four conditions (the owner's generalization axes):
  environment   same     passive records from the world itself;
                shifted  passive records from a shifted world (every table mixed half-way with a random one): earlier
                         knowledge that is now harmful (negative transfer, environmental generalization);
  interventions perfect  or off-target (CAP3's tools at rate .5; intervention generalization);
the four combinations test the two together (compositional). Structure varies with the world family and network.
Strategies (one learned layer, reconfigured): passive data none (0.6.1: roots from their own design records too) /
safe / pool (CAP2) x corroborate off / on (CAP3).
Arms, scored by tv over the clean do-queries (CAP1):
  each of the six strategies always;
  select        the learned choice: `StrategySelector` (asm/strategy.py) with `passive_features` and experience from a
                practice set (the gated arm);
  select_check  the learned choice, overridden by `holdout_losses(dist=True)` on the task's own held-back design
                records, used only when no tool push was detected (pushed records are not clean interventions);
  check_only    the lowest held-back loss;  oracle  the best in hindsight (truth);
  select_test   (0.6.1 c, third attempt) the learned choice, restricted to the strategies that use no passive data
                when `shift_test` (asm/strategy.py) rejects at SHIFT_ALPHA: a calibrated test instead of learned
                features decides that passive data are from another environment.
In development the self-check misled: held-back design records test the mechanisms, not how far passive data (the
roots' distributions) can be trusted. The gated arm is therefore the learned choice.
Runs set PYTHONHASHSEED=0 (set iteration in the layer makes results depend on Python's hash seed).
The practice set (`--practice=OUT`) stores the selector's experience: features and the true tv of each strategy on
development worlds; held-out runs load it (`--selector=FILE`) and use no truth for their choices.
0.6.1 d (fourth attempt): `--fresh=N` adds N fresh passive records from the current (unshifted) world after learning,
to the layer every arm uses; `fresh_test` (asm/strategy.py) compares them with the earlier passive records. Arms
  select_fresh       the learned choice, restricted to the no-passive strategies when `fresh_test` rejects at SHIFT_ALPHA;
  select_fresh_pass  the same, but restricted to the passive-using strategies when it does not reject.
Usage: python benchmarks/strategy_hardening.py <network.bif | lab> <out.jsonl> --worlds=a:b [--max-states=N] [--fresh=N]
         (--practice=selector.json | --selector=selector.json)
"""
import copy
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import multilevel_causal as M  # noqa: E402
from asm.strategy import StrategySelector, fresh_test, holdout_losses, passive_features, shift_test  # noqa: E402

NAMES = [f"{f}{'+corrob' if c else ''}" for c in (False, True) for f in ("none", "safe", "pool")]
CONDITIONS = [(env, rate) for env in ("same", "shifted") for rate in (0.0, 0.5)]
SHIFT_ALPHA = 0.01  # 0.6.1 c: `shift_test` below this, passive data are treated as from another environment


def shifted(w: dict, seed: int) -> dict:
    s, rnd = copy.deepcopy(w), random.Random(f"shift:{seed}")
    for v, table in s["cpt"].items():
        for key, probs in table.items():
            g = [rnd.gammavariate(1.0, 1.0) + 1e-9 for _ in probs]
            table[key] = [0.5 * p + 0.5 * x / sum(g) for p, x in zip(probs, g)]
    return s


def configure(name: str):
    fusion, corrob = name.split("+")[0], name.endswith("+corrob")

    def apply(layer):
        layer.passive_fusion, layer.corroborate = fusion, corrob
        layer._fits, layer._graphs, layer.pushed = {}, {}, type(layer.pushed)(set)
    return apply


def tv_of(layer, w, true) -> float:
    obs = w["observed"]
    tv = [0.5 * sum(abs(layer.simulate_do_dist({x: a}, y, obs).get(b, 0.0) - t) for b, t in enumerate(true[(x, a)][y]))
          for (x, a) in true for y in obs if y != x]
    return round(sum(tv) / len(tv), 5)


def run_world(path: str, seed: int, sel: StrategySelector | None, practice: bool = False, fresh: int = 0) -> dict:
    w = M.lab_world(seed) if path == "lab" else M.world(path, seed)
    obs = w["observed"]
    true = {(x, a): M.truth(w, {x: a}) for x in obs for a in range(w["k"][x])}
    strats = {n: configure(n) for n in NAMES}
    out = {"world": seed, "network": w["network"], "observed": obs, "conditions": {}}
    for env, rate in CONDITIONS:
        layer = M.learn(w, seed, tool=M.tools(w, seed, rate), passive_w=shifted(w, seed) if env == "shifted" else None)
        frnd = random.Random(seed * 7919 + 11)  # 0.6.1 d: fresh passive records from the current environment, for every arm
        for _ in range(fresh):
            layer.observe(M.sample(w, frnd))
        tv = {}
        for n in NAMES:
            strats[n](layer)
            tv[n] = tv_of(layer, w, true)
        feats = passive_features(layer, obs)
        shift_p = shift_test(layer, obs)
        rec = {**tv, "oracle": min(tv.values()), "features": [round(f, 5) for f in feats], "shift_p": shift_p}
        if fresh:
            rec["fresh_p"] = fresh_p = fresh_test(layer, obs, fresh)
        if not practice:
            check = holdout_losses(layer, obs, strats, seed=seed, dist=True)
            # the self-check scores fit to the task's own design records; when a tool pushes variables those records
            # are not clean interventions, so the check is used only when no push was detected (feature 4)
            chosen, info = sel.choose(feats, NAMES, check if feats[3] == 0 else None)
            best_check = min(NAMES, key=lambda n: (sum(check[n]) / max(1, len(check[n])), NAMES.index(n)))
            guarded = sel.choose(feats, [n for n in NAMES if n.startswith("none")])[0] if shift_p < SHIFT_ALPHA else info["learned"]
            rec.update(select_test=tv[guarded], chosen_test=guarded, select=tv[info["learned"]], select_check=tv[chosen], check_only=tv[best_check], learned=info["learned"],
                       chosen_with_check=chosen, check_best=best_check, overridden=info["overridden"])
            if fresh:  # 0.6.1 d: fresh passive records decide whether the earlier ones are from another environment
                no_passive = [n for n in NAMES if n.startswith("none")]
                f_only = sel.choose(feats, no_passive)[0] if fresh_p < SHIFT_ALPHA else info["learned"]
                f_pass = sel.choose(feats, no_passive if fresh_p < SHIFT_ALPHA else [n for n in NAMES if n not in no_passive])[0]
                rec.update(select_fresh=tv[f_only], chosen_fresh=f_only, select_fresh_pass=tv[f_pass], chosen_fresh_pass=f_pass)
        out["conditions"][f"{env},{rate}"] = rec
    return out


def main():
    path, out = sys.argv[1], Path(sys.argv[2])
    arg = lambda k, d=None: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("worlds", "0:1").split(":"))
    M.MAX_STATES = int(arg("max-states", "4"))
    practice, fresh = arg("practice"), int(arg("fresh", "0"))
    sel = None if practice else StrategySelector.from_state(json.loads(Path(arg("selector")).read_text()))
    done = {json.loads(line)["world"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for seed in range(a, b):
            if seed not in done:
                fh.write(json.dumps(run_world(path, seed, sel, practice=bool(practice), fresh=fresh)) + "\n")
                fh.flush()


def build_selector(records: list, k: int = 15, z: float = 2.0) -> StrategySelector:
    """The selector's experience from practice records: features and each strategy's true tv, per condition."""
    sel = StrategySelector(k, z)
    for r in records:
        for c in r["conditions"].values():
            sel.record(tuple(c["features"]), {n: c[n] for n in NAMES})
    return sel


if __name__ == "__main__":
    if sys.argv[1] == "--build":  # python benchmarks/strategy_hardening.py --build <selector.json> <practice.jsonl>...
        recs = [json.loads(line) for f in sys.argv[3:] for line in open(f)]
        Path(sys.argv[2]).write_text(json.dumps(build_selector(recs).state()) + "\n")
    else:
        main()
