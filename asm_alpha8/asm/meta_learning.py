"""0.6.0 Meta-Learning Foundation: a prior learned from earlier learning.

`PopulationPrior` learns from finished tasks of related systems: systems with the same variables and causal structure
whose mechanisms vary from one system to the next (machines of one model, patients, sites). From the earlier tasks'
own records (never the truth) it learns:
  - the consensus graph: the edges found in at least half of the earlier tasks;
  - per mechanism cell P(v = 1 | do(parents = c)): the population mean and how much systems differ (the between-task
    variance tau^2), by random-effects meta-analysis (DerSimonian-Laird) over the tasks' design frequencies.
A new system (`CausalLayer(population=...)`) combines its own estimate with the population's by precision: the
population counts with variance tau^2 + the uncertainty of its mean, so the learned spread decides how much is borrowed.

The guards, from the new system's own design records (cells grouped by the consensus graph), against the population:
  - task: if the standardized differences (chi-square over all cells) reject membership at level `alpha`, nothing is
    borrowed, neither edges nor mechanisms;
  - variable: a variable whose own cells reject the population (Bonferroni over the variables) keeps its own estimate.
"""
from __future__ import annotations

import math
from collections import Counter
from statistics import NormalDist


def chi2_sf(x: float, df: int) -> float:
    """P(chi-square with df degrees of freedom > x), Wilson-Hilferty approximation."""
    if df <= 0:
        return 1.0
    z = ((max(x, 0.0) / df) ** (1 / 3) - (1 - 2 / (9 * df))) / math.sqrt(2 / (9 * df))
    return 1 - NormalDist().cdf(z)


def rate(k: int, n: int) -> tuple[float, float]:
    """A cell's smoothed frequency and its sampling variance."""
    p = (k + 1) / (n + 2)
    return p, p * (1 - p) / (n + 2)


class PopulationPrior:
    def __init__(self, alpha: float = 0.01, bias_prior: bool = False) -> None:
        self.alpha = float(alpha)
        self.bias_prior = bool(bias_prior)  # 0.6.0 b: also learn how biased each variable's passive data are
        self.layers: list = []  # the finished tasks' causal layers
        self._cache: dict = {}

    @property
    def tasks(self) -> int:
        return len(self.layers)

    def state(self) -> dict:
        """INT1: the population as JSON-ready data (the earlier systems' layers)."""
        return {"alpha": self.alpha, "bias_prior": self.bias_prior, "layers": [layer.state() for layer in self.layers]}

    @classmethod
    def from_state(cls, state: dict):
        from .causal_layer import CausalLayer
        prior = cls(state["alpha"], state["bias_prior"])
        prior.layers = [CausalLayer.from_state(s) for s in state["layers"]]
        return prior

    def record(self, layer, variables: list[str]) -> None:
        """Add a finished task of the population. A detached copy is kept (INT1: a layer that itself borrows from this
        population, as the engine's current layer does, would otherwise refer back to it)."""
        if getattr(layer, "population", None) is not None:
            from .causal_layer import CausalLayer
            layer = CausalLayer.from_state(layer.state())
        layer.causal_graph(list(variables))
        self.layers.append(layer)
        self._cache = {}

    def consensus(self, variables: list[str]) -> set:
        key = ("graph", tuple(variables))
        if key not in self._cache:
            votes: dict = {}
            for layer in self.layers:
                for e in layer.causal_graph(list(variables)):
                    votes[e] = votes.get(e, 0) + 1
            self._cache[key] = {e for e, n in votes.items() if 2 * n >= len(self.layers)}
        return self._cache[key]

    @staticmethod
    def _pool(obs: list[tuple[float, float]]) -> tuple[float, float, float]:
        """Random-effects pooling (DerSimonian-Laird) of (frequency, sampling variance) pairs:
        (mean, between-task variance tau^2, variance of the mean)."""
        w = [1 / s for _, s in obs]
        mean = sum(wi * p for wi, (p, _) in zip(w, obs)) / sum(w)
        q = sum(wi * (p - mean) ** 2 for wi, (p, _) in zip(w, obs))
        denom = sum(w) - sum(wi * wi for wi in w) / sum(w)
        tau2 = max(0.0, (q - (len(obs) - 1)) / denom) if denom > 0 else 0.0
        w = [1 / (s + tau2) for _, s in obs]
        return sum(wi * p for wi, (p, _) in zip(w, obs)) / sum(w), tau2, 1 / sum(w)

    def cell(self, v: str, parents: list[str], cfg: tuple) -> tuple[float, float, float] | None:
        """(population mean, between-task variance tau^2, variance of the mean) of P(v = 1 | do(parents = cfg))."""
        key = ("cells", v, tuple(parents))
        if key not in self._cache:
            self._cache[key] = [layer._cells(layer._rows(v), parents) for layer in self.layers]
        obs = [rate(c[1], c[0]) for cells in self._cache[key] if (c := cells.get(cfg)) and c[0]]
        return self._pool(obs) if obs else None

    def passive_bias(self, v: str, parents: list[str]) -> float | None:
        """The squared bias of v's passive frequencies against its designs, pooled over the earlier systems' gaps."""
        key = ("bias", v, tuple(parents))
        if key not in self._cache:
            gaps = []
            for layer in self.layers:
                design = [(st, val) for st, val in layer._rows(v) if all(p in st for p in parents)]
                passive = [(r, r[v]) for r in layer.passive_rows if v in r and all(p in r for p in parents)]
                if design and passive:
                    gaps += layer._fused(design, passive, parents).gaps
            self._cache[key] = max(0.0, sum(gaps) / len(gaps)) if gaps else None
        return self._cache[key]

    @staticmethod
    def _passive(layer, variables: list[str]) -> dict:
        """Passive counts (ones, records): each variable's P(v = 1) and each pair's P(a = b)."""
        rows, out = layer.passive_rows, {}
        for v in variables:
            out[(v,)] = (sum(r[v] == 1 for r in rows if v in r), sum(v in r for r in rows))
        for i, a in enumerate(variables):
            for b in variables[i + 1:]:
                both = [r for r in rows if a in r and b in r]
                out[(a, b)] = (sum(r[a] == r[b] for r in both), len(both))
        return out

    def misfit(self, layer, variables: list[str]) -> tuple[float, dict]:
        """(p-value that the layer's system belongs to the population, {variable: Bonferroni p-value}).
        A variable's p-value compares its own design cells (grouped by the consensus graph) with the population's;
        the task's pools the cells of the variables not rejected and the passive frequencies among them."""
        edges, per_var = self.consensus(variables), {}

        def term(k, n, pop):
            p, s = rate(k, n)
            return (p - pop[0]) ** 2 / (s + pop[1] + pop[2])
        for v in variables:
            parents = sorted(a for a, b in edges if b == v)
            terms = [term(k, n, pop) for cfg, (n, k) in layer._cells(layer._rows(v), parents).items()
                     if n and (pop := self.cell(v, parents, cfg))]
            per_var[v] = (sum(terms), len(terms))
        p_var = {v: min(1.0, chi2_sf(s, d) * len(variables)) for v, (s, d) in per_var.items()}
        keep = {v for v, p in p_var.items() if p >= self.alpha}
        key = ("passive", tuple(variables))
        if key not in self._cache:
            past = [self._passive(layer, variables) for layer in self.layers]
            self._cache[key] = {k: self._pool([rate(*p[k]) for p in past if p[k][1]]) for k in past[0] if any(p[k][1] for p in past)}
        terms = [term(k, n, self._cache[key][c]) for c, (k, n) in self._passive(layer, variables).items()
                 if n and c in self._cache[key] and set(c) <= keep]
        stat = sum(s for v, (s, _) in per_var.items() if v in keep) + sum(terms)
        df = sum(d for v, (_, d) in per_var.items() if v in keep) + len(terms)
        return chi2_sf(stat, df), p_var


# EXT3: a claim prior learned from earlier systems of the same domain (per-claim false-claim control).
EFFECT_GRID = [i / 20 for i in range(20)]  # effect magnitudes 0, .05, ..., .95
EFFECT_VAGUE = [0.5] + [0.5 / 19] * 19


def _effect_lik(d: float, se: float) -> list[float]:
    """Density of an observed effect magnitude d at each grid magnitude (folded normal)."""
    se = max(se, 1e-6)
    return [(math.exp(-0.5 * ((d - g) / se) ** 2) + math.exp(-0.5 * ((d + g) / se) ** 2)) / se for g in EFFECT_GRID]


class ClaimPrior:
    """How often a tested pair has an effect, and how large effects are, learned by empirical Bayes (a grid prior over
    effect magnitudes, EM) from the intervention contrasts of earlier systems (`CausalLayer.do`; never the truth).
    `CausalLayer(claim_prior=...)` then calls x -> y causal when the posterior probability of a nonzero effect is at
    least 1 - q, while the new system's own contrasts favour this prior over a vague one (Bayes factor > 1); otherwise
    the Bonferroni test is kept."""

    def __init__(self, q: float = 0.05) -> None:
        self.q, self.stats, self.tasks, self.weights = float(q), [], 0, list(EFFECT_VAGUE)

    def record(self, layer, variables: list[str]) -> None:
        self.stats += layer.do_stats(list(variables))
        self.tasks += 1
        self._fit()

    def state(self) -> dict:
        return {"q": self.q, "stats": self.stats, "tasks": self.tasks}

    @classmethod
    def from_state(cls, state: dict):
        prior = cls(state["q"])
        prior.stats, prior.tasks = [tuple(s) for s in state["stats"]], state["tasks"]
        if prior.tasks:
            prior._fit()
        return prior

    def _fit(self) -> None:
        rows, g = [_effect_lik(d, se) for d, se in self.stats], list(EFFECT_VAGUE)
        for _ in range(500):
            acc = [0.0] * len(g)
            for lik in rows:
                post = [a * b for a, b in zip(g, lik)]
                s = sum(post) or 1.0
                acc = [a + x / s for a, x in zip(acc, post)]
            g = [max(a / len(rows), 1e-12) for a in acc] if rows else g
        self.weights = g

    def p_effect(self, d: float, se: float) -> float:
        post = [a * b for a, b in zip(self.weights, _effect_lik(d, se))]
        return 1 - post[0] / (sum(post) or 1.0)

    def fits(self, stats: list[tuple[float, float]]) -> bool:
        """Do these contrasts favour the learned prior over the vague one?"""
        lb = 0.0
        for d, se in stats:
            lik = _effect_lik(d, se)
            lb += math.log(max(sum(w * x for w, x in zip(self.weights, lik)), 1e-300))
            lb -= math.log(max(sum(w * x for w, x in zip(EFFECT_VAGUE, lik)), 1e-300))
        return bool(stats) and lb > 0


class MultiPopulationPrior:
    """0.6.3 Learning From Few Examples: 0.6.0's population prior for variables with any number of values. From
    earlier related systems (finished CausalLayers): a consensus graph (edges in at least half of them) and, per
    mechanism cell, the random-effects (DerSimonian-Laird) pooled distribution of the variable's values. A new system
    borrows it in `CausalLayer.mechanism_dist` and `causal_graph`, unless the guards (`misfit`, chi-square at `alpha`,
    Bonferroni over variables) say a variable, or the whole system, does not belong."""

    def __init__(self, alpha: float = 0.01, guards: bool = True, passive_guard: bool = False) -> None:
        self.alpha, self.guards = float(alpha), bool(guards)
        self.passive_guard = bool(passive_guard)  # also test the system's passive records (more power, few examples)
        self.layers: list = []
        self.bias_prior = False  # the binary path's passive-bias prior does not apply
        self._cache: dict = {}

    @property
    def tasks(self) -> int:
        return len(self.layers)

    def record(self, layer, variables: list[str]) -> None:
        if getattr(layer, "population", None) is not None:  # 0.6.5: a detached copy (as PopulationPrior.record)
            from .causal_layer import CausalLayer
            layer = CausalLayer.from_state(layer.state())
        layer.causal_graph(list(variables))
        self.layers.append(layer)
        self._cache = {}

    def state(self) -> dict:
        """0.6.5: the population as JSON-ready data, for the engine's memory."""
        return {"alpha": self.alpha, "guards": self.guards, "passive_guard": self.passive_guard,
                "layers": [layer.state() for layer in self.layers]}

    @classmethod
    def from_state(cls, state: dict):
        from .causal_layer import CausalLayer
        prior = cls(state["alpha"], state["guards"], state["passive_guard"])
        prior.layers = [CausalLayer.from_state(s) for s in state["layers"]]
        return prior

    def consensus(self, variables: list[str]) -> set:
        key = ("graph", tuple(variables))
        if key not in self._cache:
            votes: dict = {}
            for layer in self.layers:
                for e in layer.causal_graph(list(variables)):
                    votes[e] = votes.get(e, 0) + 1
            self._cache[key] = {e for e, n in votes.items() if 2 * n >= len(self.layers)}
        return self._cache[key]

    def cell_dist(self, v: str, parents: list[str], cfg: tuple, dom: list):
        """({value: pooled P(v = value | do(parents = cfg))}, mean between-system variance, mean variance of the mean),
        or None when no earlier system saw the cell."""
        key = ("cell", v, tuple(parents), cfg)
        if key not in self._cache:
            obs = {a: [] for a in dom}
            for layer in self.layers:
                c = Counter(val for st, val in layer._rows(v) if all(p in st for p in parents)
                            and tuple(st[p] for p in parents) == cfg)
                n = sum(c.values())
                if n:
                    for a in dom:
                        p = (c[a] + 0.5) / (n + 0.5 * len(dom))
                        obs[a].append((p, p * (1 - p) / n))
            if not obs[dom[0]]:
                self._cache[key] = None
            else:
                pooled = {a: PopulationPrior._pool(o) for a, o in obs.items()}
                z = sum(m for m, _, _ in pooled.values())
                self._cache[key] = ({a: m / z for a, (m, _, _) in pooled.items()},
                                    sum(t for _, t, _ in pooled.values()) / len(dom),
                                    sum(s for _, _, s in pooled.values()) / len(dom))
        return self._cache[key]

    def misfit(self, layer, variables: list[str]) -> tuple[float, dict]:
        """(p-value that the system belongs, {variable: Bonferroni p-value}). Record by record, so it works with one
        record per cell (few examples): each own design record's surprise -log m(value) under the pooled cell
        distribution m, against its expectation (m's entropy) and variance if the system belonged; one-sided z-tests,
        per variable (Bonferroni) and over the variables not rejected. No guards: 1."""
        if not self.guards:
            return 1.0, {v: 1.0 for v in variables}
        edges, stats = self.consensus(variables), {}
        for v in variables:
            parents, dom = sorted(a for a, b in edges if b == v), layer.domain(v)
            excess = var = 0.0
            for st, val in layer._rows(v):
                if not all(p in st for p in parents):
                    continue
                pop = self.cell_dist(v, parents, tuple(st[p] for p in parents), dom)
                if pop is None:
                    continue
                m = {a: max(q, 1e-6) for a, q in pop[0].items()}
                h = -sum(q * math.log(q) for q in m.values())
                excess += -math.log(m.get(val, 1e-6)) - h
                var += sum(q * math.log(q) ** 2 for q in m.values()) - h * h
            stats[v] = (excess, var)
        z = lambda e, s: e / math.sqrt(s) if s > 0 else 0.0  # noqa: E731
        p_var = {v: 1 - NormalDist().cdf(z(e, s)) for v, (e, s) in stats.items()}
        if self.passive_guard:  # and the passive frequencies, against the earlier systems' pooled passive distribution
            p_var = {v: min(p, self._passive_p(layer, v)) * 2 for v, p in p_var.items()}  # (Bonferroni over the two)
        p_var = {v: min(1.0, p * len(variables)) for v, p in p_var.items()}
        keep = {v for v, p in p_var.items() if p >= self.alpha}
        e, s = sum(stats[v][0] for v in keep), sum(stats[v][1] for v in keep)
        return 1 - NormalDist().cdf(z(e, s)), p_var

    def _passive_p(self, layer, v: str) -> float:
        """p-value that v's passive frequencies match the earlier systems' (random effects: the between-system variance
        is allowed for, so a related system's natural spread is not a misfit)."""
        dom = layer.domain(v)
        key = ("passive", v, tuple(dom))
        if key not in self._cache:
            obs = {a: [] for a in dom}
            for past in self.layers:
                c = Counter(r[v] for r in past.passive_rows if v in r)
                n = sum(c.values())
                if n:
                    for a in dom:
                        q = (c[a] + 0.5) / (n + 0.5 * len(dom))
                        obs[a].append((q, q * (1 - q) / n))
            self._cache[key] = {a: PopulationPrior._pool(o) for a, o in obs.items()} if obs[dom[0]] else None
        pooled, c = self._cache[key], Counter(r[v] for r in layer.passive_rows if v in r)
        n = sum(c.values())
        if pooled is None or not n:
            return 1.0
        stat = sum((c[a] / n - m) ** 2 / (m * (1 - m) / n + t + s + 1e-9) for a, (m, t, s) in pooled.items())
        return chi2_sf(stat, len(dom) - 1)


class ConsolidatedPrior:
    """0.6.6 Knowledge Consolidation, across systems: earlier systems sorted into groups that agree, each group a
    MultiPopulationPrior (integration, with its guards), so that knowledge that contradicts is kept apart instead of
    pooled into one blurred prior. Systems are compared by the mean total-variation distance of their mechanism cells
    (P(v | do(parents)) over the parents of the consensus graph); the groups are the cut of the average-linkage tree
    that predicts the earlier systems best (`groups`).
    A new system borrows from the group under which its own records are least surprising (`surprise`), and only if
    that group's guards accept it. Provenance: every system has an id (`ids`), and `groups()` lists the members of each group.
    Correction: `forget(id)` removes a system's knowledge (the groups are recomputed).
    Note: the group chosen by the last `misfit` call serves `consensus` and `cell_dist` (one new system at a time)."""

    def __init__(self, alpha: float = 0.01, passive_guard: bool = True, guard: str = "predictive") -> None:
        self.alpha, self.passive_guard = float(alpha), bool(passive_guard)
        self.guard = guard  # 'test': the group's own guards; 'predictive': see `predictive`
        self.layers: list = []
        self.ids: list = []
        self.bias_prior = False
        self._groups = None
        self._active = None

    @property
    def tasks(self) -> int:
        return len(self.layers)

    def record(self, layer, variables: list[str], system_id=None) -> None:
        holder = MultiPopulationPrior()
        holder.record(layer, variables)  # (the detached copy and its graph)
        self.layers.append(holder.layers[0])
        self.ids.append(system_id if system_id is not None else len(self.ids))
        self.variables, self._groups, self._active = list(variables), None, None

    def forget(self, system_id) -> None:
        i = self.ids.index(system_id)
        del self.layers[i], self.ids[i]
        self._groups, self._active = None, None

    def state(self) -> dict:
        return {"alpha": self.alpha, "passive_guard": self.passive_guard, "ids": list(self.ids),
                "variables": getattr(self, "variables", []), "layers": [layer.state() for layer in self.layers]}

    @classmethod
    def from_state(cls, state: dict):
        from .causal_layer import CausalLayer
        prior = cls(state["alpha"], state["passive_guard"])
        prior.layers = [CausalLayer.from_state(s) for s in state["layers"]]
        prior.ids, prior.variables = list(state["ids"]), list(state["variables"])
        return prior

    def _cells(self, layer, edges: set) -> dict:
        out = {}
        for v in self.variables:
            parents, dom = sorted(a for a, b in edges if b == v), layer.domain(v)
            counts: dict = {}
            for st, val in layer._rows(v):
                if all(p in st for p in parents):
                    counts.setdefault(tuple(st[p] for p in parents), Counter())[val] += 1
            for cfg, c in counts.items():
                n = sum(c.values())
                out[(v, cfg)] = {a: (c[a] + 0.5) / (n + 0.5 * len(dom)) for a in dom}
        return out

    def distance(self, i: int, j: int, cells: list) -> float:
        shared = set(cells[i]) & set(cells[j])
        tv = [0.5 * sum(abs(cells[i][k][a] - cells[j][k].get(a, 0.0)) for a in cells[i][k]) for k in shared]
        return sum(tv) / len(tv) if tv else 1.0

    def groups(self) -> list[list]:
        """The groups, as lists of system ids. Candidate partitions are the cuts of an average-linkage tree (1 to 5
        groups); the cut chosen predicts the earlier systems best: the least total surprise of each system's records
        under the rest of its group (leave one out; a system alone is predicted as uniform)."""
        if self._groups is None:
            whole = MultiPopulationPrior()
            whole.layers = self.layers
            edges = whole.consensus(self.variables)
            cells = [self._cells(layer, edges) for layer in self.layers]
            n = len(self.layers)
            d = {(i, j): self.distance(i, j, cells) for i in range(n) for j in range(i + 1, n)}
            clusters, cuts = [[i] for i in range(n)], {}
            while clusters:
                if len(clusters) <= 5:
                    cuts[len(clusters)] = [list(c) for c in clusters]
                if len(clusters) == 1:
                    break
                link = lambda a, b: sum(d[min(x, y), max(x, y)] for x in a for y in b) / (len(a) * len(b))  # noqa: E731
                _, a, b = min((link(a, b), ia, ib) for ia, a in enumerate(clusters)
                              for ib, b in enumerate(clusters) if ia < ib)
                clusters[a] = clusters[a] + clusters[b]
                del clusters[b]

            def loo(cut):
                total = 0.0
                for members in cut:
                    for i in members:
                        g = MultiPopulationPrior()
                        g.layers = [self.layers[j] for j in members if j != i]
                        total += self.surprise(g, self.layers[i], self.variables)
                return total
            best = min(sorted(cuts), key=lambda k: loo(cuts[k]))
            self._groups = []
            for members in cuts[best]:
                g = MultiPopulationPrior(self.alpha, passive_guard=self.passive_guard)
                g.layers = [self.layers[i] for i in sorted(members)]
                self._groups.append(([self.ids[i] for i in sorted(members)], g))
        return [ids for ids, _ in self._groups]

    @staticmethod
    def surprise(g, layer, variables: list[str]) -> float:
        """Total surprise -log P of the new system's records under group g: design records under g's pooled cells
        (parents from g's consensus graph), passive records under g's mean passive frequencies; a record g has no
        cell for counts as uniform, so every group is scored on the same records."""
        edges, total = (g.consensus(variables) if g.layers else set()), 0.0
        for v in variables:
            parents, dom = sorted(a for a, b in edges if b == v), layer.domain(v)
            if not g.layers:
                total += math.log(len(dom)) * (len(layer._rows(v)) + sum(v in r for r in layer.passive_rows))
                continue
            for st, val in layer._rows(v):
                pop = g.cell_dist(v, parents, tuple(st.get(p) for p in parents), dom) \
                    if all(p in st for p in parents) else None
                total -= math.log(max(pop[0].get(val, 0.0), 1e-6)) if pop else -math.log(len(dom))
            freq = Counter()
            for past in g.layers:
                c = Counter(r[v] for r in past.passive_rows if v in r)
                n = sum(c.values())
                for a in dom:
                    freq[a] += (c[a] + 0.5) / (n + 0.5 * len(dom)) / len(g.layers)
            total -= sum(math.log(max(freq[r[v]], 1e-6)) for r in layer.passive_rows if v in r)
        return total

    def misfit(self, layer, variables: list[str]) -> tuple[float, dict]:
        """The group under which the new system's records are least surprising serves it; its guards decide
        (p-value, {variable: p-value})."""
        self.groups()
        self._active = min(self._groups, key=lambda ig: self.surprise(ig[1], layer, variables))[1]
        return self.predictive(layer, variables) if self.guard == "predictive" else self._active.misfit(layer, variables)

    def predictive(self, layer, variables: list[str]) -> tuple[float, dict]:
        """A relative guard: a variable borrows only if the group predicts its design records better (less surprise)
        than the system's own records do, each record left out of its own cell (smoothed toward the variable's design
        distribution by 2 records, as `CausalLayer._own_dist`); the system borrows (edges too) if the group wins
        over all variables but the one it predicts worst (with three or more).
        As (p, {variable: p}) with p 1 (borrow) or 0."""
        edges, wins = self._active.consensus(variables), {}
        for v in variables:
            parents, dom, rows = sorted(a for a, b in edges if b == v), layer.domain(v), layer._rows(v)
            cells, total = {}, Counter(val for _, val in rows)
            for st, val in rows:
                if all(p in st for p in parents):
                    cells.setdefault(tuple(st[p] for p in parents), Counter())[val] += 1
            s_g = s_own = 0.0
            for cfg, c in cells.items():
                pop = self._active.cell_dist(v, parents, cfg, dom)
                n = sum(c.values())
                for val, k in c.items():
                    base = (total[val] - 1 + 1) / (sum(total.values()) - 1 + len(dom))
                    s_own -= k * math.log((k - 1 + 2 * base) / (n - 1 + 2))
                    s_g -= k * math.log(max(pop[0].get(val, 0.0), 1e-6)) if pop else k * math.log((k - 1 + 2 * base) / (n - 1 + 2))
            wins[v] = (s_g, s_own)
        p_var = {v: 1.0 if g <= o else 0.0 for v, (g, o) in wins.items()}
        loss = sorted((g - o for g, o in wins.values()), reverse=True)
        loss = loss[1:] if len(loss) >= 3 else loss  # one changed mechanism does not refuse the rest
        return (1.0 if any(p_var.values()) and sum(loss) <= 0 else 0.0), p_var

    def consensus(self, variables: list[str]) -> set:
        return self._active.consensus(variables) if self._active is not None else set()

    def cell_dist(self, v: str, parents: list[str], cfg: tuple, dom: list):
        return self._active.cell_dist(v, parents, cfg, dom) if self._active is not None else None
