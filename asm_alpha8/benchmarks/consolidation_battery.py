"""0.6.6 Knowledge Consolidation battery, Track 2 (across systems): earlier systems come from two families that
contradict each other, and possibly a corrupted system. Does consolidating them into groups (`asm/meta_learning.py`
ConsolidatedPrior) help a new system more than 0.6.3's one prior over everything, without harming foreign systems?

A population is a base world (CAP1's multi-level worlds: a .bif network, or "lab"). Family A is its systems (0.6.3's
`system`, spread s); family B the same around a copy with every table redrawn. Earlier systems, full budget (1000
passive, 400 design records): `n_a` from A and `n_b` from B, interleaved; with --corrupt, one more A system whose
records were learned in a world with every table redrawn but recorded as A (incorrect knowledge).
New systems, with few records (100 passive; 40 or 80 design), under 0.6.1's four conditions:
  related_a, related_b   another system of A or of B;
  changed                an A system with one variable's tables redrawn;
  foreign                every table redrawn.
Arms, on the same data: own (no prior), single (0.6.3's MultiPopulationPrior over all earlier systems, passive guard),
consolidated (ConsolidatedPrior), family (a MultiPopulationPrior over the new system's own family only: a reference
that knows the families, not a method).
Scores: tv over the clean do-queries and plan regret (CAP1). Also the groups found (as family labels).

Track 1 (--track=1, within one system, `CausalLayer.consolidate`): one system (the base world) learned over `SESSIONS`
sessions of 100 passive and 40 design records, with memory for the newest KEEP_PASSIVE passive and KEEP_DESIGN design
records. Kinds: stable; changed (one observed variable's tables redrawn after half the sessions). Arms (each its own
layer and own design choices, the same seeds): all (unbounded memory), fifo (older records dropped), consolidated
(older records become epochs, used while they agree), unguarded (epochs always used), since_change (a reference:
unbounded, records after the change only). Scores at the end, against the final world: tv, regret, records stored.
Usage: PYTHONHASHSEED=0 python benchmarks/consolidation_battery.py <network.bif | lab> <out.jsonl> --bases=a:b
       [--spread=tight|loose] [--n-a=5] [--n-b=5] [--corrupt] [--combined] [--track=1] [--max-states=N]
--t1-extra=projected: an extra Track 1 arm, consolidate(project=True) (the planning-loss fix, development).
--combined: Track 1 inside Track 2 (each earlier system learned in 4 sessions with bounded memory).
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import multilevel_causal as M  # noqa: E402
from asm.meta_learning import ConsolidatedPrior, MultiPopulationPrior  # noqa: E402
from few_examples import BUDGETS, SPREAD, mixed  # noqa: E402
from priority_battery import regret  # noqa: E402
from strategy_hardening import CONDITIONS, shifted, tv_of  # noqa: E402

KINDS = ("related_a", "related_b", "changed", "foreign")
SESSIONS, KEEP_PASSIVE, KEEP_DESIGN = 8, 200, 80
EXTRA_T1 = tuple(a for a in next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--t1-extra=")), "").split(",") if a)


def stored(layer) -> int:
    """Entries stored (`state()`): recent passive records, recent design records per target, and epoch entries
    (distinct records with a count)."""
    st = layer.state()
    return (len(st["passive"]) + sum(len(r) for r in st["design"].values())
            + sum(len(e["passive"]) + sum(len(r) for r in e["design"].values()) for e in layer.epochs))


def run_stream(path: str, base: int) -> dict:
    w0 = M.lab_world(base) if path == "lab" else M.world(path, base)
    obs = w0["observed"]
    changed_var = random.Random(f"cons-t1:{base}").choice(obs)
    w1 = mixed(w0, random.Random(f"cons-t1-change:{base}"), 1.0, only={changed_var})
    out = {"base": base, "network": w0["network"], "observed": obs, "changed_variable": changed_var, "kinds": {}}
    for kind in ("stable", "changed"):
        final = w1 if kind == "changed" else w0
        true = {(x, a): M.truth(final, {x: a}) for x in obs for a in range(final["k"][x])}
        arms = ("all", "fifo", "consolidated", "unguarded", "since_change") + EXTRA_T1
        layers = {arm: M.CausalLayer(passive_fusion="safe") for arm in arms}
        layers["unguarded"].epoch_fit = lambda e, recent, variables, edges, alpha: {v: True for v in variables}
        stale = {}
        for t in range(SESSIONS):
            w = w1 if kind == "changed" and t >= SESSIONS // 2 else w0
            for arm, layer in layers.items():
                if arm == "since_change" and kind == "changed" and t < SESSIONS // 2:
                    continue
                M.learn(w, base * 1000 + 50 * ("stable", "changed").index(kind) + t, layer=layer, rounds=2, passive_total=100)
                if arm in ("fifo", "consolidated", "unguarded") + EXTRA_T1:
                    found = layer.consolidate(obs, KEEP_PASSIVE, KEEP_DESIGN, project=arm == "projected")
                    if arm == "consolidated":
                        stale = found
                    if arm == "fifo":  # the older records are dropped instead
                        layer.epochs = []
                        layers[arm] = M.CausalLayer.from_state(layer.state())
        res = {}
        for arm, layer in layers.items():
            res[arm] = {"tv": tv_of(layer, final, true), "regret": round(regret(layer, final, true), 5), "stored": stored(layer)}
            if arm == "consolidated":
                st = layer.state()
                res[arm]["epochs"] = [[e["from"], e["to"], e["n_passive"], e["n_design"]] for e in layer.epochs]
                res[arm]["stale"] = stale
                res[arm]["accounted"] = [sum(e["n_passive"] for e in layer.epochs) + len(st["passive"]),
                                         sum(e["n_design"] for e in layer.epochs)
                                         + len({t for rows in st["design"].values() for t, _, _ in rows})]
        out["kinds"][kind] = res
    return out


def learn_earlier(w: dict, seed: int, combined: bool):
    """An earlier system, full budget. Combined (Track 1 inside Track 2): learned in 4 sessions with bounded memory
    (`CausalLayer.consolidate` after each), as a long-lived system would be."""
    if not combined:
        return M.learn(w, seed, passive_fusion="safe")
    layer = M.CausalLayer(passive_fusion="safe")
    for t in range(4):
        M.learn(w, seed * 10 + t, layer=layer, rounds=5, passive_total=250)
        layer.consolidate(w["observed"], KEEP_PASSIVE, KEEP_DESIGN)
    return layer


def run_population(path: str, base: int, spread_name: str, n_a: int, n_b: int, corrupt: bool,
                   combined: bool = False) -> dict:
    s = SPREAD[spread_name]
    wa = M.lab_world(base) if path == "lab" else M.world(path, base)
    wb = mixed(wa, random.Random(f"cons-b:{base}"), 1.0)
    obs = wa["observed"]
    single, cons = MultiPopulationPrior(passive_guard=True), ConsolidatedPrior()
    fam = {"a": MultiPopulationPrior(passive_guard=True), "b": MultiPopulationPrior(passive_guard=True)}
    order = [("a", i) for i in range(n_a)] + [("b", i) for i in range(n_b)]
    random.Random(f"cons-order:{base}").shuffle(order)
    if corrupt:
        order.insert(len(order) // 2, ("x", 0))
    for f, i in order:
        src = {"a": wa, "b": wb, "x": mixed(wa, random.Random(f"cons-x:{base}"), 1.0)}[f]
        w = mixed(src, random.Random(f"cons:{base}:{f}:{i}"), s)
        layer = learn_earlier(w, base * 1000 + 100 * "abx".index(f) + i, combined)
        single.record(layer, obs)
        cons.record(layer, obs, system_id=f"{f}{i}")
        fam["a" if f == "x" else f].record(layer, obs)  # (the corrupted system claims to be A)
    rnd = random.Random(f"cons-new:{base}")
    changed_var = rnd.choice(obs)
    new = {"related_a": mixed(wa, random.Random(f"cons-new:{base}:a"), s),
           "related_b": mixed(wb, random.Random(f"cons-new:{base}:b"), s),
           "changed": mixed(mixed(wa, random.Random(f"cons-new:{base}:c"), s), rnd, 1.0, only={changed_var}),
           "foreign": mixed(wa, random.Random(f"cons-foreign:{base}"), 1.0)}
    out = {"base": base, "spread": spread_name, "network": wa["network"], "observed": obs, "order": order,
           "combined": combined, "groups": cons.groups(), "kinds": {}}
    for kind, w in new.items():
        true = {(x, a): M.truth(w, {x: a}) for x in obs for a in range(w["k"][x])}
        own_family = fam["b" if kind == "related_b" else "a"]
        res = {}
        for env, rate in CONDITIONS:
            for rounds in BUDGETS:
                seed = base * 1000 + 900 + KINDS.index(kind)
                layer = M.learn(w, seed, tool=M.tools(w, seed, rate), passive_w=shifted(w, seed) if env == "shifted" else None,
                                rounds=rounds, passive_total=100, passive_fusion="safe")
                arms = {}
                for arm, prior in (("own", None), ("single", single), ("consolidated", cons), ("family", own_family)):
                    layer.population, layer._fits, layer._graphs = prior, {}, {}
                    arms[arm] = {"tv": tv_of(layer, w, true), "regret": round(regret(layer, w, true), 5)}
                    if prior is not None:
                        arms[arm]["borrowed"] = layer._borrowing(obs)[0]
                    if arm == "consolidated" and cons._active is not None:
                        arms[arm]["group"] = next(ids for ids, g in cons._groups if g is cons._active)
                res[f"{env},{rate},{20 * rounds}"] = arms
        out["kinds"][kind] = res
    return out


def main():
    path, out = sys.argv[1], Path(sys.argv[2])
    arg = lambda k, d=None: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{k}=")), d)  # noqa: E731
    a, b = (int(x) for x in arg("bases", "0:1").split(":"))
    M.MAX_STATES = int(arg("max-states", "4"))
    done = {json.loads(line)["base"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for base in range(a, b):
            if base not in done and arg("track") == "1":
                fh.write(json.dumps(run_stream(path, base)) + "\n")
                fh.flush()
            elif base not in done:
                rec = run_population(path, base, arg("spread", "tight"), int(arg("n-a", "5")), int(arg("n-b", "5")),
                                     "--corrupt" in sys.argv, "--combined" in sys.argv)
                fh.write(json.dumps(rec) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
