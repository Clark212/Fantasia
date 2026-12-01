# DEV36 pre-registration: causal repair with an overfit filter, on an external bug set (QuixBugs)

Written and committed to git before any repair arm was run on a QuixBugs program.
- **Item 3 of the owner's "1 to 4 in one go" (2026-12-01):** code repair beyond DEV35's limits.
- **What was read of QuixBugs so far:** only its test files' format, to choose the inclusion rule. No program was run.

## DEV35's limitation (its seen-bug records, `results/dev35/development/`)
- **57 causal edits passed a bug's tests and the project's suite.** Exactly one was correct, a constant move.
- **The other 56 were wrong:**
  - 29 synthesised guards, keyed to the tests' own data;
  - 14 variable swaps;
  - 7 condition flips;
  - 6 constant moves.

## The change (`asm/coding/causal.py` `filtered`, opt-in; nothing calls it by default)
- **Guards dropped:** synthesised guards are removed.
- **Order of the rest:** constant moves, then flips and complements, then swaps.
- **On DEV35's seen bugs** this removes 29 of the 56 wrong plausible edits and keeps the correct one.

## The data (external)
- **QuixBugs** (Lin et al. 2017; github.com/jkoppel/QuixBugs): small programs, each with a one-line bug, a correct
  version and test cases, all by its authors. ASM's developers never used it before.
- **Inclusion (fixed now):**
  - the 28 programs whose test is `assert NAME(*input_data) == expected` over json test cases;
  - the buggy version must fail at least one visible case, and the correct version must pass every case.
- **The split:** even-index cases are visible (all any arm sees); odd-index cases are hidden (correctness).
- **The runner:** programs and tests run only through `SafeTestRunner`, 3 s per case.

## Arms (`benchmarks/dev36_quixbugs.py`)
- **control:** ASM's repair workflow, 120 s.
- **causal:** DEV35: the first causal edit, in its order, that passes every visible case.
- **filtered:** DEV36: the same, after `filtered`.
- **combined:** control's patch when it has one, else filtered's.
- **Outcomes:** a patch is correct if it also passes every hidden case, wrong if it passes the visible cases only.

## Gate G36 (all five)
- **A, the filter** (filtered against causal):
  - A1: no fewer correct;
  - A2: no more wrong;
  - A3: at most half of its plausible patches wrong, with at least one plausible patch.
- **B, causal repair adds to the workflow** (combined against control):
  - B1: at least 2 more correct;
  - B2: at most 1 more wrong.

## Reported whatever the outcome
Every program and every arm, the edits' kinds, and the time taken.

## Limitations, stated in advance
- **Small programs with one-line bugs:** easier than real projects (DEV29-DEV35).
- **28 programs** give small counts.
- **Hidden cases are the same test family,** so overfitting is measured only against them.
- **The filter was derived from DEV35's seen bugs, not tuned on QuixBugs.**
