"""Exploratory: how many missed edges would passive evidence add, and how many false ones? (seen worlds)"""
import sys, random
sys.path.insert(0, "/home/user/Fantasia/asm_alpha8"); sys.path.insert(0, "/home/user/Fantasia/asm_alpha8/benchmarks")
from causal_foundation import world
from causal_discovery import sample, independent, pc
from asm.causal_layer import CausalLayer
n0, n1 = int(sys.argv[1]), int(sys.argv[2])
tot = {"true": 0, "found": 0, "add_true": 0, "add_false": 0, "add_true_sign": 0, "add_false_sign": 0, "false_found": 0}
for seed in range(n0, n1):
    w = world(seed); obs = w["observed"]
    truth = {(p, v) for v in obs for p in w["parents"][v] if p in obs}
    rnd, coin = random.Random(seed * 7919 + 1), random.Random(seed * 7919 + 3)
    layer = CausalLayer(controlled=True, interactions=True, mechanism_model="fused")
    passive = [sample(w, rnd) for _ in range(1000)]
    for r in passive: layer.observe(r)
    for _ in range(20):
        targets, randomized = layer.next_design(obs)
        for s in CausalLayer.assignments(randomized, 20, coin):
            rec = sample(w, rnd, s); layer.observe_design(s, {t: rec[t] for t in targets})
    g = set(layer.causal_graph(obs))
    tot["true"] += len(truth); tot["found"] += len(g & truth); tot["false_found"] += len(g - truth)
    pdir, pund = pc(passive, obs)
    adj = {frozenset(e) for e in pdir} | set(pund)
    for y in obs:
        st = layer.direct_causes(y, obs)
        known = sorted(x for x, s in st.items() if s == "direct")
        for x in obs:
            if x == y or (x, y) in g or st.get(x) not in ("undetermined", "untested"):
                continue
            m = len(obs) * (len(obs) - 1)
            if frozenset((x, y)) not in adj or (y, x) in pdir:
                continue
            ok = (x, y) in truth
            tot["add_true" if ok else "add_false"] += 1
            d = layer.design_stat(y, x, []) if hasattr(layer, "design_stat") else None
            # direction check: the design contrast of x on y must exceed that of y on x
            sx = layer._stratified(y, x, []); sy = layer._stratified(x, y, [])
            if sx is not None and (sy is None or sx[0] > sy[0]):
                tot["add_true_sign" if ok else "add_false_sign"] += 1
print(tot)
