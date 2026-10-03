# PS-L047 Rigorous bounds on the cubic-lattice dimer constant λ_3

**Status:** parked · **Track(s):** P · **Ladder level:** 2 · **Label:** `REPRODUCED_BASELINE` · **Portfolio role:** none

## The question
Improve the rigorous bounds 0.441075 ≤ λ_3 ≤ 0.452130 on the per-site entropy of perfect matchings of Z^3
(lower: Csikvári 2016 as reported by He; upper: He 2026, arXiv:2607.28810). A certified lower bound above 0.44715, or
an upper bound below 0.44988, would decide between the conflicting tensor-network estimates (Otsuka–Akutsu 2022;
Vanderstraeten–Vanhecke–Verstraete 2018).

## Why it matters
λ_3 is the basic constant of the 3D dimer model. Its lower bound has moved by only 0.001 since 1983, and the
numerical literature disagrees in the third decimal.

## Why an agent can win here (§5)
It mostly cannot, by the route the lead proposed. Friedland–Peled transfer-matrix lower bounds are capped near
0.38–0.43 at any feasible cross-section (F02, F03). The remaining route uses Csikvári's monotone gap function. It is
the record holder's own method, and an unverified GPT-assisted improvement to 0.442851 has already been announced
(He 2026, footnote 1).

## Where things stand
* Baseline: Friedland–Peled 2005 Table 4 and their Theorem 6.6 bounds reproduced with certified intervals and an
  independent checker (F01).
* Best certified FP lower bound: 0.3808176864 (F02). This is a negative result: it is 0.06 below the known bound.
* Feasibility: reaching 0.441075 would need cross-sections of about 7×7 or more, at least 2^49 states (F03).
* Decision: **PARK** (the A1 transfer-matrix lower-bound route is **KILLED**). See `deep_dive.md` §5.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `REPRODUCED_BASELINE` | FP 2005 Table 4 (12 values, incl. Lundow's (6,4)) and the bounds 0.3794013885 / 0.4575469308 reproduced, certified |
| F02 | `VERIFIED_FINITE_RESULT` | best FP Thm 6.6 lower bound with tori ≤ 28 sites: λ_3 ≥ 0.3808176864 (negative) |
| F03 | `OBSERVED_PATTERN` | heuristic: slab thickness 7–9 (≥ 2^49 states) needed to reach 0.441075 |

## Next gate
Parked. Unpark if, by 2027-04, Csikvári and He have published no certified improvement. The next step would then be
an A2 pilot: certified lower bounds on the monomer-dimer pressure at a grid of activities, giving a certified lower
bound on λ_3(p) and hence g(p). Done when g(p) > 0.001 is certified at some p.

## Existing material elsewhere in the repositories
None.
