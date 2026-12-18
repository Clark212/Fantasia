# 0.6.1, fourth attempt (G61d): fresh passive records tell a passive shift from a tool's push; covid1 (2026-12-18)

**Gate G61d passed: 22 of 22. 0.6.1 Learning Strategy Selection + Generalization Hardening is reached, with external
replication on covid1 (bnRep, never used before).**
- **The fix of G61c's only miss** (H3, off-target tools, same environment): +.045 [.037, .053] on covid1 and +.090
  [.078, .102] on lab, where G61c's arm was level with the default on hepar2 (−.006 [−.026, .013]).
- **Overall:** ASM's choice beats every fixed strategy on both sets.
  - covid1: .046 against .073 for the best fixed strategy ('none'); the oracle is .042.
  - lab: .103 against .113 ('none'); the oracle is .094.
- **Everything stays opt-in:** `asm/strategy.py` `fresh_test` and the battery's `--fresh` and arm. No default changes.

## The owner's choices (2026-12-18)
- 0.6.1 again, with three approved choices:
  - fresh passive records as the third reference;
  - mildew as the held-out network;
  - equal passive-data access across all arms.
- **covid1 replaced mildew** (the owner's answer, before the pre-registration). At G61c's 6-state limit no mildew world
  can be cut: its variables with at most 6 states all have parents with more. Barley has the same problem.

## The method
- **`fresh_test(layer, variables, fresh)`:** after the experiments, the agent takes a small batch of fresh passive
  records (100) from the environment it is in now. A chi-square test per variable (Bonferroni) asks whether they share
  the earlier passive records' distribution.
  - No intervention is involved, so a tool that pushes a second variable cannot look like a shift. That confusion was
    G61c's miss (its `shift_test` compares passive records with design records).
- **The battery:** the fresh records go into the layer that every fixed strategy and every arm uses.
- **The gated arm, `select_fresh_pass`:** the learned `StrategySelector` choice, restricted to:
  - the strategies without passive data when `fresh_test` rejects at .01;
  - the strategies with passive data otherwise.
- **The experience:** the 770 development worlds of 8 networks (`results/strategy_hardening/development_v4/`).
- **Development** (each network scored by a selector built from the other seven): 11 of 11 on all eight networks,
  including hepar2 (H3 +.063).

## Results (`results/strategy_hardening/heldout_v4_*`, `heldout_v4_covid1/gate.json`; 150 worlds each, 134 distinct covid1 worlds)
| condition (covid1 / lab) | none | safe (default) | pool | pool+corrob | **select_fresh_pass** | oracle |
|---|---|---|---|---|---|---|
| clean | .032 / .052 | .010 / .043 | .010 / .038 | .010 / .039 | **.010 / .040** | .009 / .037 |
| off-target tools | .100 / .123 | .062 / .185 | .016 / .094 | .014 / .088 | **.018 / .095** | .014 / .087 |
| shifted passive data | .033 / .105 | .190 / .144 | .190 / .172 | .190 / .173 | **.034 / .105** | .033 / .098 |
| both | .124 / .171 | .203 / .239 | .185 / .194 | .189 / .192 | **.124 / .170** | .111 / .155 |

| criterion | covid1 | lab |
|---|---|---|
| H1, overall, better than each fixed strategy | yes, 6 of 6 (+.026 to +.070) | yes, 6 of 6 (+.010 to +.050) |
| H2, clean, within .01 of safe | yes (−.000 [−.0006]) | yes (+.003 [.002]) |
| H3, off-target, better than safe | **yes (+.045 [.037])** | yes (+.090 [.078]) |
| H4, shifted, better than safe / pool | yes / yes (+.156 / +.156) | yes / yes (+.039 / +.067) |
| H5, shifted + off-target, better than safe | yes (+.079) | yes (+.068) |

- **The fresh test:**
  - It rejects in 148 of 150 shifted covid1 worlds and 146 of 150 shifted lab worlds, in both tool conditions.
  - On unshifted worlds it rejects in 2 and 3 on covid1 and in 1 and 2 on lab.
  - G61c's shift test fired in 84 of 150 off-target unshifted covid1 worlds. Its arm, `select_test`, recorded for
    comparison, scores .091 there against .018: it would have failed H3 again.
- **What it chooses:**
  - shifted worlds: 'none' in 148 of 150 (covid1) and 145-146 of 150 (lab);
  - unshifted worlds: safe or pool, and pool+corrob with tools in some worlds.
- **Exploratory:** the learned choice without any guard ('select') is .060 overall on covid1 and .108 on lab.

## The six generalization axes
| axis | result |
|---|---|
| structural | lab graphs and covid1, a new source (bnRep), pass |
| environmental | shifted passive data: passes with large margins |
| intervention | off-target tools: passes on both (the G61c miss) |
| compositional | both at once: passes |
| negative transfer | harmful passive data recognized in 148 of 150 shifted covid1 worlds |
| external replication | 11 of 11 on covid1 |

## Reproducibility
- Pre-registration: `benchmarks/preregistration/strategy_hardening_v4_study.md` (commit 0d6aab1, before any held-out world).
- Selector SHA-256 `5a0430b3...1afb5`; covid1.bif SHA-256 `557a91e6...b309`; bnRep tarball as in 0.6.7.
- `PYTHONHASHSEED=0 python3 -P -s`. Commands: `heldout_v4_covid1/commands.txt`.
- Without `--fresh` the battery is unchanged: G61c's hepar2 records reproduce exactly, and its gate re-scores to 21 of 22.

## Regressions
- New opt-in code only. `shift_test` now shares a chi-square helper with `fresh_test`; its output is identical
  (verified on G61c's records).
- Alpha-8 suite: 706 passed, 3 skipped (2026-12-18).

## Limits
- **Fresh records cost data:** the method needs a small fresh passive sample (100 records, a tenth of the passive
  budget). A setting that cannot observe the current environment passively cannot use it.
- **Only one kind of shift is tested:** every table is mixed half-way with a random one, which 100 records detect
  almost always. A milder shift would be missed more often, and the arm would then pool.
- **The two references must come from the same environment:** the fresh records are assumed to reflect the
  environment the experiments run in.
- **Lab** is ASM's own family; the external evidence is one network (covid1).
- **Distinct worlds:** covid1's 150 seeds give 134 distinct observed-variable sets; the intervals treat all 150 worlds
  as independent.

## Independent audit (2026-12-18, a separate agent, read-only)
- **The pre-registration came first:** it was committed before any held-out record, and no covid1 or lab 17000-17149
  record exists in an earlier commit.
- **The selector:** its hash matches. It holds exactly the 770 development worlds × 4 conditions and no held-out
  record, and it rebuilds byte-identically.
- **The 22 criteria:** recomputed with independent code (numpy bootstrap), 22 of 22. The means are identical and the
  interval ends are within .0004.
- **The choice rule:** followed in all 1,200 world-conditions, using features only.
- **Reproduction:** 4 re-run worlds (covid1 0 and 117, lab 17000 and 17123) are byte-identical.

## Next step (the owner's call)
- 0.6.9 Meta-Learning Stage Closure, or another open milestone (0.4.9, 0.6.2, 0.6.4, 0.6.7, 0.6.8).
- Whether `fresh_test` or the arm should become a default is the owner's decision.
