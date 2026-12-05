"""0.6.0 Meta-Learning Foundation: a population prior learned from related systems (asm/meta_learning.py)."""
import random

from asm.causal_layer import CausalLayer
from asm.meta_learning import PopulationPrior, chi2_sf


def system(p1: float, p0: float, seed: int, n_passive: int, n_design: int) -> CausalLayer:
    """x -> y with P(y=1 | do x=1) = p1, P(y=1 | do x=0) = p0; x is randomized in the designs."""
    rnd, layer = random.Random(seed), CausalLayer(controlled=True, mechanism_model="fused")
    draw = lambda: (lambda x: {"x": x, "y": int(rnd.random() < (p1 if x else p0))})(int(rnd.random() < 0.5))  # noqa: E731
    for _ in range(n_passive):
        layer.observe(draw())
    for i in range(n_design):
        x = i % 2
        layer.observe_design({"x": x}, {"y": int(rnd.random() < (p1 if x else p0))})
    return layer


def population(n: int = 8, spread: float = 0.03) -> PopulationPrior:
    prior, rnd = PopulationPrior(), random.Random(0)
    for i in range(n):
        prior.record(system(0.85 + rnd.uniform(-spread, spread), 0.15 + rnd.uniform(-spread, spread), i, 400, 200), ["x", "y"])
    return prior


def test_pooling_learns_the_spread_between_systems():
    assert PopulationPrior._pool([(0.5, 0.01)] * 6)[1] == 0.0
    mean, tau2, var_mean = PopulationPrior._pool([(0.2, 0.001), (0.8, 0.001), (0.3, 0.001), (0.7, 0.001)])
    assert abs(mean - 0.5) < 1e-9 and tau2 > 0.05 and var_mean > tau2 / 4 - 1e-9
    assert chi2_sf(0.0, 3) > 0.99 and chi2_sf(30.0, 3) < 0.001


def test_a_related_system_borrows_the_consensus_graph_and_mechanisms():
    prior = population()
    assert prior.consensus(["x", "y"]) == {("x", "y")}
    own = system(0.85, 0.15, 99, 30, 10)  # too few records to find the edge alone
    assert own.causal_graph(["x", "y"]) == []
    meta = system(0.85, 0.15, 99, 30, 10)
    meta.population = prior
    assert meta._borrowing(["x", "y"])[0]
    assert meta.causal_graph(["x", "y"]) == [("x", "y")]
    err = lambda layer: abs(layer.mechanism("y", ["x"], {"x": 1}) - 0.85) + abs(layer.mechanism("y", ["x"], {"x": 0}) - 0.15)  # noqa: E731
    assert err(meta) < err(own) and err(meta) < 0.1


def test_a_variable_unlike_the_population_keeps_its_own_estimate():
    foreign = system(0.15, 0.85, 99, 300, 100)  # the opposite effect
    foreign.population = population()
    assert "y" in foreign._borrowing(["x", "y"])[1]
    assert abs(foreign.mechanism("y", ["x"], {"x": 1}) - 0.15) < 0.05 and abs(foreign.mechanism("y", ["x"], {"x": 0}) - 0.85) < 0.05


def test_a_system_unlike_the_population_borrows_nothing():
    rnd, prior = random.Random(1), population()
    foreign = CausalLayer(controlled=True, mechanism_model="fused", population=prior)
    for _ in range(300):  # x and y now agree only by chance, and x is mostly 0
        foreign.observe({"x": int(rnd.random() < 0.1), "y": int(rnd.random() < 0.5)})
    for i in range(10):
        foreign.observe_design({"x": i % 2}, {"y": int(rnd.random() < 0.5)})
    assert not foreign._borrowing(["x", "y"])[0]
    assert foreign.causal_graph(["x", "y"]) == []


def test_the_learned_passive_bias_lets_a_new_system_trust_its_passive_data():
    """0.6.0 b: y was never a design target in the new system, so it cannot tell whether its passive data are biased;
    the related systems have shown that they are not (no hidden confounder), and the new mechanism differs."""
    plain, learned = population(spread=0.1), PopulationPrior(bias_prior=True)
    learned.layers = plain.layers
    assert learned.passive_bias("y", ["x"]) < 0.01
    new = system(0.75, 0.25, 99, 300, 0)
    err = {}
    for name, prior in (("plain", plain), ("learned", learned)):
        new.population, new._fits = prior, {}
        err[name] = abs(new.mechanism("y", ["x"], {"x": 1}) - 0.75) + abs(new.mechanism("y", ["x"], {"x": 0}) - 0.25)
    assert err["learned"] < err["plain"] - 0.05
    assert PopulationPrior().bias_prior is False


def test_defaults_and_through_the_engine(tmp_path):
    from asm import ASMConfig, ASMEngine
    assert CausalLayer().population is None and ASMConfig().causal_meta_learning is True
    e = ASMEngine(tmp_path / "w.db", config=ASMConfig(snapshot_every_events=10 ** 9, causal_meta_learning=True))
    e.observe_design({"x": 1}, {"y": 1})
    e.new_causal_system(["x", "y"])
    assert e.causal_population.tasks == 1 and e.causal.population is e.causal_population and not e.causal.design_rows
    e.close(save_snapshot=False)


def test_claim_prior_learns_that_effects_are_rare_and_demands_more_evidence():
    """EXT3: from earlier systems where most tested pairs have no effect, the learned prior requires stronger evidence
    than a vague prior for the same contrast; with a vague prior a moderate contrast is accepted."""
    from asm.meta_learning import ClaimPrior

    class Past:
        def __init__(self, stats):
            self.stats = stats

        def do_stats(self, variables):
            return self.stats
    rare = ClaimPrior(q=0.2)
    for _ in range(20):  # 9 of 10 tested pairs without effect, 1 with a large one
        rare.record(Past([(j % 3 / 100, 0.05) for j in range(9)] + [(0.5, 0.05)]), [])
    vague = ClaimPrior(q=0.2)
    assert rare.p_effect(0.12, 0.05) < vague.p_effect(0.12, 0.05) and rare.p_effect(0.5, 0.05) > 0.99
    assert rare.fits([(0.02, 0.05), (0.01, 0.05), (0.5, 0.05)])
    assert not ClaimPrior().tasks and CausalLayer().claim_prior is None


def test_multi_population_prior_lends_to_related_systems_and_refuses_foreign_ones():
    """0.6.3: a MultiPopulationPrior from earlier systems where y copies x (3 values) lends that mechanism to a new
    system with few records; a foreign system (y = 2 - x) is refused by the guards."""
    import random
    from asm.causal_layer import CausalLayer
    from asm.meta_learning import MultiPopulationPrior

    def system(seed, flip=False, n_passive=300, n_design=150):
        rnd, layer = random.Random(seed), CausalLayer(passive_fusion="safe")
        f = (lambda x: 2 - x) if flip else (lambda x: x)
        for _ in range(n_passive):
            x = rnd.randrange(3)
            layer.observe({"x": x, "y": f(x) if rnd.random() < 0.85 else rnd.randrange(3)})
        for i in range(n_design):
            x = i % 3
            layer.observe_design({"x": x}, {"y": f(x) if rnd.random() < 0.85 else rnd.randrange(3)})
            layer.observe_design({"y": rnd.randrange(3)}, {"x": rnd.randrange(3)})
        return layer
    prior = MultiPopulationPrior(passive_guard=True)
    for s in range(5):
        prior.record(system(s), ["x", "y"])
    assert ("x", "y") in prior.consensus(["x", "y"])
    new = system(10, n_passive=30, n_design=4)
    new.population = prior
    assert new._borrowing(["x", "y"])[0]
    assert new.simulate_do_dist({"x": 2}, "y", ["x", "y"])[2] > 0.6
    foreign = system(11, flip=True, n_passive=60, n_design=12)
    foreign.population = prior
    belongs, keep = foreign._borrowing(["x", "y"])
    assert not belongs or "y" in keep


def test_analogy_maps_renamed_variables_and_refuses_an_unrelated_system():
    """0.6.4: a renamed copy of a population's system is mapped back to the right variables and gets a transfer; a
    system with unrelated behaviour is refused by the calibrated cost (no mapping)."""
    import random
    from asm.analogy import map_variables, renamed_layer, transfer_mapping
    from asm.causal_layer import CausalLayer

    def system(seed, names=("a", "b", "c"), unrelated=False, n_passive=400, n_design=120):
        rnd, layer = random.Random(seed), CausalLayer(passive_fusion="safe")
        a_, b_, c_ = names
        def draw(a=None, b=None):
            a = rnd.randrange(3) if a is None else a
            if unrelated:
                return {a_: a, b_: rnd.randrange(2), c_: rnd.randrange(4)}
            b = (a % 2 if rnd.random() < 0.9 else rnd.randrange(2)) if b is None else b
            return {a_: a, b_: b, c_: (a + b) % 4 if rnd.random() < 0.85 else rnd.randrange(4)}
        for _ in range(n_passive):
            layer.observe(draw())
        for i in range(n_design):
            r = draw(i % 3)
            layer.observe_design({a_: r[a_]}, {b_: r[b_]})
            r = draw(rnd.randrange(3), rnd.randrange(2))
            layer.observe_design({a_: r[a_], b_: r[b_]}, {c_: r[c_]})
        return layer
    past = [system(s) for s in range(6)]
    names = {"a": "Z", "b": "X", "c": "Y"}
    new = system(50, names=("Z", "X", "Y"), n_passive=150, n_design=30)
    mapping, _ = map_variables(new, ["X", "Y", "Z"], past, ["a", "b", "c"])
    assert mapping == {v: k for k, v in names.items()}
    assert renamed_layer(past[0], names).domain("Y") == past[0].domain("c")
    assert transfer_mapping(new, ["X", "Y", "Z"], past, ["a", "b", "c"])[0] == mapping
    odd = system(51, names=("Z", "X", "Y"), unrelated=True, n_passive=150, n_design=30)
    assert transfer_mapping(odd, ["X", "Y", "Z"], past, ["a", "b", "c"])[0] is None
