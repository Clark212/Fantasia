# 0.5.4 Intervention Learning: learning causal mechanisms from interventions (gate G54 passed, 2026-11-29)

**G54 passed on 400 held-out worlds in two families, one of them new; milestone 0.5.4 is reached.** It is recorded as
`promoted_in_progress`, since 0.4.9 is still open. `asm.__version__` is unchanged.

## Objective
0.5.2's diagnosis: even with the true graph, ASM's learned mechanisms (each variable's response to its causes) cost
counterfactuals .155 against .092 for the true ones. About 70 design records per variable make a noisy table. 0.5.4
asks whether ASM can learn the mechanisms better from its interventions without assuming their form.

## Implementation (`asm/causal_layer.py`; `CausalLayer(mechanism_model=...)`, `ASMConfig.causal_mechanism`)
The default stays `table`, so 0.5.2 and 0.5.3 reproduce exactly (checked on committed worlds).
- **`logistic`:** additive in the parents, L2-regularised, Newton's method.
- **`select`:** per variable, table or logistic by 5-fold cross-validated likelihood.
- **`fused`, the 0.5.4 mechanism (model-free):**
  - per parent configuration, two estimates: the design frequency (unbiased) and the passive frequency from 1000
    passive records (precise, but biased when a hidden cause confounds v and its parents);
  - they are combined by precision;
  - the passive variance is inflated by the squared bias the two show across configurations.

  Passive data count where ASM's interventions reveal no confounding, and are discounted where they reveal it.
- **Development (additive worlds 0-199):** a first fused version used a hard agree/disagree test. It let confounding
  bias through (worse than table on confounded variables, −.009), so it was replaced by the weighting above.
- **Tests:** `tests/test_alpha8_causal_layer.py`, 13 in all:
  - logistic recovers an additive mechanism;
  - select picks the table for an XOR;
  - fused pools clean passive data and discounts confounded passive data.
- **Battery:** `benchmarks/causal_intervention_learning.py`, with analysis and gate in `..._analyze.py --gate`.
  - The generator gained optional interaction terms; existing worlds are unchanged.
  - The interaction family's exact truth was checked against simulation.
  - No ASM result on that family was seen before the held-out run.
- **Pre-registration:** `benchmarks/preregistration/causal_intervention_learning_study.md`, commit d0e11f9.

## Results: held-out worlds (`benchmarks/results/causal_intervention_learning/heldout/`)
Per world, 1000 passive records and 400 samples of 0.5.3's controlled designs; the same data feed every model.

**Additive worlds 50000-50199:**

| model | mechanism error | confounded | counterfactual, all | counterfactual, changing |
|---|---|---|---|---|
| table (0.5.2-0.5.3) | .0822 | .0885 | .0318 | .226 |
| logistic | .0680 | .0730 | .0313 | .223 |
| select | .0709 | .0775 | .0315 | .224 |
| **fused** | **.0519** | **.0752** | **.0302** | **.214** |

**Interaction worlds 51000-51199** (new family: a parent's effect depends on another parent's value):

| model | mechanism error | confounded | counterfactual, all | counterfactual, changing |
|---|---|---|---|---|
| table | .0804 | .0840 | .0443 | .321 |
| logistic | .1451 | .1568 | .0477 | .341 |
| select | .0816 | .0860 | .0445 | .322 |
| **fused** | **.0483** | **.0714** | **.0429** | **.313** |

### Gate G54 (`heldout/gate.txt`): all five criteria hold
Gains of fused over table, paired, 95% bootstrap:

| criterion | result |
|---|---|
| A1: additive, mechanism error, interval above 0 | +.0244 [.021, .028] |
| A2: additive, mechanism error on confounded variables, interval above 0 | +.0073 [.003, .012] |
| A3: additive, counterfactual error on changing queries, interval above 0 | +.0115 [.007, .016] |
| B1: interaction, mechanism error, interval above 0 | +.0247 [.021, .028] |
| B2: interaction, counterfactual on changing queries, not worse by more than .01 | +.0082 [.004, .012]: better |

## What it shows, and what it does not
- **Fusing cuts mechanism error by about 37-40% in both families.** It still helps where a hidden cause confounds a
  variable and its parents, because the bias estimate discounts the passive data there.
- **It assumes no functional form,** so it carries over to interactions it never saw.
- **The additive model fails on interactions, as predicted** (error .145, worse than the table). Cross-validated
  selection does not rescue it: select is marginally worse than the table there. Model-free fusion is the robust
  choice.
- **The counterfactual gains are smaller** (.226 → .214 additive). The edges 0.5.1-0.5.3 still miss cause most of
  the remaining counterfactual error.

## Limitations
- **Lab worlds,** binary variables.
- **One bias estimate per variable:** confounding that varies across configurations is only partly handled.
- **Passive data must exist:** without it, fused equals the table.
- **The causal layer is in-memory,** not in the snapshot.

## Regression
- `test_alpha8_*`: 652 passed, 3 skipped, and 1 failure in `test_alpha8_coding_dev10.py::test_report_is_deterministic_and_serialisable`.
  - That test probes code under time limits and failed once while the historical suite ran in parallel.
  - It passes alone (3 of 3) and its whole file passes (45 of 45). It is load-sensitive and untouched by this change.
- Historical `tests/`: 470 passed, 1 skipped.

## Next
- **0.5.5 Causal World Models:** joining the discovered graph and the learned mechanisms into one model ASM can
  simulate, plan with and query.
- **0.4.9 stays open** (deferred until after 0.5).
