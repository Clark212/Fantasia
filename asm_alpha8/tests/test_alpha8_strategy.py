"""0.6.1: strategy selection (asm/strategy.py) and passive_fusion='none'."""
import random

import pytest

from asm.causal_layer import CausalLayer
from asm.strategy import StrategySelector, fresh_test, holdout_losses, passive_features, shift_test


def _layer(shift=0.0, seed=0):
    """x (3 values, a root) -> y (= x mostly). Passive records of x come from a shifted distribution when shift > 0."""
    rnd, layer = random.Random(seed), CausalLayer()
    def draw(x=None, passive=False):
        if x is None:
            x = 0 if passive and rnd.random() < shift else rnd.randrange(3)
        return {"x": x, "y": x if rnd.random() < 0.8 else rnd.randrange(3)}
    for _ in range(600):
        layer.observe(draw(passive=True))
    for i in range(240):
        r = draw(i % 3)
        layer.observe_design({"x": r["x"]}, {"y": r["y"]})
        layer.observe_design({"y": rnd.randrange(3)}, {"x": draw()["x"]})  # x as a target (y set at random): x's own
        # current distribution
    return layer


def test_none_uses_no_passive_data_for_roots():
    with pytest.raises(ValueError):
        CausalLayer(passive_fusion="sometimes")
    layer = _layer(shift=0.9)
    p = {f: CausalLayer.from_state(layer.state(), passive_fusion=f).simulate_do_dist({}, "y", ["x", "y"])[0]
         for f in ("off", "none")}
    assert p["off"] > 0.6 and abs(p["none"] - 1 / 3) < 0.1  # shifted passive data pull 'off'; 'none' ignores them


def test_features_show_the_shift_and_holdout_scores_every_strategy():
    same, moved = passive_features(_layer(0.0), ["x", "y"]), passive_features(_layer(0.9), ["x", "y"])
    assert len(same) == 6 and moved[5] > same[5] + 0.2 and abs(same[5]) < 0.02
    strategies = {f: (lambda f: lambda lay: setattr(lay, "passive_fusion", f))(f) for f in ("none", "pool")}
    losses = holdout_losses(_layer(0.0), ["x", "y"], strategies, dist=True)
    assert set(losses) == {"none", "pool"} and len(losses["none"]) == len(losses["pool"]) > 0


def test_selector_learns_from_experience_and_overrides_only_on_clear_evidence():
    sel = StrategySelector(k=2)
    assert sel.choose((0.0,), ["a", "b"])[0] == "a"  # no experience: the first strategy
    for f, la, lb in ((0.0, 0.1, 0.3), (0.1, 0.1, 0.3), (1.0, 0.5, 0.2), (0.9, 0.5, 0.2)):
        sel.record((f,), {"a": la, "b": lb})
    assert sel.choose((0.05,), ["a", "b"])[0] == "a" and sel.choose((0.95,), ["a", "b"])[0] == "b"
    clear = {"a": [0.5] * 30, "b": [0.1 + 0.01 * (i % 3) for i in range(30)]}
    noisy = {"a": [0.5, 0.1] * 15, "b": [0.1, 0.5] * 15}
    assert sel.choose((0.05,), ["a", "b"], clear) == ("b", {"learned": "a", "predicted": sel.predict((0.05,), ["a", "b"]),
                                                            "overridden": True})
    assert sel.choose((0.05,), ["a", "b"], noisy)[0] == "a"
    assert StrategySelector.from_state(sel.state()).memory == sel.memory


def test_fresh_test_tells_a_passive_shift_from_a_push():
    """0.6.1 d: fresh passive records, compared with the earlier ones, reject only when the earlier passive data came from
    another environment; the design records (where a tool's push would show) play no part."""
    def fresh(layer, n=150, seed=9):
        rnd = random.Random(seed)
        for _ in range(n):  # the current environment: x uniform (the shift was in the earlier passive data only)
            x = rnd.randrange(3)
            layer.observe({"x": x, "y": x if rnd.random() < 0.8 else rnd.randrange(3)})
        return fresh_test(layer, ["x", "y"], n)
    assert fresh(_layer(0.9)) < 1e-6 and shift_test(_layer(0.9), ["x", "y"]) < 1e-6
    assert fresh(_layer(0.0)) > 0.01
    assert fresh_test(_layer(0.0), ["x", "y"], 0) == 1.0  # no fresh records: no evidence
