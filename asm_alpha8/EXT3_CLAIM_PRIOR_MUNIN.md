# EXT3: a learned claim prior for 0.5.0, tested on a third expert network (munin) (2026-12-01)

**0.5.0 is reached: with the learned claim prior it passes G50 on munin and on fresh lab worlds.**
- **0.5.8** passes on munin too: reached on all three external networks (andes, link, munin).
- **0.5.2** fails one criterion on munin (abduction vs none). By the pre-registered rule it returns to lab-reached.
- **The reached causal milestones are now 0.5.0 and 0.5.8.**

## Objective
- **Item 1 of the owner's "1 to 4 in one go":** fix the real-network gaps, then re-test on a fresh network.
- **The targeted gap (EXT2):** 0.5.0 controlled false claims per world, not per claim. On link 19-27% of its claims
  were false.

## Implementation (pre-registration `benchmarks/preregistration/external_causal_v3_study.md`, commit f4c8f7f)
- **`asm/meta_learning.py` `ClaimPrior`; `CausalLayer(claim_prior=...)`, `do_stats`** (opt-in):
  - from earlier systems of the same domain (their intervention contrasts), learn how often a tested pair has an
    effect and how large effects are;
  - claim x -> y when the posterior P(effect ≠ 0) ≥ 1 - q (q = .2);
  - guarded by a Bayes factor against a vague prior.
- **Battery flags:** `causal_foundation.py --claim-prior=20 --claim-q=0.2` (with EXT2's `--allocation=precision`).
- **Test:** `tests/test_alpha8_meta_learning.py::test_claim_prior_learns_that_effects_are_rare_and_demands_more_evidence`.
- **Development (seen):** link .19 → .023 false claims with recall .404; andes and lab passed. q = .2 was chosen
  there.
- **Held-out network:** munin, committed before development (35cc8f6).

## Results
**0.5.0 with the claim prior** (G50 unchanged):

| run | claims | false | rate | recall | G50 |
|---|---|---|---|---|---|
| munin, worlds 0-199 (196 distinct) | 988 | 0 | .000 | 1.000 | **passed 5/5** |
| fresh lab worlds 10700-10899 | 629 | 17 | .027 | .546 | **passed 5/5** |

- **Munin is easy for 0.5.0:** its effects are strong (988 true effects in 200 worlds). The decisive test of the false
  share was link, which is seen.

**Every gate on munin, default settings** (`heldout_munin/gates.txt`):

| milestone | andes | link | **munin** |
|---|---|---|---|
| 0.5.0 (default) | 4/5 | 4/5 | passed |
| 0.5.1 | 4/5 | 1/5 | passed |
| 0.5.2 | passed | passed | **3/4 (abduction vs none)** |
| 0.5.3 | 1/4 | 0/4 | passed |
| 0.5.4 | not computable | not computable | not computable |
| 0.5.5 | 12/14 | 6/14 | passed |
| 0.5.6 | 18/20 | 16/20 | 18/20 |
| 0.5.7 | 16/20 | 16/20 | 18/20 |
| **0.5.8** | passed | passed | **passed** |
| 0.5.9 | 68/71 | 61/71 | 68/71 |
| 0.6.0 | 50/51 | 49/51 | 34/51 |

## Release decision (pre-registered rule)
- **0.5.0:** reached, via the claim prior (an opt-in configuration).
- **0.5.8:** stays reached.
- **0.5.2:** returns to lab-reached.
- **The rest:** stay lab-reached.
- **The milestones that pass on munin** but failed on andes or link are not reached: every external network must pass.
- **Version:** `asm.__version__` stays 0.4.0-alpha.7.9.

## Limitations
- **Domain priors:** the prior needs 20 earlier systems of the same domain.
- **Munin is small and easy for 0.5.0.**
- **q was chosen on seen networks.**
- **0.5.0's reached status rests on an opt-in configuration.** Making it the default is the owner's call.
