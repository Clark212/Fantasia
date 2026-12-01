# EXT2: held-out network chosen before any development (2026-12-01)

- **Held-out network for EXT2:** `link` (bnlearn repository, https://www.bnlearn.com/bnrepository/link/link.bif.gz;
  SHA-256 in `networks_sha256.txt`).
  - Chosen from structure counts only: link is the only unseen network with enough binary variables that have binary
    ancestors (382; 151 usable as a world's seed node).
  - No world has been cut from it, and no battery has run on it.
- **Development networks (seen):** win95pts and andes (EXT1).
- **Why fixed now:** the next step develops fixes for what EXT1 exposed. Fixing the held-out network first rules out
  choosing it after the fixes are known.
