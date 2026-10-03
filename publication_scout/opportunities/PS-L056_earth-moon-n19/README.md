# PS-L056: Earth–Moon problem, order 19

**Status:** active · **Track(s):** P · **Ladder level:** 5 · **Label:** `VERIFIED_FINITE_RESULT` (F01, F02;
conditional) · **Portfolio role:** secondary

## The question
Is every biplanar graph on 19 vertices 9-colourable? Equivalently, is N10, the minimum order of a 10-chromatic
biplanar graph, at least 20?

## Why it matters
It pushes the small-order frontier of the Earth–Moon problem one step past the n <= 18 claim, and contains Gethner and
Sulanke's 2009 question (19 vertices, α = 2), which Szeider answered in September 2026.

## Why an agent can win here (§5)
Hand reductions cut the question into finite leaves with fixed small bases; exact exhaustive SAT with two code bases
and DRAT proofs closes them (see `lead.md`).

## Where things stand
* Known: order <= 13 (SAT 2023); order <= 18 claimed (EpsilonPhoenix, unrefereed); α <= 2 at every order (Szeider,
  arXiv:2609.28102).
* Repository programme (internal name P03; the material stays at its canonical paths). The α >= 3 branch at order 19
  reduces to t = |Q| in {11, 12, 15, 16}:
  * t = 12 and t = 15: hand proofs (`PROOF_DRAFT`, audit pending);
  * **leaf 16: no counterexample** (F01, 2026-10-02, `VERIFIED_FINITE_RESULT`, conditional, refereed by an agent);
  * **leaf 11 (Q = K6 ∨ C5): no counterexample** (F02, 2026-10-03, `VERIFIED_FINITE_RESULT`, conditional; 299/299
    cases UNSAT, cross-checked as recorded in F02).
* So every finite leaf is closed. **N10 >= 20 is not yet claimed**: it still rests on the unrefereed n <= 18 claim,
  the t = 12/15 `PROOF_DRAFT`s, Szeider's α <= 2 result and the classical inputs; and leaf 11 has no referee yet.

## Findings
| finding | label | one-line claim |
|---|---|---|
| [F01](findings/F01_leaf16-no-counterexample/FINDING.md) | `VERIFIED_FINITE_RESULT` (conditional) | leaf 16 has no counterexample |
| [F02](findings/F02_leaf11-no-counterexample/FINDING.md) | `VERIFIED_FINITE_RESULT` (conditional) | no 19-vertex K9-free graph with δ >= 9, e <= 102, containing K6 ∨ C5 plus a disjoint independent triple, is 10-chromatic; hence leaf 11 is empty |

## Next gate
See `STATUS.md`: referee of leaf 11 and completion of its CEGAR cross-check; audit of the t = 12/15 drafts; one
assembled write-up of the whole order-19 chain.

## Existing material elsewhere in the repositories
| path | content |
|---|---|
| `research/P03_SMALL_ORDER_NOTES.md` | the reduction and the leaf structure |
| `research/P03_LEAF16_ALPHA3_2026-10-02.md` | F01: write-up, and the plan for leaf 11 |
| `research/P03_LEAF16_REFEREE_2026-10-02.md` | the independent referee report on F01 |
| `results/P03/leaf16/`, `src/p03/leaf16/` | artifacts and code for F01 |
| `src/p03/leaf11/leaf11_sms.py` | the 2026-10-02 SMS attempt on leaf 11 (did not finish) |
| `research/P03_N19_T12_T15_PROOF_DRAFT.md` | the t = 12 and t = 15 hand proofs |
| this folder: `work/A4_leaf11_exact/`, `verification/` | code, raw output and checkers for F02 |
