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

0.5.4 Intervention Learning (`mechanism_model`): a mechanism is learned from the design records as a `table` (one
smoothed frequency per parent configuration; the default, as before), a `logistic` model (additive in the parents'
signs, L2-regularised, fitted by Newton's method), or `select`: per variable, the one with the higher 5-fold
cross-validated log-likelihood on its own records (ties: table). `fused` adds the passive records: per parent
configuration the design frequency (unbiased) and the passive one (precise, biased if v and its parents are
confounded) are combined by precision, the passive variance inflated by the bias the two show across configurations,
so passive data count where the interventions show no confounding and are discounted where they do.

0.5.5 Causal World Models: `simulate_do` answers P(y = 1 | do(setting)) for any variables and any joint setting from
one model: the discovered graph, the learned mechanisms of y's ancestors, and the passive joint distribution of the
ancestors without learned parents (so their shared hidden causes are kept). y's ancestors are computed exactly in
topological order. Hidden causes shared below those roots are averaged out: the model's approximation.

0.5.6 Causal Generalization (`transfer_from(source)`): a related system starts from the source's causal model. The
graph is the source's edges, minus those this system's designs confidently reject, plus those they find. Each
mechanism combines this system's estimate with the source's by precision; the source is discounted by the squared
bias the two systems show for that variable: target design frequencies against the source mechanism, and target
passive frequencies against the source's passive ones (a changed mechanism shifts both). Invariant mechanisms thus
transfer, and changed ones are re-learned from the new system's data.

0.5.7 Causal Planning: `plan` chooses the intervention on at most `max_vars` other variables that the world model
predicts makes y most likely to take the desired value (ties: fewer variables, then name order).

0.5.7 (second attempt) interaction tests (`interactions=True`, binary variables): a candidate x not yet shown direct
is also tested within the two strata of every other randomized variable z, with the sum of the two squared
standardized differences (chi-square, 2 degrees of freedom, so the p-value is exp(-stat/2)), Bonferroni over the z
and the pairs. An effect that changes sign across z (an interaction) cancels in the pooled tests but not here.

0.5.8 Causal Knowledge Revision: every record is timestamped. `revise(variables)` looks, per variable, for a time at
which its records split into two regimes: over parent configurations (current parents) and streams (design;
passive), the gain in Bernoulli log-likelihood from two segments over one, at candidate splits on a time grid. A change
is accepted when the best gain exceeds a BIC penalty (half a log record count per extra parameter, plus the log of the
number of candidate splits). If any variable changed, the world's change time is the median of their change times,
and the records before it form a transferred prior (0.5.6): each
variable's own estimate uses the records after the change, and the old knowledge counts where the two periods agree
and is discounted where they do not. The world model's passive roots use the records after the change.
"""
from __future__ import annotations

import itertools
import math
from collections import Counter, defaultdict
from statistics import NormalDist
from typing import Any


class CausalLayer:
    def __init__(self, *, min_support: int = 20, alpha: float = 0.05, negligible: float = 0.1,
                 prior_strength: float = 20.0, controlled: bool = False, mechanism_model: str = "table",
                 interactions: bool = False, population=None, allocation: str = "decision", claim_prior=None,
                 passive_fusion: str = "off", corroborate: bool = False, design_priority: str = "coverage",
                 level_correction: bool = False) -> None:
        self.level_correction = bool(level_correction)  # 0.6.7: Bonferroni also over a pair's level pairs and values
        if design_priority not in ("coverage", "value", "quality"):
            raise ValueError("design_priority must be 'coverage', 'value' or 'quality'")
        self.design_priority = design_priority  # 0.6.2: which variable the next design targets first
        self.corroborate = bool(corroborate)  # CAP3: a direct cause must also be associated in the passive records
        self.pushed: dict[str, set] = defaultdict(set)  # CAP3: y -> randomized x that shift y without passive support
        if passive_fusion not in ("off", "safe", "pool", "none"):
            raise ValueError("passive_fusion must be 'off', 'safe', 'pool' or 'none'")
        self.passive_fusion = passive_fusion  # CAP2: passive records in multi-level mechanisms ('safe': discounted by their bias; 'none': no passive data)
        self.claim_prior = claim_prior  # EXT3: a ClaimPrior learned from earlier systems (asm/meta_learning.py)
        if allocation not in ("decision", "precision"):
            raise ValueError("allocation must be 'decision' or 'precision'")
        self.allocation = allocation  # EXT2: 'precision' keeps testing a 'causal' pair until its interval is narrow
        self.population = population  # 0.6.0: a PopulationPrior learned from related systems (asm/meta_learning.py)
        self.interactions = bool(interactions)  # 0.5.7: interaction-sensitive direct-cause tests
        self._graphs: dict = {}  # (variables, records) -> causal_graph result
        if mechanism_model not in ("table", "logistic", "select", "fused"):
            raise ValueError("mechanism_model must be 'table', 'logistic', 'select' or 'fused'")
        self.mechanism_model = mechanism_model  # 0.5.4
        self._fits: dict = {}  # (v, parents, records) -> fitted model
        self.prior: CausalLayer | None = None  # 0.5.6: a related system's causal model, transferred
        self.controlled = bool(controlled)  # 0.5.3: stratify direct-cause tests on the direct causes already found
        self.min_support = max(2, int(min_support))  # records per value before a distribution is used in a test
        self.alpha = float(alpha)  # family-wise error over all pairs tested
        self.prior_strength = max(0.0, float(prior_strength))  # pseudo-observations of the no-effect default
        self.negligible = float(negligible)  # an effect smaller than this, confidently, is "no effect"
        self.marginal: dict[str, Counter] = defaultdict(Counter)  # passive P(Y)
        self.see: dict[tuple, Counter] = defaultdict(Counter)  # (x, x_value, y) -> counts of y's values
        self.do: dict[tuple, Counter] = defaultdict(Counter)  # (x, x_value, y) -> counts under do(x = x_value)
        self.experiments: Counter = Counter()  # (x, x_value) -> interventions made
        self.passive_rows: list[dict] = []  # 0.5.4 fused mechanisms: the passive records themselves
        self.clock = 0  # 0.5.8: record timestamps
        self.passive_times: list[int] = []
        self.design_times: dict[str, list] = defaultdict(list)
        self.since: dict[str, int] = {}  # 0.5.8: v -> time of its detected change (records before it are retired)
        self.design: dict[tuple, Counter] = defaultdict(Counter)  # (x randomized, its value, y target) -> counts of y
        self.design_n: Counter = Counter()  # y -> design records with y as a target
        self.design_rows: dict[str, list] = defaultdict(list)  # y -> [(randomized values, y's value)]
        self.epochs: list[dict] = []  # 0.6.6: older records, consolidated (see `consolidate`)
        self.hydrated = {"passive": 0, "design": {}}  # 0.6.6: leading records that come from epochs (not stored again)

    def state(self) -> dict:
        """INT1: everything needed to rebuild this layer exactly (JSON-ready): its settings and its records. Not kept:
        a transferred prior (0.5.6), a population or a claim prior; the caller restores those."""
        hp, hd = self.hydrated["passive"], self.hydrated["design"]
        return {"settings": {"min_support": self.min_support, "alpha": self.alpha, "negligible": self.negligible,
                             "prior_strength": self.prior_strength, "controlled": self.controlled,
                             "mechanism_model": self.mechanism_model, "interactions": self.interactions,
                             "allocation": self.allocation, "passive_fusion": self.passive_fusion,
                             "corroborate": self.corroborate, "design_priority": self.design_priority,
                             **({"level_correction": True} if self.level_correction else {})},
                "passive": [[t, r] for t, r in list(zip(self.passive_times, self.passive_rows))[hp:]],
                "design": {y: [[t, st, v] for t, (st, v) in list(zip(self.design_times[y], rows))[hd.get(y, 0):]]
                           for y, rows in self.design_rows.items()},
                "do": [[x, xv, y, list(c.items())] for (x, xv, y), c in self.do.items()],
                "experiments": [[x, xv, n] for (x, xv), n in self.experiments.items()],
                "since": self.since, "clock": self.clock, "epochs": self.epochs}

    @classmethod
    def from_state(cls, state: dict, **extra) -> CausalLayer:
        """Rebuild a layer from `state()` by replaying its records in time order."""
        layer = cls(**{**state["settings"], **extra})  # the caller's settings win (CAP2: the engine's passive fusion)
        events = [(t, 0, r) for t, r in state["passive"]]
        designs: dict = {}
        for y, rows in state["design"].items():
            for t, st, v in rows:
                designs.setdefault(t, (st, {}))[1][y] = v
        events += [(t, 1, d) for t, d in designs.items()]
        for t, kind, data in sorted(events, key=lambda e: (e[0], e[1])):
            layer.clock = t
            layer.observe(data) if kind == 0 else layer.observe_design(*data)
        for x, xv, y, items in state["do"]:
            layer.do[(x, xv, y)] = Counter(dict((k, n) for k, n in items))
        for x, xv, n in state["experiments"]:
            layer.experiments[(x, xv)] = n
        layer.since, layer.clock = dict(state["since"]), state["clock"]
        if state.get("epochs"):
            layer.epochs = [dict(e) for e in state["epochs"]]
            layer._hydrate(state)
        return layer

    def consolidate(self, variables: list[str], keep_passive: int, keep_design: int, alpha: float = 0.001,
                    project: bool = False, split: bool = False, design_alpha: float | None = None,
                    adaptive: bool = False, help_margin: float = 0.0) -> dict:
        """0.6.6 Knowledge Consolidation within one system (bounded memory). The records older than the newest
        `keep_passive` passive records and `keep_design` design records become an epoch: the same records with
        duplicates merged into counts (lossless), and their provenance (time span, record counts). Then every epoch is
        checked against the recent records (`epoch_fit`): an epoch's design records serve a variable only while they
        agree with its recent ones, and its passive records only while they agree for every variable. An epoch that
        does not agree is stale: kept, with its provenance, but not used. Consecutive epochs that agree everywhere are
        merged. The layer then holds the epochs in use, expanded, and the recent records; `state()` stores only the
        epochs and the recent records. With `project` (opt-in), an epoch stale for some variables still lends its
        passive records with those variables' values removed. With `split` (0.6.7, opt-in), design and passive records
        are judged apart: an epoch's design records serve y while y's design records agree (a change upstream of y
        moves y's passive distribution, not its mechanism), and its passive records serve with the variables whose
        passive records disagree removed; `design_alpha` (default `alpha`) is the level of the design-record test.
        With `adaptive` (G67c, opt-in; implies `split`), an epoch's records for a variable stay active while they help
        predict its recent records (`epoch_helps`) and are archived otherwise; every consolidation re-judges every
        epoch, so an archived epoch is recovered once it helps again; `help_margin` (nats) is the loss of held-out
        log-likelihood tolerated before an epoch is archived. Returns {variable: indices of the epochs stale for it}."""
        st = self.state()
        times = sorted({t for rows in st["design"].values() for t, _, _ in rows})
        cut_d = times[-keep_design] if keep_design and len(times) > keep_design else (times[-1] + 1 if not keep_design and times else -1)
        cut_p = st["passive"][-keep_passive][0] if keep_passive and len(st["passive"]) > keep_passive else \
            (st["passive"][-1][0] + 1 if not keep_passive and st["passive"] else -1)
        old_p = [r for t, r in st["passive"] if t < cut_p]
        old_d = {y: [(s_, v) for t, s_, v in rows if t < cut_d] for y, rows in st["design"].items()}
        if old_p or any(old_d.values()):
            span = [t for t, _ in st["passive"] if t < cut_p] + [t for t in times if t < cut_d]
            counts_p = Counter(tuple(sorted(r.items())) for r in old_p)
            counts_d = {y: Counter((tuple(sorted(s_.items())), v) for s_, v in rows) for y, rows in old_d.items() if rows}
            self.epochs.append({"from": min(span), "to": max(span), "n_passive": len(old_p), "n_design": len(set(t for t in times if t < cut_d)),
                                "passive": [[list(map(list, k)), n] for k, n in counts_p.items()],
                                "design": {y: [[list(map(list, k)), v, n] for (k, v), n in c.items()] for y, c in counts_d.items()}})
            st["passive"] = [x for x in st["passive"] if x[0] >= cut_p]
            st["design"] = {y: [x for x in rows if x[0] >= cut_d] for y, rows in st["design"].items()}
        recent = CausalLayer.from_state({**st, "epochs": []})
        edges = recent.causal_graph(variables) if self.epochs else []
        split = split or adaptive
        fits = [self.epoch_helps(e, recent, variables, edges, margin=help_margin) if adaptive else
                self.epoch_fit(e, recent, variables, edges, alpha, split, design_alpha) for e in self.epochs]
        merged, merged_fits = [], []  # consecutive epochs that agree everywhere become one
        for e, f in zip(self.epochs, fits):
            if merged and all(map(all if split else bool, merged_fits[-1].values())) and \
                    all(map(all if split else bool, f.values())):
                m = merged[-1]
                cp = Counter({tuple(map(tuple, k)): n for k, n in m["passive"]})
                cp.update({tuple(map(tuple, k)): n for k, n in e["passive"]})
                design = {}
                for y in set(m["design"]) | set(e["design"]):
                    c = Counter()
                    for k, v, n in m["design"].get(y, []) + e["design"].get(y, []):
                        c[(tuple(map(tuple, k)), v)] += n
                    design[y] = [[list(map(list, k)), v, n] for (k, v), n in c.items()]
                merged[-1] = {"from": m["from"], "to": e["to"], "n_passive": m["n_passive"] + e["n_passive"],
                              "n_design": m["n_design"] + e["n_design"],
                              "passive": [[list(map(list, k)), n] for k, n in cp.items()], "design": design}
            else:
                merged.append(e)
                merged_fits.append(f)
        for e, f in zip(merged, merged_fits):
            if split:  # f: {v: (design agrees, passive agrees)}
                e["fit_design"], e["fit_passive"] = {v: d for v, (d, _) in f.items()}, {v: q for v, (_, q) in f.items()}
                f = {v: d and q for v, (d, q) in f.items()}
            e["fit"] = f
            e["project"] = bool(project)
        self.epochs = merged
        layer = CausalLayer.from_state({**st, "epochs": self.epochs})
        for k in ("marginal", "see", "design", "design_n", "design_rows", "design_times", "passive_rows", "passive_times",
                  "hydrated", "epochs"):
            setattr(self, k, getattr(layer, k))
        self._fits, self._graphs = {}, {}
        return {v: [i for i, e in enumerate(self.epochs) if not e["fit"].get(v, True)] for v in variables}

    def view(self, variables: list[str], memory: str = "kept", alpha: float = 0.001, **settings) -> CausalLayer:
        """0.6.8 (opt-in): a new layer over the same records with a different memory policy, for choosing a strategy
        after the fact (every epoch is lossless, so nothing is lost). `memory`: 'kept' (the epochs as they are), 'all'
        (every epoch in use, as unbounded memory), 'consolidated' (0.6.6's test, re-judged now) or 'split' (0.6.7's).
        `settings` override the layer's (e.g. passive_fusion). The layer itself is not changed."""
        st = self.state()
        if memory != "kept" and st["epochs"]:
            recent = CausalLayer.from_state({**st, "epochs": []})
            edges = recent.causal_graph(variables)
            epochs = []
            for e in st["epochs"]:
                e = {k: v for k, v in e.items() if k not in ("fit", "fit_design", "fit_passive")}
                if memory == "all":
                    e["fit"] = {v: True for v in variables}
                elif memory in ("consolidated", "split"):
                    f = self.epoch_fit(e, recent, variables, edges, alpha, memory == "split")
                    if memory == "split":
                        e["fit_design"], e["fit_passive"] = {v: d for v, (d, _) in f.items()}, {v: q for v, (_, q) in f.items()}
                        f = {v: d and q for v, (d, q) in f.items()}
                    e["fit"] = f
                else:
                    raise ValueError("memory must be 'kept', 'all', 'consolidated' or 'split'")
                epochs.append(e)
            st = {**st, "epochs": epochs}
        return CausalLayer.from_state(st, **settings)

    def epoch_fit(self, e: dict, recent: CausalLayer, variables: list[str], edges: list, alpha: float,
                  split: bool = False, design_alpha: float | None = None) -> dict:
        """0.6.6: {variable: does the epoch agree with the recent records?} Per variable, G-tests of homogeneity between
        the epoch's and the recent records over the cells of v's parents in the recent graph: design records (as a
        target), and passive records (Bonferroni over the two); nothing to compare agrees. 0.6.7 `split`:
        {variable: (design records agree, passive records agree)}, each at `alpha`."""
        from .meta_learning import chi2_sf
        out = {}
        for v in variables:
            ps, p_min, ps_min = sorted(a for a, b in edges if b == v), 1.0, []
            old_d = [(dict(map(tuple, k)), val, n) for k, val, n in e["design"].get(v, [])]
            old_p = [(dict(map(tuple, k)), dict(map(tuple, k)).get(v), n) for k, n in e["passive"]]
            new_d = [(s_, val, 1) for s_, val in recent.design_rows.get(v, [])]
            new_p = [(r, r.get(v), 1) for r in recent.passive_rows]
            for old, new in ((old_d, new_d), (old_p, new_p)):
                tables: dict = defaultdict(lambda: (Counter(), Counter()))
                for i, rows in enumerate((old, new)):
                    for s_, val, n in rows:
                        if val is not None and all(p in s_ for p in ps):
                            tables[tuple(s_[p] for p in ps)][i][val] += n
                g = df = 0.0
                for a, b in tables.values():
                    na, nb, vals = sum(a.values()), sum(b.values()), set(a) | set(b)
                    if not (na and nb):
                        continue
                    for val in vals:
                        tot = a[val] + b[val]
                        g += sum(2 * o * math.log(o * (na + nb) / (tot * n)) for o, n in ((a[val], na), (b[val], nb)) if o)
                    df += len(vals) - 1
                ps_min.append(chi2_sf(g, int(df)) if df else 1.0)
                p_min = min(p_min, ps_min[-1])
            out[v] = (ps_min[0] >= (alpha if design_alpha is None else design_alpha), ps_min[1] >= alpha) if split \
                else min(1.0, 2 * p_min) >= alpha
        return out

    def epoch_helps(self, e: dict, recent: CausalLayer, variables: list[str], edges: list, folds: int = 5,
                    margin: float = 0.0) -> dict:
        """G67c: {variable: (the epoch's design records help, its passive records help)}. Records help when adding them
        does not lower by more than `margin` nats the cross-validated log-likelihood of v's recent records (`folds` interleaved folds), each
        predicted from counts per cell of v's parents in the recent graph (add-half smoothing). Nothing recent to
        predict: they help."""
        out = {}
        for v in variables:
            ps, res = sorted(a for a, b in edges if b == v), []
            sources = (([(dict(map(tuple, k)), val, n) for k, val, n in e["design"].get(v, [])],
                        [(s_, val, 1) for s_, val in recent.design_rows.get(v, [])]),
                       ([(dict(map(tuple, k)), dict(map(tuple, k)).get(v), n) for k, n in e["passive"]],
                        [(r, r.get(v), 1) for r in recent.passive_rows]))
            for old, new in sources:
                key = lambda s_: tuple(s_.get(p) for p in ps)  # noqa: E731
                new = [(key(s_), val) for s_, val, _ in new if val is not None]
                counts = Counter()
                for s_, val, n in old:
                    if val is not None:
                        counts[(key(s_), val)] += n
                old = counts
                vals = {val for _, val in new} | {val for _, val in old}
                score = [0.0, 0.0]  # without, with the epoch
                for f in range(folds):
                    train = Counter((k, val) for i, (k, val) in enumerate(new) if i % folds != f)
                    for with_old, c in enumerate((train, train + old)):
                        tot = Counter()
                        for (k, _), n in c.items():
                            tot[k] += n
                        score[with_old] += sum(math.log((c[(k, val)] + 0.5) / (tot[k] + 0.5 * len(vals)))
                                               for i, (k, val) in enumerate(new) if i % folds == f)
                res.append(score[1] >= score[0] - margin)
            out[v] = tuple(res)
        return out

    def _hydrate(self, state: dict) -> None:
        """0.6.6: rebuild the records from `state`: the epochs' records in use (see `consolidate`), then the recent."""
        events = []
        for e in self.epochs:
            fit = e.get("fit_design", e.get("fit", {}))
            stale = {v for v, ok in e.get("fit_passive", fit).items() if not ok}
            if not stale or e.get("project") or "fit_passive" in e:
                events += [(e["from"], 0, {x: val for x, val in map(tuple, k) if x not in stale})
                           for k, n in e["passive"] for _ in range(n)]
            for y, rows in e["design"].items():
                if fit.get(y, True):
                    events += [(e["from"], 1, (dict(map(tuple, k)), {y: v})) for k, v, n in rows for _ in range(n)]
        fresh = CausalLayer.from_state({**state, "epochs": []})
        for k in ("marginal", "see", "design", "design_n", "design_rows", "design_times", "passive_rows", "passive_times"):
            setattr(self, k, getattr(type(self)(), k))
        for t, kind, data in events:
            self.clock = t
            self.observe(data) if kind == 0 else self.observe_design(*data)
        self.hydrated = {"passive": len(self.passive_rows), "design": {y: len(r) for y, r in self.design_rows.items()}}
        for t, r in zip(fresh.passive_times, fresh.passive_rows):
            self.clock = t
            self.observe(r)
        for y, rows in fresh.design_rows.items():
            for t, (s_, v) in zip(fresh.design_times[y], rows):
                self.clock = t
                self.observe_design(s_, {y: v})
        self.clock = state["clock"]

    def observe(self, values: dict[str, Any]) -> None:
        """A passive record: nothing was set by ASM."""
        self.passive_rows.append(dict(values))
        self.passive_times.append(self.clock)
        self.clock += 1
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
            self.design_times[y].append(self.clock)
            for x, vx in randomized.items():
                self.design[(x, vx, y)][vy] += 1
        self.clock += 1

    def _rows(self, v: str) -> list:
        """v's design records since its detected change (all of them when none)."""
        t0 = self.since.get(v)
        if t0 is None:
            return self.design_rows[v]
        return [r for r, t in zip(self.design_rows[v], self.design_times[v]) if t >= t0]

    def _passive_since(self, t0: int | None) -> list:
        return self.passive_rows if t0 is None else [r for r, t in zip(self.passive_rows, self.passive_times) if t >= t0]

    def revise(self, variables: list[str], grid: int = 10, min_segment: int = 30) -> dict:
        """Detect changes per variable (see the module docstring). When any is found, the world's change time is the
        median of their times; the records before it become a transferred prior (0.5.6), and every variable's own
        estimate uses the records after it. Returns {variable: its change time} for the variables flagged."""
        edges = self.causal_graph(variables)

        def ll(k: int, n: int) -> float:
            q = (k + 0.5) / (n + 1)
            return k * math.log(q) + (n - k) * math.log(1 - q)
        flagged = {}
        for v in variables:
            parents = [a for a, b in edges if b == v]
            streams = [[(t, tuple(st.get(p) for p in parents), val) for (st, val), t in zip(self.design_rows[v], self.design_times[v])],
                       [(t, tuple(r.get(p) for p in parents), r[v]) for r, t in zip(self.passive_rows, self.passive_times) if v in r]]
            times = sorted(t for stream in streams for t, _, _ in stream)
            if len(times) < 2 * min_segment:
                continue
            splits = sorted({times[len(times) * i // grid] for i in range(1, grid)})
            best, best_t, best_params = 0.0, None, 0
            for t in splits:
                gain, params = 0.0, 0
                for stream in streams:
                    before, after = [x for x in stream if x[0] < t], [x for x in stream if x[0] >= t]
                    if len(before) < min_segment or len(after) < min_segment:
                        continue
                    for cfg in {c for _, c, _ in stream}:
                        b = [val for _, c, val in before if c == cfg]
                        a = [val for _, c, val in after if c == cfg]
                        if b and a:
                            gain += ll(sum(b), len(b)) + ll(sum(a), len(a)) - ll(sum(b) + sum(a), len(b) + len(a))
                            params += 1
                if gain > best:
                    best, best_t, best_params = gain, t, params
            if best_t is not None and best > 0.5 * best_params * math.log(len(times)) + math.log(len(splits)):
                flagged[v] = best_t
        if not flagged:
            return {}
        t = sorted(flagged.values())[len(flagged) // 2]
        past = CausalLayer(min_support=self.min_support, alpha=self.alpha, negligible=self.negligible,
                           prior_strength=self.prior_strength, controlled=self.controlled,
                           mechanism_model=self.mechanism_model, interactions=self.interactions)
        for r, tr in zip(self.passive_rows, self.passive_times):
            if tr < t:
                past.observe(r)
        for v in variables:
            for (st, val), tr in zip(self.design_rows[v], self.design_times[v]):
                if tr < t:
                    past.observe_design(st, {v: val})
        self.prior, self.since = past, {v: t for v in variables}
        self._fits, self._graphs = {}, {}
        return flagged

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

    def _z(self, table: dict, within: int = 1) -> float:
        """The two-sided critical value with Bonferroni over the (x, y) pairs this table can test (and, 0.6.7, over
        `within` comparisons inside a pair)."""
        m = max(1, len({(x, y) for (x, _, y) in table}))
        return NormalDist().inv_cdf(1 - self.alpha / (2 * m * within))

    def _contrast(self, table: dict, y: str, x: str, z: float | None = None) -> tuple[float, float] | None:
        """(largest |P(y=v | x=a) - P(y=v | x=b)|, its Agresti-Caffo half-width) over x's values with enough support."""
        arms = [c for (xx, _, yy), c in table.items() if xx == x and yy == y and sum(c.values()) >= self.min_support]
        if z is None and self.level_correction and len(arms) > 1:
            # 0.6.7: the largest comparison is used, so control the error over all of them (two values: one difference)
            values = set().union(*arms)
            z = self._z(table, len(arms) * (len(arms) - 1) // 2 * (1 if len(values) <= 2 else len(values)))
        z, best = z or self._z(table), None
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

    def do_stats(self, variables: list[str]) -> list[tuple[float, float]]:
        """EXT3: (|do contrast|, its standard error) of every pair with interventional evidence."""
        z = self._z(self.do)
        return [(c[0], c[1] / z) for x in variables for y in variables if x != y
                if (c := self._contrast(self.do, y, x)) is not None]

    def _claim_prior_fits(self) -> bool:
        key = ("claim_fit", sum(sum(c.values()) for c in self.do.values()))
        if key not in self._fits:
            names = sorted({k[0] for k in self.do} | {k[2] for k in self.do})
            self._fits[key] = self.claim_prior.fits(self.do_stats(names))
        return self._fits[key]

    def effect(self, x: str, y: str) -> dict:
        """The causal status of x -> y: causal, no_effect, undetermined (interventions inconclusive),
        associated_untested, not_associated (passive data only, no association), or unknown."""
        done = self._contrast(self.do, y, x)
        if done is not None:
            diff, half = done
            if self.claim_prior is not None and self.claim_prior.tasks and self._claim_prior_fits():
                found = self.claim_prior.p_effect(diff, half / self._z(self.do)) >= 1 - self.claim_prior.q
            else:
                found = diff - half > 0
            status = "causal" if found else "no_effect" if diff + half < self.negligible else "undetermined"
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
        if self.corroborate:  # CAP3: an imperfect (off-target) intervention can shift y without x; a real direct cause
            for x, st in out.items():  # of y is associated with it in passive data too (faithfulness), at 5% unadjusted
                seen = self._contrast(self.see, y, x, z=1.96) if st == "direct" else None
                if st == "direct" and seen is not None and seen[0] - seen[1] <= 0:
                    out[x] = "undetermined"
            self.pushed[y] = {x for x in candidates if x != y and out[x] == "undetermined"
                              and (c := self._contrast(self.design, y, x)) is not None and c[0] - c[1] > 0}
        if self.interactions:
            m = max(1, len({(a, b) for (a, _, b) in self.design}))
            for x, st in out.items():
                if st in ("undetermined", "not_direct") and self._interaction_p(y, x, candidates) * m < self.alpha:
                    out[x] = "direct"
        return out

    def _interaction_p(self, y: str, x: str, candidates: list[str]) -> float:
        """Bonferroni-adjusted (over z) p-value that x shifts y within some z's strata (non-cancelling statistic)."""
        zs = [z for z in candidates if z not in (x, y)]
        best = 1.0
        for z in zs:
            cells = {0: [0, 0, 0, 0], 1: [0, 0, 0, 0]}  # per z value: n1, k1, n0, k0
            for st, val in self.design_rows[y]:
                if x in st and st.get(z) in (0, 1):
                    c = cells[st[z]]
                    c[0 if st[x] else 2] += 1
                    c[1 if st[x] else 3] += int(val == 1)
            if any(c[0] < 5 or c[2] < 5 for c in cells.values()):
                continue
            stat = 0.0
            for n1, k1, n0, k0 in cells.values():
                p1, p0 = (k1 + 1) / (n1 + 2), (k0 + 1) / (n0 + 2)
                stat += (p1 - p0) ** 2 / (p1 * (1 - p1) / (n1 + 2) + p0 * (1 - p0) / (n0 + 2))
            best = min(best, math.exp(-stat / 2) * len(zs))
        return best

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
        """The direct causal edges (x, y) found so far; with a transferred prior, its edges that this system's designs do
        not confidently reject are kept too."""
        key = (tuple(variables), sum(len(r) for r in self.design_rows.values()), len(self.passive_rows), id(self.prior),
               id(self.population), self.population.tasks if self.population else 0)
        self._pop_variables = list(variables)  # 0.6.3: mechanism_dist's guards need the system's variables
        if key not in self._graphs:
            status = {y: self.direct_causes(y, variables) for y in variables}
            own = {(x, y) for y in variables for x, st in status[y].items() if st == "direct"}
            if self.prior is not None:
                own |= {(x, y) for x, y in self.prior.causal_graph(variables) if status[y].get(x) != "not_direct"}
            belongs, keep = self._borrowing(variables) if self.population is not None else (False, set())
            if belongs:
                own |= {(x, y) for x, y in self.population.consensus(variables) if y not in keep and status[y].get(x) != "not_direct"}
            self._graphs = {key: sorted(own)}
        return list(self._graphs[key])

    def transfer_from(self, source: CausalLayer) -> None:
        """Start from a related system's causal model (0.5.6)."""
        self.prior = source

    @staticmethod
    def _cells(rows: list, parents: list[str]) -> dict:
        cells: dict[tuple, list] = defaultdict(lambda: [0, 0])
        for st, val in rows:
            if all(p in st for p in parents):
                c = cells[tuple(st[p] for p in parents)]
                c[0], c[1] = c[0] + 1, c[1] + val
        return cells

    def _transferred(self, v: str, parents: list[str]):
        key = ("transfer", v, tuple(parents), len(self.design_rows[v]), len(self.passive_rows), self.since.get(v))
        if key not in self._fits:
            src = self.prior
            mine_d = self._cells(self._rows(v), parents)
            src_d = self._cells(src.design_rows[v], parents)
            mine_p = self._cells([(r, r[v]) for r in self._passive_since(self.since.get(v)) if v in r], parents)
            src_p = self._cells([(r, r[v]) for r in src.passive_rows if v in r], parents)
            rate = lambda c: ((c[1] + 1) / (c[0] + 2), ((c[1] + 1) / (c[0] + 2)) * (1 - (c[1] + 1) / (c[0] + 2)) / (c[0] + 2))  # noqa: E731
            gaps = []
            for cfg in itertools.product((0, 1), repeat=len(parents)):
                config = dict(zip(parents, cfg))
                if cfg in mine_d:  # this system's interventions against the source's mechanism
                    pt, vt = rate(mine_d[cfg])
                    gaps.append((pt - src.mechanism(v, parents, config)) ** 2 - vt)
                if cfg in mine_p and cfg in src_p:  # passive frequencies of the two systems
                    (pa, va), (pb, vb) = rate(mine_p[cfg]), rate(src_p[cfg])
                    gaps.append((pa - pb) ** 2 - va - vb)
            bias2 = max(0.0, sum(gaps) / len(gaps)) if gaps else 0.0

            def predict(config):
                cfg = tuple(config.get(p) for p in parents)
                own = self._fit(v, parents)(config) if self._rows(v) else self._dist(self.marginal[v])[0].get(1, 0.5)
                ps = src.mechanism(v, parents, config)
                n_own, n_src = mine_d.get(cfg, [0, 0])[0], src_d.get(cfg, [0, 0])[0]
                var_own = max(own * (1 - own), 1e-3) / (n_own + 2)
                var_src = max(ps * (1 - ps), 1e-3) / (n_src + 2) + bias2
                return (own / var_own + ps / var_src) / (1 / var_own + 1 / var_src)
            self._fits[key] = predict
        return self._fits[key]

    def next_design(self, variables: list[str], goal: str | None = None) -> tuple[list[str], list[str]]:
        """(targets, randomized): the least-covered variable first, then every variable that passive data show to be
        unassociated with all targets chosen so far (in either direction), least covered first; the rest is randomized.
        0.6.2 'value': the whole choice uses half of min_support (where to look next is a heuristic, not a claim; it did
        better in development), and once every variable has that many design records the most valuable goes first.
        The lenient causal graphs it builds are set aside, so the model's own answers keep the full support.
        0.6.7 `goal` (opt-in): the plan's goal is known, so the target is the least-covered of the goal and its
        established ancestors (the variables a plan for it rests on); everything else is randomized."""
        if goal is not None:
            edges, anc, stack = self.causal_graph(variables), set(), [goal]
            while stack:
                v = stack.pop()
                if v not in anc:
                    anc.add(v)
                    stack += [a for a, b in edges if b == v]
            target = min(sorted(anc), key=lambda v: self.design_n[v])
            return [target], [v for v in variables if v != target]
        if self.design_priority in ("value", "quality"):
            saved, graphs = self.min_support, self._graphs
            self.min_support, self._graphs = max(2, saved // 2), {}
            try:
                return self._next_design(variables)
            finally:
                self.min_support, self._graphs = saved, graphs
        return self._next_design(variables)

    def _next_design(self, variables: list[str]) -> tuple[list[str], list[str]]:
        def apart(a: str, b: str) -> bool:
            return all((c := self._contrast(self.see, v, u)) is not None and c[0] + c[1] < self.negligible
                       for u, v in ((a, b), (b, a)))
        order = sorted(variables, key=lambda v: (self.design_n[v], v))
        if self.design_priority in ("value", "quality") and all(self.design_n[v] >= self.min_support for v in variables):
            value = self.design_values(variables)
            order = sorted(variables, key=lambda v: (-value[v], self.design_n[v], v))
        targets = []
        for v in order:
            if not targets or all(apart(v, t) for t in targets):
                targets.append(v)
        return targets, [v for v in variables if v not in targets]

    def design_values(self, variables: list[str]) -> dict[str, float]:
        """0.6.2 adaptive priorities: the value of more design records with v as a target. The uncertainty left in v's
        mechanism (mean over its parent configurations of the sampling variance of its value frequencies; a
        configuration never seen counts as 1), weighted by 1 + the number of variables v reaches in the discovered
        graph (the queries it affects), plus the share of v's candidate causes still undetermined (discovery)."""
        edges = self.causal_graph(variables)
        kids = {v: [b for a, b in edges if a == v] for v in variables}
        out = {}
        for v in variables:
            parents = sorted(a for a, b in edges if b == v)
            cells: dict = defaultdict(Counter)
            for st, val in self._rows(v):
                if all(p in st for p in parents):
                    cells[tuple(st[p] for p in parents)][val] += 1
            n_cfg = math.prod(len(self.domain(p)) for p in parents)
            var = sum(sum(c[a] / n * (1 - c[a] / n) for a in c) / (n + 1) for c in cells.values() if (n := sum(c.values())))
            var = (var + max(0, n_cfg - len(cells))) / max(1, n_cfg)
            if self.design_priority == "quality":
                var = self._evidence_var(v, parents)
            reach, stack = set(), list(kids[v])
            while stack:
                u = stack.pop()
                if u not in reach:
                    reach.add(u)
                    stack += kids[u]
            status = self.direct_causes(v, variables)
            open_ = sum(st == "undetermined" for u, st in status.items() if u != v) / max(1, len(variables) - 1)
            out[v] = (1 + len(reach)) * var + open_
        return out

    def _evidence_var(self, v: str, parents: list[str]) -> float:
        """0.6.2 b 'quality': the uncertainty left in v's mechanism given how good its evidence is, the mean over all
        parent configurations of its sampling variance. Passive records count only as far as the layer trusts them
        (`_own_dist`: CAP2's weight, which shrinks with their measured bias, so shifted or confounded passive data add
        little, and nothing when passive fusion is off or 'none'). When a tool pushes v (CAP3), v's design records are
        not clean interventions: each counts half per pushing tool, and passive records are not used."""
        cfgs = list(itertools.product(*[self.domain(p) for p in parents]))
        q = 0.5 ** len(self.pushed.get(v, ()))
        if q == 1 or not self._rows(v):
            return sum(self._own_dist(v, parents, dict(zip(parents, c)))[1] for c in cfgs) / len(cfgs)
        dom, cells = self.domain(v), defaultdict(Counter)
        for st, val in self._rows(v):
            if all(p in st for p in parents):
                cells[tuple(st[p] for p in parents)][val] += 1
        def var(c: Counter) -> float:
            n = sum(c.values())
            return sum((c[a] + 1) / (n + len(dom)) * (1 - (c[a] + 1) / (n + len(dom))) for a in dom) / (q * n + 3)
        return sum(var(cells.get(c, Counter())) for c in cfgs) / len(cfgs)

    @staticmethod
    def _table(rows: list, parents: list[str]):
        """One frequency per parent configuration, smoothed toward the records' mean (2 pseudo-records)."""
        base = (sum(val for _, val in rows) + 1) / (len(rows) + 2)
        cells: dict[tuple, list] = defaultdict(lambda: [0, 0])
        for setting, val in rows:
            cell = cells[tuple(setting.get(p) for p in parents)]
            cell[0], cell[1] = cell[0] + val, cell[1] + 1
        cell = lambda config: cells.get(tuple(config.get(p) for p in parents), [0, 0])  # noqa: E731
        predict = lambda config: (cell(config)[0] + 2 * base) / (cell(config)[1] + 2)  # noqa: E731
        predict.var = lambda config: (lambda m: max(m * (1 - m), 1e-3) / (cell(config)[1] + 2))(predict(config))  # 0.6.0
        return predict

    @staticmethod
    def _logistic(rows: list, parents: list[str], l2: float = 1.0):
        """P(v = 1) = sigmoid(w0 + sum w_p * (2 * parent - 1)), L2 on the w_p, Newton's method."""
        xs = [[1.0] + [2.0 * setting[p] - 1 for p in parents] for setting, _ in rows]
        d, w = len(parents) + 1, [0.0] * (len(parents) + 1)
        sig = lambda z: 1 / (1 + math.exp(-max(-30.0, min(30.0, z))))  # noqa: E731
        for _ in range(30):
            g, h = [0.0] * d, [[1e-9 * (a == b) for b in range(d)] for a in range(d)]
            for xi, (_, yi) in zip(xs, rows):
                pr = sig(sum(a * b for a, b in zip(w, xi)))
                for a in range(d):
                    g[a] += (yi - pr) * xi[a]
                    for b in range(d):
                        h[a][b] += pr * (1 - pr) * xi[a] * xi[b]
            for a in range(1, d):
                g[a] -= l2 * w[a]
                h[a][a] += l2
            m = [row[:] + [gi] for row, gi in zip(h, g)]  # solve h * step = g (Gaussian elimination)
            for c in range(d):
                piv = max(range(c, d), key=lambda r: abs(m[r][c]))
                m[c], m[piv] = m[piv], m[c]
                for r in range(d):
                    if r != c and m[c][c]:
                        f = m[r][c] / m[c][c]
                        m[r] = [a - f * b for a, b in zip(m[r], m[c])]
            step = [m[c][d] / m[c][c] if m[c][c] else 0.0 for c in range(d)]
            w = [a + b for a, b in zip(w, step)]
            if max(abs(x) for x in step) < 1e-9:
                break
        return lambda config: sig(w[0] + sum(wp * (2.0 * config[p] - 1) for wp, p in zip(w[1:], parents)))

    def _fused(self, design: list, passive: list, parents: list[str], bias_prior: float | None = None):
        """Per parent configuration: the design frequency (unbiased; smoothed as by `_table`) and the passive one
        (precise, but biased when v and its parents are confounded), combined by precision, with the passive variance
        inflated by the bias the two show across configurations (mean squared difference beyond sampling noise).
        0.6.0 b: `bias_prior`, the squared bias learned from related systems, counts as one gap per configuration."""
        base = (sum(val for _, val in design) + 1) / (len(design) + 2)
        cells: dict[tuple, list] = defaultdict(lambda: [0, 0, 0, 0])  # design n, k; passive n, k
        for i, rows in enumerate((design, passive)):
            for st, val in rows:
                c = cells[tuple(st[p] for p in parents)]
                c[2 * i] += 1
                c[2 * i + 1] += val

        def parts(c):
            pd, pp = (c[1] + 2 * base) / (c[0] + 2), (c[3] + 1) / (c[2] + 2)
            return pd, pd * (1 - pd) / (c[0] + 2), pp, pp * (1 - pp) / (c[2] + 2)
        gaps = [(pd - pp) ** 2 - vd - vp for pd, vd, pp, vp in (parts(c) for c in cells.values() if c[0] and c[2])]
        if bias_prior is not None:
            k = 2 ** len(parents)
            bias2 = max(0.0, (sum(gaps) + k * bias_prior) / (len(gaps) + k))
        else:
            bias2 = max(0.0, sum(gaps) / len(gaps)) if gaps else 0.25
        predict_gaps = gaps

        def combined(config):
            c = cells.get(tuple(config.get(p) for p in parents), [0, 0, 0, 0])
            pd, vd, pp, vp = parts(c)
            if not c[2]:
                return pd, max(vd, 1e-9)
            wd, wp = 1 / max(vd, 1e-9), 1 / (vp + bias2)
            return (wd * pd + wp * pp) / (wd + wp), 1 / (wd + wp)
        predict = lambda config: combined(config)[0]  # noqa: E731
        predict.var = lambda config: combined(config)[1]  # 0.6.0: the estimate's variance
        predict.gaps = predict_gaps  # 0.6.0 b: what related systems learn about this system's passive bias
        return predict

    def _fit(self, v: str, parents: list[str]):
        key = (v, tuple(parents), len(self.design_rows[v]), len(self.passive_rows) if self.mechanism_model == "fused" else 0,
               self.since.get(v), self.population.tasks if self.population else 0)
        if key not in self._fits:
            rows = self._rows(v)
            kind = self.mechanism_model
            full = [(st, val) for st, val in rows if all(p in st for p in parents)]
            if kind == "fused":
                passive = [(r, r[v]) for r in self._passive_since(self.since.get(v)) if v in r and all(p in r for p in parents)]
                prior = self._bias_prior(v, parents)
                self._fits[key] = self._fused(full, passive, parents, prior) if full or prior is not None else self._table(rows, parents)
                return self._fits[key]
            if kind == "select" and len(full) >= 10:
                def cv(k):
                    ll = 0.0
                    for f in range(5):
                        train = [r for i, r in enumerate(full) if i % 5 != f]
                        model = self._table(train, parents) if k == "table" else self._logistic(train, parents)
                        for st, val in (r for i, r in enumerate(full) if i % 5 == f):
                            pr = min(1 - 1e-3, max(1e-3, model(st)))
                            ll += math.log(pr if val else 1 - pr)
                    return ll
                kind = max(("table", "logistic"), key=lambda k: (cv(k), k == "table"))
            elif kind == "select":
                kind = "table"
            self._fits[key] = self._table(rows, parents) if kind == "table" or not full else self._logistic(full, parents)
        return self._fits[key]

    def mechanism(self, v: str, parents: list[str], config: dict) -> float:
        """P(v = 1 | do(parents = config)), learned from the design records where v was a target with the model
        `mechanism_model`; v's passive frequency when it was never a target."""
        if self.prior is not None:
            return self._transferred(v, parents)(config)
        fit = self._fit(v, parents) if self._rows(v) or self._bias_prior(v, parents) is not None else None
        own = fit(config) if fit else self._dist(self.marginal[v])[0].get(1, 0.5)
        if self.population is None or not self.population.tasks or not hasattr(self.population, "cell"):
            return own  # (0.6.5: a multi-level prior serves mechanism_dist, not this binary path)
        variables = sorted(set(self.marginal) | set(self.design_rows))
        belongs, keep = self._borrowing(variables)
        cfg = tuple(config.get(p) for p in parents)
        pop = self.population.cell(v, parents, cfg) if belongs and v not in keep else None
        if pop is None:
            return own
        if fit is not None and hasattr(fit, "var"):
            var_own = fit.var(config)
        else:
            var_own = max(own * (1 - own), 1e-3) / (self._cells(self._rows(v), parents).get(cfg, [0, 0])[0] + 2)
        var_pop = pop[1] + pop[2]
        return (own / var_own + pop[0] / max(var_pop, 1e-9)) / (1 / var_own + 1 / max(var_pop, 1e-9))

    def _bias_prior(self, v: str, parents: list[str]) -> float | None:
        """0.6.0 b: the passive data's squared bias for v, learned from related systems (fused mechanisms only)."""
        if self.population is None or not self.population.bias_prior or self.mechanism_model != "fused" or not parents:
            return None
        belongs, keep = self._borrowing(sorted(set(self.marginal) | set(self.design_rows)))
        return self.population.passive_bias(v, parents) if belongs and v not in keep else None

    def _borrowing(self, variables: list[str]) -> tuple[bool, set]:
        """0.6.0: (does this system belong to the learned population?, the variables that keep their own estimate)."""
        if not self.population.tasks:
            return False, set(variables)
        if not hasattr(self.population, "cell_dist") and any(set(self.domain(v)) - {0, 1} for v in variables):
            return False, set(variables)  # 0.6.5 fix: the binary PopulationPrior cannot pool values beyond 0 and 1
        key = ("population", tuple(variables), self.population.tasks, sum(self.design_n.values()))
        if key not in self._fits:
            p_task, p_var = self.population.misfit(self, variables)
            a = self.population.alpha
            self._fits[key] = (p_task >= a, {v for v, p in p_var.items() if p < a})
        return self._fits[key]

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

    def simulate_do(self, setting: dict, y: str, variables: list[str]) -> float:
        """P(y = 1 | do(setting)) from the causal world model (binary variables)."""
        if y in setting:
            return float(setting[y] == 1)
        edges = self.causal_graph(variables)
        parents = {v: [a for a, b in edges if b == v] for v in variables}
        anc, stack = set(), [y]
        while stack:  # y and its ancestors, stopping at the intervened variables
            v = stack.pop()
            if v not in anc and v not in setting:
                anc.add(v)
                stack += parents[v]
        roots = sorted(v for v in anc if not parents[v])  # no learned causes: drawn jointly from the passive records
        rest, order = anc - set(roots), []
        while len(order) < len(rest):  # topological; a cycle falls back to name order
            ready = [v for v in sorted(rest - set(order)) if all(p in setting or p in roots or p in order for p in parents[v])]
            order.append((ready or sorted(rest - set(order)))[0])
        rows = self._passive_since(max((self.since[r] for r in roots if r in self.since), default=None))
        configs = Counter(tuple(r[v] for v in roots) for r in rows if all(v in r for v in roots)) if roots else Counter({(): 1})
        total, out = sum(configs.values()), 0.0
        for cfg, n in configs.items():
            branches = [({**dict(zip(roots, cfg)), **setting}, 1.0)]
            for v in order:
                grown = []
                for vals, w in branches:
                    pr = self.mechanism(v, parents[v], vals)
                    grown += [({**vals, v: 1}, w * pr), ({**vals, v: 0}, w * (1 - pr))]
                branches = grown
            out += n / (total or 1) * sum(w for vals, w in branches if vals.get(y) == 1)
        return out

    # CAP1: variables with more than two values. Discovery needs nothing new: the plain design contrasts (`controlled` and
    # `interactions` off) compare any values. Mechanisms, the world model and planning get distribution versions.
    def domain(self, v: str) -> list:
        """The values v has taken in any record."""
        key = ("domain", v, len(self.passive_rows), sum(self.design_n.values()))
        if key not in self._fits:
            vals = {r[v] for r in self.passive_rows if v in r} | {val for _, val in self.design_rows.get(v, [])}
            vals |= {st[v] for rows in self.design_rows.values() for st, _ in rows if v in st}
            self._fits[key] = sorted(vals)
        return self._fits[key]

    def mechanism_dist(self, v: str, parents: list[str], config: dict) -> dict:
        """P(v | do(parents = config)) over v's values: the design frequency in the configuration's cell, smoothed toward
        v's design distribution (2 pseudo-records); v's passive distribution when it was never a target. 0.6.3: with a
        MultiPopulationPrior (asm/meta_learning.py) that the system belongs to, combined by precision with the earlier
        systems' pooled distribution for the cell."""
        dist, var = self._own_dist(v, parents, config)
        pop = self.population
        if pop is None or not hasattr(pop, "cell_dist") or not pop.tasks or not getattr(self, "_pop_variables", None):
            return dist
        belongs, keep = self._borrowing(self._pop_variables)
        pooled = pop.cell_dist(v, parents, tuple(config.get(p) for p in parents), self.domain(v)) if belongs and v not in keep else None
        if pooled is None:
            return dist
        mean, tau2, var_mean = pooled
        w = var / (var + tau2 + var_mean) if var + tau2 + var_mean > 0 else 0.0
        return {a: w * mean.get(a, 0.0) + (1 - w) * q for a, q in dist.items()}

    def _own_dist(self, v: str, parents: list[str], config: dict) -> tuple[dict, float]:
        """(the system's own P(v | do(parents = config)), its sampling variance summed over values)."""
        pushers = frozenset(self.pushed.get(v, ()))
        key = ("mdist", v, tuple(parents), len(self.design_rows[v]), len(self.passive_rows), pushers)
        if key not in self._fits:
            dom, rows = self.domain(v), self._rows(v)
            pushed = bool(pushers)  # CAP3: a tool pushes v directly, so its design records are not v's mechanism: use
            if pushed:  # its passive records in their place
                rows = [({p: r[p] for p in parents if p in r}, r[v]) for r in self._passive_since(self.since.get(v)) if v in r]
            src = Counter(val for _, val in rows) if rows else Counter(r[v] for r in self.passive_rows if v in r)
            base = {a: (src[a] + 1) / (sum(src.values()) + len(dom)) for a in dom}
            cells: dict = defaultdict(Counter)
            for st, val in rows:
                if all(p in st for p in parents):
                    cells[tuple(st[p] for p in parents)][val] += 1
            seen: dict = defaultdict(Counter)
            if rows and self.passive_fusion != "off" and not pushed:
                for r in self._passive_since(self.since.get(v)):
                    if v in r and all(p in r for p in parents):
                        seen[tuple(r[p] for p in parents)][r[v]] += 1
            bias = self._bias2(cells, seen, dom) if self.passive_fusion == "safe" else 0.0
            self._fits[key] = (dom, base, cells, bool(rows), seen, bias)
        dom, base, cells, designed, seen, bias = self._fits[key]
        if not designed:
            return dict(base), 1.0  # no design record: as uncertain as can be
        cfg = tuple(config.get(p) for p in parents)
        c, s = cells.get(cfg, Counter()), seen.get(cfg, Counter())
        n, m = sum(c.values()), sum(s.values())
        d = {a: (c[a] + 2 * base[a]) / (n + 2) for a in dom}
        var_d = sum(q * (1 - q) for q in d.values()) / (n + 3)
        if not m:
            return d, var_d
        p = {a: s[a] / m for a in dom}
        var_p = sum(q * (1 - q) for q in p.values()) / m
        lam = var_d / (var_d + var_p + bias) if var_d + var_p + bias > 0 else 0.0
        return {a: lam * p[a] + (1 - lam) * d[a] for a in dom}, (1 - lam) ** 2 * var_d + lam ** 2 * (var_p + bias)

    @staticmethod
    def _bias2(cells: dict, seen: dict, dom: list) -> float:
        """CAP2: the squared bias of v's passive cells against its design cells (a hidden confounder of v and its parents
        makes passive P(v | parents) differ from P(v | do(parents))): per cell both have, the squared distance less both
        sampling variances, averaged over cells by their design records and floored at 0."""
        est = []
        for cfg, c in cells.items():
            s, n = seen.get(cfg), sum(c.values())
            if s and n > 1:
                m = sum(s.values())
                d, p = {a: c[a] / n for a in dom}, {a: s[a] / m for a in dom}
                est.append((n, sum((d[a] - p[a]) ** 2 - d[a] * (1 - d[a]) / (n - 1) - p[a] * (1 - p[a]) / m for a in dom)))
        return max(0.0, sum(n * e for n, e in est) / sum(n for n, _ in est)) if est else 0.0

    def simulate_do_dist(self, setting: dict, y: str, variables: list[str]) -> dict:
        """P(y | do(setting)) over y's values, from the discovered graph, `mechanism_dist` and the passive joint of the
        ancestors without learned parents (as `simulate_do`, for any values)."""
        if y in setting:
            return {a: float(a == setting[y]) for a in self.domain(y)}
        edges = self.causal_graph(variables)
        parents = {v: [a for a, b in edges if b == v] for v in variables}
        anc, stack = set(), [y]
        while stack:
            v = stack.pop()
            if v not in anc and v not in setting:
                anc.add(v)
                stack += parents[v]
        roots = sorted(v for v in anc if not parents[v])
        rest, order = anc - set(roots), []
        while len(order) < len(rest):
            ready = [v for v in sorted(rest - set(order)) if all(p in setting or p in roots or p in order for p in parents[v])]
            order.append((ready or sorted(rest - set(order)))[0])
        configs = Counter(tuple(r[v] for v in roots) for r in self.passive_rows if all(v in r for v in roots)) if roots else Counter({(): 1})
        if roots and self.passive_fusion == "none":  # 0.6.1: no passive data at all; a root's own design records as a
            dists = []  # target (nothing set it) show its current distribution; roots are then taken as independent
            for v in roots:
                c = Counter(val for _, val in self._rows(v)) or Counter(r[v] for r in self.passive_rows if v in r)
                dists.append(c)
            configs = Counter()
            for combo in itertools.product(*[sorted(c) for c in dists]):
                configs[combo] = math.prod(c[a] / sum(c.values()) for c, a in zip(dists, combo))
        total, out = sum(configs.values()), Counter()
        for cfg, n in configs.items():
            branches = [({**dict(zip(roots, cfg)), **setting}, 1.0)]
            for v in order:
                branches = [({**vals, v: a}, w * p) for vals, w in branches
                            for a, p in self.mechanism_dist(v, parents[v], vals).items() if p > 0]
            for vals, w in branches:
                out[vals[y]] += n / (total or 1) * w
        return {a: out[a] for a in self.domain(y)}

    def plan_dist(self, y: str, variables: list[str], desired, max_vars: int = 1) -> tuple[dict, float]:
        """(the setting of at most max_vars variables predicted to make y == desired most likely, that probability), any
        values. A larger setting replaces a smaller one only if it predicts strictly more."""
        best = ({}, -1.0)
        for k in range(1, max_vars + 1):
            for xs in itertools.combinations(sorted(v for v in variables if v != y), k):
                for vals in itertools.product(*[self.domain(x) for x in xs]):
                    p = self.simulate_do_dist(dict(zip(xs, vals)), y, variables).get(desired, 0.0)
                    if p > best[1] + 1e-12:
                        best = (dict(zip(xs, vals)), p)
        return best

    def plan_report(self, y: str, variables: list[str], desired, margin: float = 0.05, max_vars: int = 1,
                    fallback: str = "none") -> dict:
        """0.6.7: `plan_dist`'s plan, its predicted gain over doing nothing (`baseline`: the predicted P(y = desired)
        without an action), and whether it is identified: its variables are established ancestors of y in the learned
        graph and the predicted gain exceeds `margin`. When it is not, nothing learned says the action helps (a choice
        among equal predictions is arbitrary), so the caller should not rely on it. `fallback='direct'` (G67d, opt-in):
        an unidentified plan is replaced by `direct_plan` (`direct` is then True); `identified` is unchanged."""
        setting, p = self.plan_dist(y, variables, desired, max_vars)
        baseline = self.simulate_do_dist({}, y, variables).get(desired, 0.0)
        edges, anc, stack = self.causal_graph(variables), set(), [y]
        while stack:
            v = stack.pop()
            for a, b in edges:
                if b == v and a not in anc:
                    anc.add(a)
                    stack.append(a)
        rep = {"setting": setting, "p": p, "baseline": baseline, "direct": False,
               "identified": bool(setting) and set(setting) <= anc and p - baseline > margin}
        if fallback == "direct" and not rep["identified"] and (d := self.direct_plan(y, desired)):
            rep.update(setting=d, direct=True)
        return rep

    def direct_plan(self, y: str, desired) -> dict:
        """G67d: the single setting {x: a} with the highest P(y = desired | do(x = a)), read straight from the active
        design records with y as the target (every other variable is randomized there, so no graph is needed), each
        add-half smoothed: (hits + .5) / (n + 1). Ties go to the larger (x, a). {} without such records."""
        n, hit = {}, {}
        for s, v in self.design_rows.get(y, []):
            for x, a in s.items():
                if x != y:
                    n[(x, a)] = n.get((x, a), 0) + 1
                    hit[(x, a)] = hit.get((x, a), 0) + (v == desired)
        return dict([max(n, key=lambda k: ((hit[k] + 0.5) / (n[k] + 1), k))]) if n else {}

    def plan(self, y: str, variables: list[str], max_vars: int = 1, desired: int = 1) -> tuple[dict, float]:
        """(the best setting of at most max_vars variables other than y, its predicted P(y = desired))."""
        best = ({}, -1.0)
        others = [v for v in variables if v != y]
        for k in range(1, max_vars + 1):
            for xs in itertools.combinations(others, k):
                for vals in itertools.product((0, 1), repeat=k):
                    setting = dict(zip(xs, vals))
                    p1 = self.simulate_do(setting, y, variables)
                    score = p1 if desired == 1 else 1 - p1
                    if score > best[1] + 1e-12:
                        best = (setting, score)
        return best

    def next_experiment(self, variables: list[str], values: dict[str, list]) -> tuple[str, Any]:
        """The intervention that resolves the most: the variable with the most associations that are untested or
        inconclusive, set to its least-tested value. Ties go to the variable intervened on least."""
        def open_(e: dict) -> bool:  # EXT2 'precision': a significant pair whose interval is still wide stays open,
            # so a chance early significance is tested further instead of frozen (optional stopping)
            return e["status"] in ("associated_untested", "undetermined", "unknown") or (
                self.allocation == "precision" and e["status"] == "causal" and e["interval"] > self.negligible)

        def need(x: str) -> int:
            return sum(open_(self.effect(x, y)) for y in variables if y != x)
        x = max(variables, key=lambda v: (need(v), -sum(self.experiments[(v, a)] for a in values[v]), v))
        return x, min(values[x], key=lambda a: (self.experiments[(x, a)], str(a)))
