"""INT1: causal knowledge (the layer and the learned population prior) kept in the engine's memory across restarts."""
import random

import pytest

pytest.importorskip("torch")
from asm import ASMConfig, ASMEngine  # noqa: E402
from asm.causal_layer import CausalLayer  # noqa: E402


def feed(e, seed, n_passive=200, rounds=4):
    rnd = random.Random(seed)
    draw = lambda s=None: (lambda x: {"x": x, "y": int(rnd.random() < (0.8 if x else 0.2)), "z": int(rnd.random() < 0.5)})(  # noqa: E731
        s["x"] if s and "x" in s else int(rnd.random() < 0.5))
    for _ in range(n_passive):
        e.observe_variables(draw())
    for _ in range(rounds):
        targets, randomized = e.next_causal_design(["x", "y", "z"])
        for s in CausalLayer.assignments(randomized, 20, rnd):
            rec = draw(s)
            e.observe_design(s, {t: rec[t] for t in targets})


def test_layer_state_round_trip_is_exact():
    a = CausalLayer(controlled=True, mechanism_model="fused")
    rnd = random.Random(0)
    for i in range(300):
        a.observe({"x": i % 2, "y": int(rnd.random() < 0.5)})
        if i % 10 == 0:
            a.observe_design({"x": i % 4 // 2}, {"y": int(rnd.random() < 0.7)})
    a.observe_intervention("x", 1, {"y": 1})
    b = CausalLayer.from_state(a.state())
    assert b.state() == a.state()
    assert b.simulate_do({"x": 1}, "y", ["x", "y"]) == a.simulate_do({"x": 1}, "y", ["x", "y"])
    assert b.effect("x", "y") == a.effect("x", "y")


def test_engine_keeps_causal_knowledge_and_population_across_restarts(tmp_path):
    cfg = ASMConfig(snapshot_every_events=10 ** 9, causal_memory=True, causal_meta_learning=True,
                    causal_controlled=True, causal_mechanism="fused")
    e = ASMEngine(tmp_path / "w.db", config=cfg)
    feed(e, 1)
    e.new_causal_system(["x", "y", "z"])  # the first system goes into the population
    feed(e, 2, n_passive=50, rounds=1)
    before = (e.causal.state(), e.causal_population.tasks, e.simulate_intervention({"x": 1}, "y", ["x", "y", "z"]))
    e.close()
    e2 = ASMEngine(tmp_path / "w.db", config=cfg)
    after = (e2.causal.state(), e2.causal_population.tasks, e2.simulate_intervention({"x": 1}, "y", ["x", "y", "z"]))
    assert after == before and after[1] == 1 and e2.causal.population is e2.causal_population
    e2.close(save_snapshot=False)


def test_memory_off_keeps_nothing(tmp_path):
    assert ASMConfig().causal_memory is True  # default since 2026-12-01
    e = ASMEngine(tmp_path / "w.db", config=ASMConfig(snapshot_every_events=10 ** 9, causal_memory=False))
    feed(e, 1, rounds=1)
    e.close()
    e2 = ASMEngine(tmp_path / "w.db", config=ASMConfig(snapshot_every_events=10 ** 9, causal_memory=False))
    assert not e2.causal.passive_rows
    e2.close(save_snapshot=False)


def test_engine_default_passive_fusion_is_safe_and_survives_restart(tmp_path):
    """CAP2 as an engine default (owner, 2026-12-02): layers use 'safe' passive fusion, also after a restart; the
    multi-level queries answer over every value. The CausalLayer class default stays 'off'."""
    assert ASMConfig().causal_passive_fusion == "safe" and CausalLayer().passive_fusion == "off"
    cfg = ASMConfig(snapshot_every_events=10 ** 9)
    e = ASMEngine(tmp_path / "a.db", config=cfg)
    feed(e, 3, rounds=12)
    assert e.causal.passive_fusion == "safe"
    p = e.simulate_intervention_dist({"x": 1}, "y", ["x", "y", "z"])
    assert set(p) == {0, 1} and abs(sum(p.values()) - 1) < 1e-9 and p[1] > 0.6
    assert e.plan_causal_intervention_dist("y", ["x", "y", "z"], 1)[0] == {"x": 1}
    e.close()
    e = ASMEngine(tmp_path / "a.db", config=cfg)
    assert e.causal.passive_fusion == "safe" and e.simulate_intervention_dist({"x": 1}, "y", ["x", "y", "z"]) == p
    e.close(save_snapshot=False)


def test_engine_defaults_survive_multi_valued_data(tmp_path):
    """0.6.5 fix: with today's defaults (the binary PopulationPrior on), systems whose variables have three values must
    not crash the prior's pooling; the binary prior simply lends nothing to them."""
    cfg = ASMConfig(snapshot_every_events=10 ** 9)
    e = ASMEngine(tmp_path / "m.db", config=cfg)
    rnd = random.Random(5)
    for _ in range(2):
        for _ in range(200):
            x = rnd.randrange(3)
            e.observe_variables({"x": x, "y": x if rnd.random() < 0.8 else rnd.randrange(3)})
        for i in range(120):
            x = i % 3
            e.observe_design({"x": x}, {"y": x if rnd.random() < 0.8 else rnd.randrange(3)})
        e.new_causal_system(["x", "y"])
    for _ in range(50):
        x = rnd.randrange(3)
        e.observe_variables({"x": x, "y": x})
    p = e.simulate_intervention_dist({"x": 2}, "y", ["x", "y"])
    assert abs(sum(p.values()) - 1) < 1e-9 and e.causal._borrowing(["x", "y"])[0] is False
    e.close(save_snapshot=False)
