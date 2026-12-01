# CAP2 pre-registration: safe use of observational data in causal mechanisms, held-out on hailfinder

Written and committed to git before any world of hailfinder or of the held-out lab seeds was cut or run.
- **Held-out network:** hailfinder was chosen before any CAP development (commit fa204f1,
  `results/external_causal/CAP_HELDOUT_NETWORKS.md`).
- **The owner (2026-12-01):** "make more capabilities". This is the second capability: safe use of observational
  data.

## The capability (`asm/causal_layer.py`)
- **The option:** `CausalLayer(passive_fusion='off' | 'safe' | 'pool')`, default 'off' (CAP1 unchanged).
- **In `mechanism_dist`,** a cell's design estimate d (n records, smoothed) is combined with the passive frequency p of
  the same parent configuration (m records):
  - 'pool' weights them by count;
  - 'safe' uses the mean-squared-error weight on p: λ = var_d / (var_d + var_p + b²).
- **The squared bias b²** (`_bias2`) is estimated per variable, across all cells that have both kinds of records. It is
  the squared distance between design and passive frequencies minus both sampling variances, averaged by design
  records and floored at 0.
- **Why it matters:** a hidden confounder of a variable and its parents biases passive P(v | parents). 'safe' then
  leans on the designs, and otherwise on the far larger passive sample.
- **Test:** `tests/test_alpha8_causal_layer.py::test_passive_fusion_discounts_confounded_passive_data`.

## The battery (`benchmarks/multilevel_causal.py --cap2`; CAP1's, plus arms)
- **The new arms:** `asm_safe` and `asm_pool` beside asm (CAP1, design-only mechanisms), binarized, correlation and
  marginal, all on the same data.
- **The lab family `lab_world`:** 4 observed 3-value variables and a hidden 3-value root that drives one variable and
  one of its parents (Dirichlet .5 tables).
- **`tv_pair`:** the error of P(child | do(parent)) for that confounded pair.
- **Analysis:** `benchmarks/multilevel_causal_analyze.py --cap2`.

## Development (`results/cap2/development/`; seen: alarm, water, pigs, lab seeds 0-59)
| | tv asm / safe / pool / marginal | regret asm / safe | tv_pair asm / safe / pool |
|---|---|---|---|
| alarm | .059 / .041 / .038 / .145 | .027 / .026 | |
| water | .043 / .028 / .024 / .046 | .021 / .014 | |
| pigs | .048 / .029 / .022 / .045 | .004 / .003 | |
| lab | .060 / .045 / .037 / .079 | .017 / .021 | .106 / .090 / .101 |

- **A dry run of the gate below,** with pigs and lab seeds 0-59, passes 7 of 7.
- **Tried and replaced in development:**
  - a per-variable chi-square test that drops passive data when biased: it dropped too often;
  - bias averaged over cells equally: no different from weighting by design records.
- **On these networks pooling is better than 'safe' over all queries (not gated).** 'safe' pays for its protection of
  confounded mechanisms.

## Held-out (generated only after this commit)
- **hailfinder:** worlds 0-199.
- **The lab family:** seeds 1000-1199.
- **Run:** `python benchmarks/multilevel_causal.py <hailfinder.bif | lab> <out> --worlds=a:b --cap2`, in shards.
  Nothing is dropped or re-run.

## Gate CAP2 (all seven)
Differences are arm − asm_safe, paired over worlds, with 95% bootstrap intervals (10,000 resamples, seed 0).
- **On hailfinder:**
  - S1-S4: tv against asm (design only), marginal, binarized and correlation; each interval lies above 0.
  - S5: regret against asm, with the lower end above −.01 (non-inferior).
- **On the lab family:**
  - S6: tv_pair against asm_pool, above 0 (safe where pooling is biased).
  - S7: tv against asm, above 0.

## Limitations, stated in advance
- **Only the multi-level path:** the binary fused mechanisms (0.5.4) are unchanged.
- **Detecting the bias requires designs on the confounded mechanism.**
- **The questions and designs are ASM's own;** hailfinder is external, and the lab family is ASM's own.
