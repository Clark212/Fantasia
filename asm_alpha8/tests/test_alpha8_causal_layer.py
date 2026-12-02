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


def designed(rows):
    """A layer whose design records say: x randomized, y a target; rows = [(x, y), ...]."""
    c = CausalLayer()
    for xv, yv in rows:
        c.observe_design({"x": xv}, {"y": yv})
    return c


def test_counterfactual_abduction_keeps_the_units_randomness():
    # P(y=1 | do x=1) ~ .8, P(y=1 | do x=0) ~ .2; a unit with x=1, y=1 had low noise, so had x been 0,
    # y would have been 1 with probability about .2 / .8 = .25, not the population's .2
    c = designed([(1, 1)] * 80 + [(1, 0)] * 20 + [(0, 1)] * 20 + [(0, 0)] * 80)
    assert c.causal_graph(["x", "y"]) == [("x", "y")]
    unit = {"x": 1, "y": 1}
    assert abs(c.counterfactual(unit, "x", 0, "y", ["x", "y"]) - 0.2594) < 0.005
    assert abs(c.counterfactual(unit, "x", 0, "y", ["x", "y"], abduction=False) - 0.2059) < 0.005
    assert c.counterfactual({"x": 0, "y": 0}, "x", 1, "y", ["x", "y"]) > 0.7  # noise above .2 is below .8 with prob .75


def test_counterfactual_of_a_non_descendant_is_its_observed_value():
    c = designed([(1, 1)] * 80 + [(1, 0)] * 20 + [(0, 1)] * 20 + [(0, 0)] * 80)
    assert c.counterfactual({"x": 1, "y": 0}, "y", 1, "x", ["x", "y"]) == 1.0


def test_balanced_assignments_split_every_variable_in_half():
    rows = CausalLayer.assignments(["a", "b", "c"], 20, random.Random(0))
    assert len(rows) == 20 and all(sum(r[v] for r in rows) == 10 for v in "abc")


def test_controlled_test_finds_a_weak_cause_hidden_by_a_strong_one():
    """y depends strongly on a and weakly on b; stratifying on a (found first) narrows b's interval and reveals it."""
    rnd, coin = random.Random(2), random.Random(3)
    plain, controlled = CausalLayer(), CausalLayer(controlled=True)
    for setting in CausalLayer.assignments(["a", "b"], 240, coin):
        y = int(rnd.random() < 0.08 + 0.8 * setting["a"] + 0.12 * setting["b"])
        for c in (plain, controlled):
            c.observe_design(setting, {"y": y})
    assert controlled._stratified("y", "b", ["a"])[1] < 0.7 * plain._contrast(plain.design, "y", "b")[1]
    assert plain.direct_causes("y", ["a", "b"]) == {"a": "direct", "b": "undetermined"}
    assert controlled.direct_causes("y", ["a", "b"]) == {"a": "direct", "b": "direct"}


def mech_layer(model, rule, n=200, seed=0):
    """Design records for v with parents a, b randomized; v = 1 with probability rule(a, b)."""
    rnd, c = random.Random(seed), CausalLayer(mechanism_model=model)
    for st in CausalLayer.assignments(["a", "b"], n, random.Random(seed + 1)):
        c.observe_design(st, {"v": int(rnd.random() < rule(st["a"], st["b"]))})
    return c


def test_logistic_and_select_models():
    additive = lambda a, b: 1 / (1 + 2.718281828 ** -(-1 + 2 * a + 1 * b))  # noqa: E731
    lg = mech_layer("logistic", additive)
    assert all(abs(lg.mechanism("v", ["a", "b"], {"a": a, "b": b}) - additive(a, b)) < 0.1 for a in (0, 1) for b in (0, 1))
    xor = lambda a, b: 0.9 if a != b else 0.1  # noqa: E731  an interaction no additive model can represent
    sel, tab = mech_layer("select", xor), mech_layer("table", xor)
    assert all(sel.mechanism("v", ["a", "b"], cfg) == tab.mechanism("v", ["a", "b"], cfg)
               for cfg in ({"a": 0, "b": 1}, {"a": 1, "b": 1}))  # select chose the table


def test_fused_mechanisms_use_unconfounded_passive_data_and_discount_confounded_data():
    rule = lambda a, b: 0.2 + 0.6 * a  # noqa: E731
    rnd = random.Random(5)
    clean, biased = mech_layer("fused", rule, n=40), mech_layer("fused", rule, n=40)
    for _ in range(4000):
        a, b = int(rnd.random() < 0.5), int(rnd.random() < 0.5)
        clean.observe({"a": a, "b": b, "v": int(rnd.random() < rule(a, b))})
        biased.observe({"a": a, "b": b, "v": int(rnd.random() < (0.95 if a else 0.05))})  # confounded: far stronger
    cfg = {"a": 1, "b": 0}
    assert abs(clean.mechanism("v", ["a", "b"], cfg) - 0.8) < 0.05  # pooled: the passive data sharpen the estimate
    table = mech_layer("table", rule, n=40)
    assert abs(biased.mechanism("v", ["a", "b"], cfg) - table.mechanism("v", ["a", "b"], cfg)) < 0.06  # discounted


def test_world_model_composes_interventions_through_the_graph():
    """x -> m -> y with a hidden u driving x and y. Designs give the graph and P(m | do x), P(y | do m); the world model
    then answers P(y | do x) = sum_m P(m | do x) P(y | do m), which no single experiment measured, without the
    confounding that makes P(y | x) wrong."""
    rnd, coin, c = random.Random(11), random.Random(12), CausalLayer(controlled=True, mechanism_model="fused")
    for _ in range(3000):
        c.observe(chain(rnd, {}))
    names = ["x", "m", "y"]
    for _ in range(80):
        targets, randomized = c.next_design(names)
        for setting in CausalLayer.assignments(randomized, 20, coin):
            rec = chain(rnd, setting)
            c.observe_design(setting, {t: rec[t] for t in targets})
    assert set(c.causal_graph(names)) == {("x", "m"), ("m", "y")}
    for xv in (0, 1):  # truth: P(m=1 | do x) = .85 or .15; P(y=1 | do m) = .3 + .5 m (u averages out)
        pm = 0.85 if xv else 0.15
        truth = pm * 0.8 + (1 - pm) * 0.3
        assert abs(c.simulate_do({"x": xv}, "y", names) - truth) < 0.05
    see = c.p_see("y", "x", 1)[0][1] - c.p_see("y", "x", 0)[0][1]
    do = c.simulate_do({"x": 1}, "y", names) - c.simulate_do({"x": 0}, "y", names)
    assert see > do + 0.1  # correlation exaggerates the effect; the model does not
    assert c.simulate_do({"x": 0, "m": 1}, "y", names) > 0.75  # a joint intervention


def system(p_y, n_passive, rounds, seed):
    """x -> y and x -> z; P(y=1 | x) = p_y[x], P(z=1 | x) = .2 + .6x. Passive x is a fair coin."""
    rnd, coin, c = random.Random(seed), random.Random(seed + 1), CausalLayer(controlled=True, mechanism_model="fused")

    def draw(x):
        return {"x": x, "y": int(rnd.random() < p_y[x]), "z": int(rnd.random() < 0.2 + 0.6 * x)}
    for _ in range(n_passive):
        c.observe(draw(int(rnd.random() < 0.5)))
    for _ in range(rounds):
        targets, randomized = c.next_design(["x", "y", "z"])
        for st in CausalLayer.assignments(randomized, 20, coin):
            rec = {**draw(st.get("x", int(rnd.random() < 0.5))), **st}
            c.observe_design(st, {t: rec[t] for t in targets})
    return c


def test_transfer_keeps_invariant_mechanisms_and_relearns_changed_ones():
    source = system({0: 0.2, 1: 0.8}, 2000, 40, seed=1)
    target = system({0: 0.8, 1: 0.2}, 300, 3, seed=2)  # y's mechanism flipped; z's unchanged
    alone = system({0: 0.8, 1: 0.2}, 300, 3, seed=2)
    target.transfer_from(source)
    assert ("x", "z") in target.causal_graph(["x", "y", "z"]) and ("x", "y") in target.causal_graph(["x", "y", "z"])
    z_err = [abs(m.mechanism("z", ["x"], {"x": 1}) - 0.8) for m in (target, alone)]
    assert z_err[0] < 0.05 and z_err[0] <= z_err[1] + 1e-9  # invariant: the source's sharper estimate carries over
    assert abs(target.mechanism("y", ["x"], {"x": 1}) - 0.2) < 0.15  # changed: re-learned, not the source's .8
    assert abs(source.mechanism("y", ["x"], {"x": 1}) - 0.8) < 0.08


def test_planning_picks_the_causal_lever_not_the_correlated_one():
    """y is driven by m (x -> m -> y) and shares a hidden cause u with x. Setting m directly is the best lever; the
    planner finds it from the world model, while correlation alone would favour x (its association is inflated by u)."""
    rnd, coin, c = random.Random(21), random.Random(22), CausalLayer(controlled=True, mechanism_model="fused")
    for _ in range(3000):
        c.observe(chain(rnd, {}))
    names = ["x", "m", "y"]
    for _ in range(80):
        targets, randomized = c.next_design(names)
        for setting in CausalLayer.assignments(randomized, 20, coin):
            rec = chain(rnd, setting)
            c.observe_design(setting, {t: rec[t] for t in targets})
    setting, p = c.plan("y", names, max_vars=1)
    assert setting == {"m": 1} and abs(p - 0.8) < 0.06  # truth: P(y=1 | do m=1) = .3 + .5 = .8
    assert c.p_see("y", "x", 1)[0][1] > c.p_see("y", "m", 1)[0][1] - 0.05  # x looks about as good to correlation


def test_interaction_tests_find_causes_whose_average_effect_cancels():
    """y = a XOR b (with noise): neither a nor b moves y on average, so pooled tests miss both; the within-stratum
    test finds both, and an unrelated randomized c stays out."""
    rnd, coin = random.Random(31), random.Random(32)
    plain, inter = CausalLayer(controlled=True), CausalLayer(controlled=True, interactions=True)
    for st in CausalLayer.assignments(["a", "b", "c"], 400, coin):
        y = int(rnd.random() < (0.85 if st["a"] != st["b"] else 0.15))
        for c in (plain, inter):
            c.observe_design(st, {"y": y})
    assert plain.direct_causes("y", ["a", "b", "c"])["a"] != "direct"
    assert {k for k, v in inter.direct_causes("y", ["a", "b", "c"]).items() if v == "direct"} == {"a", "b"}


def drifting(change: bool, seed=41):
    """A stream on x -> y and x -> z; with change=True, y's mechanism flips after the first 1500 rounds."""
    rnd, coin, c = random.Random(seed), random.Random(seed + 1), CausalLayer(controlled=True, mechanism_model="fused")
    for i in range(2000):
        flipped = change and i >= 1500
        py = {0: 0.8, 1: 0.2} if flipped else {0: 0.2, 1: 0.8}
        x = int(rnd.random() < 0.5)
        c.observe({"x": x, "y": int(rnd.random() < py[x]), "z": int(rnd.random() < 0.2 + 0.6 * x)})
        if i % 10 == 0:
            st = {"x": coin.randint(0, 1)}
            c.observe_design(st, {"y": int(rnd.random() < py[st["x"]]), "z": int(rnd.random() < 0.2 + 0.6 * st["x"])})
    return c


def test_revision_detects_a_changed_mechanism_and_keeps_the_rest():
    c = drifting(change=True)
    before = c.mechanism("y", ["x"], {"x": 1})
    flagged = c.revise(["x", "y", "z"])
    assert "y" in flagged and "z" not in flagged
    assert before > 0.5 and c.mechanism("y", ["x"], {"x": 1}) < 0.35  # revised toward the new .2
    assert abs(c.mechanism("z", ["x"], {"x": 1}) - 0.8) < 0.06  # unchanged knowledge kept


def test_revision_raises_no_alarm_without_a_change():
    c = drifting(change=False)
    assert c.revise(["x", "y", "z"]) == {} and c.prior is None


def test_precision_allocation_keeps_testing_a_significant_but_imprecise_pair():
    """EXT2: with allocation='precision', a pair that is significant but whose interval is wider than `negligible`
    still counts as open, so experiments are not stopped by an early (possibly chance) significance."""
    from asm.causal_layer import CausalLayer
    out = {}
    for allocation in ("decision", "precision"):
        layer = CausalLayer(allocation=allocation, min_support=5)
        for i in range(12):  # x shifts y strongly, but with few records: significant, wide interval
            layer.observe_intervention("x", 1, {"y": 1})
            layer.observe_intervention("x", 0, {"y": int(i < 1)})
        for i in range(2000):  # passive records: x and y unassociated, so y -> x needs no experiment
            layer.observe({"x": i % 2, "y": (i // 2) % 2})
        assert layer.effect("x", "y")["status"] == "causal" and layer.effect("x", "y")["interval"] > layer.negligible
        out[allocation] = layer.next_experiment(["x", "y"], {"x": [0, 1], "y": [0, 1]})[0]
    assert out == {"decision": "y", "precision": "x"}
    assert CausalLayer().allocation == "decision"


def test_multilevel_mechanisms_world_model_and_plan():
    """CAP1: a three-level cause x drives y (y = x, mostly); the layer finds the edge from designs and predicts
    P(y | do(x = a)) over all of y's values, then plans y == 2 with x = 2."""
    import random
    from asm.causal_layer import CausalLayer
    rnd, layer = random.Random(0), CausalLayer()
    def draw(x=None):
        x = rnd.randrange(3) if x is None else x
        return {"x": x, "y": x if rnd.random() < 0.8 else rnd.randrange(3)}
    for _ in range(300):
        layer.observe(draw())
    for i in range(300):
        rec = draw(i % 3)
        layer.observe_design({"x": rec["x"]}, {"y": rec["y"]})
    assert ("x", "y") in layer.causal_graph(["x", "y"])
    p = layer.simulate_do_dist({"x": 2}, "y", ["x", "y"])
    assert set(p) == {0, 1, 2} and abs(sum(p.values()) - 1) < 1e-9 and p[2] > 0.8
    assert layer.plan_dist("y", ["x", "y"], 2)[0] == {"x": 2}


def test_passive_fusion_discounts_confounded_passive_data():
    """CAP2: unconfounded passive records sharpen a multi-level mechanism; when a hidden h drives both x and y, passive
    P(y | x) is biased, and 'safe' fusion stays near the designs while 'pool' follows the bias."""
    import random
    from asm.causal_layer import CausalLayer
    import pytest
    with pytest.raises(ValueError):
        CausalLayer(passive_fusion="always")

    def fit(confounded: bool, mode: str) -> float:
        rnd, layer = random.Random(1), CausalLayer(passive_fusion=mode)
        def draw(x=None):
            h = rnd.randrange(3)
            x = (h if confounded and rnd.random() < 0.9 else rnd.randrange(3)) if x is None else x
            y = (h if confounded else x) if rnd.random() < 0.7 else rnd.randrange(3)
            return {"x": x, "y": y}
        for _ in range(1000):
            layer.observe(draw())
        for i in range(60):
            rec = draw(i % 3)
            layer.observe_design({"x": rec["x"]}, {"y": rec["y"]})
        return layer.mechanism_dist("y", ["x"], {"x": 0})[0]

    # unconfounded: the truth is P(y = 0 | do(x = 0)) = .8; with passive data the estimate is no worse
    assert abs(fit(False, "safe") - 0.8) <= abs(fit(False, "off") - 0.8) + 0.02
    # confounded: the truth is 1/3 (y ignores x); pooling follows the passive bias (about .7), 'safe' does not
    assert fit(True, "pool") > 0.5 and abs(fit(True, "safe") - 1 / 3) < 0.15


def test_corroboration_rejects_off_target_tool_effects():
    """CAP3: x's tool also pushes z (an off-target effect) while x truly causes y; in passive data x and z are
    independent. With `corroborate`, x -> z is not claimed and z is flagged as pushed by x; x -> y stays."""
    import random
    from asm.causal_layer import CausalLayer
    rnd = random.Random(2)

    def draw(x=None, push=False):
        x = rnd.randrange(3) if x is None else x
        y = x if rnd.random() < 0.8 else rnd.randrange(3)
        z = x if push and rnd.random() < 0.7 else rnd.randrange(3)
        return {"x": x, "y": y, "z": z}
    layers = {c: CausalLayer(corroborate=c) for c in (False, True)}
    for _ in range(600):
        r = draw()
        for lay in layers.values():
            lay.observe(r)
    for i in range(300):
        r = draw(i % 3, push=True)
        for lay in layers.values():
            lay.observe_design({"x": r["x"]}, {"y": r["y"], "z": r["z"]})
    names = ["x", "y", "z"]
    assert {("x", "y"), ("x", "z")} <= set(layers[False].causal_graph(names))
    edges = set(layers[True].causal_graph(names))
    assert ("x", "y") in edges and ("x", "z") not in edges and layers[True].pushed["z"] == {"x"}


def test_value_priority_targets_the_uncertain_variable_and_keeps_the_model_strict():
    """0.6.2: with design_priority='value', the next design targets the most valuable variable (scored at half of
    min_support, the lenient level the choice uses); the lenient graphs built for the choice are not cached into the
    model's own answers, and min_support is restored."""
    import random
    from asm.causal_layer import CausalLayer
    import pytest
    with pytest.raises(ValueError):
        CausalLayer(design_priority="greedy")
    rnd = random.Random(3)
    layer = CausalLayer(design_priority="value")
    for _ in range(300):
        a, b = rnd.randrange(3), rnd.randrange(3)
        layer.observe({"a": a, "b": b, "y": (a + b) % 3 if rnd.random() < 0.9 else rnd.randrange(3)})
    for i in range(60):  # a and b well covered as targets; y as a target only sparsely
        a, b = rnd.randrange(3), rnd.randrange(3)
        layer.observe_design({"b": b, "y": rnd.randrange(3)}, {"a": rnd.randrange(3)})
        layer.observe_design({"a": a, "y": rnd.randrange(3)}, {"b": rnd.randrange(3)})
        if i % 6 == 0:
            layer.observe_design({"a": a, "b": b}, {"y": (a + b) % 3 if rnd.random() < 0.9 else rnd.randrange(3)})
    lenient = CausalLayer.from_state(layer.state(), min_support=10)
    values = lenient.design_values(["a", "b", "y"])
    graphs_before = dict(layer._graphs)
    targets, _ = layer.next_design(["a", "b", "y"])
    assert targets[0] == max(values, key=values.get)
    assert layer._graphs == graphs_before and layer.min_support == 20
