# CAP2: safe use of observational data in causal mechanisms, held-out on hailfinder (2026-12-01)

**Gate CAP2 passed (7 of 7).**
- **The capability:** ASM's multi-level mechanisms now borrow the passive records too. Each is weighted by its
  mean-squared error, and the weight shrinks when the passive data disagree with ASM's own experiments.
- **On hailfinder (unseen):**
  - query error falls from .056 to .039, a third;
  - it beats no effect (.095), the old binary stack (.081) and correlation (.107);
  - planning regret is no worse (.014 against .016).
- **On the lab family with a hidden confounder of a mechanism,** safe fusion is better than plain pooling on that
  mechanism (.102 against .117), and better than design-only overall.
- **The big caveat:** hailfinder gave only 8 distinct worlds in 200. The evidence is 8 sub-networks, each seen 7-63
  times with fresh data. Safe beats design-only in all 8, and no effect in 7 of 8.

## Objective
- **The owner:** "make more capabilities", second of four: safe use of observational data.
- **The gap:** CAP1 failed on pigs because design-only mechanisms are noisy where effects are small. EXT1 and EXT2
  showed that passive evidence is underused on real networks.

## Implementation (pre-registration `benchmarks/preregistration/safe_passive_study.md`, commit 7e1e0c2)
- **`CausalLayer(passive_fusion='off' | 'safe' | 'pool')`,** default 'off'.
- **In `mechanism_dist`:**
  - 'safe' weights a cell's passive frequency by λ = var_d / (var_d + var_p + b²);
  - `_bias2` estimates b², the squared bias across cells less sampling variance.
- **Battery:**
  - `multilevel_causal.py --cap2` adds the arms `asm_safe` and `asm_pool`;
  - the `lab` family has a hidden root that drives a variable and its parent;
  - `tv_pair` scores that pair.
- **Analysis:** `multilevel_causal_analyze.py --cap2`.
- **Test:** `test_passive_fusion_discounts_confounded_passive_data`.

## Results (`benchmarks/results/cap2/heldout_hailfinder/gate.json`; 200 hailfinder worlds, 200 lab worlds)
| | asm (design only) | **asm_safe** | asm_pool | marginal | binarized | correlation |
|---|---|---|---|---|---|---|
| hailfinder tv | .0558 | **.0392** | .0378 | .0946 | .0805 | .1074 |
| hailfinder regret | .0163 | **.0135** | .0135 | .1888 | .1842 | .0000 |
| lab tv | .0593 | **.0450** | .0393 | .0781 | .0755 | .1069 |
| lab tv_pair (confounded) | .1128 | **.1019** | .1169 | .2330 | .2007 | .1158 |

| criterion | arm − safe [95%] | passed |
|---|---|---|
| S1 tv vs design only | +.0166 [.0151, .0181] | yes |
| S2 tv vs marginal | +.0554 [.0506, .0602] | yes |
| S3 tv vs binarized | +.0413 [.0371, .0454] | yes |
| S4 tv vs correlation | +.0682 [.0637, .0726] | yes |
| S5 regret vs design only (> −.01) | +.0028 [.0010, .0050] | yes |
| S6 lab tv_pair vs pool | +.0150 [.0080, .0220] | yes |
| S7 lab tv vs design only | +.0143 [.0130, .0155] | yes |

- **Not gated:** pooling is slightly better than safe over all hailfinder queries (−.0015 [−.0028, .0001]). That is
  the price of the protection S6 shows.
- **Correlation's zero regret:** on hailfinder its goals happen to be met by the best setting seen in the passive data.

## Per distinct hailfinder world (exploratory)
- **Safe beats design-only in all 8 sets, and marginal in 7.**
- **The exception** is CombClouds, CombMoisture, CombVerMo, CurPropConv (14 worlds): .024 against .019. Effects there
  are tiny (marginal .019).

## Regressions
- **The default is 'off',** so CAP1's records reproduce; checked on alarm worlds 0-2.
- **The causal-layer tests:** 22 passed.

## Limitations
- **8 distinct hailfinder worlds,** so the intervals over 200 worlds overstate independence.
- **Only the multi-level mechanisms are covered;** binary fused mechanisms (0.5.4) are unchanged.
- **Bias is detected only where ASM ran designs on that mechanism.**
- **The lab family is ASM's own.**

## Made an engine default (owner, 2026-12-02: "default", "cap 2")
- **`ASMConfig.causal_passive_fusion = 'safe'`:**
  - the engine passes it to every layer it makes, and to layers restored from memory;
  - `CausalLayer.state` now records `passive_fusion` and `corroborate`;
  - a caller's settings win in `from_state`.
- **New engine methods:** `simulate_intervention_dist` and `plan_causal_intervention_dist` give the multi-level world
  model and planning to engine users.
- **The `CausalLayer` class default stays 'off',** so CAP1-CAP3 records reproduce.
- **No effect on the binary engine paths,** which do not use `mechanism_dist`. Checked on EXT5 populations 0-2: old and
  new code give identical results under a fixed hash seed.
- **Found while checking:** EXT5's battery depends on Python's hash seed (mae .0337 against .0310 under seeds 0 and 1).
  Its committed records were made under a random seed and cannot be reproduced exactly. This is the same kind of quirk
  as 0.5.9's PC baseline.
- **Test:** `test_alpha8_causal_memory.py::test_engine_default_passive_fusion_is_safe_and_survives_restart`.
