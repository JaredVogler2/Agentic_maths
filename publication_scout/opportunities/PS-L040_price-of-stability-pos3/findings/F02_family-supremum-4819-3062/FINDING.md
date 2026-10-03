# F02 Affine one-parameter family with PoS = 4819/3062 - (8919/1531) delta on (0, 1e-4], so PoS(3) >= 4819/3062 as a supremum

Opportunity: PS-L040 · Date found: 2026-09-27 (imported 2026-10-03) · Label: `CANDIDATE_CONSTRUCTION` · Track(s): P

## Claim
Costs c(δ) = x0 + δ·x1 on the F01 graph (table in `../../work/PS-A03_pos3/README.md` §3) give, for every
δ in (0, 10^-4], a unique-best NE N with cost(N) = 4819/3062 − (8919/1531)δ and cost(OPT) = 1. Hence PoS(3) ≥
4819/3062 ≈ 1.5738080 (supremum, not attained; at δ = 0 ties create cheaper equilibria).

## Evidence
`code/exact_family.py results/families/k5_p3k2_best_spec.json`: every condition is affine in δ and checked in exact
rationals at δ → 0+ and δ = 10^-4 with a common witness (56 cheaper profiles each destabilised by one fixed strictly
improving deviation). Re-run 2026-10-03: "exact verification on (0, 1/10000]: True"; regenerated family and δ = 10^-6,
10^-8 files byte-identical to the committed ones (`../../verification/rerun_20261003/`exact_family_compare.out).

## Verification
One exact implementation of the parametric argument; four members certified by 3–4 checkers (F01).

## Novelty
Deep-dive audit 2026-09-27 (`../../work/source_deep_dive_PS-L040.md` §2): DFKM TCS 2015 read in full (states the k = 3 value is unknown; best lower bound 1769/1126); 24 distinct citers of DFKM / Bilò–Bove screened at title level; exact-number search for 1769/1126 found only DFKM. Openness for 'any lower bound above 1769/1126' recorded as OPEN_CONFIRMED_AS_OF_20260927 with residual risk: Bilò–Bove 2011 and Lee–Ligett EC 2013 full texts unread, ETH theses unsearched. Not re-audited for this specific value; one web search on 2026-10-03 (snippet level) found nothing newer than DFKM.
Novelty class (§10): new result (small).

## Caveats and open questions
The affine-in-δ argument should be re-derived by a second implementation or by hand before it is cited.

## Provenance
Produced 2026-09-27 by the earlier program's PS-A03 agent and orchestrator on branch `origin/claude/relaxed-euler-glw42o` (head `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; PS-A03 files last changed in `6be6ad4d`, pilots `410ce1d5`). Never merged to `main`; imported here 2026-10-03 (bootstrap step 4); see `../../work/README.md`. Provenance class: AI-core. Disclosure status: private.

## Promotion
Not promoted.
