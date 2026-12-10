# 0.6.7 Planning Reliability & Generalization: data provenance (2026-12-10)

**The owner's choices (2026-12-10):**
- the planning loss of 0.6.6 is folded into 0.6.7;
- the external data come from a new source, bnRep;
- the gate covers both settings: the goal known before the experiments, and the goal revealed at the end.

The proposal: `asm_alpha8/STAGE6_PLANNING_RELIABILITY_0_6_7_PROPOSAL.md`.

## bnRep (the external source)
- **The package:** bnRep 0.0.6 from CRAN (`https://cran.r-project.org/src/contrib/bnRep_0.0.6.tar.gz`, MIT licence),
  "A Repository of Bayesian Networks from the Academic Literature". It holds 225 networks as R `bn.fit` objects.
- **Handling:** the download is untrusted data, unpacked in its own directory outside the repository.
  - `tools/bnrep_to_bif.py` converts the discrete networks to BIF. It runs with `python -I` in a separate
    environment holding the `rdata` reader (pure Python; not a project dependency).
  - 142 networks were converted. 83 were skipped (a non-discrete node, or not a network).
- **Check:** bnRep's asia matches bnlearn's asia table for table, by named states.
- **Hashes:** `bnrep_sha256.txt` (the tarball and the five selected networks).

## The selection, fixed before any development (structure only)
- **The scan:** `tools/bnrep_scan.py` gives `bnrep_scan.json`: per network, the usable variables and the distinct
  worlds of 40 at MAX_STATES 4 and 6. 105 networks yield worlds. Nothing was learned or scored on them.
- **The draw:** `tools/bnrep_select.py` gives `bnrep_selection.json`.
  - Eligible networks: multi-level worlds at MAX_STATES 4, at least 30 distinct worlds of 40, and no name shared with
    a bnlearn network.
  - Families form one group.
  - Two groups are drawn as held-out with the seed string `0.6.7:bnrep-selection`.
- **Held-out:** bankruptcy and onlinerisk. They must not be run before the pre-registration is committed.
- **Development:** adhd, nanomaterials1 and nanomaterials2, plus lab worlds and networks used before.

## G67b (the owner's "b", 2026-12-10): a fresh external network
The five networks the first rule allowed are all used. `bnrep_selection_b.json` comes from `tools/bnrep_select.py
bnrep_scan.json --any-levels --exclude=adhd,bankruptcy,nanomaterials1,nanomaterials2,onlinerisk --held=1
--seed=0.6.7b:bnrep-selection`. Only the multi-level condition is dropped; the rest of the rule is the same. Without
the new options the script reproduces `bnrep_selection.json`.
- **Held-out:** lithium (binary; 30 distinct worlds of 40). It must not be run before G67b's pre-registration is
  committed.
- **Development:** the other nine; inverters is used.
