"""0.6.0 Meta-Learning Foundation: a prior learned from earlier learning.

`EffectPrior` collects, from finished causal tasks, the design contrast of every tested pair (x, y): the estimated
effect |P(y=1 | do x=1) - P(y=1 | do x=0)| of a randomized x on a target y, with its standard error (stratified on
y's direct causes when the layer is controlled). By empirical Bayes it fits how often a tested pair has an effect and
how strong effects usually are: a prior over the effect magnitude on a grid (0, .05, ..., .95), the observed magnitude
a folded normal around it, fitted by EM (nonparametric maximum likelihood). No truth is used, only ASM's own records.

A new task (`CausalLayer(effect_prior=...)`) then calls x a direct cause of y when the posterior probability of a
nonzero effect is at least 1 - `q` (a local false discovery rate of at most `q`), instead of the fixed Bonferroni
test. The guard: the learned rule is used only while the new task's own contrasts are better explained by the learned
prior than by a vague one (a Bayes factor above 1); otherwise ASM keeps its default test.
"""
from __future__ import annotations

import math

GRID = [i / 20 for i in range(20)]  # effect magnitudes
VAGUE = [0.5] + [0.5 / (len(GRID) - 1)] * (len(GRID) - 1)  # half no effect, the rest spread evenly


def _lik(d: float, se: float) -> list[float]:
    """Density of an observed magnitude d at each grid magnitude (folded normal)."""
    se = max(se, 1e-6)
    return [(math.exp(-0.5 * ((d - g) / se) ** 2) + math.exp(-0.5 * ((d + g) / se) ** 2)) / se for g in GRID]


class EffectPrior:
    def __init__(self, q: float = 0.05) -> None:
        self.q = float(q)
        self.stats: list[tuple[float, float]] = []  # (|effect|, standard error) of every tested pair of every task
        self.tasks = 0
        self.weights = list(VAGUE)

    def record(self, layer, variables: list[str]) -> None:
        """Add a finished task's contrasts (stratified on its own final direct causes when it is controlled)."""
        for y in variables:
            status = layer.direct_causes(y, variables)
            known = sorted(x for x, st in status.items() if st == "direct") if layer.controlled else []
            for x in variables:
                stat = layer.design_stat(y, x, [k for k in known if k != x])
                if stat is not None:
                    self.stats.append(stat)
        self.tasks += 1
        self.fit()

    def fit(self, iterations: int = 500) -> None:
        rows = [_lik(d, se) for d, se in self.stats]
        g = list(VAGUE)
        for _ in range(iterations):
            acc = [0.0] * len(GRID)
            for lik in rows:
                post = [a * b for a, b in zip(g, lik)]
                s = sum(post) or 1.0
                for j, x in enumerate(post):
                    acc[j] += x / s
            g = [max(a / len(rows), 1e-12) for a in acc] if rows else g
        self.weights = g

    def p_effect(self, d: float, se: float) -> float:
        """Posterior probability that the effect is not zero."""
        post = [a * b for a, b in zip(self.weights, _lik(d, se))]
        return 1 - post[0] / (sum(post) or 1.0)

    def log_bayes_factor(self, stats: list[tuple[float, float]]) -> float:
        """log P(stats | learned prior) - log P(stats | vague prior)."""
        out = 0.0
        for d, se in stats:
            lik = _lik(d, se)
            a, b = sum(w * x for w, x in zip(self.weights, lik)), sum(w * x for w, x in zip(VAGUE, lik))
            out += math.log(max(a, 1e-300)) - math.log(max(b, 1e-300))
        return out
