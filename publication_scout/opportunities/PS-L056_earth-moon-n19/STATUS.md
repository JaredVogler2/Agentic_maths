# PS-L056 status

Track: P · Ladder level: 5 · Label: `VERIFIED_FINITE_RESULT` (F01; conditional) · Status: active · Claim owner: Jared
Vogler (pending review)

**Frozen statement:** every biplanar graph on 19 vertices is 9-colourable (`research/P03_STATUS.md`, SG-B).

**Why an agent can win here (§5):** the problem reduces to finite structured enumerations. These are cheap to verify
exactly with two code bases (SMS and nauty), and exact colouring clauses let SAT handle them.

**Strongest prior art (with inspection level):**
* SAT 2023, ≤ 13 vertices (full text);
* EpsilonPhoenix, ≤ 18 vertices (full text, unrefereed);
* Szeider, arXiv:2609.28102, α ≤ 2 (abstract only);
* Zenodo 22074335, C5 blow-ups (snippet).

No 19-vertex claim was found (2026-10-02).

**Attack strategies:**
* A1 lazy CEGAR on attachment bases: did not converge (2026-09-24).
* A2 hand proofs: t = 12 and t = 15 closed.
* A3 exact three-level enumeration with exact colouring clauses: **closed leaf 16** (F01).
* A4, planned: the same method for leaf 11.

**Kill criteria:** a published or claimed proof of N10 ≥ 20 by others (then F01 becomes an independent check), or an
error in the reduction chain that cannot be repaired.

**Dependencies:**
* the unrefereed n ≤ 18 claim;
* the t = 12/15 `PROOF_DRAFT`s;
* Szeider's α ≤ 2 result.

**Next gate:** leaf 11.

**Human-only items:** expert review of the whole chain; a decision on coordinating with the n ≤ 18 authors.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-02 | 0 → 5 | folder created; F01 verified by two code bases and an independent referee; leaf 11 still open |
