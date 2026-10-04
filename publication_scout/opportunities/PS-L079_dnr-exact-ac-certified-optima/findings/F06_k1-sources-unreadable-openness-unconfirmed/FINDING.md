# F06 Negative result: the residual question's openness could not be confirmed (K1 sources not readable)

Opportunity: PS-L079 · Date found: 2026-10-03 · Label: `OPENNESS_UNCONFIRMED` · Track(s): P, O

## Claim
The residual question of this card is: "are rigorous, all-AC-solution certificates of the loss-minimising radial
configuration published for the 33/69/84/119/136-bus DNR benchmarks?" As of 2026-10-03 it is neither confirmed open nor
confirmed answered. The sources that could settle kill criterion K1 were not read in full:
* Hijazi & Thiebaux, "Optimal AC distribution systems reconfiguration", PSCC 2014. The abstract (ANU research portal and
  ANU Open Research record b84fc976-..., abstract level) claims "AC feasible solutions with provable optimality gaps, and
  ... global optimal solutions in some cases". The ANU repository offers only a "request a copy" link for the PDF
  (checked by the finalizer, 2026-10-03), so its tables were not read. If it reports zero-gap exact-AC optima for the
  33/69/119-bus systems, most of the residual novelty goes.
* Taylor & Hover 2012 (IEEE TPWRS 27(3)): the DSpace@MIT copy (handle 1721.1/87726) returned 405/HTML to the red team;
  `red_team/lit/taylor_hover2012.pdf` is in fact a 2 kB HTML error page, not the paper. Secondary evidence
  (arXiv:2511.22957 Table 8, full text) calls Taylor's MIQP globally optimal only within the simplified-DistFlow model.
* Jabr, Singh & Pal 2012 (IEEE TPWRS 27(2)): paywalled; bibliographic data only.
* Morton & Mareels 2000: paywalled; known through citations.
What was found: no paper claiming rigorous (interval) exact-AC certificates for DNR benchmarks, in the deep-dive searches
and in the red team's arXiv API sweep of 2022-2026 abstracts. This is an absence of evidence, not a confirmation.
Observation from literature search (negative result), not a computed result.

## Evidence
`literature/sources.md` (S5, S6, S11-S14), `red_team/RED_TEAM_2026-10-03.md` section 3, `work/SEARCH_LEDGER.md`.

## Verification
Two agents searched with different terms (deep dive, red team); the finalizer re-checked the ANU record. Correlated
(all agents).

## Novelty
Novelty class (§10): none (status of the literature; no result claimed).

## Caveats and open questions
Library access to Hijazi-Thiebaux 2014, Jabr-Singh-Pal 2012, Taylor-Hover 2012 and Morton-Mareels 2000 would settle K1.
Peng, Tang & Low, "Feeder Reconfiguration in Distribution Networks Based on Convex Relaxation of OPF" (Caltech authors
record, search-result title only) is another convex-relaxation reconfiguration paper to check.

## Provenance
PS-L079 finalizer, run claude/jolly-faraday-03q2px, 2026-10-03, from the deep dive and red-team searches.
Disclosure status: private.

## Promotion
Not promoted.
