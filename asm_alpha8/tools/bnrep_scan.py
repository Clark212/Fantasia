import json, sys, signal
from pathlib import Path
sys.path.insert(0, "benchmarks")
import multilevel_causal as M
out = {}
for f in sorted(Path(sys.argv[1]).glob("*.bif")):
    res = {}
    for ms in (4, 6):
        M.MAX_STATES = ms
        signal.alarm(20)
        try:
            k, par, _ = M.network(str(f))
            cuts = {tuple(M.world(str(f), b)["observed"]) for b in range(40)}
            res[ms] = {"vars": len(k), "distinct": len(cuts), "multilevel": any(n > 2 for n in k.values())}
        except Exception as e:
            res[ms] = str(type(e).__name__)
        finally:
            signal.alarm(0)
    out[f.stem] = res
json.dump(out, open(sys.argv[2], "w"), indent=1)
