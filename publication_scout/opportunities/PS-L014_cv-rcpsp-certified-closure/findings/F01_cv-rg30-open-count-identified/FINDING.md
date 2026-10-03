# F01 Current open count: 4 of 623 CV instances and 4 of 1,800 RG30 instances remain open (literature identification)

Opportunity: PS-L014 · Date found: 2026-10-03 · Label: `OPEN_CONFIRMED_AS_OF_20261003` · Track(s): P

## Claim
As of 2026-10-03, according to the dataset owners' own publication and best-known-solutions workbook, exactly 4 CV
instances and 4 RG30 instances have best lower bound < best upper bound:
| instance | LB-lit | UB-lit |
|---|---|---|
| CV cv108 | 46 | 47 |
| CV cv365 | 60 | 62 |
| CV cv373 | 62 | 66 |
| CV cv542 | 69 | 71 |
| RG30 Set 1 / Pat42 | 72 | 73 |
| RG30 Set 1 / Pat81 | 69 | 71 |
| RG30 Set 4 / Pat22 | 63 | 64 |
| RG30 Set 4 / Pat26 | 63 | 65 |
The other 619 CV and 1,796 RG30 instances are listed as closed (LB = UB) — by uncertified solver runs (SAT,
branch-and-bound), with no published proof logs. This answers the scout's question and corrects the lead record,
which assumed the CV set was largely open. Observed from the sources (not computed by us).

## Evidence
* Coelho & Vanhoucke 2026, C&OR 186:107308 (CC BY; full text in `literature/`): Table 5 (CV: 623 instances, 22 open
  in Aug 2024; RG30: 116 open) and Table 18 ("All" rows: CV 18 closed; RG30 112 closed; "# Open" after: RG30 4, CV 4).
* OR&S workbook "RCPLIB (Parameters and BKS).xlsx" v6, Feb 2025 (sha256 258c1121...0064): columns LB-lit / UB-lit;
  extracted slim copy `work/data/CV_sheet.csv`, `work/data/RG30_sheet.csv`. Count: `python3 -c` one-liner in LOG.md.
* OR&S SolutionsUpdate portal, RCPSP table and results list, http://solutionsupdate.ugent.be/rcpsp and
  /solutions-update/results (bare host, plain http; accessed 2026-10-03, full HTML; text extracts
  `work/RT_data/portal_rcpsp_20261003.txt`, `work/RT_data/portal_res_20261003.txt`): CV 623 instances, 4 open, AG 2.2;
  RG30 1,800, 4 open, AG 1.5; no CV or RG30 upload after CV24c (2024-11).

## Verification
Three sources agree (paper table counts, workbook rows, live portal table). Counting script is a 5-line CSV filter;
the red team re-downloaded the workbook (sha256 matches), parsed it with its own zip+XML code and got the same 8
instances and bounds (`work/RT_data/parse_bks.py`). The finalizer re-fetched the portal page (HTTP 200, CV 4 / RG30 4
open). All checks agent-written: correlated evidence. (Earlier caveat that the portal was unreachable is withdrawn: only
the www. host fails DNS.) Red-team report: `red_team/RED_TEAM_2026-10-03.md`.

## Novelty
Novelty class (§10): literature identification. Searches: OpenAlex/Crossref record for S1, arXiv API 2025-2026,
OptalCP 2025 preprint (full text), PMS 2026 abstracts (CV MILP study), web searches (see `literature/sources.md`).

## Caveats and open questions
"Closed" in the workbook is not certified. Whether LB-lit for the 4 CV instances came from S1 or earlier B&B is not
recorded per instance.

## Provenance
PS-L014 deep-dive agent, run claude/jolly-faraday-rc4neg, 2026-10-03. Disclosure status: private.

## Promotion
Not promoted.
