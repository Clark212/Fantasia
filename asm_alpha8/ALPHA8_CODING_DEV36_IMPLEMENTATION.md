# DEV36: causal repair with an overfit filter, on an external bug set (QuixBugs) (2026-12-01)

**Gate G36 not passed (2 of 5).** On 24 QuixBugs programs, written by others and never used by this project, ASM repairs
very little whichever arm runs:
- the repair workflow: 2 correct, 2 wrong;
- DEV35's causal repair: 2 correct, 2 wrong;
- with DEV36's filter: 1 correct, 2 wrong.

The filter removed one guard that happened to pass the hidden cases, and causal repair adds nothing over the workflow.

## Objective
- **Item 3 of the owner's "1 to 4 in one go":** code repair beyond DEV35's limits, judged on an external bug set.

## Investigation
- **DEV35's seen-bug records:** of 57 causal edits that passed a bug's tests and the project's suite, only one was
  correct, a constant move.
- **The wrong 56:** 29 synthesised guards (all fitting the tests' own data), 14 swaps, 7 flips and 6 constant moves.

## Implementation (pre-registration `benchmarks/preregistration/dev36_quixbugs_study.md`, commit d23aef5)
- **`asm/coding/causal.py` `filtered` / `edit_kind`** (opt-in; nothing calls it by default): drop synthesised guards,
  then try constants, flips and swaps in that order.
- **`benchmarks/dev36_quixbugs.py`:**
  - 28 QuixBugs programs; even-index test cases visible, odd-index hidden;
  - every run through `SafeTestRunner`, 3 s per case;
  - arms control (the repair workflow, 120 s), causal (DEV35), filtered (DEV36), combined.
- **Data:** QuixBugs at the commit in `benchmarks/results/dev36/environment.txt`.

## Results (`benchmarks/results/dev36/`; 28 programs, 24 included)
- **Excluded by the pre-registered rule:** knapsack, quicksort, levenshtein and hanoi. Either the correct version fails
  some cases under this harness, or the buggy one passes every visible case.

| arm | correct | wrong (passes visible, fails hidden) | no patch |
|---|---|---|---|
| control | 2 (bucketsort, next_permutation) | 2 (lis, find_in_sorted) | 20 |
| causal (DEV35) | 2 (next_permutation, is_valid_parenthesization) | 2 (lis, find_in_sorted) | 20 |
| filtered (DEV36) | 1 (next_permutation) | 2 | 21 |
| combined | 2 | 2 | 20 |

| criterion | value | pass |
|---|---|---|
| A1 filtered correct ≥ causal | 1 vs 2 | no |
| A2 filtered wrong ≤ causal | 2 vs 2 | yes |
| A3 filtered wrong share ≤ .5 | 2 of 3 | no |
| B1 combined correct ≥ control + 2 | 2 vs 2 | no |
| B2 combined wrong ≤ control + 1 | 2 vs 2 | yes |

## What it says
- **The filter removed the only guard that passed the hidden cases** (is_valid_parenthesization:
  `paren == '('` guarded with `parens == '(('`).
  - Read against the correct program, which returns whether the depth is 0, that guard is still keyed to the test data.
  - The hidden cases did not expose it. So the filter's judgement looks right, but under the pre-registered measure it
    is a loss.
- **The wrong patches are not guards.** lis and find_in_sorted are variable swaps (`val -> i`, `mid -> end`) that pass
  half of the cases. The filter does not touch swaps.
- **Little is repaired.** 20 of 24 programs get no plausible patch from any arm.
  - Most QuixBugs bugs need an edit that neither the workflow nor single-site interventions make: a wrong operator in
    an expression, a missing term, a wrong return.
  - This is the same limit DEV34 and DEV35 found on real projects.

## Regressions and limitations
- **No default changed.**
- **Load during the run:** EXT3's munin battery ran at the same time. The workflow's 120 s budget may have been
  shortened by the load, which could cost the control arm repairs.
- **Small programs, small counts.** The hidden cases come from the same test family, so they measure overfitting only
  partly, as is_valid_parenthesization shows.

## Next step
Repair needs a richer edit space (operators inside expressions, missing terms) judged against more than the given
tests. Filtering the existing edits does not change how little is repaired.
