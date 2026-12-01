"""Exploratory (seen worlds): 0.5.0's false claims and recall with the current allocation (A) and with allocation that
keeps testing a 'causal' pair until its interval is narrower than `negligible` (B)."""
import sys, random
sys.path.insert(0, "/home/user/Fantasia/asm_alpha8"); sys.path.insert(0, "/home/user/Fantasia/asm_alpha8/benchmarks")
from causal_foundation import world, truth, sample
from asm.causal_layer import CausalLayer


class B(CausalLayer):
    def next_experiment(self, variables, values):
        def need(x):
            n = 0
            for y in variables:
                if y == x:
                    continue
                e = self.effect(x, y)
                n += e["status"] in ("associated_untested", "undetermined", "unknown") or (
                    e["status"] == "causal" and e["interval"] > self.negligible)
            return n
        x = max(variables, key=lambda v: (need(v), -sum(self.experiments[(v, a)] for a in values[v]), v))
        return x, min(values[x], key=lambda a: (self.experiments[(x, a)], str(a)))


n0, n1 = int(sys.argv[1]), int(sys.argv[2])
res = {"A": [0, 0, 0], "B": [0, 0, 0]}  # claims, false claims, found true effects
true_effects = 0
for seed in range(n0, n1):
    w = world(seed); obs = w["observed"]
    tr = {(x, xv): truth(w, x, xv) for x in obs for xv in (0, 1)}
    eff = {(x, y): abs(tr[(x, 1)][y] - tr[(x, 0)][y]) for x in obs for y in obs if x != y}
    true_effects += sum(e >= 0.1 for e in eff.values())
    for name, cls in (("A", CausalLayer), ("B", B)):
        rnd, layer = random.Random(seed * 7919 + 1), cls()
        for _ in range(1000):
            layer.observe(sample(w, rnd))
        for _ in range(20):
            x, xv = layer.next_experiment(obs, {v: [0, 1] for v in obs})
            for _ in range(20):
                rec = sample(w, rnd, do=(x, xv))
                layer.observe_intervention(x, xv, {k: v for k, v in rec.items() if k != x})
        for (x, y), e in eff.items():
            if layer.effect(x, y)["status"] == "causal":
                res[name][0] += 1; res[name][1] += e < 0.05; res[name][2] += e >= 0.1
for k, (c, f, t) in res.items():
    print(k, "claims", c, "false", f, "rate", round(f / max(c, 1), 4), "recall", round(t / max(true_effects, 1), 4))
