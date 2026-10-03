# F03 On the DFKM 7-edge topology the same construction has supremum 1451/922 ~ 1.5737527

Opportunity: PS-L040 · Date found: 2026-09-27 (imported 2026-10-03) · Label: `CANDIDATE_CONSTRUCTION` · Track(s): P

## Claim
On DFKM's own 7-edge topology (Fig. 2(b)), the same δ-family construction gives sup = 1451/922 ≈ 1.5737527
(slope −1859/461), the δ → 0 limit of the pilot's LP polish (9554/6071).

## Evidence
`results/families/dfkm_topology_spec.json`, `code/exact_family.py`; certificates `pos3_dfkm_topology_delta1e-*.json`.
Re-run 2026-10-03: exact verification True; files byte-identical; certificates 8/8 by check3, check_orch, certify_all.

## Verification
As F02.

## Novelty
Deep-dive audit 2026-09-27 (`../../work/source_deep_dive_PS-L040.md` §2): DFKM TCS 2015 read in full (states the k = 3 value is unknown; best lower bound 1769/1126); 24 distinct citers of DFKM / Bilò–Bove screened at title level; exact-number search for 1769/1126 found only DFKM. Openness for 'any lower bound above 1769/1126' recorded as OPEN_CONFIRMED_AS_OF_20260927 with residual risk: Bilò–Bove 2011 and Lee–Ligett EC 2013 full texts unread, ETH theses unsearched. Not re-audited for this specific value; one web search on 2026-10-03 (snippet level) found nothing newer than DFKM.
Novelty class (§10): new result (small).

## Caveats and open questions
A different 7-edge graph reaches the same limit 1451/922 (local optimum of this mechanism?).

## Provenance
Produced 2026-09-27 by the earlier program's PS-A03 agent and orchestrator on branch `origin/claude/relaxed-euler-glw42o` (head `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; PS-A03 files last changed in `6be6ad4d`, pilots `410ce1d5`). Never merged to `main`; imported here 2026-10-03 (bootstrap step 4); see `../../work/README.md`. Provenance class: AI-core. Disclosure status: private.

## Promotion
Not promoted.
