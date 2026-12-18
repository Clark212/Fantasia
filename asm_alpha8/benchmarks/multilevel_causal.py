"""CAP1: causal learning with multi-level variables, on worlds cut from expert networks (variables with 2-4 states).

A world: 4-5 observed variables with every non-root ancestor included; the remaining root ancestors are hidden (one with
a single observed child is summed out of that child's table); values are state indices 0..k-1; the truth is the
network's own tables, by exact enumeration. ASM sees 1000 passive records, then 400 design records (rounds of 20; the
targets from `next_design`, every other variable set uniformly at random over its values).
Arms, on the same data:
  asm          `CausalLayer` (plain design tests) with `simulate_do_dist` / `plan_dist` (CAP1);
  binarized    every variable collapsed to "first state or not" and the binary Stage 5 stack (controlled designs,
               interaction tests, fused mechanisms) on that data: what ASM could do before CAP1; a value's probability
               is the binary one, split over the other states by their passive shares;
  correlation  P(y | x = a) from the passive records;
  marginal     P(y) from the passive records (no effect).
Scores: tv, the mean total-variation distance between predicted and true P(y | do(x = a)) over every ordered pair and
value; regret of a single-variable plan for 3 goals (y == a random non-first state), against the best true setting.
CAP2 (--cap2): arms asm_safe and asm_pool (`CausalLayer(passive_fusion=...)`), and tv_confounded, the tv over queries
whose true P(y | do(x = a)) differs from the true P(y | x = a) by more than .05.
The network "lab" gives CAP2's lab family (`lab_world`), where pooling passive records is biased; tv_pair is the tv of
P(child | do(parent)) for the confounded parent and child.
CAP3 (--cap3=RATE): imperfect tools (`tools`, `run_world_cap3`).
Usage: python benchmarks/multilevel_causal.py <network.bif | lab> <out.jsonl> --worlds=a:b [--cap2 | --cap3=RATE]
"""
import itertools
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asm.causal_layer import CausalLayer  # noqa: E402
from expert_worlds import ancestors, parse_bif  # noqa: E402

MAX_STATES, MAX_HIDDEN = 4, 2  # 0.6.1's battery may raise MAX_STATES (child needs 6)


def network(path: str) -> tuple[dict, dict, dict]:
    """(states count, parents, cpt {v: {parent value tuple: [probabilities]}}) over variables with 2-4 states whose
    ancestors all have 2-4 states; values are state indices."""
    states, parents, cpt = parse_bif(path)
    ok = {v for v, s in states.items() if 2 <= len(s) <= MAX_STATES}
    while True:
        keep = {v for v in ok if all(p in ok for p in parents[v])}
        if keep == ok:
            break
        ok = keep
    idx = lambda v, name: states[v].index(name)  # noqa: E731
    table = {v: {tuple(idx(p, s) for p, s in zip(parents[v], key)): probs for key, probs in cpt[v].items()} for v in ok}
    return {v: len(states[v]) for v in ok}, {v: list(parents[v]) for v in ok}, table


def world(path: str, seed: int) -> dict:
    k, parents, table = network(path)
    rnd = random.Random(f"multilevel:{path.rsplit('/', 1)[-1]}:{seed}")
    nonroot = sorted(v for v in parents if parents[v])
    for _ in range(10000):
        obs = set()
        for t in rnd.sample(nonroot, len(nonroot)):
            grown = obs | {t} | {a for a in ancestors(parents, t) if parents[a]}
            if len(grown) <= 5:
                obs = grown
            if len(obs) >= 4 and rnd.random() < 0.5:
                break
        hidden = sorted({a for v in obs for a in ancestors(parents, v)} - obs)
        if 4 <= len(obs) <= 5:
            w = {"seed": seed, "network": path.rsplit("/", 1)[-1], "observed": sorted(obs), "hidden": hidden,
                 "k": {v: k[v] for v in obs | set(hidden)}, "parents": {v: parents[v] for v in obs | set(hidden)},
                 "cpt": {v: dict(table[v]) for v in obs | set(hidden)}}
            for h in list(w["hidden"]):
                kids = [v for v in w["observed"] if h in w["parents"][v]]
                if len(kids) == 1:
                    fold(w, h, kids[0])
            if len(w["hidden"]) <= MAX_HIDDEN:
                order = []
                while len(order) < len(w["observed"]):
                    order += sorted(v for v in w["observed"] if v not in order and all(p in order or p in w["hidden"] for p in w["parents"][v]))
                w["order"] = order
                return w
    raise ValueError(f"no multi-level world in {path}")


def lab_world(seed: int) -> dict:
    """CAP2's lab family: 4 observed variables with 3 values, in a random order with each earlier one a parent with
    probability .5, and a hidden 3-value root H that drives a variable and one of its parents (a confounded mechanism).
    Sharp tables (Dirichlet .5)."""
    rnd = random.Random(f"multilevel:lab:{seed}")
    obs = [f"V{i}" for i in range(4)]
    parents = {v: [u for u in obs[:i] if rnd.random() < 0.5] for i, v in enumerate(obs)}
    child = rnd.choice(obs[1:])
    if not parents[child]:
        parents[child] = [rnd.choice(obs[:obs.index(child)])]
    for v in (child, rnd.choice(parents[child])):
        parents[v] = parents[v] + ["H"]
    parents["H"], k = [], {v: 3 for v in obs + ["H"]}

    def draw():
        g = [rnd.gammavariate(0.5, 1) + 1e-9 for _ in range(3)]
        return [x / sum(g) for x in g]
    cpt = {v: {key: draw() for key in itertools.product(range(3), repeat=len(parents[v]))} for v in obs + ["H"]}
    return {"seed": seed, "network": "lab", "observed": obs, "hidden": ["H"], "k": k, "parents": parents, "cpt": cpt,
            "order": obs}


def fold(w: dict, h: str, child: str) -> None:
    ph, ps = w["cpt"][h][()], w["parents"][child]
    i, rest = ps.index(h), [p for p in ps if p != h]
    new = {}
    for key in itertools.product(*[range(w["k"][p]) for p in rest]):
        rows = [w["cpt"][child][key[:i] + (hv,) + key[i:]] for hv in range(w["k"][h])]
        new[key] = [sum(ph[hv] * rows[hv][a] for hv in range(w["k"][h])) for a in range(w["k"][child])]
    w["cpt"][child], w["parents"][child] = new, rest
    w["hidden"].remove(h)
    del w["cpt"][h], w["parents"][h], w["k"][h]


def dist(w: dict, v: str, vals: dict) -> list:
    return w["cpt"][v][tuple(vals[p] for p in w["parents"][v])]


def sample(w: dict, rnd, setting: dict | None = None) -> dict:
    vals = {}
    for v in w["hidden"] + w["order"]:
        if setting and v in setting:
            vals[v] = setting[v]
            continue
        u, acc, probs = rnd.random(), 0.0, dist(w, v, vals)
        vals[v] = next((a for a, p in enumerate(probs) if (acc := acc + p) >= u), len(probs) - 1)
    return {v: vals[v] for v in w["observed"]}


def truth(w: dict, setting: dict, given: dict | None = None) -> dict:
    """{y: [P(y = a | do(setting), given)]} for every observed y, by enumeration (CAP2: `given` conditions, as seeing)."""
    names = w["hidden"] + w["order"]
    out = {y: [0.0] * w["k"][y] for y in w["observed"]}
    for vals_t in itertools.product(*[range(w["k"][v]) for v in names]):
        vals, p = dict(zip(names, vals_t)), 1.0
        for v in names:
            p *= (1.0 if vals[v] == setting[v] else 0.0) if v in setting else dist(w, v, vals)[vals[v]]
            if p == 0.0:
                break
        if p and given and any(vals[g] != gv for g, gv in given.items()):
            p = 0.0
        if p:
            for y in w["observed"]:
                out[y][vals[y]] += p
    z = sum(out[w["observed"][0]])
    return {y: [q / z for q in ps] for y, ps in out.items()} if z > 0 else None  # None: `given` is impossible


def tools(w: dict, seed: int, rate: float) -> dict:
    """CAP3: imperfect tools. With probability `rate` the tool that sets x also pushes one other observed variable z:
    {x: (z, [z's value for each of x's values])}; the push takes effect with probability .7 when z is not itself set."""
    rnd, obs = random.Random(f"tools:{seed}"), w["observed"]
    out = {}
    for x in obs:
        if rnd.random() < rate:
            z = rnd.choice([v for v in obs if v != x])
            out[x] = (z, [rnd.randrange(w["k"][z]) for _ in range(w["k"][x])])
    return out


def learn(w: dict, seed: int, binary: bool = False, tool: dict | None = None, passive_w: dict | None = None,
          rounds: int = 20, layer: CausalLayer | None = None, passive_total: int = 1000, goal: str | None = None,
          design: str = "coverage", per_round: int = 20, **kw) -> CausalLayer:
    obs = w["observed"]
    push = random.Random(seed * 7919 + 5)
    rnd, coin = random.Random(seed * 7919 + 1), random.Random(seed * 7919 + 3)
    conv = (lambda r: {v: int(x == 0) for v, x in r.items()}) if binary else (lambda r: r)  # noqa: E731
    if layer is None:
        layer = (CausalLayer(controlled=True, interactions=True, mechanism_model="fused") if binary else CausalLayer(**kw))
    for _ in range(rounds):  # 0.6.2: fewer rounds = a smaller design budget (20 records each); passive stays 1000
        for _ in range(passive_total // rounds):  # 0.6.3: few examples = fewer passive records too
            layer.observe(conv(sample(passive_w or w, rnd)))  # 0.6.1: passive records may come from another environment
        if design == "random":  # 0.6.7 control: a random target, everything else randomized
            t = random.Random(f"random-design:{seed}:{layer.clock}").choice(obs)
            targets, randomized = [t], [v for v in obs if v != t]
        else:
            targets, randomized = layer.next_design(obs) if goal is None else layer.next_design(obs, goal=goal)
        for _ in range(per_round):  # 0.6.2 second attempt: design records per round (default 20)
            setting = {v: coin.randrange(w["k"][v]) for v in randomized}
            forced = dict(setting)
            for x in sorted(setting):  # CAP3: off-target pushes of imperfect tools (none when `tool` is None)
                z, g = (tool or {}).get(x, (None, None))
                if z is not None and z not in forced and push.random() < 0.7:
                    forced[z] = g[setting[x]]
            rec = sample(w, rnd, forced)
            layer.observe_design(conv(setting), {t: conv(rec)[t] for t in targets})
    return layer


def run_world(path: str, seed: int, n_goals: int = 3, cap2: bool = False) -> dict:
    w = lab_world(seed) if path == "lab" else world(path, seed)
    obs = w["observed"]
    queries = [(x, a) for x in obs for a in range(w["k"][x])]
    true = {q: truth(w, {q[0]: q[1]}) for q in queries}
    asm, binl = learn(w, seed), learn(w, seed, binary=True)
    prnd = random.Random(seed * 7919 + 7)  # the baselines' own 1000 passive records
    passive = [sample(w, prnd) for _ in range(1000)]
    pshare = {v: [sum(r[v] == a for r in passive) / len(passive) for a in range(w["k"][v])] for v in obs}

    def corr(x, a, y):
        rows = [r for r in passive if r[x] == a]
        return [sum(r[y] == b for r in rows) / len(rows) if rows else pshare[y][b] for b in range(w["k"][y])]

    def binarized(x, a, y):
        p0 = binl.simulate_do({x: int(a == 0)}, y, obs)  # binary value 1 means "first state"
        rest = sum(pshare[y][1:]) or 1.0
        return [p0] + [(1 - p0) * pshare[y][b] / rest for b in range(1, w["k"][y])]
    layer_pred = lambda lay: lambda x, a, y: [lay.simulate_do_dist({x: a}, y, obs).get(b, 0.0) for b in range(w["k"][y])]  # noqa: E731
    preds = {"asm": layer_pred(asm), "binarized": binarized, "correlation": corr, "marginal": lambda x, a, y: pshare[y]}
    if cap2:  # CAP2: passive records in the mechanisms, safely (unless biased) and always (pooled)
        preds |= {f"asm_{m}": layer_pred(learn(w, seed, passive_fusion=m)) for m in ("safe", "pool")}
    tv = {arm: [] for arm in preds}
    tvc = {arm: [] for arm in preds}  # CAP2: queries whose truth differs from seeing (confounded) by more than .05
    tvd = lambda p, t: 0.5 * sum(abs(pi - ti) for pi, ti in zip(p, t))  # noqa: E731
    pair = [v for v in obs if "H" in w["parents"][v]] if w["network"] == "lab" else []  # the confounded mechanism
    tvp = {arm: [tvd(f(pair[0], a, pair[1]), true[(pair[0], a)][pair[1]]) for a in range(3)] for arm, f in preds.items()} if pair else {}
    for x, a in queries:
        seen = truth(w, {}, {x: a}) if cap2 else None
        for y in obs:
            if y != x:
                for arm, f in preds.items():
                    p = f(x, a, y)
                    tv[arm].append(tvd(p, true[(x, a)][y]))
                    if seen and tvd(seen[y], true[(x, a)][y]) > 0.05:
                        tvc[arm].append(tvd(p, true[(x, a)][y]))
    q = random.Random(f"goals:{seed}")
    regret = {arm: [] for arm in preds}
    for _ in range(n_goals):
        y = q.choice(obs)
        goal = q.randrange(1, w["k"][y])
        cands = [(x, a) for x, a in queries if x != y]
        value = {c: true[c][y][goal] for c in cands}
        best = max(value.values())
        for arm, f in preds.items():
            choice = max(cands, key=lambda c: (f(c[0], c[1], y)[goal], -cands.index(c)))
            regret[arm].append(best - value[choice])
    return {"world": w["seed"], "network": w["network"], "observed": obs, "levels": [w["k"][v] for v in obs],
            "hidden": w["hidden"], "arms": {arm: {"tv": round(sum(tv[arm]) / len(tv[arm]), 5),
                                                 "regret": round(sum(regret[arm]) / len(regret[arm]), 5),
                                                 **({"tv_confounded": round(sum(tvc[arm]) / len(tvc[arm]), 5),
                                                     "n_confounded": len(tvc[arm])} if cap2 and tvc[arm] else {}),
                                                 **({"tv_pair": round(sum(tvp[arm]) / 3, 5)} if pair else {})}
                                           for arm in preds}}


def run_world_cap3(path: str, seed: int, rate: float) -> dict:
    """CAP3: arms asm_safe (CAP2's mechanisms, perfect-intervention assumption) and asm_corrob (`corroborate=True`) on
    data from imperfect tools; asm_clean (asm_safe on perfect tools) as a reference. Scores: directed edges among the
    observed variables against the world's direct edges (precision, recall), and tv over the clean do-queries."""
    w = lab_world(seed) if path == "lab" else world(path, seed)
    obs, tool = w["observed"], tools(w, seed, rate)
    truth_edges = {(p, v) for v in obs for p in w["parents"][v] if p in obs}
    true = {(x, a): truth(w, {x: a}) for x in obs for a in range(w["k"][x])}
    layers = {"asm_safe": learn(w, seed, tool=tool, passive_fusion="safe"),
              "asm_corrob": learn(w, seed, tool=tool, passive_fusion="safe", corroborate=True),
              "asm_clean": learn(w, seed, passive_fusion="safe")}
    arms = {}
    for arm, lay in layers.items():
        edges = set(lay.causal_graph(obs))
        tv = [0.5 * sum(abs(lay.simulate_do_dist({x: a}, y, obs).get(b, 0.0) - t) for b, t in enumerate(true[(x, a)][y]))
              for (x, a) in true for y in obs if y != x]
        arms[arm] = {"tv": round(sum(tv) / len(tv), 5), "claims": len(edges), "correct": len(edges & truth_edges),
                     "precision": round(len(edges & truth_edges) / len(edges), 5) if edges else None,
                     "recall": round(len(edges & truth_edges) / len(truth_edges), 5) if truth_edges else None}
    return {"world": seed, "network": w["network"], "observed": obs, "rate": rate, "true_edges": len(truth_edges),
            "off_target": {x: z for x, (z, _) in tool.items()}, "arms": arms}


def main():
    path, out = sys.argv[1], Path(sys.argv[2])
    a, b = (int(x) for x in next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--worlds=")), "0:1").split(":"))
    done = {json.loads(line)["world"] for line in out.open()} if out.exists() else set()
    with out.open("a") as fh:
        for seed in range(a, b):
            if seed not in done:
                rate = next((float(x.split("=", 1)[1]) for x in sys.argv if x.startswith("--cap3=")), None)
                rec = run_world_cap3(path, seed, rate) if rate is not None else run_world(path, seed, cap2="--cap2" in sys.argv)
                fh.write(json.dumps(rec) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()
