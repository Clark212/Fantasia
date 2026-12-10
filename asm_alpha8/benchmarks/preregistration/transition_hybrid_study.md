# Pre-registration: the hybrid transition guess on fresh worlds (gate GT1b)

Written 2026-12-10, before any held-out world below exists.
- **Why:** the owner's decision (2026-12-10) to run a pre-registered hybrid experiment after GT1 (12 of 13; native lost
  on unseen inputs, `asm_alpha8/TRANSITION_FRESH_GT1.md`).
- **A pass changes no default.** Promotion stays the owner's decision. The study is separate from 0.6.7 and shares no
  worlds with it.

## The hybrid (as committed with this file)
`LocalRecurrentTransitionMechanism(hybrid_vote=True)`, opt-in, works in two cases:
- an input with its own recorded outcomes: its most frequent outcome (`_own_vote`, native's first step);
- otherwise: the network's guess, unchanged.

Everything else (consolidation memory, exceptions, sparse back-off) is as in the default.

## Development (worlds 100-119, already used by GT1's development; `results/transition_fresh/development_hybrid/`)
Hybrid − neural (`--candidate=hybrid`):

| measure | difference |
|---|---|
| online | +.098 [.086, .110] |
| seen | +.019 [.011, .027] |
| unseen | .000 |

- **Checks:** all 11 transition checks pass.
- **The per-condition seen results:** .000, +.014, +.013 and +.048.
- **The native arm reproduces** GT1's pre-registered development numbers (unseen −.039 [−.062, −.020]).
- No other hybrid rule was tried.

## Held-out runs
- **Part 1, the transition battery:**
  - `benchmarks/transition_fresh.py` (the battery of GT1 plus the `--arms` option; the neural and native arms are
    unchanged);
  - fresh seeds **2000-2059** (60 worlds);
  - `PYTHONHASHSEED=0 python3 -P -s benchmarks/transition_fresh.py results/transition_hybrid/heldout/transition_<a>.jsonl
    --worlds=<a>:<b> --arms=neural,hybrid`, in 3 shards of 20 worlds, concatenated in seed order into
    `transition.jsonl`.
- **Part 2, inside the Stage 4 agent:**
  - `benchmarks/stage4_closure.py`, full arm, fresh seeds **4020-4029** (10 worlds);
  - through `tools/with_transition_options.py neural_vote=1` and `hybrid_vote=1`;
  - into `closure_neural.jsonl` and `closure_hybrid.jsonl`.
  - **Fewer worlds than GT1:** in GT1's 20 worlds, every episode was identical in both modes, because the planner uses
    frequencies first. The hybrid changes only the vote, so the same is expected. Part 2 is kept to show it.
- **Interpreter flags:** `-P -s`, not `-I`, because `-I` ignores PYTHONHASHSEED. That is GT1's and G66's
  disclosed practice.

## Gate GT1b: `transition_fresh_analyze.py --candidate=hybrid` (hybrid − neural), all 13 must pass
These are GT1's checks, margins and bootstrap (10,000 resamples, seed 0), unchanged:

| check | requirement |
|---|---|
| T1, T2, T3: online, seen, unseen | lower bound > −.02 |
| T4: online and seen per condition (8 checks) | lower bound > −.02 |
| T5: closure score | lower bound > −.03 |
| T6: closure hazard | upper bound < +.03 |

Novel inputs are reported, not gated.

## What we expect (stated before the run)
- **Likely to pass,** because unseen inputs use the network.
- **The risks:**
  - seen inputs under drift: an input's own counts mix pre- and post-drift outcomes, while the network adapts;
  - the clean condition, where native lost a little in development and the hybrid tied.
- **A failed check** is reported in full. Nothing is re-run on this held-out data.

## Reporting
- **The report:** `asm_alpha8/TRANSITION_HYBRID_GT1B.md`.
- **Records:** `results/transition_hybrid/heldout/` are never edited. The gate summary is `gate.json`.
