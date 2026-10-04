# PS-L071 pre-submission review packet

## Question for reviewer
Does the exact certificate establish an admissible K4 Kuramoto/lossless-power-flow instance with 20 distinct real isolated equilibria, and is the paper's claim scoped correctly relative to the historical Baillieul–Byrnes question and the later zero-injection literature?

## Primary theorem under review
There exists a K4 instance with strictly positive couplings and nonzero injections attaining all 20 real equilibria allowed by the generic complex bound.

## What to inspect
1. SHORT_NOTE_DRAFT.md for theorem wording and scope.
2. verification/SPEC.md for the mathematical object and certificate contract.
3. verification/minimal_checker.py for definition-level exact verification.
4. F05 certificate and F09 standard-library recheck.
5. red_team/STATEMENT_FIDELITY_2026-10-03.md.
6. CI run 37165915448 and verification/verify_publication.sh.

## Known caveats
- P=0 is not solved at 20; do not conflate the two questions.
- Level 8 is intentionally withheld pending human primary-source bibliography.
- The integer-family asymptotic mechanism is not necessary for the finite theorem and should be omitted or weakened if its proof is not closed.

## Requested verdict
SURVIVES / SURVIVES_WITH_FIXES / MAJOR_FLAW, with separate assessments of mathematical validity, statement fidelity, novelty/priority, and exposition.
