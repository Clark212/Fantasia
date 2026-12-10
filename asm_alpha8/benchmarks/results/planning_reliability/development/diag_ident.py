"""0.6.7 development: where a goal-directed plan is flagged identified but no action helps by more than .05, is the
chosen variable a true ancestor of the goal, and how large is the predicted gain? Usage: diag_ident.py <bif|lab> a:b [option ...]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import multilevel_causal as M  # noqa: E402
from planning_battery import goals  # noqa: E402
from strategy_hardening import CONDITIONS, shifted  # noqa: E402


def ancestors(w, y):
    out, stack = set(), list(w["parents"][y])
    while stack:
        v = stack.pop()
        if v not in out:
            out.add(v)
            stack += w["parents"].get(v, [])
    return out


EXTRA = {o: True for o in sys.argv[3:]}  # CausalLayer options, e.g. level_correction
path, (a, b) = sys.argv[1], (int(x) for x in sys.argv[2].split(":"))
for base in range(a, b):
    w = M.lab_world(base) if path == "lab" else M.world(path, base)
    obs, seen = w["observed"], M.truth(w, {})
    for env, rate in CONDITIONS:
        kw = {"tool": M.tools(w, base, rate), "passive_w": shifted(w, base) if env == "shifted" else None}
        for y, g in goals(w):
            layer = M.learn(w, base, goal=y, rounds=8, passive_total=800, passive_fusion="safe", **kw, **EXTRA)
            rep = layer.plan_report(y, obs, g)
            top = max(M.truth(w, {x: v})[y][g] for x in obs if x != y for v in range(w["k"][x]))
            if rep["identified"] and top - seen[y][g] <= 0.05:
                x, v = next(iter(rep["setting"].items()))
                print(base, env, rate, y, x, "true-anc" if x in ancestors(w, y) else "NOT-anc",
                      f"pred gain {rep['p'] - rep['baseline']:+.3f} true gain {M.truth(w, {x: v})[y][g] - seen[y][g]:+.3f}")
