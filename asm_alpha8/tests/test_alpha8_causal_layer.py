"""0.5.0 Causal Reasoning Foundation: seeing versus doing (asm/causal_layer.py)."""
import random

from asm.causal_layer import CausalLayer


def sample(rnd, do=None):
    """Hidden u drives x and y (confounding); x does not affect y; x drives z."""
    u = rnd.random() < 0.5
    x = (rnd.random() < (0.9 if u else 0.1)) if do is None else do
    y = rnd.random() < (0.85 if u else 0.15)
    z = rnd.random() < (0.8 if x else 0.2)
    w = rnd.random() < 0.5  # unrelated
    return {"x": int(x), "y": int(y), "z": int(z), "w": int(w)}


def layer(passive=2000, interventions=0, seed=0):
    rnd, c = random.Random(seed), CausalLayer()
    for _ in range(passive):
        c.observe(sample(rnd))
    for i in range(interventions):
        v = i % 2
        rec = sample(rnd, do=v)
        c.observe_intervention("x", v, {k: val for k, val in rec.items() if k != "x"})
    return c


def test_association_alone_is_never_called_causal():
    c = layer()
    assert c.effect("x", "y")["status"] == "associated_untested"
    assert c.effect("x", "w")["status"] == "not_associated"
    pred = c.predict_do("y", "x", 1)
    assert pred["source"] == "no_effect_default" and abs(pred["p"][1] - 0.5) < 0.06  # not P(y | x=1) ~ 0.78


def test_too_few_interventions_stay_undetermined():
    assert layer(interventions=400).effect("x", "y")["status"] == "undetermined"  # the 99% interval is still too wide


def test_interventions_separate_confounding_from_effect():
    c = layer(interventions=2000)
    assert c.effect("x", "y")["status"] == "no_effect"
    assert c.effect("x", "z")["status"] == "causal"
    assert abs(c.predict_do("z", "x", 1)["p"][1] - 0.8) < 0.08 and c.predict_do("z", "x", 1)["source"] == "intervention"
    assert abs(c.predict_do("y", "x", 1)["p"][1] - 0.5) < 0.1


def test_next_experiment_targets_unresolved_associations():
    c = layer()
    x, v = c.next_experiment(["x", "y", "z", "w"], {k: [0, 1] for k in "xyzw"})
    assert x != "w" and v in (0, 1)
    tested = layer(interventions=2000)
    assert tested.next_experiment(["x", "y", "z", "w"], {k: [0, 1] for k in "xyzw"})[0] != "x"


def test_engine_exposes_the_layer(tmp_path):
    from asm import ASMConfig, ASMEngine
    e = ASMEngine(tmp_path / "w.db", config=ASMConfig(snapshot_every_events=10 ** 9))
    rnd = random.Random(1)
    for i in range(300):
        e.observe_intervention("x", i % 2, {k: v for k, v in sample(rnd, do=i % 2).items() if k != "x"})
    assert e.causal_effect("x", "z")["status"] == "causal"
    assert e.predict_intervention("z", "x", 0)["source"] == "intervention"
    e.close(save_snapshot=False)


def chain(rnd, setting):
    """x -> m -> y, with a hidden u driving x and y; `setting` fixes randomized variables."""
    u = rnd.random() < 0.5
    v = {}
    v["x"] = setting.get("x", int(rnd.random() < (0.85 if u else 0.15)))
    v["m"] = setting.get("m", int(rnd.random() < (0.85 if v["x"] else 0.15)))
    v["y"] = setting.get("y", int(rnd.random() < (0.3 + 0.5 * v["m"] + (0.15 if u else -0.15))))
    return v


def test_designs_find_direct_edges_not_indirect_or_confounded_ones():
    rnd, coin, c = random.Random(3), random.Random(4), CausalLayer()
    for _ in range(1000):
        c.observe(chain(rnd, {}))
    names = ["x", "m", "y"]
    for _ in range(60):
        targets, randomized = c.next_design(names)
        assert set(targets) | set(randomized) == set(names) and not set(targets) & set(randomized)
        for _ in range(20):
            setting = {v: coin.randint(0, 1) for v in randomized}
            rec = chain(rnd, setting)
            c.observe_design(setting, {t: rec[t] for t in targets})
    assert set(c.causal_graph(names)) == {("x", "m"), ("m", "y")}  # x -> y is indirect and confounded: not direct
    assert c.direct_causes("y", ["x", "m"])["x"] in ("not_direct", "undetermined")


def test_engine_exposes_designs(tmp_path):
    from asm import ASMConfig, ASMEngine
    e = ASMEngine(tmp_path / "w.db", config=ASMConfig(snapshot_every_events=10 ** 9))
    rnd, coin = random.Random(5), random.Random(6)
    for _ in range(400):
        setting = {"x": coin.randint(0, 1), "y": coin.randint(0, 1)}
        e.observe_design(setting, {"m": chain(rnd, setting)["m"]})
    assert e.causal_graph(["x", "m", "y"]) == [("x", "m")]
    assert set(e.next_causal_design(["x", "m", "y"])[0]) <= {"x", "m", "y"}
    e.close(save_snapshot=False)
