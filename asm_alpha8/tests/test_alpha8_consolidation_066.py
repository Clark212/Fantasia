"""0.6.6 Knowledge Consolidation: CausalLayer.consolidate (within one system) and ConsolidatedPrior (across systems)."""
import random

from asm.causal_layer import CausalLayer
from asm.config import ASMConfig
from asm.engine import ASMEngine
from asm.meta_learning import ConsolidatedPrior

VARS = ["x", "y", "z"]


def feed(layer, p_y, n, seed, z_dep=0.8):
    """x -> y (P(y=1 | x) = p_y[x]), z independent; passive records and randomized designs with y and z as targets."""
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.randrange(2)
        layer.observe({"x": x, "y": int(rnd.random() < p_y[x]), "z": int(rnd.random() < z_dep)})
        x = rnd.randrange(2)
        layer.observe_design({"x": x}, {"y": int(rnd.random() < p_y[x]), "z": int(rnd.random() < z_dep)})


def test_consolidate_is_lossless_in_a_stable_world_and_stores_less():
    full, cons = CausalLayer(passive_fusion="safe"), CausalLayer(passive_fusion="safe")
    for i in range(4):
        feed(full, (0.2, 0.8), 150, i)
        feed(cons, (0.2, 0.8), 150, i)
        stale = cons.consolidate(VARS, 100, 100)
    assert stale == {v: [] for v in VARS} and len(cons.epochs) == 1
    assert sorted(full.causal_graph(VARS)) == sorted(cons.causal_graph(VARS))
    for x in (0, 1):
        assert full.mechanism_dist("y", ["x"], {"x": x}) == cons.mechanism_dist("y", ["x"], {"x": x})
    st = cons.state()
    stored = len(st["passive"]) + sum(len(r) for r in st["design"].values()) + sum(
        len(e["passive"]) + sum(len(r) for r in e["design"].values()) for e in st["epochs"])
    assert stored < len(full.state()["passive"]) + sum(len(r) for r in full.state()["design"].values())
    again = CausalLayer.from_state(st)
    assert again.mechanism_dist("y", ["x"], {"x": 1}) == cons.mechanism_dist("y", ["x"], {"x": 1})
    assert len(again.passive_rows) == len(cons.passive_rows)


def test_a_changed_mechanism_makes_old_epochs_stale_but_kept_with_provenance():
    layer = CausalLayer(passive_fusion="safe")
    for i in range(4):
        feed(layer, (0.2, 0.8) if i < 2 else (0.8, 0.2), 150, i)
        stale = layer.consolidate(VARS, 100, 100)
    assert stale["y"] and not stale["x"]
    old = layer.epochs[stale["y"][0]]
    assert old["from"] == 0 and old["n_design"] > 0 and old["fit"]["y"] is False
    # y's mechanism now follows the new world only
    assert layer.mechanism_dist("y", ["x"], {"x": 1})[1] < 0.4


def test_project_lends_stale_epochs_passive_records_without_the_stale_variables():
    plain, proj = CausalLayer(passive_fusion="safe"), CausalLayer(passive_fusion="safe")
    for i in range(4):
        for layer, project in ((plain, False), (proj, True)):
            feed(layer, (0.2, 0.8) if i < 2 else (0.8, 0.2), 150, i)
            stale = layer.consolidate(VARS, 100, 100, project=project)
    assert stale["y"]  # the same epochs are stale in both
    assert len(proj.passive_rows) > len(plain.passive_rows)
    assert all("y" in r for r in plain.passive_rows)
    assert sum("y" not in r for r in proj.passive_rows) == len(proj.passive_rows) - len(plain.passive_rows)
    assert proj.mechanism_dist("y", ["x"], {"x": 1})[1] < 0.4  # y still follows the new world only
    assert CausalLayer.from_state(proj.state()).passive_rows == proj.passive_rows


def test_consolidated_prior_keeps_contradicting_families_apart_and_forgets():
    prior = ConsolidatedPrior()
    for i in range(8):
        layer = CausalLayer(passive_fusion="safe")
        feed(layer, (0.1, 0.9) if i % 2 else (0.9, 0.1), 300, 100 + i)
        prior.record(layer, VARS, system_id=f"{'ab'[i % 2]}{i}")
    groups = sorted(sorted(g) for g in prior.groups())
    assert [{x[0] for x in g} for g in groups] == [{"a"}, {"b"}]
    new = CausalLayer(passive_fusion="safe", population=prior)
    feed(new, (0.1, 0.9), 20, 999)
    new.causal_graph(VARS)
    assert new._borrowing(VARS)[0]
    assert all(i.startswith("b") for ids, g in prior._groups if g is prior._active for i in ids)
    prior.forget("b1")
    assert "b1" not in sum(prior.groups(), [])
    again = ConsolidatedPrior.from_state(prior.state())
    assert again.groups() == prior.groups()


def test_engine_keeps_a_consolidated_prior_in_memory(tmp_path):
    cfg = ASMConfig(snapshot_every_events=10 ** 9, causal_memory=True, causal_multi_prior=True,
                    causal_consolidation=True)
    e = ASMEngine(tmp_path / "w.db", config=cfg)
    assert isinstance(e.causal_multi, ConsolidatedPrior)
    feed(e.causal, (0.2, 0.8), 150, 1)
    assert e.consolidate_causal_memory(VARS, 50, 50) == {v: [] for v in VARS}
    e.new_causal_system(VARS)
    e.close()
    e = ASMEngine(tmp_path / "w.db", config=cfg)
    assert isinstance(e.causal_multi, ConsolidatedPrior) and e.causal_multi.tasks == 1
    e.close(save_snapshot=False)
