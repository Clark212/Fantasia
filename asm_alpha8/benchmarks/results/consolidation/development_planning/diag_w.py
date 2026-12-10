import random, sys
sys.path.insert(0, "benchmarks"); sys.path.insert(0, ".")
import consolidation_battery as B, multilevel_causal as M
from few_examples import mixed
path, base, y = sys.argv[1], int(sys.argv[2]), sys.argv[3]
w0 = M.world(path, base); obs = w0["observed"]; cv = random.Random(f"cons-t1:{base}").choice(obs)
w1 = mixed(w0, random.Random(f"cons-t1-change:{base}"), 1.0, only={cv})
L = {a: M.CausalLayer(passive_fusion="safe") for a in ("all", "consolidated")}
for t in range(B.SESSIONS):
    w = w1 if t >= B.SESSIONS // 2 else w0
    for a, l in L.items():
        M.learn(w, base * 1000 + 50 + t, layer=l, rounds=2, passive_total=100)
        if a == "consolidated":
            f = l.consolidate(obs, B.KEEP_PASSIVE, B.KEEP_DESIGN)
    print(t, {a: (len(l.design_rows[y]), len(l.passive_rows), sorted(e for e in l.causal_graph(obs) if e[1] == y)) for a, l in L.items()}, {v: i for v, i in f.items() if i})
for a, l in L.items():
    print(a, "direct_causes", l.direct_causes(y, obs) if hasattr(l, "direct_causes") else None)
