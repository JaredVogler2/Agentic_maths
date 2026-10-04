# F04 Exactly three simple 4-polytopes with 10 facets reach stable-set bound 30

Opportunity: PS-L037 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Among the 162,004 combinatorial types of simple 4-polytopes with 10 facets (duals of S3's simplicial polytopes), the
stable-set bound (S2 Thm 3) is 30 for exactly 3 types (Firsching/Lutz indices i190611, i202437, i242395, all with 35
vertices, i.e. dual-neighborly); i242395 is combinatorially C4(10)^Δ (incidence-graph isomorphism), the other two are
not. Distribution for >= 32 vertices in `work/A2_stable_set_4x6/ssb_10facets_summary.out`.
Open: do i190611 / i202437 support a 4 x 6 game with 29 Nash equilibria (analogue of S1 §4.1's three 4 x 4 types)?
That needs a 6-polytope Q and a labelling, e.g. Q = C6(10)^Δ or neighborly-dual 6-polytopes (Firsching:
neighborly10_6inscribed.txt), and a 10!-labelling search.

## Evidence
`work/A2_stable_set_4x6/ssb_10facets_per_polytope.txt`, `which_is_cyclic.py/.out`.

## Verification
CP-SAT optimum and SAT (K=15 SAT, K=16 UNSAT) agree for these 3 types. Scope correction (red team 2026-10-04): the
discovery only solved types with >= 32 facets, so types with 30 or 31 facets (which could have bound 30) were not
covered; the red team's solver-free check over all 162,004 types (incl. the 56,104 with 30-31 facets) finds exactly
these 3, and confirms i242395 = C4(10) by canonical form (`red_team/cyclic_check.out`). Correlated (same model family).

## Novelty
Not found in S1. Novelty class: new result (minor, a classification detail).

## Caveats and open questions
Data indices refer to Firsching's file numbering (Lutz enumeration).

## Provenance
claude/jolly-faraday-ydip6g, 2026-10-04. Private.

## Promotion
Not promoted.
