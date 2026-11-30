"""0.6.0 Meta-Learning Foundation: learning a prior from earlier learning.

`MechanismPrior` collects the design records of finished causal tasks (each grouped by the task's own learned graph:
one cell per variable and configuration of its learned direct causes) and fits, by empirical Bayes, a nonparametric
prior over cell probabilities (a 50-point grid, EM on the binomial likelihoods). A new task's mechanism estimates then
start from that prior instead of ASM's fixed smoothing (`CausalLayer(meta_prior=...)`).

The guard against a task unlike the earlier ones: the new task's own cells give a Bayes factor between the learned
prior and a flat one, and the learned estimate is weighted by its posterior probability (even prior odds).
"""
from __future__ import annotations

import math

GRID = [(i + 0.5) / 50 for i in range(50)]
LOG_P, LOG_Q = [math.log(p) for p in GRID], [math.log(1 - p) for p in GRID]


def _log_lik(k: int, n: int) -> list[float]:
    return [k * a + (n - k) * b for a, b in zip(LOG_P, LOG_Q)]


def _log_sum_exp(xs) -> float:
    m = max(xs)
    return m + math.log(sum(math.exp(x - m) for x in xs))


class MechanismPrior:
    def __init__(self) -> None:
        self.cells: list[tuple[int, int]] = []  # (ones, records) per cell of every recorded task
        self.tasks = 0
        self.weights = [1 / len(GRID)] * len(GRID)

    def record(self, layer, variables: list[str]) -> None:
        """Add a finished task: its design cells, grouped by its own learned graph."""
        graph = layer.causal_graph(list(variables))
        for v in variables:
            parents = sorted(a for a, b in graph if b == v)
            for n, k in layer._cells(layer._rows(v), parents).values():
                self.cells.append((k, n))
        self.tasks += 1
        self.fit()

    def fit(self, iterations: int = 300) -> None:
        """Nonparametric maximum likelihood (EM) over the grid; identical cells are grouped."""
        groups: dict[tuple, int] = {}
        for c in self.cells:
            groups[c] = groups.get(c, 0) + 1
        rows = []
        for (k, n), m in groups.items():
            ll = _log_lik(k, n)
            top = max(ll)
            rows.append(([math.exp(x - top) for x in ll], m))
        total, g = sum(m for _, m in rows), [1 / len(GRID)] * len(GRID)
        for _ in range(iterations):
            acc = [0.0] * len(GRID)
            for lik, m in rows:
                post = [a * b for a, b in zip(g, lik)]
                s = sum(post)
                for j, x in enumerate(post):
                    acc[j] += m * x / s
            g = [max(a / total, 1e-12) for a in acc]
        self.weights = g

    def log_marginal(self, k: int, n: int) -> float:
        """log P(k of n | the learned prior), without the binomial coefficient."""
        return _log_sum_exp([math.log(w) + x for w, x in zip(self.weights, _log_lik(k, n))])

    @staticmethod
    def log_marginal_flat(k: int, n: int) -> float:
        """The same under a flat prior: the beta function B(k + 1, n - k + 1)."""
        return math.lgamma(k + 1) + math.lgamma(n - k + 1) - math.lgamma(n + 2)

    def posterior(self, k: int, n: int) -> tuple[float, float]:
        """Posterior mean and variance of the cell probability."""
        ll = [math.log(w) + x for w, x in zip(self.weights, _log_lik(k, n))]
        top = max(ll)
        post = [math.exp(x - top) for x in ll]
        s = sum(post)
        mean = sum(p * x for p, x in zip(GRID, post)) / s
        return mean, max(sum(p * p * x for p, x in zip(GRID, post)) / s - mean * mean, 1e-9)

    def weight(self, cells: list[tuple[int, int]]) -> float:
        """Posterior probability (even prior odds) that these cells come from the learned prior, not a flat one."""
        if not self.tasks:
            return 0.0
        log_bf = sum(self.log_marginal(k, n) - self.log_marginal_flat(k, n) for k, n in cells)
        return 1 / (1 + math.exp(-max(-50.0, min(50.0, log_bf))))
