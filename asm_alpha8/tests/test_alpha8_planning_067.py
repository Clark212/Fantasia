"""0.6.7 Planning Reliability (development): goal-directed designs, plan_report, level_correction."""
import random

from asm.causal_layer import CausalLayer


def _layer(n: int, effect: bool, **kw) -> CausalLayer:
    """x (4 levels) randomized, y (4 levels) the target; y depends on x only when `effect`."""
    rnd, layer = random.Random(0), CausalLayer(**kw)
    for _ in range(n):
        x = rnd.randrange(4)
        y = x if effect and rnd.random() < 0.8 else rnd.randrange(4)
        layer.observe({"x": x, "y": y})
        layer.observe_design({"x": x}, {"y": y})
    return layer


def test_level_correction_is_off_by_default_and_widens_multilevel_intervals_only():
    plain, corrected = _layer(200, False), _layer(200, False, level_correction=True)
    assert "level_correction" not in plain.state()["settings"]
    assert corrected.state()["settings"]["level_correction"] is True
    a, b = plain._contrast(plain.design, "y", "x"), corrected._contrast(corrected.design, "y", "x")
    assert a[0] == b[0] and b[1] > a[1]
    assert CausalLayer.from_state(corrected.state()).level_correction


def test_level_correction_still_finds_a_real_multilevel_cause():
    layer = _layer(200, True, level_correction=True)
    assert layer.direct_causes("y", ["x"])["x"] == "direct"


def test_plan_report_identifies_only_established_causes_with_a_predicted_gain():
    rep = _layer(200, True).plan_report("y", ["x", "y"], 2)
    assert rep["setting"] == {"x": 2} and rep["identified"] and rep["p"] - rep["baseline"] > 0.05
    assert not _layer(200, False, level_correction=True).plan_report("y", ["x", "y"], 2)["identified"]


def test_goal_directed_design_targets_the_least_covered_of_the_goal_and_its_causes():
    layer = _layer(200, True)  # y has 200 design records, its established cause x none
    layer.observe({"x": 0, "y": 0, "z": 1})
    assert layer.next_design(["x", "y", "z"], goal="y") == (["x"], ["y", "z"])
    assert _layer(200, False, level_correction=True).next_design(["x", "y"], goal="y") == (["y"], ["x"])


def test_split_consolidation_keeps_design_records_whose_mechanism_agrees():
    """G67b: an epoch whose y passive records disagree but whose y design records agree still lends y's design
    records; its passive records come back without y."""
    epoch = {"from": 0, "to": 1, "n_passive": 2, "n_design": 1, "project": False,
             "passive": [[[["x", 0], ["y", 1]], 2]], "design": {"y": [[[["x", 0]], 1, 3]]},
             "fit": {"x": True, "y": False}, "fit_design": {"x": True, "y": True}, "fit_passive": {"x": True, "y": False}}
    layer = CausalLayer.from_state({**CausalLayer().state(), "epochs": [epoch]})
    assert len(layer.design_rows["y"]) == 3
    assert layer.passive_rows == [{"x": 0}, {"x": 0}]
    whole = CausalLayer.from_state({**CausalLayer().state(), "epochs": [{k: v for k, v in epoch.items()
                                                                          if not k.startswith("fit_")}]})
    assert not whole.design_rows["y"] and not whole.passive_rows  # 0.6.6: the stale epoch is not used at all
