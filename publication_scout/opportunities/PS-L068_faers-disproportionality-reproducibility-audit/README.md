# PS-L068 Pre-registered meta-reproducibility audit of published FAERS disproportionality signals

**Status:** active · **Track(s):** P, O · **Ladder level:** 1 · **Label:** `OPEN_CONFIRMED_AS_OF_20261004` ·
**Portfolio role:** none · **Decision (2026-10-04):** KEEP_SCOUTING

This is a computational reproducibility study of published statistics. It assesses no drug's safety, makes no
clinical claim and gives no medical advice. It uses public data only (openFDA API, FDA FAERS quarterly ASCII files)
and commits no record-level data.

## The question
How often do published FAERS drug–event signals (counts, ROR/PRR with CI) come out the same when recomputed from the
public data with documented pipelines, and which unstated analytic choices (deduplication, role, drug-name
normalisation, contingency unit, cohort restriction, date field) explain the differences? The sample of papers is
drawn by a pre-registered random rule.

## Why it matters
Pharmacovigilance researchers, journal editors and regulators who have to judge published "signals". One journal
published 174 FAERS disproportionality papers in 2024 before refusing them (Retraction Watch, Sep 2025), and
a reporting audit of 100 randomly selected studies found that 78% did not report how cases, reactions or comparators
were selected (Khouri et al. 2021, abstract). No study found so far actually re-runs a sample of published signals.

## Why an agent can win here (§5)
Tedium and scale (levers 2 and 4): the ETL is tedious, but once written each signal costs seconds (a 4-quarter P2
run takes 15–20 s; the 19-quarter run took 116 s on 2 threads), and every count is an exact integer that can be
checked against public files. See `lead.md`.

## Where things stand
Pilot of 3 randomly sampled 2025 papers (5 screened), 15 signals, pipelines P1 (openFDA) and P2 (FAERS ASCII with FDA
deduplication). Restated after the red team (RT01, SURVIVES_WITH_CORRECTIONS; F08): threshold agreement 15/15
(uninformative, because the pre-registered rule picked the strongest signals); 1/15 within the strict tolerance
(fortuitous, unit mismatch); 2/15 not evaluable (exposure mismatch, carbidopa); 5/15 compared without the paper's IBD
cohort by design. With that cohort applied (exploratory P2), all 5 CIs overlap but 0/5 are strict. The pre-registered
internal-consistency check M5 (F07, exact rationals) shows that two papers' printed statistics do not fit the
report-level margins they print. For osilodrostat they fit the paper's AE (report–PT row) count instead. The
pre-registered drug-matching rules failed on salts and combinations (F02). Deviations from the lead statement: the
frame is 2025 only, and the headline uses openFDA rather than the quarterly files (disclosed in F02).
Verification: independent P2 re-implementations (Python 48/48 + 40/40; RT01 awk 55/55), stats 32/32 (scipy and awk),
live openFDA re-query 9/9, sample redraw identical.
Closest prior art: Khouri et al. 2021 (reporting audit), Khouri et al. 2021 Front Pharmacol (analytic variability on a
reference set), Fusaroli et al. 2023, READUS-PV 2024, Jiao et al. 2025 (counting-unit heterogeneity, reporting level),
the faers R package (2026 preprint, 2 replications) and an openFDA-accuracy paper (snippet only).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `OPEN_CONFIRMED_AS_OF_20261004` | No sampled multi-paper recomputation audit found (search + abstract level, corroborated by RT01; step 11 open) |
| F02 | `OBSERVED_PATTERN` | Pre-registration hashed before outcomes; exact name rules fail on salts/combinations; first-5-rows rule makes threshold agreement uninformative |
| F03 | `OBSERVED_PATTERN` | Osilodrostat paper: ROR ×1.23–1.31 under P1; printed stats imply report–PT-row unit (confirmed by M5, F07) |
| F04 | `OBSERVED_PATTERN` | Benserazide/carbidopa paper: CI overlap 0/3 evaluable + 2 exposure-mismatched; cohort/role/naming dominate |
| F05 | `OBSERVED_PATTERN` | Upadacitinib-IBD paper: unrestricted ROR ×0.08–0.47; with IBD restriction ×0.58–1.56, CI overlap 5/5 |
| F06 | `OBSERVED_PATTERN` | openFDA vs ASCII on identical windows: close for single-ingredient drugs (ROR ×0.89–1.17), far for combinations |
| F07 | `OBSERVED_PATTERN` | Pre-registered M5: 2 of 3 papers' printed statistics are inconsistent with their own printed report-level margins |
| F08 | `OBSERVED_PATTERN` | Pilot outcome restated: 15/15 threshold agreement uninformative; 1/15 strict (fortuitous); 7/15 not like-for-like |

## Next gate
Finish §12 step 11 (full texts of Khouri 2021 and the faers preprint replication section; citation chase of
READUS-PV and Jiao 2025; read the openFDA-accuracy paper). If this is not done in the next run, F01 is downgraded to
OPENNESS_UNCONFIRMED and the ladder to 0. Then run the cheapest falsifiable test, pre-registered M5 on the v2 sample,
which needs no FAERS download. Write PREREGISTRATION v2 (2023–2026 frame, ingredient normalisation, random PT-row
sampling, a NOT_EVALUABLE class, P2 as primary, N = 30) and build the full-window P2. The owner decides on a
pharmacovigilance co-author (K3).

## Existing material elsewhere in the repositories
None. Raw FAERS zips are kept outside the repository (`/tmp/claude-0/faers/`, SHA-256 in
`work/A4_P2_ascii/zips.sha256`).
