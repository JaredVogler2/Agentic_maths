# PS-L045 Rigorous upper bound on the SAW connective constant of Z^3

**Status:** active · **Track(s):** P · **Ladder level:** 3 · **Label:** `CANDIDATE_CONSTRUCTION` · **Portfolio role:** secondary

## The question
Lower the rigorous upper bound mu(Z^3) <= 4.7387 (Pönitz–Tittmann 2000; quoted as 4.73871 in 2025) for the
connective constant of nearest-neighbour self-avoiding walks on the simple cubic lattice (estimate 4.68404), with an
exactly checkable certificate.

## Why it matters
A 26-year-old entry in the standard table of rigorous SAW bounds; certified constants are reusable by anyone.
Modest significance (third decimal).

## Why an agent can win here (§5)
The Pönitz–Tittmann automaton is pure engineering; 2026 hardware reaches loop length 16 in two minutes, and exact
Collatz–Wielandt certificates make the bound checkable without trusting floating point.

## Where things stand
- F03 (`CANDIDATE_CONSTRUCTION`, level 3): mu(Z^3) <= 79388253/2^24 = 4.7319086194 (memory 16, 12,994,574 states),
  exact certificate checked on every row, negative controls rejected; automaton counts match OEIS A001412 to n = 16.
- F02: PT Table 2 reproduced exactly. F04: PT's 9-digit 2D value 2.679192495 is below the certified mu(2,22).
- Prior art: PT 2000 (full text), Couronné 2022 Z^2 (full text), Kim–Pinna 2025 (full text, relevant parts).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `OPEN_CONFIRMED_AS_OF_20261003` | no Z^3 bound below 4.7387 found |
| F02 | `REPRODUCED_BASELINE` | PT Table 2 reproduced; 4.7386307 <= mu(3,14) <= 4.7386308 |
| F03 | `CANDIDATE_CONSTRUCTION` | mu(Z^3) <= 4.7319086194 (certified, memory 16) |
| F04 | `CANDIDATE_COUNTEREXAMPLE` | 2.679192495 (PT abstract) < mu(2,22) >= 2.6791925998 |
| F05 | `INFEASIBLE_WITH_CURRENT_RESOURCES` | memory 18 in Z^3 needs about 2e8 states |

## Next gate
Red team and an algorithm-level independent re-derivation of F03; read Madras–Slade and Guttmann (2009) for a missed
bound; then k = 18 or Couronné-type simplifications.
