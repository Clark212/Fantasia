"""0.6.2, second attempt: CausalLayer(design_priority='quality') weighs experiment value by evidence quality."""
import random

import pytest

from asm.causal_layer import CausalLayer


def _layer(shift_x: float = 0.0, seed: int = 0, **kw) -> CausalLayer:
    """x and y: independent three-valued roots with equal design records. x's passive records come from a shifted
    distribution when shift_x > 0 (y's never do)."""
    rnd, layer = random.Random(seed), CausalLayer(**{"passive_fusion": "safe", "design_priority": "quality", **kw})
    for _ in range(600):
        layer.observe({"x": 0 if rnd.random() < shift_x else rnd.randrange(3), "y": rnd.randrange(3)})
    rnd = random.Random(seed + 1)  # the same design records whatever the passive data
    for _ in range(60):
        layer.observe_design({"y": rnd.randrange(3)}, {"x": rnd.randrange(3)})
        layer.observe_design({"x": rnd.randrange(3)}, {"y": rnd.randrange(3)})
    return layer


def test_quality_is_opt_in_and_kept_in_state():
    assert CausalLayer().design_priority == "coverage"
    with pytest.raises(ValueError):
        CausalLayer(design_priority="best")
    layer = _layer()
    assert CausalLayer.from_state(layer.state()).design_priority == "quality"


def test_untrusted_passive_data_leave_more_to_learn():
    """Shifted passive data of x disagree with x's own design records, so safe fusion trusts them less: x's mechanism
    stays more uncertain. Without passive fusion the shift makes no difference."""
    mean = lambda shift, **kw: sum(_layer(shift, sd, **kw)._evidence_var("x", []) for sd in range(6)) / 6  # noqa: E731
    shifted, same, off = mean(0.9), mean(0.0), mean(0.9, passive_fusion="off")
    assert shifted > 2 * same  # trusted passive data reduce the uncertainty; shifted ones hardly do
    assert off == pytest.approx(mean(0.0, passive_fusion="off")) and shifted == pytest.approx(off, rel=0.05)
    layer = _layer(shift_x=0.9)
    value = CausalLayer.from_state(layer.state(), design_priority="value").design_values(["x", "y"])
    quality = layer.design_values(["x", "y"])
    assert quality["x"] - value["x"] != pytest.approx(0.0)  # only the uncertainty term differs from 'value'


def test_records_from_a_pushing_tool_count_less():
    layer = _layer()
    before = layer._evidence_var("x", [])
    layer.pushed["x"] = {"y"}  # CAP3: the tool that sets y also pushes x
    assert layer._evidence_var("x", []) > 1.5 * before
