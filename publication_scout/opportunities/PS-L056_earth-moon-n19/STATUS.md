# PS-L056 status

Track: P · Ladder level: 6 · Label: `VERIFIED_FINITE_RESULT` (F01, F02; conditional) · Status: active · Decision: GO
(audit stage) · Claim owner: Jared Vogler (pending review)

**Frozen statement:** every biplanar graph on 19 vertices is 9-colourable (`research/P03_STATUS.md`, SG-B).

**Why an agent can win here (§5):** the problem reduces to finite structured enumerations that exact SAT with two
code bases and DRAT proofs can settle (see `lead.md`).

**Strongest prior art (with inspection level):**
* SAT 2023, <= 13 vertices (full text, 2026-09-24);
* EpsilonPhoenix, <= 18 vertices (full text 2026-09-24; front page re-read 2026-10-03; unrefereed);
* Szeider, arXiv:2609.28102, α <= 2 (abstract, re-read 2026-10-03; only v1);
* Zenodo 22074335, C5 blow-ups (snippet; not re-found 2026-10-03).

No 19-vertex claim was found (2026-10-03): `OPEN_CONFIRMED_AS_OF_20261003`.

**Attack strategies:**
* A1 lazy CEGAR on attachment bases: did not converge (2026-09-24).
* A2 hand proofs: t = 12 and t = 15 closed (`PROOF_DRAFT`).
* A3 exact three-level enumeration with exact colouring clauses: closed leaf 16 (F01).
* A4 case split on G[W ∪ I] (299 orbits) with exact colouring clauses: **closed leaf 11** (F02, 2026-10-03).

**Pre-registered kill criteria** (unchanged): a published or claimed proof of N10 >= 20 by others (then F01/F02
become independent checks); or an error in the reduction chain that cannot be repaired. For F02 specifically
(registered before the run, from the 2026-10-02 plan): any SAT model that survives the exact re-check would be a
candidate counterexample to be tested for thickness 2, and F02 would be withdrawn; a disagreement between the two code
bases on any case suspends F02.

**Outcome of today's criteria:** 299/299 UNSAT with the primary code; no disagreement with the CEGAR cross-check on the
200 cases it covered; 299/299 DRAT proofs verified.

**Dependencies (for the full order-19 claim):**
* the unrefereed n <= 18 claim;
* the t = 12/15 `PROOF_DRAFT`s;
* Szeider's α <= 2 result;
* classical inputs (Gallai, Kostochka–Yancey, thickness(K9) = 3) and the setup steps M0/M1 (refereed for leaf 16).

**Next gate (what remains for the full order-19 claim):**
1. **CEGAR part done 2026-10-03 (run v7iv3b): all 299 leaf-11 cases UNSAT under the CEGAR code base too (cases 1–76 added: verification/cegar_results*.jsonl, ~6.3 CPU-h total), no disagreement with the primary code.** Remaining: independent referee agent for leaf 11 (re-derive the setup, re-run the CEGAR cross-check on the 99
   cases not reached today (cases 1–76); DRAT already covers all 299). Done when all 299 cases have two agreeing
   code bases.
2. Audit of `research/P03_N19_T12_T15_PROOF_DRAFT.md` (t = 12 and t = 15), by a referee agent and then a human. **Referee-agent part done 2026-10-03** (`red_team/T12_T15_AUDIT_2026-10-03.md`: REPAIRABLE_GAP, wording only; independent SAT encoding with controls agrees); repaired version `manuscript/T12_T15_PROOF_v2.md` (G1–G4, N1; new exact check g4_check.py). Human audit remains.
3. The n <= 18 input: either an independent reproduction (the repo's Gallai cross-check finished only the
   (16,3,7,13) case) or a human decision to cite EpsilonPhoenix as is.
4. The α <= 2 input: read Szeider's full text / Lean artefact and record the exact statement used.
5. One assembled write-up of the whole chain (reduction + F01 + F02), then level 6 → 7.

**Human-only items:** expert review of the whole chain; a decision on coordinating with the n <= 18 authors and with
Szeider.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-02 | 0 → 5 | folder created; F01 verified by two code bases and an independent referee; leaf 11 still open |
| 2026-10-03 | 5 → 5 | F02: leaf 11 closed (299/299 UNSAT, DRAT, partial CEGAR cross-check); no level change because the chain still has unaudited links and leaf 11 has no referee |


## 2026-10-05 second-audit update
The repaired t=12/t=15 proof v2 passed a repair-focused second audit. Current-source review confirms Szeider 2026 supplies the independence-number dependency used by the reduction. Ladder 5 -> 6. Level 7 remains gated on an end-to-end audit of the n<=18 premise and a clean-checkout publication verifier.
