import json, random, sys
sys.path.insert(0, "benchmarks"); sys.path.insert(0, ".")
import consolidation_battery as B, multilevel_causal as M
from few_examples import mixed
from strategy_hardening import tv_of
path, (a, b), out = sys.argv[1], map(int, sys.argv[2].split(":")), sys.argv[3]
def regret(plan, w, true, n_goals=3):  # priority_battery.regret with the planner passed in
    obs, q, res = w["observed"], random.Random(f"goals:{w['seed']}"), []
    for _ in range(n_goals):
        y = q.choice(obs); goal = q.randrange(1, w["k"][y])
        value = {(x, v): true[(x, v)][y][goal] for x in obs if x != y for v in range(w["k"][x])}
        chosen = next(iter(plan(y, obs, goal)[0].items()), None)
        res.append(max(value.values()) - value.get(chosen, min(value.values())))
    return sum(res) / len(res)
def fallback(layer):
    st = layer.state()
    view = M.CausalLayer.from_state({**st, "epochs": [{**e, "fit": {v: True for v in e["fit"]}} for e in st["epochs"]]})
    def plan(y, obs, goal):
        has_cause = any(b_ == y for _, b_ in layer.causal_graph(obs))
        return (layer if has_cause else view).plan_dist(y, obs, goal)
    return plan
with open(out, "w") as fh:
    for base in range(a, b):
        w0 = M.lab_world(base) if path == "lab" else M.world(path, base); obs = w0["observed"]
        cv = random.Random(f"cons-t1:{base}").choice(obs)
        w1 = mixed(w0, random.Random(f"cons-t1-change:{base}"), 1.0, only={cv})
        rec = {"base": base}
        for kind in ("stable", "changed"):
            final = w1 if kind == "changed" else w0
            true = {(x, v): M.truth(final, {x: v}) for x in obs for v in range(final["k"][x])}
            L = {arm: M.CausalLayer(passive_fusion="safe") for arm in ("all", "consolidated")}
            for t in range(B.SESSIONS):
                w = w1 if kind == "changed" and t >= B.SESSIONS // 2 else w0
                for arm, l in L.items():
                    M.learn(w, base * 1000 + 50 * ("stable", "changed").index(kind) + t, layer=l, rounds=2, passive_total=100)
                    if arm != "all":
                        l.consolidate(obs, B.KEEP_PASSIVE, B.KEEP_DESIGN)
            c = L["consolidated"]
            rec[kind] = {"all": regret(L["all"].plan_dist, final, true), "consolidated": regret(c.plan_dist, final, true),
                         "fallback": regret(fallback(c), final, true)}
        fh.write(json.dumps(rec) + "\n"); fh.flush()
