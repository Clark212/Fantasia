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
