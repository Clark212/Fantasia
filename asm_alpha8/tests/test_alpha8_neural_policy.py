"""The owner's neural-component rules (2026-12-08): PyTorch is optional, and a neural model never decides ASM's
memories alone; every neural guess can be replaced by a native one for comparison."""
import tempfile

import pytest

from asm import ASMConfig
from asm.consolidation import ConsolidationGate


def _decide(cfg, text, tokens, p):
    return ConsolidationGate(cfg).decide(text, training=False, structured=False, social_probability=p,
                                         intent="other", intent_confidence=0.9, token_count=tokens)


def test_social_probe_is_advisory_by_default():
    cfg = ASMConfig()
    long = "the reactor pressure rose steadily after the second valve failed"
    assert _decide(cfg, long, 11, 0.999).persist  # the probe alone cannot drop a meaningful memory
    assert not _decide(cfg, "hi there", 2, 0.999).persist  # short text: the native rules agree
    assert _decide(cfg, "hi there", 2, 0.999).reason == "high_confidence_social"


def test_social_probe_veto_is_the_old_behaviour():
    cfg = ASMConfig(consolidation_social_authority="veto")
    long = "the reactor pressure rose steadily after the second valve failed"
    assert _decide(cfg, long, 11, 0.999).reason == "high_confidence_social"


def test_core_engine_needs_no_torch_for_causal_work():
    import subprocess
    import sys
    code = ("import sys\n"
            "class B:\n"
            "    def find_spec(self, n, p=None, t=None):\n"
            "        if n == 'torch' or n.startswith('torch.'):\n"
            "            raise ModuleNotFoundError(n)\n"
            "sys.meta_path.insert(0, B())\n"
            "from asm.causal_layer import CausalLayer\n"
            "from asm.meta_learning import MultiPopulationPrior\n"
            "lay = CausalLayer()\n"
            "lay.observe({'a': 1, 'b': 0})\n"
            "print('ok')\n")
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=str(__import__("pathlib").Path(__file__).resolve().parents[1]))
    assert out.stdout.strip() == "ok", out.stderr


def test_native_vote_replaces_the_network_guess():
    pytest.importorskip("torch")
    from asm.transition_mechanism import LocalRecurrentTransitionMechanism
    m = LocalRecurrentTransitionMechanism("door", neural_vote=False, train_steps=1)
    for _ in range(3):
        m.observe(entity_id="d", state={"mode": "closed"}, action="open", after_state={"mode": "open"})
        m.observe(entity_id="d", state={"mode": "open"}, action="close", after_state={"mode": "closed"})
    p = m.predict(entity_id="d", state={"mode": "closed"}, action="open")
    assert p.predicted_state == {"mode": "open"}
    q = m.predict(entity_id="e", state={"mode": "open"}, action="close")
    assert q.predicted_state == {"mode": "closed"}


def test_hybrid_vote_uses_own_counts_when_seen_and_the_network_otherwise():
    pytest.importorskip("torch")
    from asm.transition_mechanism import LocalRecurrentTransitionMechanism
    m = LocalRecurrentTransitionMechanism("door", hybrid_vote=True, train_steps=1)
    for _ in range(3):
        m.observe(entity_id="d", state={"mode": "closed"}, action="open", after_state={"mode": "open"})
    assert m._own_vote({"mode": "closed"}, "open", None, 1.0) is not None
    assert m.predict(entity_id="d", state={"mode": "closed"}, action="open").predicted_state == {"mode": "open"}
    assert m._own_vote({"mode": "ajar"}, "open", None, 1.0) is None  # never seen: the network's guess is kept


def test_hybrid_vote_is_the_default_and_can_be_switched_off():
    """The owner's decision after GT1b (2026-12-14): hybrid_vote is the default; hybrid_vote=False restores the
    network's guess alone, and neural_vote=False still means native counts everywhere."""
    pytest.importorskip("torch")
    from asm.transition_mechanism import LocalRecurrentTransitionMechanism
    assert LocalRecurrentTransitionMechanism("door", train_steps=1).hybrid_vote
    assert not LocalRecurrentTransitionMechanism("door", hybrid_vote=False, train_steps=1).hybrid_vote
