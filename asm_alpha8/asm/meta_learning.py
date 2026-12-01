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
