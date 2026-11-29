# 0.5.6 Causal Generalization pre-registration: carrying a causal model to a related system (gate G56)

Written and committed to git before any held-out world below was generated or run, and before any arm ran on an
interaction-family transfer. Stage 5, after 0.5.0-0.5.5 (G50-G55 passed). The project owner: "yes update main and go
ahead with 0.5.6" (2026-11-29). If G56 passes, milestone 0.5.6 is marked reached (`promoted_in_progress`);
`asm.__version__` is unchanged. Anything not listed here is exploratory.

## Question
ASM learns a causal world model of one system (the source). It then meets a related system (the target): the same
variables and graph, but one or two variables' mechanisms changed, and a shifted background. Hidden causes' base rates
change, which also changes their children's mechanisms. With a quarter of the data, can ASM reuse what still holds and
re-learn what changed? This is the causal form of M4's structural-transfer question.

## The mechanism (`asm/causal_layer.py` `transfer_from`; engine `transfer_causal_model`)
- **The graph:** the source's edges, minus those the target's designs confidently reject, plus those they find.
- **The mechanisms:** each one combines the target's own (fused) estimate with the source's, by precision.
  - The source is discounted by the squared bias the two systems show for that variable.
  - The bias is measured two ways: target design frequencies against the source mechanism, and target passive
    frequencies against the source's passive ones (a changed mechanism shifts both, so changes are visible even where
    the target ran no experiment).
  - Invariant mechanisms transfer; changed ones are re-learned.
- **Tests:** `tests/test_alpha8_causal_layer.py` (15). In one, y's mechanism flips while z's stays:
  - z keeps the source's sharper estimate, within .05;
  - y is re-learned (.2, not the source's .8).

## The battery (`benchmarks/causal_generalization.py`; analysis and gate `..._analyze.py --gate`)
- **The source:** 0.5.4's families, additive and interaction.
- **The target:** 1-2 observed variables get redrawn mechanisms (weights, bias, interaction weight), and every hidden
  cause's bias shifts by ±U(0.3, 0.8).
- **The data:**
  - source: 1000 passive records and 400 controlled design samples (0.5.3 with 0.5.4's fused mechanisms);
  - target: 300 passive records and 100 design samples, the same for every arm.
- **Arms, all answering in the target:**

  | arm | what it is |
  |---|---|
  | `transfer` | the target's model started from the source's |
  | `target_only` | the target's data alone (0.5.5's world model) |
  | `source_only` | the source's model, unchanged |
  | `pooled` | one model from both systems' data (transfer without change detection) |
- **Queries:** 0.5.5's (every ordered pair; 20 joint settings), with exact truth in the target.
- **Scores:** error on single and joint queries; mechanism error (true observed parents, every configuration) on the
  changed and on the unchanged variables. Paired per-world differences, 95% bootstrap (10,000 resamples, seed 0).

## Development (additive worlds 0-199, seen; `benchmarks/results/causal_generalization/development/`)
| arm | single | joint | mechanism, changed | mechanism, unchanged |
|---|---|---|---|---|
| transfer | .0379 | .0460 | .1061 | .0521 |
| target_only | .0565 | .0847 | .1008 | .1047 |
| source_only | .0798 | .0876 | .3007 | .0578 |
| pooled | .0622 | .0686 | .2407 | .0492 |

Error of the arm minus transfer's:
- **single:** target_only +.019 [.016, .021]; source_only +.042 [.038, .046]; pooled +.024 [.021, .028].
- **joint:** +.039 [.034, .044]; +.042 [.037, .046]; +.023 [.019, .027].
- **changed mechanisms:** target_only −.005 [−.014, .005]; source_only +.195 [.159, .231]; pooled +.135 [.106, .164].
- **unchanged mechanisms:** target_only +.053 [.045, .061]; source_only +.006 [.003, .009]; pooled −.003 [−.005, −.001]
  (pooled is slightly better there).

The interaction family is not run in development; it is the generalization test.

## Held-out worlds (generated only after this commit)
- additive: seeds 70000-70199 (200 worlds);
- interaction: seeds 71000-71199 (200 worlds).

Analysed with `causal_generalization_analyze.py --gate` (`gate_g56`, committed with this file). Nothing is dropped or
re-run.

## Gate G56 (all must hold, in each family; differences are arm − transfer, 95% intervals)
- **Single and joint queries:** transfer is better than target_only, source_only and pooled (intervals above 0).
- **Changed mechanisms:** transfer is better than source_only and pooled (intervals above 0), and not worse than
  target_only by more than .02 (interval's lower end > −.02).
- **Unchanged mechanisms:** transfer is better than target_only (interval above 0).

That is 10 criteria per family, 20 in all.

## Reported, not gated
Unchanged mechanisms against pooled and source_only, and every arm's numbers.

## Limitations, stated in advance
- **Lab worlds,** binary variables.
- **The target has the same variables (same names) and the same graph.** Mapping renamed or restructured systems is
  not tested.
- **One bias estimate per variable.**
- **The shift generator was written with the mechanism.**
