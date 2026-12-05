# 0.6.4 second attempt, development only (2026-12-05; the owner's "B")

Seen sets: lab, alarm, water and pigs, bases 100-119, both spreads. Arm `analogy` is the first attempt (cheapest
mapping); `analogy_b` chooses among the 5 cheapest mappings.

- **`pvalue_ranking/`** (by the guard's p-value): worse. Related mappings are right less often (alarm loose .89 → .63,
  lab tight .81 → .62), and related gains shrink.
- **`surprise_ranking/`** (by total surprise, `asm/analogy.py surprise`, the current code):
  - better on 6 of 8 sets (correct .52 → .58-.98; related tv gains rise, pigs and water loose now positive);
  - lab loose, the criterion G64 missed, is unchanged (+.0028, lower bound −.0007);
  - foreign cost on alarm loose −.0138 [lower −.022], beyond G64's −.02 margin.
- **No held-out data was generated.** Stopped for the owner's decision.
