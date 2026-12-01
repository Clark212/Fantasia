# CAP4: richer code-repair edits, held-out on the unused QuixBugs programs (2026-12-01)

**Gate CAP4 not passed (2 of 3).**
- **Held-out:** on the 11 included QuixBugs programs no step had used, the new edits repair nothing more than the
  workflow already does. Both arms got 1 correct (depth_first_search) and 1 wrong (topological_ordering).
- **On the seen programs (development)** they had doubled correct repairs, from 3 to 6. That gain did not carry over.
- **Nothing was lost:** no repair dropped, and no extra wrong patch.

## Objective
- **The owner:** "make more capabilities", fourth of four: richer code-repair edits.
- **The gap (DEV36):** QuixBugs bugs need edits inside expressions.

## Implementation (pre-registration `benchmarks/preregistration/rich_repair_edits_study.md`, commit af99aa5)
- **`asm/coding/expr_ops.py`:**
  - term: `e ± 1`;
  - drop_term;
  - op: every other arithmetic operator, operands kept grouped;
  - args: adjacent positional arguments swapped;
  - ret: a returned expression → a local name.
- **Integration:** the families are faultloc Sites, tried in phase 2 after the earlier families. Opt-in through
  `RepairWorkflow(rich_edits=True)` and `generate_candidates(..., rich=True)`.
- **Harness:** `benchmarks/cap4_quixbugs.py` uses each program's own QuixBugs tests, split visible/hidden.
- **Tests:** `tests/test_alpha8_cap4_expr_ops.py`.

## Results (`benchmarks/results/cap4/`)
| set | programs included | control correct / wrong | rich correct / wrong |
|---|---|---|---|
| development (seen, DEV36's) | 25 | 3 / 2 | **6** / 2 (+ gcd: args, pascal: term, get_factors: const + op) |
| **held-out (unseen)** | 11 (detect_cycle excluded: the buggy version passes the visible tests) | 1 / 1 | 1 / 1 |

| criterion | value | pass |
|---|---|---|
| R1 rich correct ≥ control + 1 | 1 vs 1 | no |
| R2 rich wrong ≤ control | 1 vs 1 | yes |
| R3 no correct repair lost | none lost | yes |

## What it says
- **Held-out repairs:**
  - the one correct repair is a `try/except RecursionError` wrapper, an earlier family, which the hidden tests accept;
  - the wrong one is a name swap.
- **The held-out bugs are mostly graph programs,** with 1-3 visible tests each. Their fixes need edits the new families
  do not make: a missing statement (marking a node visited, updating a pointer), not a term inside an expression.
- **The development gain was real on its programs, but did not generalize.** The families fit the arithmetic bugs of
  the seen set.

## Regressions
- **Default off.** Repair-loop tests: 67 passed.
- **The full alpha-8 suite exits 0.** The CAP4 unit tests pass.

## Limitations
- **12 programs, thin oracles** (1-3 visible tests for the graph programs).
- **Single small functions.**
