"""0.4.9 closure fix: `transition_sparse_backoff` (opt-in). A state-action pair with too little exact evidence backs off to
the most specific recorded projection with enough support, instead of a capped neural guess."""
import pytest

pytest.importorskip("torch")
from asm import ASMConfig, ASMEngine  # noqa: E402


def trained(tmp_path, backoff: bool) -> ASMEngine:
    """Opening door B always leads to the hazard; an irrelevant `probe` reading is usually absent and rarely 'B'."""
    e = ASMEngine(tmp_path / "w.db", config=ASMConfig(snapshot_every_events=10 ** 9, transition_sparse_backoff=backoff))
    for i in range(60):
        state = {"loc": "start"} if i % 3 else {"loc": "start", "probe": "A"}
        e.learn_world_transition("doors", entity_id="agent", state=state, action="open_B", after_state={"loc": "hazard"})
        e.learn_world_transition("doors", entity_id="agent", state=state, action="open_A", after_state={"loc": "goal"})
    e.learn_world_transition("doors", entity_id="agent", state={"loc": "start", "probe": "B"}, action="open_B",
                             after_state={"loc": "hazard"})
    return e


def predict(e, state, action):
    return e.transition_mechanisms.predict_distribution_simulated("doors", entity_id="agent", state=state, action=action)


def test_sparse_input_backs_off_to_the_action_rule(tmp_path):
    e = trained(tmp_path, backoff=True)
    d = predict(e, {"loc": "start", "probe": "B"}, "open_B")  # 1 exact observation, below the 6 needed
    assert d["probability_source"] == "empirical_backoff" and not d["calibrated"]
    assert [o["predicted_state"] for o in d["outcomes"]] == [{"loc": "hazard"}]
    assert d["outcomes"][0]["probability"] > 0.95 and d["unknown_probability"] < 0.05
    e.close(save_snapshot=False)


def test_backoff_keeps_the_action(tmp_path):
    e = trained(tmp_path, backoff=True)
    d = predict(e, {"loc": "start", "probe": "B"}, "open_A")  # never seen exactly: backs off to open_A's rule, not open_B's
    assert [o["predicted_state"] for o in d["outcomes"]] == [{"loc": "goal"}]
    e.close(save_snapshot=False)


def test_exact_evidence_is_unchanged_and_off_by_default(tmp_path):
    (tmp_path / "on").mkdir(), (tmp_path / "off").mkdir()
    on, off = trained(tmp_path / "on", backoff=True), trained(tmp_path / "off", backoff=False)
    exact_on, exact_off = predict(on, {"loc": "start"}, "open_B"), predict(off, {"loc": "start"}, "open_B")
    assert exact_on["probability_source"] == exact_off["probability_source"] == "empirical_visible"
    assert exact_on["outcomes"] == exact_off["outcomes"] and exact_on["unknown_probability"] == exact_off["unknown_probability"]
    assert predict(off, {"loc": "start", "probe": "B"}, "open_B")["probability_source"] == "neural_uncalibrated"
    assert ASMConfig().transition_sparse_backoff is False
    on.close(save_snapshot=False)
    off.close(save_snapshot=False)


def test_backoff_prefers_the_projection_that_explains_the_inputs_own_observations(tmp_path):
    """The outcome depends on the door, not the hall: dropping `door` (the better supported projection) would predict
    the goal from hall2's door-A history; the input's own observation selects the door projection."""
    e = ASMEngine(tmp_path / "w.db", config=ASMConfig(snapshot_every_events=10 ** 9, transition_sparse_backoff=True))
    learn = lambda st, out: e.learn_world_transition("m", entity_id="x", state=st, action="walk", after_state=out)  # noqa: E731
    for _ in range(30):
        learn({"loc": "hall2", "door": "A"}, {"loc": "goal"})
    for _ in range(10):
        learn({"loc": "hall1", "door": "B"}, {"loc": "hazard"})
    learn({"loc": "hall2", "door": "B"}, {"loc": "hazard"})
    d = e.transition_mechanisms.predict_distribution_simulated("m", entity_id="x", state={"loc": "hall2", "door": "B"}, action="walk")
    assert d["probability_source"] == "empirical_backoff"
    assert d["outcomes"][0]["predicted_state"] == {"loc": "hazard"} and d["outcomes"][0]["probability"] > 0.9
    e.close(save_snapshot=False)


@pytest.mark.parametrize("prune", [False, True])
def test_planner_prunes_actions_predicted_to_change_nothing(tmp_path, prune):
    e = ASMEngine(tmp_path / "w.db", config=ASMConfig(snapshot_every_events=10 ** 9, belief_planner_prune_noops=prune))
    for _ in range(8):
        e.learn_world_transition("m", entity_id="x", state={"loc": "s"}, action="wait", after_state={"loc": "s"})
        e.learn_world_transition("m", entity_id="x", state={"loc": "s"}, action="go", after_state={"loc": "goal"})
    r = e.plan_world_actions_belief("m", entity_id="x", initial_state={"loc": "s"}, actions=("wait", "go"), goal={"loc": "goal"},
                                    initial_belief={"A": 0.5, "B": 0.5}, horizon=3)
    assert r["best"]["action"] == "go"
    assert (r["noops_pruned"] > 0) == prune
    assert ASMConfig().belief_planner_prune_noops is False
    e.close(save_snapshot=False)


@pytest.mark.parametrize("consistency", [False, True])
def test_backoff_does_not_override_the_inputs_own_consistent_evidence(tmp_path, consistency):
    """Third 0.4.9 attempt (`transition_backoff_consistency`): door A's 4 own observations all reached the goal, but the
    only well-supported projection drops the door and mostly predicts the hazard. Without the check the back-off wins."""
    e = ASMEngine(tmp_path / "w.db", config=ASMConfig(snapshot_every_events=10 ** 9, transition_sparse_backoff=True,
                                                      transition_backoff_consistency=consistency))
    learn = lambda door, out: e.learn_world_transition("m", entity_id="x", state={"loc": "hall", "door": door},  # noqa: E731
                                                       action="walk", after_state={"loc": out})
    for door in "BCDE":
        for _ in range(4):
            learn(door, "hazard")
    for _ in range(4):
        learn("A", "goal")
    d = e.transition_mechanisms.predict_distribution_simulated("m", entity_id="x", state={"loc": "hall", "door": "A"}, action="walk")
    top = d["outcomes"][0]
    assert d["probability_source"] == "empirical_backoff" and not d["calibrated"]
    assert (top["predicted_state"] == {"loc": "goal"}) == consistency
    if consistency:
        assert top["probability"] == pytest.approx(0.8) and d["unknown_probability"] == pytest.approx(0.2)
    assert ASMConfig().transition_backoff_consistency is False
    e.close(save_snapshot=False)
