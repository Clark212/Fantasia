import json, random, sys
sys.argv = [sys.argv[0]] + sys.argv[1:]
sys.path.insert(0, "benchmarks"); sys.path.insert(0, ".")
import consolidation_battery as B
import multilevel_causal as M
from few_examples import mixed
path, bases = sys.argv[1], range(*map(int, sys.argv[2].split(":")))
agg = {}
for base in bases:
    w0 = M.lab_world(base) if path == "lab" else M.world(path, base)
    obs = w0["observed"]; cv = random.Random(f"cons-t1:{base}").choice(obs)
    w1 = mixed(w0, random.Random(f"cons-t1-change:{base}"), 1.0, only={cv})
    true = {(x, a): M.truth(w1, {x: a}) for x in obs for a in range(w1["k"][x])}
    layers = {a: M.CausalLayer(passive_fusion="safe") for a in ("all", "consolidated")}
    for t in range(B.SESSIONS):
        w = w1 if t >= B.SESSIONS // 2 else w0
        for arm, layer in layers.items():
            M.learn(w, base * 1000 + 50 + t, layer=layer, rounds=2, passive_total=100)
            if arm == "consolidated":
                layer.consolidate(obs, B.KEEP_PASSIVE, B.KEEP_DESIGN)
    g = {a: set(l.causal_graph(obs)) for a, l in layers.items()}
    truth_edges = set()
    q = random.Random(f"goals:{w1['seed']}")
    for _ in range(3):
        y = q.choice(obs); goal = q.randrange(1, w1["k"][y])
        value = {(x, a): true[(x, a)][y][goal] for x in obs if x != y for a in range(w1["k"][x])}
        ch = {a: next(iter(l.plan_dist(y, obs, goal)[0].items()), None) for a, l in layers.items()}
        reg = {a: max(value.values()) - value.get(c, min(value.values())) for a, c in ch.items()}
        if abs(reg["all"] - reg["consolidated"]) > 1e-9:
            best = max(value, key=value.get)
            print(base, "cv", cv, "y", y, "best", best, "all", ch["all"], round(reg["all"], 3), "cons", ch["consolidated"], round(reg["consolidated"], 3),
                  "| y==cv", y == cv, "| edges->y all", sorted(a for a, b in g["all"] if b == y), "cons", sorted(a for a, b in g["consolidated"] if b == y))
