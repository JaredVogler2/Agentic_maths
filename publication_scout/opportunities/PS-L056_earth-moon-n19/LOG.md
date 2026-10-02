# PS-L056 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-02 (claude/admiring-einstein-q6xsvj; folder created)
- **Did:** attacked P03 leaf 16.
  - A five-line lemma gives α(J) ≤ 3.
  - Exact pipeline: 1,522 α = 2 bases (geng); 500,000 12-vertex cores (SMS, and separately geng + C over
    5.4 × 10^9 graphs); 42 α = 3 bases; exact attachment of the last triple.
  - Independent referee agent.
- **Found:**
  - F01: leaf 16 has no counterexample (0 extensions of 1,564 bases).
  - Sensitivity: without K9-freeness, every α = 3 base extends.
- **Negative results:**
  - Plain SMS on 18 vertices, the packing case split and the direct α = 3 SMS all stalled.
  - Leaf-11 SMS (fixed K6 ∨ C5, strong counting constraints) gave no answer after 5 h.
- **Commits:** cd1aaa9 … (branch `claude/admiring-einstein-q6xsvj`).
- **Next:** leaf 11 by exact colouring clauses over fixed G[W ∪ I] (plan in `research/P03_LEAF16_ALPHA3_2026-10-02.md`).
