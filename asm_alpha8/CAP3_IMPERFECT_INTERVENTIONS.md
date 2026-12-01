# CAP3: imperfect (off-target) interventions, held-out on insurance (2026-12-01)

**Gate CAP3 passed (7 of 7), with a small effect.**
- **The capability:** with tools that also push a second variable, a passive-corroboration rule cuts ASM's false edge
  claims and its query error. It loses almost no recall, and nothing when the tools are perfect.
- **The size on insurance (unseen):** false claims per world fall from 1.15 to .97, and query error from .137 to .124.
  With perfect tools the error is .040, so most of the damage from imperfect tools remains.
- **On Sachs's real data (a seen check, recorded before the held-out run)** the rule makes things worse: precision .39 →
  .23. It does not solve EXT4's problem.

## Objective
- **The owner:** "make more capabilities", third of four: imperfect interventions.
- **The gap (EXT4):** ASM assumed perfect do(), and real interventions shifted most proteins.

## Implementation (pre-registration `benchmarks/preregistration/imperfect_interventions_study.md`, commit 05aaf32)
- **`CausalLayer(corroborate=True)`,** opt-in.
  - A direct cause found by designs must also be passively associated with its effect, at 5% unadjusted.
  - If it is not, the pair is undetermined, and the target is recorded in `pushed`. Its mechanism then comes from its
    passive records.
- **Battery:** `multilevel_causal.py --cap3=RATE` (imperfect `tools`, `run_world_cap3`).
- **Analysis:** `multilevel_causal_analyze.py --cap3`.
- **Test:** `test_corroboration_rejects_off_target_tool_effects`.
- **Sachs check:** `benchmarks/cap3_sachs_check.py`.

## Results (`benchmarks/results/cap3/heldout_*`; 200 worlds each, 39 distinct insurance worlds)
| condition | arm | false claims / world | recall | tv |
|---|---|---|---|---|
| insurance, tools push (rate .5) | asm_safe | 1.150 | .302 | .1372 |
| | **asm_corrob** | **.965** | .293 | **.1242** |
| | asm_clean (perfect tools) | .105 | .339 | .0396 |
| lab, rate .5 | asm_safe | 1.290 | .675 | .1769 |
| | **asm_corrob** | **.950** | .673 | **.1471** |
| | asm_clean | .220 | .793 | .0457 |
| insurance, perfect tools (rate 0) | asm_safe | .105 | .339 | .0396 |
| | **asm_corrob** | **.085** | .339 | **.0395** |

| criterion | value [95%] | passed |
|---|---|---|
| T1 insurance false claims, safe − corrob | +.185 [.130, .245] | yes |
| T2 insurance recall, corrob − safe (> −.05) | −.009 [−.016, −.003] | yes |
| T3 insurance tv, safe − corrob | +.013 [.009, .017] | yes |
| T4 lab false claims | +.34 [.26, .43] | yes |
| T5 lab tv | +.030 [.022, .038] | yes |
| T6 perfect tools tv (> −.005) | +.0001 [.0000, .0003] | yes |
| T7 perfect tools recall (> −.05) | .000 [.000, .000] | yes |

## What it means
- **The rule catches pushes into variables the tool's target is not associated with.**
- **It cannot catch the rest:** in development, about half of the pushes went into variables that are passively
  associated anyway. That gap remains, and it is larger on insurance than on the development networks (precision gain
  there .1-.2).
- **Real data:** on Sachs, passive associations do not track the consensus network, so corroboration discards true
  claims (recall .93 → .20).
- **What real imperfect interventions need:** a model of the intervention itself, for instance two different tools for
  the same variable, or measurements of the tool's direct targets. Passive data alone cannot separate a push from a
  confounded true effect.

## Regressions
- **The default is off.** CAP1 and CAP2 records reproduce.
- **The causal-layer tests:** 23 passed. The full suites run at the end of the CAP run.

## Limitations
- **The tool model is ASM's own** (one push per tool).
- **Recall on insurance is low in every arm** (.30-.34).
- **39 distinct insurance worlds;** the lab family is ASM's own.
