"""G67c development: in 0.6.6's changed stream (coverage designs), which epochs does each memory keep active at the
end, by record kind, for the changed variable and the others, for epochs before and after the change?
Usage: diag_archive.py <bif|lab> a:b"""
import random
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import multilevel_causal as M  # noqa: E402
from consolidation_battery import KEEP_DESIGN, KEEP_PASSIVE, SESSIONS  # noqa: E402
from few_examples import mixed  # noqa: E402

path, (a, b) = sys.argv[1], (int(x) for x in sys.argv[2].split(":"))
c = Counter()
for base in range(a, b):
    w0 = M.lab_world(base) if path == "lab" else M.world(path, base)
    obs = w0["observed"]
    ch = random.Random(f"cons-t1:{base}").choice(obs)
    w1 = mixed(w0, random.Random(f"cons-t1-change:{base}"), 1.0, only={ch})
    for mem in ("split", "adaptive"):
        layer, change = M.CausalLayer(passive_fusion="safe"), None
        for t in range(SESSIONS):
            if t == SESSIONS // 2:
                change = layer.clock
            M.learn(w1 if t >= SESSIONS // 2 else w0, base * 1000 + 50 + t, layer=layer, rounds=2, passive_total=100)
            layer.consolidate(obs, KEEP_PASSIVE, KEEP_DESIGN, split=True, adaptive=mem == "adaptive")
        for e in layer.epochs:
            when = "before" if e["to"] < change else "after"
            for v in obs:
                kind = "changed" if v == ch else "other"
                c[(mem, kind, when, "design active")] += e["fit_design"][v]
                c[(mem, kind, when, "passive active")] += e["fit_passive"][v]
                c[(mem, kind, when, "n")] += 1
for k in sorted(c):
    print(k, c[k])
