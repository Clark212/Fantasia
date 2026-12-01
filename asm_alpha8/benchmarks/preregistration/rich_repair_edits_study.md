# CAP4 pre-registration: richer repair edits, held-out on the unused QuixBugs programs

Written and committed to git before any held-out program was run. No held-out program's source was read; only
the test files were read, to build the harness.
- **The owner (2026-12-01):** "make more capabilities". This is the fourth: richer code-repair edits.
- **The gap (DEV36):** 20 of 24 QuixBugs programs got no plausible patch. Their bugs need edits inside expressions.

## The capability (`asm/coding/expr_ops.py`; opt-in `RepairWorkflow(rich_edits=True)`)
- **The families:**
  - term: `e` → `e + 1`, `e - 1`;
  - drop_term: `a op b` → `a`, `b`;
  - op: every other arithmetic operator;
  - args: adjacent positional arguments swapped;
  - ret: a returned expression → a local name bound earlier.
- **They are faultloc Sites,** tried in phase 2 after DEV14/DEV15's edits on each line, in suspiciousness order, and
  combinable into pairs.
- **Test:** `tests/test_alpha8_cap4_expr_ops.py`.

## The harness (`benchmarks/cap4_quixbugs.py`)
- **The tests:** each program's own QuixBugs test file, rewritten as data.
  - json-driven: even-index cases visible, odd hidden;
  - function-driven: even-index test functions visible, odd hidden.
  - Each test gets a 3 s alarm, and everything runs through SafeTestRunner.
- **Inclusion:** the buggy version fails at least one visible test, and the correct version passes all.
- **Arms:** the repair workflow with 120 s, control against `rich_edits=True`.
- **Judging:** correct = passes every hidden test; wrong = passes the visible tests but not the hidden.

## Development (`results/cap4/development/quixbugs_seen.jsonl`; DEV36's 28 programs, 25 included)
| arm | correct | wrong | none |
|---|---|---|---|
| control | 3 (hanoi, bucketsort, next_permutation) | 2 (lis, find_in_sorted) | 20 |
| rich | 6 (+ gcd: args, pascal: term, get_factors: const + op pair) | 2 (same) | 17 |

- **Defects fixed during development:**
  - an `op` edit that changed operand grouping, found by the unit test;
  - a crash in the harness.

## Held-out (run only after this commit)
- **The QuixBugs programs DEV36 did not use:** breadth_first_search, depth_first_search, detect_cycle, flatten,
  kheapsort, minimum_spanning_tree, reverse_linked_list, shortest_path_length, shortest_path_lengths, shortest_paths,
  sqrt, topological_ordering.
- **Same commit of QuixBugs** (`results/dev36/environment.txt`). Nothing is dropped or re-run.

## Gate CAP4 (all three, over the included held-out programs)
- **R1:** rich correct ≥ control correct + 1.
- **R2:** rich wrong ≤ control wrong.
- **R3:** rich loses no program that control repairs correctly.

## Limitations, stated in advance
- **Only 12 programs.** The graph programs have 3-6 tests, so 1-3 visible: a thin oracle that invites overfitting.
- **Single small functions:** DEV34's real-project limits are not addressed.
