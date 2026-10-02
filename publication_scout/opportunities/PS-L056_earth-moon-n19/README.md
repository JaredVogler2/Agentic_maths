# PS-L056: Earth–Moon problem, order 19

**Question.** Is every biplanar graph on 19 vertices 9-colourable? Equivalently, is N10, the minimum order of a
10-chromatic biplanar graph, at least 20?

**Known.**
* Order ≤ 13: every biplanar graph is 9-colourable (SAT 2023).
* Order ≤ 18: the same is claimed by EpsilonPhoenix (unrefereed).
* α ≤ 2: biplanar graphs are 9-colourable at every order (Szeider, arXiv:2609.28102).

**Repository programme** (internal name P03; the material stays at its canonical paths):
* The order-19 case reduces to two leaves.
* t = 12 and t = 15 are closed by hand proofs (`PROOF_DRAFT`).
* **Leaf 16 has no counterexample** (F01, 2026-10-02; `VERIFIED_FINITE_RESULT`, conditional).
* **Leaf 11 (Q = K6 ∨ C5) is open.**

| path | content |
|---|---|
| `research/P03_SMALL_ORDER_NOTES.md` | the reduction and the leaf structure |
| `research/P03_LEAF16_ALPHA3_2026-10-02.md` | F01: write-up, and the plan for leaf 11 |
| `research/P03_LEAF16_REFEREE_2026-10-02.md` | the independent referee report on F01 |
| `results/P03/leaf16/`, `src/p03/leaf16/` | artifacts and code for F01 |
| `research/P03_N19_T12_T15_PROOF_DRAFT.md` | the t = 12 and t = 15 hand proofs |
