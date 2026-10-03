# F04 Guided search reaches gap 11/10, below the published record 1.1795

Opportunity: PS-L034 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
E = (12, (62,48,40,38,32,30,27,17,16,13,12,1), 64, (1,...,1)) has z_LP = 51/10, z = 4, Delta = 11/10 (certified).
This is a negative result for the record attempt: 11/10 < 1.1795 (Kartak-Ripatti 2019). A 10-CPU-minute simulated
annealing run (43,639 exact evaluations, L in [12,120], <= 12 items) found nothing larger.

## Evidence
work/search_local.py (seed 20261003, 600 s), work/local_seed20261003.json/.log;
verification/certificates/sa_L64_gap11over10.json.

## Verification
verification/check_certificate.py PASS (304 dual patterns checked; CP-SAT INFEASIBLE for 5 bins); negative controls
rejected. Correlated-verification caveat: the search code, the checker and the cross-check were all written by agents of the same model family in one session; they are AI-written algorithmic cross-checks, not independent human verification.

## Novelty
Novelty class (§10): new result at instance level only, with no standalone value (below the record; Kartak-Ripatti
also report a CSP proper gap of exactly 1.1, unrelated instance).

## Caveats and open questions
The search is heuristic; it proves nothing about unexplored regions.

## Provenance
Agent session 2026-10-03. Reproduce: `cd work && python3 search_local.py 20261003 600 out.json` (timing-dependent;
the certificate is the durable artifact). Disclosure status: private.

## Promotion
Not promoted.
