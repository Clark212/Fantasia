# 0.5.4 Intervention Learning pre-registration: learning causal mechanisms from interventions (gate G54)

Written and committed to git before any held-out world below was generated or run, and before any ASM arm ran on an
interaction world. Stage 5, after 0.5.0-0.5.3 (G50-G53 passed). The project owner: "lets do 0.5.4" (2026-11-29). If G54
passes, milestone 0.5.4 is marked reached (`promoted_in_progress`); `asm.__version__` is unchanged. Anything not listed
here is exploratory.

## Question
0.5.2's diagnosis: with the true graph, learned mechanisms still cost counterfactuals .155 against .092 for the true
ones. A mechanism P(v | do(parents)) learned from about 70 design records per variable is noisy. Can ASM learn the
mechanisms better from its interventions, without assuming their form?

## The mechanism (`asm/causal_layer.py`; `CausalLayer(mechanism_model=...)`, `ASMConfig.causal_mechanism`)
The default stays `table`, so 0.5.2-0.5.3 reproduce exactly (checked on 25 of 0.5.3's committed worlds).
- **`table`:** one smoothed frequency per parent configuration, from the design records (as before).
- **`logistic`:** additive in the parents' signs, L2-regularised, Newton's method.
- **`select`:** per variable, the one of table and logistic with the higher 5-fold cross-validated log-likelihood.
- **`fused` (the 0.5.4 mechanism; model-free):** per parent configuration, two estimates are combined by precision:
  - the design frequency: unbiased;
  - the passive frequency from the 1000 passive records: precise, but biased when v and its parents share a hidden
    cause;
  - the passive variance is inflated by the squared bias the two show across configurations, beyond sampling noise.

  Passive data then count where the interventions show no confounding and are discounted where they do.
- **Tests:** `tests/test_alpha8_causal_layer.py` (13):
  - logistic recovers an additive mechanism;
  - select picks the table for an XOR;
  - fused pools clean passive data (estimate within .05 of the truth) and discounts confounded passive data (stays
    within .06 of the table).

## The battery (`benchmarks/causal_intervention_learning.py`; analysis and gate `..._analyze.py --gate`)
- **Two world families,** both on 0.5.0's generator:
  - **additive:** as before;
  - **interaction (new):** every variable with at least two observed parents gets an interaction term
    w·s_a·s_b, |w| ~ U(1.5, 3), between two of them. `p_one` honours it; existing worlds are unchanged (checked).
- **Per world:** 1000 passive records and 400 samples of 0.5.3's controlled designs. The same data feed all four
  models.
- **Scores:**
  - **mechanism error:** |learned − true P(v=1 | do(observed parents))| over every configuration of each variable's
    true observed parents. It is also reported over the confounded variables: a hidden parent of v is an ancestor of
    one of v's observed parents.
  - **counterfactual error:** 0.5.2's queries and exact truth, 50 units per world, with the learned graph.
- **Gains:** the paired per-world gain over `table` (table's error minus the model's), with a 95% bootstrap interval.
- **Interaction family before this commit:** only harness checks, no ASM results looked at. The exact counterfactual
  truth was checked against simulation (.0277 vs .0253; .9426 vs .9409), and the battery was run once on one world
  with its output discarded unread (exit 0).

## Development (additive worlds 0-199, seen; `benchmarks/results/causal_intervention_learning/development*/`)
Paired gains over table (per-world means):

| version | mechanism, all | mechanism, confounded | counterfactual, all | counterfactual, changing |
|---|---|---|---|---|
| select | +.0081 [.006, .011] | +.0078 [.005, .011] | +.0006 [.0003, .0010] | +.0038 [.002, .006] |
| fused v1: hard agreement test (rejected) | +.024 [.019, .030] | −.009 [−.015, −.003]: worse | | +.011 [.003, .018] |
| **fused (as pre-registered)** | **+.028 [.024, .032]** | **+.0095 [.005, .014]** | **+.0015 [.0009, .0021]** | **+.0115 [.006, .016]** |

The hard agreement test let confounding bias through; the soft, bias-weighted fusion replaced it.

## Held-out worlds (generated only after this commit)
- additive: seeds 50000-50199 (200 worlds);
- interaction: seeds 51000-51199 (200 worlds).

Analysed with `causal_intervention_learning_analyze.py --gate` (`gate_g54`, committed with this file). Nothing is
dropped or re-run.

## Gate G54 (all must hold; gains of `fused` over `table`, 95% intervals)
- **A1, additive:** mechanism error gain, interval above 0.
- **A2, additive:** mechanism error gain on confounded variables, interval above 0.
- **A3, additive:** counterfactual error gain on changing queries, interval above 0.
- **B1, interaction:** mechanism error gain, interval above 0.
- **B2, interaction:** counterfactual error on changing queries no worse than table's by more than .01 (the
  interval's lower end > −.01).

## Reported, not gated
logistic and select in both families (logistic cannot represent interactions); the remaining gap to the true-model
counterfactual ceiling.

## Limitations, stated in advance
- **Lab worlds,** binary variables.
- **The fusion's bias estimate is one number per variable** (the mean over configurations). Confounding that varies
  across configurations is only partly handled.
- **The development thresholds and choices come from the additive family;** the interaction family is new.
