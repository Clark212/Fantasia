"""0.6.2 development only: variants of design_values, run through priority_battery with the 'value' arm replaced."""
import sys, json, math
from pathlib import Path
sys.path.insert(0, '.'); sys.path.insert(0, 'benchmarks')
import asm.causal_layer as CL
import priority_battery as PB
variant, path, out, a, b, ms = sys.argv[1], sys.argv[2], Path(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
PB.M.MAX_STATES = ms
orig = CL.CausalLayer.design_values
def patched(self, variables):
    v = orig(self, variables)
    if variant == 'noreach' or variant == 'nodisc':
        edges = self.causal_graph(variables)
        st = {x: self.direct_causes(x, variables) for x in variables}
        op = {x: sum(s == 'undetermined' for u, s in st[x].items() if u != x) / max(1, len(variables) - 1) for x in variables}
        kids = {x: [q for p, q in edges if p == x] for x in variables}
        def reach(x):
            r, s = set(), list(kids[x])
            while s:
                u = s.pop()
                if u not in r: r.add(u); s += kids[u]
            return len(r)
        var = {x: (v[x] - op[x]) / (1 + reach(x)) for x in variables}
        return {x: (var[x] + op[x]) if variant == 'noreach' else (1 + reach(x)) * var[x] for x in variables}
    return v
CL.CausalLayer.design_values = patched
if variant == 'early':
    orig_nd = CL.CausalLayer.next_design
    def nd(self, variables):
        ms_ = self.min_support; self.min_support = max(2, ms_ // 2)
        try: return orig_nd(self, variables)
        finally: self.min_support = ms_
    CL.CausalLayer.next_design = nd
PB.ARMS = ("coverage", "value")
with out.open('w') as fh:
    for seed in range(a, b):
        fh.write(json.dumps(PB.run_world(path, seed)) + '\n')
