# F01 Openness and competition gate: multi-paper recomputation audit of published FAERS signals

Opportunity: PS-L068 · Date found: 2026-10-04 · Label: `OPEN_CONFIRMED_AS_OF_20261004` (search and abstract level; see caveats) · Track(s): P, O

## Claim
As of 2026-10-04, no published or preprinted study was found that (i) samples published FAERS disproportionality
papers by a stated rule and (ii) recomputes their reported drug–PT counts and ROR/PRR under two or more documented
pipelines. Existing work is of other kinds: reporting/methods audits without recomputation (Khouri et al. 2021 as
quoted by Hammad et al. 2025: 100 studies, "78% ... lacked clear definitions"), the READUS-PV reporting guideline
(2024; its statement says "over 75% of published disproportionality studies failed to report essential elements
needed to understand and reproduce the analyses"), a variability study on a 399-pair reference set (Khouri et al.
2021, Front Pharmacol: 60% of pairs could be positive or negative depending on the model), single-paper re-checks (PARP-inhibitor commentary 2023: niraparib–LAM 16 vs 6 reports after deduplication),
package validations replicating two studies (faers R package, medRxiv 2026, preprint), one-topic re-analyses
(İnkaya & Güngör 2026, empirical-null calibration) and cross-database concordance benchmarks (Shi et al. 2026). This
is an observation from searching, not a proof of absence.

## Evidence
`literature/sources.md` (L1–L14, searches listed there). PubMed: 31 + 11 + 70 titles screened from three structured
queries; ~10 web searches.

## Verification
Single agent; correlated. §12 step 11 partly done: the READUS-PV statement and E&E (PMC11116242, PMC11116264) and
Fusaroli et al. 2023 (PMC10442263) were scanned in full text for reproduction/recomputation content (none); Khouri
2021 (J Clin Epidemiol) and the faers preprint replication section were not read in full; no citation chase via OpenAlex/Semantic Scholar; no
registry search (OSF, protocols.io). GitHub not opened.

## Novelty
Novelty class (§10): literature identification of a gap (status), not a result.

## Caveats and open questions
Competition risk is real: the READUS-PV group, FDA OSE (Janiczak 2025), the faers-package authors and the many groups
writing FAERS papers could run such an audit; the Retraction Watch report (Sep 2025) on Expert Opin Drug Saf refusing
FAERS papers makes the topic visible. Re-check before any manuscript work.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04 ~04:21–04:28 UTC, autonomous run. Private.

## Red team
Source: `red_team/RT01_20261004.md` (verdict SURVIVES_WITH_CORRECTIONS); integrator response `red_team/INTEGRATOR_RESPONSE_20261004.md`.
* RT01 ran an independent collision search with different terminology (6 PubMed queries, 14 titles; web searches on
  analytical flexibility, recomputation, openFDA vs quarterly files): no sampled multi-paper recomputation audit found,
  so K1 is not triggered.
* Added sources: Jiao et al. 2025 (Eur J Clin Pharmacol 81:309, PMID 39690247; abstract) documents heterogeneity in
  counting unit, drug role and drug-name standardisation across 33 pregnancy DA studies; partial prior art for the
  F03/F06/F07 observations as reporting findings (no recomputation). "Investigating the accuracy of the openFDA API
  using FAERS" (snippet only; authors/year UNVERIFIED) is prior art for the topic of F06. See literature L20–L23.
* Label kept as `OPEN_CONFIRMED_AS_OF_20261004` with the qualifier "search and abstract level". Pre-committed
  downgrade: if §12 step 11 (Khouri 2021 J Clin Epidemiol full text, faers preprint replication section, forward
  citation chase of READUS-PV and Jiao 2025) is not finished in the next run on this lead, F01 becomes
  `OPENNESS_UNCONFIRMED` and the ladder returns to 0.

## Promotion
Not promoted.
