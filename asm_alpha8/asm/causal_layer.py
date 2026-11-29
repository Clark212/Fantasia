"""0.5.0 Causal Reasoning Foundation: seeing versus doing over discrete variables.

ASM keeps two kinds of evidence apart:
  - seeing: passive records of variable values, which give P(Y | X = x) (association);
  - doing: records of its own interventions do(X = x), which give P(Y | do(X = x)) (effect).
A link X -> Y is called causal only when interventions on X shift Y's distribution beyond a confidence interval
(Agresti-Caffo, for small samples; family-wise level `alpha`, Bonferroni over the pairs tested); an association without
interventions is reported as `associated_untested`, never as causal. An established effect is predicted from the
interventions, shrunk toward the no-effect default P(Y) (`prior_strength` pseudo-observations); every other intervention
is predicted with the no-effect default, never with the association, which a hidden common cause can create.
`next_experiment` spends an intervention budget on the variables whose associations are still unresolved.

0.5.1 Causal Relationship Discovery adds randomized designs: ASM sets every observed variable except a few targets to
independent random values. A randomized x that still shifts a target y is a direct cause of y among the observed
variables (the randomization cuts every other path into x, hidden common causes included, and every path through
another randomized variable). `next_design` takes as targets variables that passive data show to be mutually
unassociated, so one design tests several; `direct_causes` and `causal_graph` report the result.

0.5.2 Counterfactual Reasoning (binary variables): `counterfactual` answers "for this unit, what would y have been had
x been x'?" by abduction, action and prediction over the discovered graph. Each variable's mechanism
P(v = 1 | do(parents)) is estimated from the design records in which v was a target (its parents randomized).
Abduction keeps the unit's own randomness: under the threshold model v = [noise < P(v = 1 | parents)] with uniform
noise, an observed v = 1 puts the noise below its factual probability and v = 0 above it. The descendants of x are then
recomputed with that noise; everything else keeps its observed value.

0.5.3 Controlled Experimentation (`controlled=True`, binary variables): the test of x -> y is stratified on y's direct
causes already found (a pooled Agresti-Caffo difference across their value combinations). Every variable is randomized
independently, so this stays valid and removes their share of y's variance; it is repeated until no new cause appears.
`assignments` gives balanced designs: in each batch every randomized variable is 1 in exactly half of the records.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from statistics import NormalDist
from typing import Any


class CausalLayer:
    def __init__(self, *, min_support: int = 20, alpha: float = 0.05, negligible: float = 0.1,
                 prior_strength: float = 20.0, controlled: bool = False) -> None:
        self.controlled = bool(controlled)  # 0.5.3: stratify direct-cause tests on the direct causes already found
        self.min_support = max(2, int(min_support))  # records per value before a distribution is used in a test
        self.alpha = float(alpha)  # family-wise error over all pairs tested
        self.prior_strength = max(0.0, float(prior_strength))  # pseudo-observations of the no-effect default
        self.negligible = float(negligible)  # an effect smaller than this, confidently, is "no effect"
        self.marginal: dict[str, Counter] = defaultdict(Counter)  # passive P(Y)
        self.see: dict[tuple, Counter] = defaultdict(Counter)  # (x, x_value, y) -> counts of y's values
        self.do: dict[tuple, Counter] = defaultdict(Counter)  # (x, x_value, y) -> counts under do(x = x_value)
        self.experiments: Counter = Counter()  # (x, x_value) -> interventions made
        self.design: dict[tuple, Counter] = defaultdict(Counter)  # (x randomized, its value, y target) -> counts of y
        self.design_n: Counter = Counter()  # y -> design records with y as a target
        self.design_rows: dict[str, list] = defaultdict(list)  # y -> [(randomized values, y's value)]

    def observe(self, values: dict[str, Any]) -> None:
        """A passive record: nothing was set by ASM."""
        for y, vy in values.items():
            self.marginal[y][vy] += 1
            for x, vx in values.items():
                if x != y:
                    self.see[(x, vx, y)][vy] += 1

    def observe_intervention(self, target: str, value: Any, values: dict[str, Any]) -> None:
        """ASM set `target` to `value`; `values` is what it then observed (other variables)."""
        self.experiments[(target, value)] += 1
        for y, vy in values.items():
            if y != target:
                self.do[(target, value, y)][vy] += 1

    def observe_design(self, randomized: dict[str, Any], values: dict[str, Any]) -> None:
        """A randomized-design record: ASM set `randomized` to independent random values; `values` are the targets."""
        for y, vy in values.items():
            self.design_n[y] += 1
            self.design_rows[y].append((dict(randomized), vy))
            for x, vx in randomized.items():
                self.design[(x, vx, y)][vy] += 1

    @staticmethod
    def _dist(c: Counter) -> tuple[dict, int]:
        n = sum(c.values())
        return ({k: v / n for k, v in c.items()} if n else {}), n

    def p_see(self, y: str, x: str, x_value: Any) -> tuple[dict, int]:
        return self._dist(self.see[(x, x_value, y)])

    def p_do(self, y: str, x: str, x_value: Any) -> tuple[dict, int]:
        return self._dist(self.do[(x, x_value, y)])

    def predict_do(self, y: str, x: str, x_value: Any) -> dict:
        """P(y | do(x = x_value)). Where interventions establish x -> y as causal: their frequencies, shrunk toward the
        no-effect default P(y). Everywhere else: the no-effect default itself, the prediction consistent with no
        established effect (untested, inconclusive or no effect)."""
        c, base = self.do[(x, x_value, y)], self._dist(self.marginal[y])[0]
        n, k = sum(c.values()), self.prior_strength
        if not n or self.effect(x, y)["status"] != "causal":
            return {"p": base, "n": n, "source": "no_effect_default"}
        return {"p": {v: (c.get(v, 0) + k * base.get(v, 0.0)) / (n + k) for v in set(c) | set(base)}, "n": n,
                "source": "intervention"}

    def _z(self, table: dict) -> float:
        """The two-sided critical value with Bonferroni over the (x, y) pairs this table can test."""
        m = max(1, len({(x, y) for (x, _, y) in table}))
        return NormalDist().inv_cdf(1 - self.alpha / (2 * m))

    def _contrast(self, table: dict, y: str, x: str) -> tuple[float, float] | None:
        """(largest |P(y=v | x=a) - P(y=v | x=b)|, its Agresti-Caffo half-width) over x's values with enough support."""
        arms = [c for (xx, _, yy), c in table.items() if xx == x and yy == y and sum(c.values()) >= self.min_support]
        z, best = self._z(table), None
        for i in range(len(arms)):
            for j in range(i + 1, len(arms)):
                c1, c2 = arms[i], arms[j]
                n1, n2 = sum(c1.values()), sum(c2.values())
                for v in set(c1) | set(c2):
                    p1, p2 = (c1.get(v, 0) + 1) / (n1 + 2), (c2.get(v, 0) + 1) / (n2 + 2)
                    diff, half = abs(p1 - p2), z * (p1 * (1 - p1) / (n1 + 2) + p2 * (1 - p2) / (n2 + 2)) ** 0.5
                    if best is None or diff - half > best[0] - best[1]:
                        best = (diff, half)
        return best

    def effect(self, x: str, y: str) -> dict:
        """The causal status of x -> y: causal, no_effect, undetermined (interventions inconclusive),
        associated_untested, not_associated (passive data only, no association), or unknown."""
        done = self._contrast(self.do, y, x)
        if done is not None:
            diff, half = done
            status = "causal" if diff - half > 0 else "no_effect" if diff + half < self.negligible else "undetermined"
            return {"status": status, "do_difference": round(diff, 4), "interval": round(half, 4)}
        seen = self._contrast(self.see, y, x)
        if seen is None:
            return {"status": "unknown"}
        diff, half = seen
        status = "associated_untested" if diff - half > 0 else "not_associated" if diff + half < self.negligible else "unknown"
        return {"status": status, "see_difference": round(diff, 4), "interval": round(half, 4)}

    def _stratified(self, y: str, x: str, given: list[str]) -> tuple[float, float] | None:
        """(|pooled P(y=1 | x=1) - P(y=1 | x=0)| within strata of `given`, its half-width) from y's design records."""
        strata: dict[tuple, list] = defaultdict(lambda: [0, 0, 0, 0])  # n1, k1, n0, k0
        for setting, val in self.design_rows[y]:
            if x in setting and all(g in setting for g in given):
                cell = strata[tuple(setting[g] for g in given)]
                cell[0 if setting[x] else 2] += 1
                cell[1 if setting[x] else 3] += int(val == 1)
        if sum(c[0] for c in strata.values()) < self.min_support or sum(c[2] for c in strata.values()) < self.min_support:
            return None
        num = den = var = 0.0
        for n1, k1, n0, k0 in strata.values():
            if n1 and n0:
                p1, p0, w = (k1 + 1) / (n1 + 2), (k0 + 1) / (n0 + 2), n1 * n0 / (n1 + n0)
                num, den = num + w * (p1 - p0), den + w
                var += w * w * (p1 * (1 - p1) / (n1 + 2) + p0 * (1 - p0) / (n0 + 2))
        return (abs(num / den), self._z(self.design) * var ** 0.5 / den) if den else None

    def direct_causes(self, y: str, candidates: list[str]) -> dict[str, str]:
        """For each candidate x: direct (randomized x shifts y), not_direct (confidently below `negligible`),
        undetermined, or untested. Controlled: re-tested within strata of y's direct causes until none is added."""
        def status(c):
            return "untested" if c is None else "direct" if c[0] - c[1] > 0 else \
                "not_direct" if c[0] + c[1] < self.negligible else "undetermined"
        out = {x: status(self._contrast(self.design, y, x) if x != y else None) for x in candidates}
        while self.controlled:
            known = sorted(x for x, st in out.items() if st == "direct")
            redo = {x: status(self._stratified(y, x, known)) for x, st in out.items() if st != "direct" and known and x != y}
            out.update({x: st for x, st in redo.items() if st != "untested"})  # too sparse to stratify: keep the status
            if not any(st == "direct" for st in redo.values()):
                break
        return out

    @staticmethod
    def assignments(randomized: list[str], n: int, rnd) -> list[dict]:
        """n balanced design records: each randomized variable is 1 in exactly half (odd n: a coin decides the extra)."""
        cols = {}
        for v in randomized:
            col = [1] * (n // 2) + [0] * (n // 2) + ([rnd.randint(0, 1)] if n % 2 else [])
            rnd.shuffle(col)
            cols[v] = col
        return [{v: cols[v][i] for v in randomized} for i in range(n)]

    def causal_graph(self, variables: list[str]) -> list[tuple[str, str]]:
        """The direct causal edges (x, y) found so far."""
        return [(x, y) for y in variables for x, st in self.direct_causes(y, variables).items() if st == "direct"]

    def next_design(self, variables: list[str]) -> tuple[list[str], list[str]]:
        """(targets, randomized): the least-covered variable first, then every variable that passive data show to be
        unassociated with all targets chosen so far (in either direction), least covered first; the rest is randomized."""
        def apart(a: str, b: str) -> bool:
            return all((c := self._contrast(self.see, v, u)) is not None and c[0] + c[1] < self.negligible
                       for u, v in ((a, b), (b, a)))
        targets = []
        for v in sorted(variables, key=lambda v: (self.design_n[v], v)):
            if not targets or all(apart(v, t) for t in targets):
                targets.append(v)
        return targets, [v for v in variables if v not in targets]

    def mechanism(self, v: str, parents: list[str], config: dict) -> float:
        """P(v = 1 | do(parents = config)) from the design records where v was a target, smoothed toward v's mean
        there (2 pseudo-records); v's passive frequency when it was never a target."""
        rows = self.design_rows[v]
        if not rows:
            return self._dist(self.marginal[v])[0].get(1, 0.5)
        base = (sum(val for _, val in rows) + 1) / (len(rows) + 2)
        match = [val for setting, val in rows if all(setting.get(p) == config.get(p) for p in parents)]
        return (sum(match) + 2 * base) / (len(match) + 2)

    def counterfactual(self, unit: dict, x: str, x_value: int, y: str, variables: list[str],
                       abduction: bool = True) -> float:
        """P(y would have been 1 had x been x_value | the unit's observed values). Without abduction, the descendants
        get fresh noise: the model's interventional answer with the unit's non-descendants held fixed."""
        edges = self.causal_graph(variables)
        parents = {v: [a for a, b in edges if b == v] for v in variables}
        desc, stack = set(), [x]
        while stack:
            a = stack.pop()
            for b in [b for s, b in edges if s == a and b != x and b not in desc]:
                desc.add(b)
                stack.append(b)
        if y not in desc:
            return float(unit[y])
        order = []
        while len(order) < len(desc):  # topological within the descendants; a cycle falls back to name order
            ready = [v for v in sorted(desc - set(order)) if all(p not in desc or p in order for p in parents[v])]
            order.append((ready or sorted(desc - set(order)))[0])
        branches = [({**unit, x: x_value}, 1.0)]
        for v in order:
            pf = self.mechanism(v, parents[v], unit)
            lo, hi = (0.0, pf) if unit[v] else (pf, 1.0)
            grown = []
            for vals, w in branches:
                pc = self.mechanism(v, parents[v], vals)
                q = (max(0.0, min(hi, pc) - lo) / (hi - lo) if hi > lo else float(unit[v])) if abduction else pc
                grown += [({**vals, v: val}, w * pr) for val, pr in ((1, q), (0, 1 - q)) if pr > 0]
            branches = grown
        return sum(w for vals, w in branches if vals[y] == 1)

    def next_experiment(self, variables: list[str], values: dict[str, list]) -> tuple[str, Any]:
        """The intervention that resolves the most: the variable with the most associations that are untested or
        inconclusive, set to its least-tested value. Ties go to the variable intervened on least."""
        def need(x: str) -> int:
            return sum(self.effect(x, y)["status"] in ("associated_untested", "undetermined", "unknown") for y in variables if y != x)
        x = max(variables, key=lambda v: (need(v), -sum(self.experiments[(v, a)] for a in values[v]), v))
        return x, min(values[x], key=lambda a: (self.experiments[(x, a)], str(a)))
