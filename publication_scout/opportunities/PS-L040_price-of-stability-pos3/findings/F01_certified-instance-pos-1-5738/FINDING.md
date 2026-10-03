# F01 Explicit integer 3-player instance (5 vertices, 8 edges, unique NE) with PoS = 2409499999991081/1531000000000000 ~ 1.5738080 > 1769/1126

Opportunity: PS-L040 · Date found: 2026-09-27 (imported 2026-10-03) · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Track(s): P

## Claim
Model of DFKM §1 (undirected graph, positive edge costs, simple-path strategies, Shapley sharing,
pure NE with strict improvement). Vertices s1, T, s2, t2, s3 with T = t1 = t3; graph K5 minus {s2–T, t2–s3} (8 edges);
integer costs in `certificates/pos3_K5minus2_8edges_delta1e-12.json`. All 448 simple-path profiles enumerated: exactly
one pure NE (each player on its direct edge) and PoS = 2409499999991081/1531000000000000 ≈ 1.5738079686 > 1769/1126 ≈
1.5710480. Same for the members at δ = 10^-4, 10^-6, 10^-8. Exact finite computation.

## Evidence
`../../work/PS-A03_pos3/certificates/pos3_K5minus2_8edges_delta1e-*.json`; checkers `verify/check3.py`, pilot
`pos_exact.py` and `verify_independent.py` (`../../work/pilots/PS-L040/`), orchestrator's `verify_orchestrator/check_orch.py`.
Re-run 2026-10-03 (in a pristine `git archive` export so the committed relative paths resolve): check3 8/8 agree,
check_orch 9/9 MATCH (8 certificates + DFKM baseline 1769/1126), certify_all 8/8 certified by 3 checkers in agreement,
mutation tests 32 ok / 0 failures (`../../verification/rerun_20261003/`).

## Verification
Four implementations with different algorithms (three by the project agent, one written by the orchestrator
without reading the others) agree exactly. All are AI-written: correlated evidence. No hostile red team was run.

## Novelty
Deep-dive audit 2026-09-27 (`../../work/source_deep_dive_PS-L040.md` §2): DFKM TCS 2015 read in full (states the k = 3 value is unknown; best lower bound 1769/1126); 24 distinct citers of DFKM / Bilò–Bove screened at title level; exact-number search for 1769/1126 found only DFKM. Openness for 'any lower bound above 1769/1126' recorded as OPEN_CONFIRMED_AS_OF_20260927 with residual risk: Bilò–Bove 2011 and Lee–Ligett EC 2013 full texts unread, ETH theses unsearched. Not re-audited for this specific value; one web search on 2026-10-03 (snippet level) found nothing newer than DFKM.
Novelty class (§10): new result (small; pending novelty re-audit).

## Caveats and open questions
Model conventions (simple paths, strict improvement, shared terminals) must be confirmed by an AGT expert
(kill criterion 3). The gain over 1769/1126 is 0.00276 (4.4 % of the gap to 286/175).

## Provenance
Produced 2026-09-27 by the earlier program's PS-A03 agent and orchestrator on branch `origin/claude/relaxed-euler-glw42o` (head `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; PS-A03 files last changed in `6be6ad4d`, pilots `410ce1d5`). Never merged to `main`; imported here 2026-10-03 (bootstrap step 4); see `../../work/README.md`. Provenance class: AI-core. Disclosure status: private.

## Promotion
Not promoted.
