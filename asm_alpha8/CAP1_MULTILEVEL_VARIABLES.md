# CAP1: causal learning with multi-level variables, held-out on pigs (2026-12-01)

**Gate CAP1 not passed (3 of 5).**
- **Planning works with multi-level variables on an unseen network:** regret .003, against .060 for the old binary
  stack, .071 for no effect and .015 for correlation.
- **Query error does not pass:**
  - level with the binarized stack (C1);
  - slightly worse than the no-effect model (C2, −.0024);
  - better than correlation (C3).
- **Likely reason (exploratory):** pigs' true effects are small and rare. 86% of its do-queries move their target by
  under .01, so predicting "no effect" is hard to beat, and ASM's estimation noise exceeds it.

## Objective
- **The owner (2026-12-01):** "make more capabilities", choosing all four offered. This step is the first: multi-level
  variables.
- **Before:** ASM's causal layer handled binary variables only.

## Implementation (pre-registration `benchmarks/preregistration/multilevel_causal_study.md`, commit 2aefa79)
- **New `CausalLayer` methods, in `asm/causal_layer.py`; the binary paths are unchanged:**
  - `domain`: the values of a variable;
  - `mechanism_dist`: P(v | do(parents)) as a distribution, from design cells smoothed toward v's design distribution;
  - `simulate_do_dist`: P(y | do(setting)) over the discovered graph;
  - `plan_dist`: the best single-variable setting for a goal value.
- **Discovery:** the plain design contrasts already took any values.
- **Battery:** `benchmarks/multilevel_causal.py`; analysis `benchmarks/multilevel_causal_analyze.py`.
- **Test:** `tests/test_alpha8_causal_layer.py::test_multilevel_mechanisms_world_model_and_plan`.

## Results (pigs, 200 worlds, 185 distinct; `benchmarks/results/cap1/heldout_pigs/summary.json`)
| arm | tv | regret |
|---|---|---|
| asm | .0457 | .0033 |
| binarized (old stack) | .0456 | .0604 |
| correlation | .0576 | .0150 |
| marginal (no effect) | .0433 | .0712 |

| criterion | arm − asm [95%] | passed |
|---|---|---|
| C1 tv vs binarized | −.0001 [−.0021, .0018] | no |
| C2 tv vs marginal | −.0024 [−.0046, −.0003] | no |
| C3 tv vs correlation | +.0118 [.0094, .0143] | yes |
| C4 regret vs binarized | +.0571 [.0483, .0662] | yes |
| C5 regret vs marginal | +.0679 [.0573, .0790] | yes |

- **Development, for comparison:**
  - on alarm, ASM won every comparison (tv .066 against .145 binarized);
  - on water, tv was level, as on pigs.

## Why query error does not carry over (exploratory, 30 worlds per network)
| network | mean true effect (tv from the marginal) | share of queries with effect < .01 |
|---|---|---|
| alarm | .147 | .70 |
| water | .032 | .86 |
| pigs | .029 | .86 |

- **Where effects are large (alarm),** learning them pays.
- **Where they are small and rare (water, pigs):**
  - the no-effect answer is nearly right;
  - every estimated effect adds noise;
  - ASM's multi-level mechanisms are not shrunk toward "no effect" when the evidence is weak.
- **This is the same gap EXT3 closed for binary claims** with a learned claim prior. It is not yet applied to the
  multi-level path, and it is the obvious next fix.
- **Planning is unaffected:** it needs only the ordering of the large effects.

## Regressions
- **New methods only,** so the binary paths and committed records are untouched.
- **The new test and the causal-layer tests pass.** The full suites run at the end of the CAP run.

## Limitations
- **Not yet multi-level:** fused mechanisms, stratified and interaction tests, and counterfactuals.
- **The questions and designs are ASM's own;** the networks are external.
