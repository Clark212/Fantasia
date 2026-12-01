# EXT5: the generalization fixes as engine defaults, tested on an unused expert network (hepar2) (2026-12-01)

**Gate EXT5 not passed (2 of 5).**
- **What changed:** the fixes that helped generalization are now `ASMConfig` defaults: meta-learning with its
  passive-data bias, precision allocation, causal memory and the learned claim prior.
- **On hepar2, the network no step had used,** they change little:
  - regret is unchanged (tight) or slightly, not significantly, worse (loose, +.002);
  - query error is a hair better (−.0005 tight, significant; −.0002 loose, not);
  - restoration after restarts is exact.
- **On andes (seen) the same comparison showed large gains:** regret .05 against .18-.24.
- **The defaults stay on, as you asked.** They do not hurt measurably on hepar2. Your call whether that should change.

## Objective
- **The owner:** "make the generalization stronger hard coded" → "Build fixes in as defaults".
- **Declined:** hard-coding answers or network-specific rules, which would game the tests.

## Implementation (pre-registration `benchmarks/preregistration/ext5_defaults_study.md`, commit a21954c)
- **`asm/config.py` defaults:**
  - `causal_meta_learning=True` and `causal_meta_passive_bias=True`;
  - `causal_allocation='precision'`;
  - `causal_memory=True`;
  - new `causal_claim_prior=True` with `causal_claim_q=.2`.
- **`asm/engine.py`:** the engine learns EXT3's `ClaimPrior` in `new_causal_system` and keeps it in memory
  (`ClaimPrior.state` / `from_state`).
- **The `CausalLayer` class defaults are unchanged,** so batteries that build layers directly reproduce their committed
  records.
- **Tests** pinning the old engine defaults now pin the new ones.

## Results (hepar2, 150 populations per spread, 125 distinct; `benchmarks/results/ext5/heldout_hepar2/summary.json`)
| spread | regret new / old | old − new [95%] | mae new / old | old − new [95%] |
|---|---|---|---|---|
| tight | .0249 / .0249 | .000 [.000, .000] | .0309 / .0313 | +.0005 [.0002, .0008] |
| loose | .0413 / .0397 | −.0016 [−.0046, .0001] | .0338 / .0340 | +.0002 [−.0004, .0007] |

- **Criteria:** E1 and E2 (regret) not met, E3 (mae, tight) met, E4 (mae, loose) not met, E5 (restoration) met.

## Why the gain does not carry over (exploratory)
- **No headroom:** on hepar2 the old defaults already plan almost perfectly (regret .025-.040). Its usable binary part
  is small, and its effects are easy to find with the new system's own 40 design records.
- **Where borrowing pays:** it pays where a system's own small budget leaves its causes unclear, as on andes.
- **The defaults help where a new system is hard to learn alone, and are about neutral otherwise.** That is a
  generalization of the method's safety, not of its gain.

## Regressions
- **The full suites with the new defaults:**
  - `tests/test_alpha8_*.py`: 672 passed, 3 skipped;
  - the historical suite: 470 passed, 1 skipped.
- **No regressions.**

## Limitations
- **One small network.** The populations and goals are ASM's own construction.
- **Not exercised here:** the claim prior and precision allocation, which act on 0.5.0's claims.
