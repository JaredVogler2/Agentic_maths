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

## Promotion
Not promoted.
