# 0.6.1, second attempt (G61b): noise-corrected shift test, munin (2026-12-02)

**Gate G61b not passed (20 of 22), so 0.6.1 is not reached; stopped for the owner's decision.**
- **What passed:** every per-condition criterion on both the fresh external network (munin) and fresh lab worlds.
  ASM's choice beats today's default in the clean condition (non-inferior), with off-target tools, with harmful
  (shifted) passive data, and with both. It beats five of six fixed strategies overall.
- **What failed:** both failures are H1 against "never use passive data" ('none'), where ASM only ties.
  - munin: +.0008, interval [−.0052, .0067];
  - lab: +.0028, interval [−.0003, .0059].
- **Why (exploratory):** the costs are asymmetric. ASM pools wrongly in about a fifth to a third of the shifted
  worlds. Each such mistake costs far more (pool .39 against none .16 on munin, shifted) than ignoring good passive
  data does in a clean world (none .08 against pool .05).
- **Compared with G61 (child):** the fix worked. On munin the selector picks pooling in 121 of 150 clean worlds and
  'none' in 113 of 150 shifted ones. The external network went from 5/11 (child) to 10/11 (munin).

## Objective
- **The owner:** option (a), a graph-free shift test, then G61 again on a fresh external network.

## Implementation (pre-registration `benchmarks/preregistration/strategy_hardening_v2_study.md`, commit 25e3a1c)
- **`passive_features`, feature 6:**
  - likely roots: no randomized variable shifts them, even at 5% unadjusted;
  - the shift: squared passive-vs-design distance less both sampling variances.
- **Development (exploratory, before the change):** the raw distance read .11 on child with no shift, from noise.
- **ASM's experience:** practice worlds plus child (now development data), stored before the run.
- **Cosmetic fix after the run:** `strategy_hardening_analyze.py` named the external set "child" whatever it was. It
  now takes the name from the directory. The computation is unchanged, and G61's gate file reproduces.

## Results (`benchmarks/results/strategy_hardening/heldout_v2_*`, `heldout_v2_munin/gate.json`; 150 worlds each, 146 distinct munin worlds)
| condition (munin / lab) | none | safe (default) | pool | select | oracle |
|---|---|---|---|---|---|
| clean | .082 / .055 | .051 / .047 | .047 / .039 | .055 / .043 | .047 / .038 |
| off-target tools | .210 / .119 | .206 / .179 | .111 / .090 | .160 / .102 | .106 / .083 |
| shifted passive data | .159 / .113 | .342 / .152 | .388 / .183 | .202 / .124 | .157 / .102 |
| shifted + off-target | .297 / .175 | .423 / .239 | .414 / .201 | .328 / .182 | .285 / .158 |
| **all** | .187 / .115 | .256 / .154 | .240 / .129 | **.186 / .113** | .149 / .095 |

| criterion | munin | lab |
|---|---|---|
| H1 against none, safe, pool and their +corrob versions | 5 of 6 (ties none) | 5 of 6 (ties none) |
| H2 clean, non-inferior to the default (−.01) | −.004 yes | +.004 yes |
| H3 off-target, beats the default | +.046 yes | +.078 yes |
| H4 shifted, beats safe / pool | +.140 / +.186 yes | +.028 / +.060 yes |
| H5 shifted + off-target, beats the default | +.095 yes | +.058 yes |

## The six generalization axes
| axis | result |
|---|---|
| structural | lab graphs and munin's expert structure: per-condition criteria pass |
| environmental | shifted passive data: beats the default and pooling on both |
| intervention | off-target tools: beats the default on both |
| compositional | both at once: beats the default on both |
| negative transfer | recognized (none chosen in 113 of 150 shifted munin worlds); misses cost much |
| external replication | 10 of 11 on munin, against 5 of 11 on child |

## What would close the gap (not tried; the owner's call)
- **Asymmetric choice:** the selector predicts each strategy's loss from its nearest earlier tasks and takes the
  minimum. A rule that also weighs the spread of each prediction would choose 'none' when unsure: a mistaken pool is
  expensive, a mistaken none cheap. This is a small change; it needs a third attempt on a fresh network.
- **Or accept the result:** the selector already beats the engine's current default by .04-.19 in every compromised
  condition, on external data.

## Regressions
- **New feature code only.** Full suites after the run: alpha-8 681 passed, 3 skipped; historical 470 passed, 1 skipped.
