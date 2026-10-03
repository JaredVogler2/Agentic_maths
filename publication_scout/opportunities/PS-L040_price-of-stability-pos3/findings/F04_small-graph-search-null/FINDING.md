# F04 Negative: systematic search on <= 6 vertices found nothing above ~1.5738 (exhaustive only in parts); kill criterion 2 met

Opportunity: PS-L040 · Date found: 2026-09-27 (imported 2026-10-03) · Label: `EXPERIMENTAL_SIGNAL` · Track(s): P

## Claim
Negative. Search for 3-player instances above 1.5737 (float LP pattern branch and bound, margin 10^-5):
on K5 (covers all graphs ≤ 5 vertices) terminal structures P3+K2, P4, triangle fully resolved — only the F02/F03
patterns exceed 1.5737; star/double structures 152/122/257 patterns unresolved. On 6 vertices: all 2,907 instances with
6–7 edges (24 patterns unresolved, 0 leaves), 2,361/3,859 8-edge instances (0 leaves), heuristic screen of all 16,526
instances max 1.5628890; K6 direct-edge targets weak evidence. No instance above ≈ 1.5738 → deep-dive kill criterion 2
(nothing ≥ ≈ 1.58 on ≤ 6 vertices) met; project PARKED by the orchestrator 2026-09-27.

## Evidence
`../../work/PS-A03_pos3/results/` (exhaustive_*.jsonl, table_*.csv, validation_K5_P3+K2_scipyBnB.json), `logs/`, README §4.

## Verification
Float searches; leaf set of the K5 P3+K2 run reproduced by an independent scipy B&B. Not re-run 2026-10-03:
`code/exhaustive_fast.py` needs `highspy`, which is not installed in this environment (attempt recorded in
`../../verification/rerun_20261003/`exhaustive_K5_P3K2.out).

## Novelty
Deep-dive audit 2026-09-27 (`../../work/source_deep_dive_PS-L040.md` §2): DFKM TCS 2015 read in full (states the k = 3 value is unknown; best lower bound 1769/1126); 24 distinct citers of DFKM / Bilò–Bove screened at title level; exact-number search for 1769/1126 found only DFKM. Openness for 'any lower bound above 1769/1126' recorded as OPEN_CONFIRMED_AS_OF_20260927 with residual risk: Bilò–Bove 2011 and Lee–Ligett EC 2013 full texts unread, ETH theses unsearched. Not re-audited for this specific value; one web search on 2026-10-03 (snippet level) found nothing newer than DFKM.
Novelty class (§10): n/a (negative search result).

## Caveats and open questions
Margin-dependent; incomplete for star/double structures, dense 6-vertex graphs, K6; 7 vertices not attempted.

## Provenance
Produced 2026-09-27 by the earlier program's PS-A03 agent and orchestrator on branch `origin/claude/relaxed-euler-glw42o` (head `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; PS-A03 files last changed in `6be6ad4d`, pilots `410ce1d5`). Never merged to `main`; imported here 2026-10-03 (bootstrap step 4); see `../../work/README.md`. Provenance class: AI-core. Disclosure status: private.

## Promotion
Not promoted.
