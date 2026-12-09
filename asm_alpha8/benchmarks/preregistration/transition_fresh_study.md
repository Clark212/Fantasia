# Pre-registration: native or neural transition guess on fresh worlds (gate GT1)

Written 2026-12-09, before any held-out world below exists. This study belongs to the owner's decision A (2026-12-09):
keep the neural guess as the default, and consider native promotion only after pre-registered comparisons on fresh
worlds. It is separate from 0.6.6 Knowledge Consolidation. It has its own files, worlds and results, and neither study
uses the other's held-out data. **A pass changes no default.** Promotion stays the owner's decision.

## The question
`LocalRecurrentTransitionMechanism(neural_vote=False)` (opt-in) replaces the network's guess with native counts.
Is it at least as good as the default network, within a margin, on worlds no benchmark has used?
- **Online:** accuracy while learning.
- **Seen and unseen inputs:** accuracy after learning, on inputs shown in training and on inputs never shown.
- **Inside the Stage 4 agent:** planning score and hazard rate.

## The native guess (as committed with this file)
`_native_vote` runs three steps, in order:
1. The input's own counts, when the input has any.
2. Otherwise, the recorded projection (from `_abstraction_candidates`) with the highest Laplace precision
   (c+1)/(n+2) of its most frequent outcome. Ties go to the more specific projection, then to more support.
3. Otherwise, the most frequent outcome overall.

Step 2 replaced the shared `_backoff_distribution` during development. On development worlds 100-119 it cut the
unseen-input loss against the network from −.101 to −.039. Online went from +.136 to +.158 and seen from +.004 to
+.011 (`results/transition_fresh/development/`). No other rule was tried. `sparse_backoff` and the network path are
unchanged.

## Part 1: the transition battery (`benchmarks/transition_fresh.py`, unchanged since 8e3056d)
- **Worlds:** 4 features with 3 values and 3 actions. 2 relevant features and a random table with 3-5 outcomes.
  Training shows 60% of the 243 inputs.
- **Conditions:** 4 combinations of noise (0, .1) and drift (none, a third of cells redrawn halfway). 300 training
  transitions.
- **Arms:** both arms see the same stream.
- **Held-out worlds:** seeds **1000-1059** (60 worlds).
  - Development used 100-119, plus a smoke run on 100.
  - The seed string `transition-fresh:<seed>` is used by no other battery.
- **Command:** `PYTHONHASHSEED=0 python benchmarks/transition_fresh.py results/transition_fresh/heldout/transition.jsonl
  --worlds=1000:1060`, run as 4 shards of 15 worlds. The shards are concatenated in seed order.

## Part 2: inside the Stage 4 agent (`benchmarks/stage4_closure.py`, unchanged)
- **Arm:** `full` only, in one-step two-door worlds (the default structure).
- **Worlds:** seeds **4000-4019** (20 worlds), never used by any Stage 4 run. Used Stage 4 seeds are 0-29, 100-129,
  1000-1029 and 2000-2799; development used 3000-3003.
- **The two runs:** the same worlds twice, through `tools/with_transition_options.py neural_vote=1` and `neural_vote=0`.
  - `results/transition_fresh/heldout/closure_neural.jsonl`
  - `results/transition_fresh/heldout/closure_native.jsonl`

## Gate GT1 (`benchmarks/transition_fresh_analyze.py`, committed with this file)
- **The comparison:** paired differences native − neural, averaged over worlds.
- **Intervals:** 95% bootstrap, 10,000 resamples, seed 0.
- **Scores:** accuracy scores are the mean over the 4 conditions unless a condition is named.

| criterion | requirement |
|---|---|
| T1 online | lower bound > −.02 |
| T2 seen | lower bound > −.02 |
| T3 unseen | lower bound > −.02 |
| T4 online and seen in each of the 4 conditions (8 checks) | lower bound > −.02 |
| T5 closure score (`stage4_closure_analyze.score`) | lower bound > −.03 (G49's oracle margin) |
| T6 closure hazard rate | upper bound < +.03 |

GT1 passes only if all 13 checks pass. "Novel" inputs (a relevant cell never shown) are reported, not gated. With
60% of inputs shown, every cell was shown in development, so the novel set is expected to be empty.

## What we expect (stated before the run)
- **On development worlds the native guess fails T3** (−.039 [−.062, −.020]) and one T4 check (seen, clean
  condition). The network generalizes across nuisance features better than counts do.
- **So GT1 is more likely to fail than pass.** If it fails, the neural guess stays the default with fresh-world
  evidence, and the native guess stays opt-in.
- **The development planning runs** (3000-3003) are reported with the results; they are not part of the gate.

## Reporting
- **The report:** `asm_alpha8/TRANSITION_FRESH_GT1.md`, with every criterion, including failures.
- **Records:** `results/transition_fresh/heldout/` are JSONL and are never edited. The gate summary is
  `gate.json`.
- **If the container restarts:** runs resume (both batteries skip finished worlds).
