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
deduplication). Under the pre-registered tolerance only 1/15 signals is REPRODUCED and 14/15 are
QUALITATIVELY_REPRODUCED. Threshold agreement is 15/15, but that metric tells us little here because the
pre-registered rule picked the strongest signals. The magnitudes diverge in ways that can be traced to specific
choices: two papers' printed statistics imply report–PT rows as the counting unit (F03), an unstated indication
restriction accounts for most of one paper's ROR inflation (F05), and for levodopa combinations, drug naming and role
coding swamp everything else (F04, F06). The pre-registered drug-matching rules failed on salts and combinations
(F02). Verification: an independent streaming re-implementation of P2 (0/48 mismatches) and scipy cross-checks.
Closest prior art: Khouri et al. 2021 (reporting audit), Khouri et al. 2021 Front Pharmacol (analytic variability on a
reference set), Fusaroli et al. 2023, READUS-PV 2024, and the faers R package (2026 preprint, 2 replications).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `OPEN_CONFIRMED_AS_OF_20261004` | No sampled multi-paper recomputation audit found (search + abstract level; step 11 open) |
| F02 | `OBSERVED_PATTERN` | Pre-registration hashed before outcomes; exact name rules fail on salts/combinations; first-5-rows rule makes threshold agreement uninformative |
| F03 | `OBSERVED_PATTERN` | Osilodrostat paper: ROR ×1.23–1.31 under P1; printed stats imply report–PT-row unit |
| F04 | `OBSERVED_PATTERN` | Benserazide/carbidopa paper: a ×0.06–4.86, ROR ×0.90–2.70; cohort/role/naming dominate |
| F05 | `OBSERVED_PATTERN` | Upadacitinib-IBD paper: unrestricted ROR ×0.08–0.47; with IBD restriction ×0.58–1.56, CI overlap 5/5 |
| F06 | `OBSERVED_PATTERN` | openFDA vs ASCII on identical windows: close for single-ingredient drugs (ROR ×0.89–1.17), far for combinations |

## Next gate
Finish §12 step 11 (full texts of Khouri 2021 and the faers preprint replication section; citation chase of READUS-PV), then write
PREREGISTRATION v2 (ingredient normalisation, random PT-row sampling, N = 30) and build full-window P2. Owner decision
on a pharmacovigilance co-author (kill criterion K3).

## Existing material elsewhere in the repositories
None. Raw FAERS zips are kept outside the repository (`/tmp/claude-0/faers/`, SHA-256 in
`work/A4_P2_ascii/zips.sha256`).
