# 0.5.9 Causal Stage Closure pre-registration: do the Stage 5 components work together? (gate G59)

Written and committed to git before any held-out world below was generated or run. Stage 5, after 0.5.0-0.5.8 (0.5.7
by G57b). This is part of the owner's run (2026-11-30): 0.5.9 → the third 0.4.9 attempt → 0.6.0; a failed gate stops
the run. If G59 passes, milestone 0.5.9 is marked reached (`promoted_in_progress`) and Stage 5 is closed in the lab;
`asm.__version__` is unchanged. Anything not listed here is exploratory.

## Question
Each Stage 5 milestone was gated on its own battery. Do the parts work as one system? One agent learns from one
continuing stream, chooses its own experiments, may face a change in its world that it is not told about, and must
then answer intervention queries, counterfactuals and planning goals in the world as it is at the end. Does the full
stack do this well, and does each component still earn its place, or at least not hurt, once the others are present?

## No new mechanism
`asm/causal_layer.py` is used as committed for 0.5.8. Nothing in the library changes for 0.5.9.

## The battery (`benchmarks/causal_closure.py`; analysis and gate `benchmarks/causal_closure_analyze.py --gate`)
- **Worlds:** 0.5.4's two families (additive, interaction).
- **The stream:** 20 rounds of 50 passive records plus 20 records of the agent's own design (`next_design`). In 2 of
  3 worlds (decided per seed) the world then changes (0.5.6's shift: 1-2 mechanisms redrawn, the hidden causes' base
  rates moved), and 5 more rounds of 60 + 20 follow. The agent is told neither whether nor when.
- **Questions, all in the final world, with exact truth:**
  - intervention queries (0.5.5): every ordered pair and both values (single), 20 joint settings of two variables;
  - counterfactuals (0.5.2): 50 fresh units, one query each; error over the changing queries (truth moves by ≥ .1);
  - planning (0.5.7): 3 goals, each planned with one variable and with up to two; regret against the true best.
- **Arms:**

  | arm | what it is |
  |---|---|
  | `full` | balanced designs and stratified tests (0.5.3), interaction tests (0.5.7 b), fused mechanisms (0.5.4), `revise` (0.5.8), the world model (0.5.5) for every answer |
  | `no_controlled` | 0.5.1's designs: coin-flip assignments, unstratified tests |
  | `no_interactions` | without the interaction tests |
  | `table_mechanisms` | table mechanisms instead of fused |
  | `no_revision` | without `revise` |
  | `passive_model` | no experiments: as many records, all passive; PC's graph and passive tables |
- **Scores:** `mae_single`, `mae_joint`, `cf_changing`, `regret_single`, `regret_joint`. Paired per-world differences
  (arm − full; positive = full is better), 95% bootstrap (10,000 resamples, seed 0).

## Development (seen worlds 0-199 in both families; `benchmarks/results/causal_closure/development/`)
Both families were run in development, since the question here is integration, not a new family. The interaction
family's mechanisms were already seen in 0.5.4-0.5.8.

| family | arm | single | joint | counterfactual | regret single | regret joint |
|---|---|---|---|---|---|---|
| additive | full | .0366 | .0431 | .220 | .016 | .022 |
| additive | no_controlled | .0362 | .0416 | .205 | .016 | .025 |
| additive | no_interactions | .0367 | .0430 | .222 | .017 | .024 |
| additive | table_mechanisms | .0435 | .0497 | .233 | .017 | .024 |
| additive | no_revision | .0488 | .0543 | .237 | .025 | .031 |
| additive | passive_model | .0750 | .1047 | .343 | .061 | .068 |
| interaction | full | .0351 | .0393 | .175 | .014 | .017 |
| interaction | no_controlled | .0343 | .0379 | .164 | .013 | .018 |
| interaction | no_interactions | .0383 | .0459 | .277 | .021 | .038 |
| interaction | table_mechanisms | .0421 | .0465 | .198 | .014 | .018 |
| interaction | no_revision | .0486 | .0527 | .198 | .025 | .028 |
| interaction | passive_model | .0742 | .1044 | .367 | .062 | .073 |

- **What each component does in the stack:**
  - revision, fused mechanisms and experimenting at all help everywhere (intervals above 0);
  - interaction tests help in interaction worlds (counterfactual +.102, joint regret +.020) and are neutral in
    additive ones;
  - **0.5.3's controlled designs no longer help.** Removing them is slightly better on every error, and nowhere
    significantly: counterfactual −.015 [−.034, .004] additive, −.011 [−.027, .005] interaction.
- **Why (exploratory, interaction worlds 0-199):**

  | variant | precision | recall | counterfactual |
  |---|---|---|---|
  | full | .952 | .855 | .175 |
  | balanced assignments only | .953 | .854 | .173 |
  | stratified tests only | .961 | .863 | .164 |
  | neither | .962 | .862 | .164 |

  The graphs are almost the same. The interaction tests already compare within strata of the other randomized
  variables, which is what 0.5.3's stratification added; with 500 design records, coin-flip designs are close enough
  to balanced. The difference that remains is within noise. The full stack is kept as built: dropping a component
  after seeing development data would be a new design, not a closure check.
- **The gate below holds on the development worlds (71 of 71).**

## Held-out worlds (generated only after this commit)
- additive: seeds 92000-92299 (300 worlds);
- interaction: seeds 93000-93299 (300 worlds).

Analysed with `causal_closure_analyze.py --gate` (`gate_g59`, committed with this file). Nothing is dropped or re-run.

## Gate G59 (all must hold, in each family; over all worlds; arm − full, 95% intervals)
1. **Experimenting pays:** full beats `passive_model` on all five scores (5 per family).
2. **Revision pays:** full beats `no_revision` on single and joint error and on both regrets (4).
3. **Fused mechanisms pay:** full beats `table_mechanisms` on single and joint error and the counterfactual (3).
4. **Interaction tests pay in interaction worlds:** full beats `no_interactions` on joint error, the counterfactual
   and joint regret (3, interaction family only).
5. **No component hurts:** for each of `no_controlled`, `no_interactions`, `table_mechanisms` and `no_revision`, on
   each score, the interval's lower end is above −margin: .005 for intervention error, .01 for regret, .05 for the
   counterfactual (20). The counterfactual margin was set with the development intervals in view (lower ends −.034 and
   −.027 for `no_controlled`); it is wider because only a few queries per world are changing ones.
6. **Plans are good:** full's mean regret ≤ .045 (G57's bound), single and joint (2).

That is 34 criteria for additive and 37 for interaction, 71 in all.

## Limitations, stated in advance
- **Lab worlds,** binary variables, 0.5.4's two families, one possible change per stream.
- **Counterfactuals remain the weak spot** (.18-.22 on changing queries; 0.5.2's true-model ceiling was .083).
- **0.5.3's controlled designs are expected to add nothing here;** the gate asks only that they do not hurt.
- **The causal layer is in-memory,** not in the snapshot.
