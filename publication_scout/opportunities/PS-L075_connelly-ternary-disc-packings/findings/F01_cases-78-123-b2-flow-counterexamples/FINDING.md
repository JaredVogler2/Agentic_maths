# F01 Cases 78 and 123: binary packings from the b2 flows are denser than every triangulated packing

Opportunity: PS-L075 · Date found: 2026-10-03 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` (was `CANDIDATE_COUNTEREXAMPLE`; raised after red team 2026-10-03) · Track(s): P

## Claim
Case numbering of Fernique-Hashemi-Sizova 2021 (as in the authors' `cases.csv`, commit 9c0e7249).

* **Case 78**: r ≈ 0.7295935146 (root of 9r^4-180r^3+174r^2-36r+1), s ≈ 0.5450691269 (root of
  9s^4-108s^3+390s^2-492s+169). A periodic packing by discs of radius 1 and s (3 + 3 discs per cell; the
  r9<->r2 flow of Fernique 2022 evaluated at ratio s) has density ≥ 0.9115878300. Every triangulated packing by
  discs of radii {1, r, s} has density ≤ 0.9109483070. The ternary triangulated packing of the case has density
  0.9099307703 (the authors' value 0.909931).
* **Case 123**: r ≈ 0.7330462271, s ≈ 0.5454801092 (degree-11 minimal polynomials in cases.csv). A periodic packing by
  discs of radius 1 and s (3 + 3 per cell; the r2<->1 flow at ratio s) has density ≥ 0.9113578433. Every
  triangulated packing by {1, r, s} has density ≤ 0.9094548637, which is the density of the case's ternary
  triangulated packing (0.909455).

If this holds, Connelly's conjecture (S1, Conjecture 3: "If a finite set of discs allows a triangulated saturated
packing, then the density of packings by these discs is maximized on a triangulated packing") fails for these two
triplets too. Both cases are listed as open in Pchelina's thesis (78 among the 18 "two coronas" cases,
123 among the 50 "empty polyhedra" cases, Sec. 5.1) and are not among the 45 counterexamples of S3/S4.

Status: computer-certified (exact rationals + ball arithmetic), by agent-written code only.

## Evidence
* Construction: `work/A2_b2_flow_certificates/construct.py` (flows ported in `work/A1_binary_flow_competitors/binflows.py`).
  The packing is dilated by a factor 1 + 1e-9 so that every gap is strictly positive, then rounded to rationals
  with denominator 10^40. Certificates: `work/A2_b2_flow_certificates/certificates/case78_r9-r2.json`,
  `case123_r2-1.json` (hashes in `verification/manifest.sha256`).
* Non-overlap and density: `verification/verify_packing.py`: s pinned by an exact Sturm root count; every
  pair/translate in a provably sufficient range checked in exact rational arithmetic with radius s_upper ≥ s
  (750 checks per certificate); density lower bound π(3 + 3 s_lower^2)/|det|.
* Bound on all triangulated packings: `verification/corona_enum.py` + `verification/check_claim.py`. All cyclic
  neighbour words of an r-disc (≤ 8 neighbours, 9.8k words) and an s-disc (≤ 7 neighbours, 3.3k words) are tested in
  arb ball arithmetic. Only the csv coronas and the hexagonal coronas rrrrrr, ssssss can close. So the triangles
  containing r or s come in a fixed "bundle" (case 78: per s-disc 11s:1, 1rs:2, rss:1, 1rr:1, rrr:1/3; case 123:
  1rs:2, rrs:3, 11r:2, 1rr:1), and every other triangle (111, rrr, sss) has density π/√12. The density of any
  triangulated packing is therefore at most max(bundle density, π/√12).
* Output: `verification/check_claim_output.txt` ("checked 2 claims, 2 hold").

## Why the authors' search missed them (diagnosis)
The counterexample search in the authors' repository (`c/search_for_denser_bin.sage`, functions `base_area` /
`almost_compact_density_r_smaller` for "b2") evaluates the undeformed b2 packing at density 0.59989, whereas the
true b2 density is 0.91163. (numerical port: `work/A2_b2_flow_certificates/authors_b2_formula_check.py`; for case 78 it gives 0.5998, for case 123 0.7087). Any b2-based
deformation was therefore never competitive, and App. 3.B of the thesis lists no counterexample "derived from b2".
Cases 78 and 123 are the two open cases whose ratio 1:s is closest to r2 ≈ 0.5451510 (|s - r2| ≈ 8e-5 and 3.3e-4).
This diagnosis is our reading of their code. The authors may have checked b2 by some other means that is not in the repository.

## Verification
* Two independent implementations: `verify_packing.py` (Fraction + Sturm + python-flint arb, Gram-matrix translate
  bound, tangent-triangle area √(abc(a+b+c))) and `verify_packing_iv.py` (mpmath interval arithmetic, brute-force
  translate box |k|,|l| ≤ 8, 10,398 checks, Heron areas). They agree.
* Positive control: the published counterexample of case 73 (b7->b8 flow; S3 Fig. 3.16: δ'73 ≥ 0.924545 > 0.920565)
  is rebuilt (`control_case73_r8-r7.json`) and accepted with δ ≥ 0.9245447.
* Negative controls (`verification/negative_controls.py`): 12 mutated certificates (lattice shrunk by 1e-6, a disc
  moved by 1e-3, a small disc relabelled as a unit disc, an empty disc list, a wrong s bracket, a 2% dilation that
  stays a packing but is less dense). All 12 are rejected, and the dilated ones are reported as NOT_DENSER.
* Caveat: every check was written and run by one AI agent in one session. This is correlated evidence. No human has
  reviewed it.

## Red team (2026-10-03): SURVIVES
Separate agent (same model family, so correlated evidence), report `red_team/REDTEAM_2026-10-03.md`, code
`red_team/replication/` (no discovery code imported):
* exact re-verification of both certificates (sympy root isolation of s from the authors' csv, Gauss-reduced translate
  range, Fractions): density >= 0.9115878300 / 0.9113578433; 28/28 mutated certificates rejected; undilated
  packings have exact contacts (gap -1e-40);
* triangulated bound re-derived by a different method (LP over corona count vectors + arb-checked rational dual
  certificate): 0.9109483069 (r,s coronas; equals the bound above) and 0.9102079225 with unit-disc coronas for case 78;
  0.9094548637 for case 123; control s := r2 reproduces delta(b2) = 0.9116274775 and refuses to certify;
* averaging step periodic -> general triangulated packings sketched in the report (O(R) boundary terms);
* statement fidelity checked against thesis Sec. 3.6 / Thm 3.2 / Sec. 5.1 (binary competitors are the authors'
  convention; 78 and 123 in the open lists; both saturated cases); b2-branch diagnosis re-evaluated (0.59989 / 0.70874);
* novelty: no prior art found; journal version Computational Geometry 115 (2023) 102032 not yet read (metadata only).

## Novelty
Searched 2026-10-03: S1-S4 and S7 read at full-text level for the counterexample lists. The thesis (Oct 2023) and the
2026 survey give 45 counterexamples, not including 78 or 123. Fernique's 2025 survey says "40 ... 75 open". Forward
citations of arXiv:2211.02905 and arXiv:2107.14079 (Semantic Scholar) and arXiv listings by date found no later
ternary-disc work. An extended web search found nothing newer.
Novelty class (§10): new result (pending expert review). Rediscovery risk: the authors may have noticed this privately.

## Caveats and open questions
* Update 2026-10-03 (run claude/jolly-faraday-8pbn9a): the averaging step for general (non-periodic) triangulated
  packings is now written out, and both densities and both bounds are given as exact algebraic numbers in F04
  (`findings/F04_exact-algebraic-certificates-and-written-proof/FINDING.md`, `manuscript/F01_proof.md`). The two items
  below about the averaging step and the closed form are addressed there.
* The triangulated-packing bound relies on the definition "triangulated = contact graph is a triangulation", and on
  every triangle being three mutually tangent discs. The bundle argument is written for periodic packings. For a
  general triangulated packing a standard averaging over large regions is needed. That step is not written out.
* The competitor uses only two of the three sizes. This is the same type of competitor as all 45 published counterexamples.
* Not yet done: an exact closed form of the competitor density (a degree-? algebraic number), a picture, and a
  statement-fidelity check by a separate agent (§9.6).

## Provenance
Found by the deep-dive agent, run claude/jolly-faraday-7qhvlh, 2026-10-03, by sweeping the binary flows of Fernique 2022
over all 164 cases (`work/A1_binary_flow_competitors/compare.py`). Reproduce: `sh verification/verify_all.sh`.
Disclosure status: private.

## Promotion
Not promoted. Together with any further cases, this could be a short note or a status-table update for the authors.

## Red team (2026-10-03, run claude/jolly-faraday-8pbn9a, hostile referee of manuscript/F01_proof.md)
The written proof survives a hostile reading and an independent re-computation; no FLAW was found. See
`red_team/REDTEAM_F01_proof_2026-10-03.md` and F06.
* Radii were re-derived from the FHS21 coronas.
* Lemma 4 was re-run by unpruned enumeration.
* Theorem B was re-derived via the extreme rays of the incidence cone.
* The competitor was rebuilt from the prose and given a rational certificate.

One minor text GAP remains: square-based density is not covered explicitly. Evidence is correlated (same model family).
