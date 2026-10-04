# PS-L068 pre-registration: pilot of a reproducibility audit of published FAERS disproportionality signals

Written 2026-10-04 (UTC) by run claude/jolly-faraday-koc9k0, BEFORE any paper was sampled and BEFORE any published
drug-event signal was recomputed. Its SHA-256 is recorded in `work/PREREGISTRATION.sha256` together with the UTC
timestamp at which it was frozen. Any later change to this plan must be written as a dated amendment at the end of this
file (the original text is never edited), and every outcome affected by an amendment is labelled as such.

Scope and boundaries. This is a computational reproducibility study of published statistics. It is not a safety
assessment of any drug, makes no clinical claim and gives no medical advice. Disproportionality statistics are
hypothesis-generating only. Data: openFDA drug/event API and FDA FAERS quarterly ASCII extracts (both public, no
credentials). No case narratives are read or published, no record-level data are committed, and no re-identification
of any kind is attempted.

What was looked at before freezing this plan (so that readers can judge independence): the openFDA `meta` block
(total = 20,692,690, last_updated 2026-07-30, queried 2026-10-04 ~04:27 UTC, no drug or event filter); the openFDA
field definitions YAML (receivedate = first version received, receiptdate = most recent information received, openFDA
shows only the most recent version of a report); a 1 kB range request on faers_ascii_2024Q1.zip (reachability only);
titles/abstracts of methodological and meta-research papers during the novelty gate (several of which are FAERS
studies; none of them is eligible for the sample below unless the random draw selects it, and no table of any of them
was read).

## 1. Sampling rule (papers)

* Database: PubMed, via NCBI E-utilities `esearch` (db=pubmed, retmax=10000, sort=pub_date is NOT used; the returned
  PMID list is sorted numerically ascending before shuffling).
* Query (verbatim):
  `(FAERS[tiab] OR "FDA Adverse Event Reporting System"[tiab] OR "Food and Drug Administration Adverse Event Reporting System"[tiab]) AND disproportionality[tiab] AND "pubmed pmc"[sb] AND 2025/01/01:2025/12/31[dp]`
  i.e. FAERS disproportionality papers with a PMC copy, publication date in calendar year 2025.
* Random order: Python 3 `random.Random(20261004).shuffle(pmids)` on the ascending-sorted list of PMID strings.
* Screening: walk the shuffled list in order. For each PMID fetch the PMC full text (Europe PMC
  `fullTextXML` or PMC). Include the paper if ALL hold:
  I1. FAERS is a data source of a disproportionality analysis (other databases may also be used).
  I2. Full text is openly readable (PMC/Europe PMC).
  I3. At least one table or text passage reports, for a named drug (active ingredient or a product name mappable to one)
      and a named MedDRA Preferred Term (PT), the case/report count `a` AND the ROR or PRR AND its 95% CI.
  I4. The FAERS data window is stated (quarters or calendar dates).
  Exclusion: E1 retracted or an erratum notice; E2 the drug–event results are only at SOC/SMQ/HLT/custom-group level
  (no PT row anywhere); E3 vaccine or device-only studies (VAERS/MAUDE).
  Every screened PMID, included or not, is logged with its reason in `work/A1_pilot/screening_log.csv`.
* Pilot sample size: the first **3** included papers (time permitting; fewer if the run ends, and the number screened
  is reported). The full study (not this run) uses the same query and seed with N = 30 papers.

## 2. Which signals of an included paper are recomputed

* Primary signal set: the first **5** PT-level rows (in reading order) of the first table (main text first,
  supplements only if the main text has none) that reports `a`, ROR/PRR and 95% CI for single drug–PT pairs. If that
  table has fewer than 5 rows, take all of them. No other selection; rows are not chosen by their values.
* Extracted per signal (from the paper, before recomputation, into `work/A1_pilot/extracted_signals.csv`): drug as
  written, PT as written, a, ROR (CI), PRR (CI) if given, the paper's stated window, role filter, deduplication rule,
  drug-name matching rule, and the paper's signal criterion.

## 3. Pipelines

Common definitions. 2x2 table: a = reports(drug & PT); b = reports(drug & not PT); c = reports(not drug & PT);
d = all others. N = a+b+c+d is the background (all reports in the window). ROR = (a·d)/(b·c), 95% CI =
exp(ln ROR ± 1.96·sqrt(1/a+1/b+1/c+1/d)) (Woolf). PRR = (a/(a+b)) / (c/(c+d)), 95% CI = exp(ln PRR ±
1.96·sqrt(1/a − 1/(a+b) + 1/c − 1/(c+d))). Computed in exact rationals (`fractions.Fraction`) for the point estimates;
logs/CI in mpmath at 30 digits. No continuity correction unless a cell is 0 (then report "undefined").

**P1 — openFDA API, report level.** Unit: openFDA report (latest version per `safetyreportid`; no further
deduplication). Drug match: `patient.drug.openfda.generic_name.exact:"<INGREDIENT>"` (upper case INN as in openFDA),
any role (openFDA queries cannot tie role to the matched drug). Event match:
`patient.reaction.reactionmeddrapt.exact:"<PT>"` (PT spelled as in the paper, MedDRA capitalisation, then upper-case
retry if 0). Window: `receivedate:[YYYYMMDD TO YYYYMMDD]` from the paper's window (quarter Qk of year Y = first day to
last day of that calendar quarter). Counts from `meta.results.total` of `search=...&limit=1`.
Sensitivity P1s (only if time permits, reported separately): drug match widened to
`(patient.drug.openfda.generic_name.exact:"X" OR patient.drug.medicinalproduct:"X" OR patient.drug.activesubstance.activesubstancename:"X")`.

**P2 — FAERS quarterly ASCII files, case level.** Files: `faers_ascii_YYYYQq.zip` from fis.fda.gov (stored outside the
repository; SHA-256 of each zip recorded). Steps: (i) union DEMO over the quarters; (ii) remove PRIMARYIDs/CASEIDs
listed in each quarter's DELETED file (where present); (iii) FDA-recommended deduplication: for each CASEID keep the
row with the latest FDA_DT, ties broken by the largest PRIMARYID; (iv) DRUG rows of kept PRIMARYIDs; drug match if the
upper-cased `prod_ai` equals the ingredient, or (when `prod_ai` is empty) `drugname` contains the ingredient as a whole
word; primary analysis role_cod = PS (primary suspect); sensitivity: any role; (v) REAC rows of kept PRIMARYIDs, PT
match case-insensitive exact on `pt`; (vi) 2x2 over kept cases. Quarter window: FAERS file quarters as stated by the
paper.
**P2 feasibility rule (pre-registered because of the 4-CPU/disk budget):** P2 is run on the paper's full window only if
it spans ≤ 8 quarters. Otherwise P2 is run on a fixed paper-independent sub-window, **2024Q1–2024Q4**, when it lies
inside the paper's window, and is compared only with P1 restricted to the same sub-window (pipeline-vs-pipeline
agreement, not paper-vs-pipeline). Raw zips are kept under `/tmp/claude-0/faers/`, never in the repository.

## 4. Agreement metrics (per signal)

M1 count ratio  r_a = a_recomputed / a_paper.
M2 ROR ratio    r_ROR = ROR_recomputed / ROR_paper (and PRR likewise if reported).
M3 CI overlap   recomputed 95% CI intersects the paper's 95% CI (yes/no).
M4 threshold agreement: apply the paper's own stated signal criterion (default if unstated: a ≥ 3 and lower 95% CI
   of ROR > 1) to both the paper's and the recomputed numbers; agree yes/no.
M5 internal consistency of the paper's row: recompute the CI from the paper's own a and the implied cells when the
   paper also reports a+b, a+c or N (flag rows whose printed CI is inconsistent with their own counts), else "n/a".

## 5. Decision rules (per signal and pilot)

Per signal, under each pipeline:
* REPRODUCED: 0.90 ≤ r_a ≤ 1.10 AND 0.80 ≤ r_ROR ≤ 1.25 AND M4 agrees.
* QUALITATIVELY_REPRODUCED: M4 agrees but a numeric bound fails.
* NOT_REPRODUCED: M4 disagrees.
* UNDER_SPECIFIED: the paper does not state enough (drug name, PT, window) to run the pipeline; the missing item is
  named. (A paper that states the window but not deduplication/role is NOT under-specified; it is run with the
  pre-registered defaults and the omission is recorded.)
Pilot (feasibility, not inference): no hypothesis test is done on 3 papers. The pilot reports counts in each class
with the numbers, the screening yield (included/screened) and the per-signal time cost. These pilot thresholds feed
the GO decision:
* G1 screening yield ≥ 1 included per 4 screened (else the full study needs a larger screening budget).
* G2 P1 runs for ≥ 80% of the extracted signals (else drug/PT normalisation is the bottleneck).
* G3 at least one of P1/P2 is executed end-to-end on at least one paper.
The full study's primary outcome (not computed now) is the proportion of signals REPRODUCED or
QUALITATIVELY_REPRODUCED under P2, with a Wilson 95% CI, plus the M1/M2 distributions; secondary: which undocumented
choices (role, dedup, window field, name matching) explain divergence, by ablation between P1, P1s, P2-PS, P2-any.
Negative controls for the full study: for each paper, its PTs paired with a drug drawn uniformly at random (seed
20261004) from a fixed list of drugs with no label mention of that PT, computed under the same pipelines.

## 6. Reporting

All outcomes, including UNDER_SPECIFIED and pipeline failures, are reported. No paper is described as wrong: a
divergence is a divergence between documented pipelines and the published value, not evidence of error or of a safety
issue. Papers are identified by PMID in the private repository only.

## Amendment 1 (2026-10-04, written after screening 5 papers and extracting their reported numbers, BEFORE any recomputation; no openFDA drug/event query and no FAERS file had been opened)

Reason: screening showed three situations the original text did not cover. The original text above is unchanged.
* A1.1 Text-only signals. If an included paper has no table that qualifies under §2 but its Results text reports
  drug–PT signals with a, ROR and 95% CI (I3 is met by text), the signal set is the first 5 drug–PT statements in
  reading order of the Results section. Each (drug, PT) pair is one signal.
* A1.2 Non-US products. If the drug has no openFDA-harmonised generic name (e.g. a product not marketed in the US),
  P1 uses `patient.drug.activesubstance.activesubstancename:"X"` (the P1s field) as its drug match, and says so.
  For a fixed-dose combination the match is on the defining component (e.g. benserazide or carbidopa), as the paper
  defines its exposure.
* A1.3 P2 sub-window. If 2024Q1–2024Q4 is not inside the paper's window, P2 uses the last 4 FAERS quarters of the
  paper's window instead, compared with P1 on the same calendar dates.
* A1.4 Signal criterion. M4 is evaluated on the components of the paper's criterion that the pilot recomputes (ROR
  lower CI > 1 with the paper's count threshold; PRR and chi-square where the paper uses them). IC/EBGM components are
  not recomputed in the pilot; this is reported per paper.
* A1.5 Cohort restrictions. Where a paper restricts the exposure to an indication or route (screened: indication IBD;
  oral route + Parkinson's disease), P1 primary does NOT apply the restriction (openFDA cannot tie indication or route
  to the matched drug); the recomputed drug denominator a+b is reported next to the paper's, and the divergence is
  attributed to the restriction only descriptively.

## Amendment 2 (2026-10-04 ~04:56 UTC) — EXPLORATORY addition, written after the sub-window results were seen

Not part of the confirmatory plan. Because paper 40008128's window (2019Q3–2024Q1, 19 quarters) exceeds the
8-quarter P2 limit of §3, its full-window P2 is run as an exploratory analysis to see how close a pipeline that
follows the paper's own stated method can get: case level and report–PT-row level; FDA dedup over all 19 quarters;
PS role; whole-word ingredient match; exposure additionally restricted to reports whose upadacitinib DRUG row has an
INDI pt in {colitis ulcerative, crohn's disease, inflammatory bowel disease}; background = all kept reports (or rows).
Same metrics M1–M4 against the paper's Table 4 rows S5.1–S5.5. Labelled exploratory in every output.
