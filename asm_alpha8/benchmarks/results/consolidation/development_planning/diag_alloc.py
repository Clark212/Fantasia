import json, random, sys
sys.path.insert(0, "benchmarks"); sys.path.insert(0, ".")
import consolidation_battery as B, multilevel_causal as M
from few_examples import mixed
from priority_battery import regret
from strategy_hardening import tv_of
path, (a, b), out = sys.argv[1], map(int, sys.argv[2].split(":")), sys.argv[3]
def stale_counts(layer):
    c = {}
    for e in layer.epochs:
        for y, rows in e["design"].items():
            if not e["fit"].get(y, True):
                c[y] = c.get(y, 0) + sum(n for _, _, n in rows)
    return c
with open(out, "w") as fh:
    for base in range(a, b):
        w0 = M.lab_world(base) if path == "lab" else M.world(path, base); obs = w0["observed"]
        cv = random.Random(f"cons-t1:{base}").choice(obs)
        w1 = mixed(w0, random.Random(f"cons-t1-change:{base}"), 1.0, only={cv})
        rec = {"base": base}
        for kind in ("stable", "changed"):
            final = w1 if kind == "changed" else w0
            true = {(x, v): M.truth(final, {x: v}) for x in obs for v in range(final["k"][x])}
            L = {arm: M.CausalLayer(passive_fusion="safe") for arm in ("all", "consolidated", "alloc")}
            for t in range(B.SESSIONS):
                w = w1 if kind == "changed" and t >= B.SESSIONS // 2 else w0
                for arm, l in L.items():
                    M.learn(w, base * 1000 + 50 * ("stable", "changed").index(kind) + t, layer=l, rounds=2, passive_total=100)
                    if arm != "all":
                        l.consolidate(obs, B.KEEP_PASSIVE, B.KEEP_DESIGN)
                        if arm == "alloc":  # stale design records still count for where to experiment next
                            for y, n in stale_counts(l).items():
                                l.design_n[y] += n
            rec[kind] = {arm: {"tv": tv_of(l, final, true), "regret": regret(l, final, true)} for arm, l in L.items()}
        fh.write(json.dumps(rec) + "\n"); fh.flush()
