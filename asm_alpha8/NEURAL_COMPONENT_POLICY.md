# Neural components in ASM: policy and the first native benchmark (2026-12-08)

## The owner's rules (2026-12-07, "Go" on 2026-12-08)
1. Keep ASM's cognitive authority independent of PyTorch.
2. Make PyTorch optional, not mandatory.
3. Basic ASM functionality must not require a GPU.
4. ASM may learn through both neural and non-neural methods.
5. Every neural component is benchmarked against a native implementation.
6. A neural model never independently overwrites ASM's beliefs or memories.

Neural outputs are evidence that ASM weighs, never direct writes.

## Where ASM stands
- **The core needs no PyTorch (rules 1-3).**
  - The engine, causal layer, meta-learning, analogy, planning and every Stage 5 and 6 milestone run without it.
  - `test_core_engine_needs_no_torch_for_causal_work` checks this with torch blocked.
  - The five neural modules (`recurrent_reader`, `recurrent_writer`, `rwkv7_core`, `social_probe`,
    `transition_mechanism`) load torch only when used, on the CPU.
- **The tests (rule 2):**
  - Historical tests of neural components skip without PyTorch: `pytest.importorskip` in five files, and
    `tests/conftest.py` lists the 56 tests that need it.
  - Without torch: 396 passed, 61 skipped, none failed (before: 57 failed and 3 modules could not load).
  - With torch: 470 passed, 1 skipped, as before.
- **The social probe is advisory (rule 6).**
  - It used to decide alone that unstructured text is small talk and drop it from memory.
  - Now (`ASMConfig.consolidation_social_authority='advisory'`, the default) it can drop only short text, at most
    `consolidation_uncertain_token_limit` tokens, where the native rules agree it may be small talk.
  - 'veto' restores the old behaviour. Structured cognition always persists, as before.
  - Tests: `tests/test_alpha8_neural_policy.py`. Every historical test passes unchanged.

## The native benchmark of the neural transition guess (rule 5)
- **The neural part:** `LocalRecurrentTransitionMechanism` predicts a transition with a recurrent network.
- **The native parts it already defers to:** exact consolidation memory, exceptions, abstractions, trace counts.
- **The new switch:** `neural_vote=False` (opt-in) replaces the network's guess with native counts. These are the
  input's own outcome counts, else the most specific recorded projection, else the most frequent outcome. The network
  still trains, so torch is still needed for this mechanism.
- **The run:** `tools/with_transition_options.py neural_vote=0` ran all 20 transition and planning release jobs
  (alpha 3.2-3.12, 4.1-4.4) unchanged, each arm in its own copy of the code. The neural arm is `neural_vote=1`.
- **Records:** `benchmarks/results/native_vs_neural/` (`jobs.txt` and the main results per arm).

**Release jobs:** neural 20 of 20; native 18 of 20.
- **The two native misses are ablation checks, not lost capability.**
  - In alpha 3.6, "the old replay forgets" and "anchors materially improve retention".
  - In alpha 3.8, "the no-consolidation ablation reproduces forgetting" and "consolidation gives a material gain".
  - With counts, nothing is forgotten (the ablation scores 16/16 and 1.0), so the fixes built for the network's
    forgetting have nothing to fix.
  - Every retention, restart, lockbox, transfer and planning check passes in both arms.

**Online accuracy** (predictions made before each transition is learned):

| benchmark | neural | native |
|---|---|---|
| alpha 3.8 no-consolidation ablation | .407 | .875 |
| alpha 3.8 main | .694 | .929 |
| alpha 3.9 main (1024 outcomes) | .273 | .818 |
| alpha 3.10 main (1536 outcomes) | .202 | .800 |
| alpha 3.12 structured train | .211 | .473 |
| alpha 3.7 elastic capacity | .646 | .933 |
| alpha 3.6 continual retention | .786 | .971 |
| alpha 4.1 planning | .573 | .594 |
| alpha 3.2 transition | .932 | .955 |

Random controls stay at chance in both arms (alpha 3.11 and 3.12: 8 against 9, and 5 against 6, of 128-256).

## What it means
- **On ASM's own transition benchmarks, the network's guess adds nothing measurable.** Counts predict as well or
  better, most of all early and with many outcomes.
- **The limits:**
  - These are the benchmarks the neural mechanism was built for. They are not fresh and not pre-registered: this is
    a development comparison, not a gate.
  - The network may still help on inputs no count or projection covers, which these benchmarks do not test.
- **The owner's decision (2026-12-09):** neural stays the default. Native promotion needs pre-registered comparisons
  on fresh worlds first, and no promotion rests on historical benchmarks alone.
- **Not changed:** the default stays `neural_vote=True`. Making native the default, or building a torch-free
  transition mechanism, is the owner's call. The next evidence would be a pre-registered comparison on fresh worlds
  with unseen inputs.
- **GT1, the fresh-world comparison (2026-12-09; `TRANSITION_FRESH_GT1.md`): not passed (12 of 13).** On 60 fresh
  worlds native is far better online (+.166) and level on seen inputs (+.010), but worse on unseen inputs (−.031
  [−.039, −.023]; T3). In the Stage 4 agent (20 fresh worlds) every episode is identical in both modes. Neural stays
  the default.
- **GT1b, the hybrid (2026-12-10; `TRANSITION_HYBRID_GT1B.md`): passed (13 of 13).** `hybrid_vote=True` (opt-in) uses
  an input's own counts when it has any and the network otherwise: online +.106, seen +.010, unseen identical, the
  Stage 4 agent identical in 10 fresh worlds. Making it the default is the owner's call; it still needs the network
  for unseen inputs.
- **The hybrid is the default (the owner's decision, 2026-12-14):** `LocalRecurrentTransitionMechanism(hybrid_vote=True)`
  by default; `hybrid_vote=False` restores the network's guess alone (older records:
  `tools/with_transition_options.py hybrid_vote=0`). Regression on the new default:
  - `test_alpha8_*`: 702 passed, 3 skipped.
  - historical torch suite: 469 passed, 1 skipped, **1 failed**:
    `test_v030a4.py::test_seismic_reduces_calls_vs_dense`. The prediction is the same, but a seen input's confidence
    is now its count frequency with a pseudo-count held back for unseen outcomes (3 of 3 → .75 raw, .264 calibrated,
    against the network's .352), so seismic routing makes a second call (2, the test wants 1). It passes with
    `hybrid_vote=0`. **The owner's "b" (2026-12-14):** the test pins `hybrid_vote=False` through a new
    `TransitionMechanismBank(hybrid_vote=...)` pass-through (default True), and `test_seismic_hybrid_recovery_call`
    records the cost (2 calls, the same choice). Historical suite: 471 passed, 1 skipped.
  - the 20 transition and planning release jobs (as the native benchmark, `results/native_vs_neural/hybrid/`):
    **18 of 20**, the same two ablation checks as native (alpha 3.6 and 3.8: the ablations no longer forget, 16/16).
  - online accuracy equals native's where inputs are seen and neural's where they are not:

    | benchmark | neural | native | hybrid |
    |---|---|---|---|
    | alpha 3.8 no-consolidation ablation | .407 | .875 | .875 |
    | alpha 3.9 main (1024 outcomes) | .273 | .818 | .818 |
    | alpha 3.10 main (1536 outcomes) | .202 | .800 | .800 |
    | alpha 3.12 structured train | .211 | .473 | .211 |
    | alpha 3.7 elastic capacity | .646 | .933 | .933 |
    | alpha 3.6 continual retention | .786 | .971 | .971 |
    | alpha 4.1 planning | .573 | .594 | .573 |
- **Not yet benchmarked against a native version:** the recurrent reader and writer, the RWKV core, and the social
  probe.
