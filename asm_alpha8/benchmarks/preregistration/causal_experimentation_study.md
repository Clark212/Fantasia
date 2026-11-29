# 0.5.3 Controlled Experimentation pre-registration: more structure and better counterfactuals from the same budget (gate G53)

Written and committed to git before any held-out world below was generated or run. Stage 5, after 0.5.0-0.5.2 (G50-G52
passed). The project owner: "yes go ahead with 0.5.3" (2026-11-29). If G53 passes, milestone 0.5.3 is marked reached
(`promoted_in_progress`); `asm.__version__` is unchanged. Anything not listed here is exploratory.

## Question
0.5.1's designs found 65% of the direct edges (statistical power), and 0.5.2's counterfactuals suffered from the missed
ones. With the same data budget, does controlled experimentation find more of the causal structure, and answer
counterfactuals better?

## The mechanism (`asm/causal_layer.py`; `CausalLayer(controlled=True)`, `ASMConfig.causal_controlled`, default off)
- **Balanced assignment** (`CausalLayer.assignments`): in each batch of design records, every randomized variable is 1
  in exactly half of them, independently shuffled.
- **Controlled (stratified) tests:** the test of x → y is repeated within strata of y's direct causes already found, a
  pooled Agresti-Caffo difference. It is iterated until no new cause appears.
  - It is valid because every variable is randomized independently.
  - It removes the found causes' share of y's variance, so weaker causes become detectable.
  - Family-wise α = .05 with Bonferroni, as before.
- **Tests:** `tests/test_alpha8_causal_layer.py` (11). One checks that stratification narrows the interval (.08 vs .14)
  and reveals a weak cause that the plain test leaves undetermined.

## The battery (`benchmarks/causal_experimentation.py`; analysis and gate `benchmarks/causal_experimentation_analyze.py --gate`)
- **Worlds:** 0.5.0's generator.
- **The data:** every arm gets 1000 passive records and 400 design samples in rounds of 20 (0.5.1's `next_design`).
- **Arms:**

  | arm | assignment | tests |
  |---|---|---|
  | `designs_0_5_1` | coin flips | unstratified (0.5.1 exactly) |
  | `controlled` | balanced | stratified |
  | `stratified_only` | coin flips | stratified (ablation) |
  | `balanced_only` | balanced | unstratified (ablation) |
- **Scores:** directed edges against the true direct observed edges; counterfactual error on 50 fresh units per world
  (0.5.2's queries and exact truth), over all queries and over changing queries.
- **Comparison:** paired per-world gains over `designs_0_5_1`, with a 95% bootstrap interval (10,000 resamples, seed 0).

## Development (seen; `benchmarks/results/causal_experimentation/development/`, worlds 0-399)
Worlds 100-399 were used for the first time here, to measure the spread of the gains.

| arm | precision | recall | F1 | counterfactual error, all | counterfactual error, changing |
|---|---|---|---|---|---|
| designs_0_5_1 | .980 | .624 | .771 | .0364 | .274 |
| controlled | .976 | .690 | .816 | .0320 | .236 |
| stratified_only | .980 | .657 | .793 | .0345 | .258 |
| balanced_only | .975 | .651 | .792 | .0342 | .253 |

- **Gains of controlled over 0.5.1:** F1 +.044 [.023, .065]; recall +.056 [.031, .079]; counterfactual error, all
  queries, −.0044 [.0025, .0064]; changing queries −.037 [.022, .052].
- **Both components contribute** (each about +.021 F1).
- **Tried and rejected** (exploratory, worlds 0-99):
  - Grouping targets that designs show are not direct causes of each other never triggered: confirming "not direct"
    both ways needs more data.
  - Allocating the budget to targets with undetermined candidates was worse (recall .648 vs .691).
- **On the first 100 worlds alone,** the F1 interval of controlled crossed 0 ([−.010, .066]). Balanced assignment
  changes the random data drawn, so the paired comparison is noisy. Hence 400 held-out worlds.

## Held-out worlds
- Seeds 40000-40399 (400 worlds), generated only after this commit, in shards.
- Analysed with `causal_experimentation_analyze.py --gate` (`gate_g53`, committed with this file).
- Nothing is dropped or re-run.

## Gate G53 (all must hold over the 400 held-out worlds; gains of `controlled` over `designs_0_5_1`)
- **A1:** directed-edge F1 gain: the 95% interval lies above 0.
- **A2:** counterfactual error, all queries, reduction: the interval lies above 0.
- **A3:** counterfactual error, changing queries, reduction: the interval lies above 0.
- **B:** controlled's pooled directed precision ≥ .95.

## Reported, not gated
The ablations, recall, and the remaining gap to the true-model counterfactual ceiling (0.5.2: .083).

## Limitations, stated in advance
- **Lab worlds,** binary variables (the stratified test is binary).
- **The same budget as 0.5.1, so the gains are incremental:** recall stays below 70%.
- **The thresholds come from development.**
