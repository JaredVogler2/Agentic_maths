# F02 Pre-registration v1 (+ amendment 1) and two specification flaws exposed by the pilot

Opportunity: PS-L068 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
1. The analysis plan `work/PREREGISTRATION.md` was frozen before any sampling or recomputation
   (sha256 32df0b1f…8a0e53 at 2026-10-04T04:29:41Z) and amended once (Amendment 1, sha256 c6d045db…81cfee at
   04:34:03Z) after screening/extraction but before any openFDA drug/event query or FAERS file was opened. Every
   outcome file in `work/A2_*`, `work/A3_*`, `work/A4_*` has a later mtime (first outcome file p1_queries.jsonl
   written ~04:35 UTC). The commit timestamp (made by the orchestrator, after the outcomes) is NOT itself a
   pre-registration proof; the evidence is the hash + mtime record only.
2. Flaw A (drug normalisation). The pre-registered P2 drug rule "upper(prod_ai) equals the ingredient" fails on salt
   forms and fixed-dose combinations: in 2023Q4–2024Q3 it finds 15 primary-suspect osilodrostat cases versus 486 with
   a whole-word match (`prod_ai` is mostly "OSILODROSTAT PHOSPHATE"); 0 benserazide and 3 carbidopa cases versus 0 and
   5,852 (prod_ai "CARBIDOPA\LEVODOPA"). The pre-registered P1 rule "openfda.generic_name.exact = CARBIDOPA" finds
   2,632 reports against 45,430 for a tokenised match. It works as intended for upadacitinib.
3. Flaw B (signal selection). "First 5 rows of the first PT table" picks the most frequent or strongest signals
   (tables sorted by count or ROR), so threshold agreement (M4) was 15/15 under every pipeline and is uninformative;
   magnitude metrics (M1–M3) carry the information.

## Evidence
`work/PREREGISTRATION.md`, `work/PREREGISTRATION.sha256`, `work/A4_P2_ascii/p2_counts_*.csv`,
`work/A4_P2_ascii/p2_meta_*.json` (prod_ai value counts), `work/A2_P1_openfda/p1_counts.csv`.

## Verification
P2 counts re-derived by an independent streaming implementation (`verification/verify_p2_streaming.py`, 48 integers,
0 mismatches, negative control detected).

## Novelty
Salt/combination naming problems in FAERS are well known (e.g. the reason RxNorm normalisation is used); this is a
lesson for the study protocol, not a contribution. Novelty class: none (design record).

## Caveats and open questions
A v2 protocol for the full study must: normalise ingredients (salt stripping + whole-word match on `prod_ai`, with
`drugname` fallback; RxNorm where licence-free), and sample PT rows uniformly at random from each paper's tables
(or take all rows), so that borderline signals enter the sample.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04. Private.

## Red team
Source: `red_team/RT01_20261004.md` (verdict SURVIVES_WITH_CORRECTIONS); integrator response `red_team/INTEGRATOR_RESPONSE_20261004.md`.
* C1 (screening error): paper 40115262 does have a qualifying PT table (Table 4: N, ROR (95% CI), IC, EBGM per PT for
  BSZ and CD), confirmed by the integrator in the PMC XML (PMC11922873, efetch 2026-10-04). Amendment A1.1 (signals
  from Results text) was invoked in error. The first 5 drug–PT cells of Table 4 in row-major order are exactly
  S3.1–S3.5, so no number changes. `work/A1_pilot/screening_log.csv` is corrected in place, with a note. The v2
  protocol must say whether a table row with two drug columns is one signal or two.
* C4 (deviations of the pilot from the lead's frozen statement; allowed for a pilot, now disclosed): (1) the lead
  says "recent (2023–2026)" papers, the pilot sampling frame is 2025 only; (2) the lead says signals are recomputed
  "from the public FAERS quarterly files under two or more independent pipelines", but the headline paper-vs-pipeline
  comparison uses P1 (openFDA) only; P2 (quarterly files) was compared with a paper for 5 signals only, exploratorily
  (Amendment 2). Pre-registered metric M5 (internal consistency) was skipped by discovery; computed now in F07.
* The pre-registration timestamps are self-recorded (hash + mtime written by the agent); nothing anchors them
  externally before the orchestrator's commit. Already disclosed above.

## Promotion
Not promoted.
