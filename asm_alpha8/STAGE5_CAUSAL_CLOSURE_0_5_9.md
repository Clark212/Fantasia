# 0.5.9 Causal Stage Closure: the Stage 5 components working together (gate G59 passed, 2026-11-30)

**G59 passed on 600 held-out worlds in two families (71 of 71 criteria); milestone 0.5.9 is reached and Stage 5 is
closed in the lab.** It is recorded as `promoted_in_progress`; `asm.__version__` is unchanged. This is part of the
owner's run: 0.5.9 → the third 0.4.9 attempt → 0.6.0.

## Objective
Each Stage 5 milestone was gated on its own battery. This check asks whether the parts work as one system:
- one agent learns from one continuing stream and chooses its own experiments;
- its world may change partway, and it is told neither whether nor when;
- at the end it answers intervention queries, counterfactuals and planning goals in the world as it then is.

It also asks whether each component still helps, or at least does not hurt, once the others are present.

## Implementation
- **No library change.** `asm/causal_layer.py` is used as committed for 0.5.8.
- **Battery:** `benchmarks/causal_closure.py`; analysis and gate: `benchmarks/causal_closure_analyze.py --gate`.
- **The stream:**
  - 20 rounds of 50 passive records and 20 records of the agent's own designs, in 0.5.4's families;
  - in 2 of 3 worlds, 0.5.6's shift follows, then 5 rounds of 60 + 20.
- **The questions** (exact truth in the final world):
  - 0.5.5's intervention queries;
  - 0.5.2's counterfactuals (error over the changing queries);
  - 0.5.7's planning goals (regret, single and joint plans).
- **Arms:**
  - the full stack;
  - the full stack without one component each: controlled designs (0.5.3), interaction tests (0.5.7 b), fused
    mechanisms (0.5.4), revision (0.5.8);
  - a passive model with as many records, all passive (PC's graph and passive tables).
- **Pre-registration:** `benchmarks/preregistration/causal_closure_study.md`, commit 7ecc81b.
- **Development:** seen worlds 0-199 in both families. The interaction family's mechanisms were already seen in
  0.5.4-0.5.8, and the question here is integration.
  - Removing 0.5.3's controlled designs was slightly better in development, nowhere significantly (counterfactual
    −.015 [−.034, .004] additive).
  - An exploratory look found the graphs almost identical: the interaction tests already compare within strata of the
    other randomized variables, which is what 0.5.3 added.
  - The stack was kept as built. The gate asks only that controlled designs not hurt.

## Results: held-out worlds (`benchmarks/results/causal_closure/heldout/`)
- **The worlds:** additive 92000-92299 (216 changed, 84 unchanged) and interaction 93000-93299 (206 changed, 94
  unchanged).
- **Means over all 300 worlds per family:**

| family | arm | single | joint | counterfactual | regret single | regret joint |
|---|---|---|---|---|---|---|
| additive | **full** | **.0368** | **.0424** | **.193** | **.016** | **.024** |
| additive | no_controlled | .0378 | .0444 | .198 | .017 | .026 |
| additive | no_interactions | .0367 | .0428 | .199 | .017 | .026 |
| additive | table_mechanisms | .0439 | .0497 | .216 | .018 | .026 |
| additive | no_revision | .0535 | .0610 | .229 | .030 | .042 |
| additive | passive_model | .0812 | .1108 | .382 | .074 | .085 |
| interaction | **full** | **.0349** | **.0388** | **.171** | **.014** | **.019** |
| interaction | no_controlled | .0359 | .0399 | .179 | .016 | .019 |
| interaction | no_interactions | .0373 | .0443 | .263 | .024 | .044 |
| interaction | table_mechanisms | .0428 | .0470 | .189 | .016 | .020 |
| interaction | no_revision | .0511 | .0543 | .205 | .028 | .034 |
| interaction | passive_model | .0759 | .1023 | .360 | .072 | .085 |

### Gate G59 (`heldout/gate.txt`): all 71 criteria hold
Error of the arm minus the full stack's, 95% bootstrap (positive = the full stack is better):

| comparison | additive | interaction |
|---|---|---|
| passive model, single | +.044 [.041, .048] | +.041 [.038, .044] |
| passive model, counterfactual | +.189 [.159, .220] | +.189 [.162, .216] |
| passive model, joint regret | +.060 [.050, .070] | +.066 [.056, .076] |
| no revision, single | +.017 [.014, .019] | +.016 [.014, .019] |
| no revision, joint regret | +.017 [.011, .024] | +.015 [.010, .021] |
| table mechanisms, single | +.007 [.006, .008] | +.008 [.007, .009] |
| table mechanisms, counterfactual | +.023 [.017, .029] | +.018 [.013, .023] |
| no interaction tests, counterfactual | +.006 [.001, .014] | +.091 [.074, .109] |
| no interaction tests, joint regret | +.002 [.000, .003] | +.025 [.018, .032] |
| no controlled designs, single | +.001 [−.000, .002] | +.001 [−.001, .003] |
| no controlled designs, counterfactual | +.006 [−.009, .021] | +.008 [−.005, .020] |

The other criteria hold too:
- every no-harm margin (lowest lower end −.009 against a .05 margin, on the counterfactual without controlled
  designs);
- full's regret at most .045 (at most .024).

## What it shows, and what it does not
- **The Stage 5 components work as one system.**
  - With its own experiments the agent's answers are about half as wrong as a passive model's.
  - Its plans have a quarter of a passive model's regret.
  - This holds through a change it was not told about.
- **Each component adds or at least does no harm in the stack:**
  - revision, fused mechanisms and experimenting help in both families;
  - interaction tests help strongly where there are interactions and a little elsewhere;
  - 0.5.3's controlled designs are now neutral: about .001 on intervention error, within noise. The interaction
    tests do most of their work.
- **Counterfactuals remain the weakest part:** .17-.19 on changing queries. 0.5.2's true-model ceiling was .083.
- **Unchanged worlds:** revision changes nothing; the full stack's and no-revision's numbers are identical.

## Limitations
- **Lab worlds:** binary variables, 0.5.4's two families, one possible change per stream.
- **One stream length** and one design budget per round.
- **The causal layer is in-memory,** not in the snapshot. It is not yet linked to the planning and coding parts of
  ASM outside these batteries.

## Regression
- No library code changed for 0.5.9. The 0.5.8 runs stand: `test_alpha8_*` 659 passed, 3 skipped; historical
  `tests/` 470 passed, 1 skipped.
- `tests/test_alpha8_causal_layer.py` was re-run for this report: 19 passed.

## Next
- **The third 0.4.9 attempt:** the back-off fix (reject a projection that the input's own observations contradict,
  else use the exact counts), and a pre-registered re-run of the closure check including three-door two-step worlds.
- **Then 0.6.0** Meta-Learning Foundation.
