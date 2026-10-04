# PS-L068 deep dive: pre-registered reproducibility audit of published FAERS disproportionality signals

Run claude/jolly-faraday-koc9k0, 2026-10-04 (UTC). Brief §8.1, §8.2, §12. This is a computational reproducibility
study of published statistics: no safety assessment of any drug, no clinical claim, no medical advice. Public data
only (openFDA drug/event API; FDA FAERS quarterly ASCII extracts). No record-level data are committed.

## 1. Frozen statement
Lead wording (raw_leads.json, PS-L068): "Sample (by a pre-registered, random rule) recent (2023-2026) published FAERS
disproportionality papers that report specific drug-event ROR/PRR/IC values; re-compute every reported signal from
the public FAERS quarterly files under two or more independent, documented pipelines (case-level deduplication per
FDA guidance; RxNorm-normalized active ingredient; MedDRA PT/SMQ as stated); quantify agreement (case counts, ROR
ratios, threshold crossings) and identify which undocumented analytic choices drive divergence."
Not a question posed verbatim by others; it answers the call for transparency in READUS-PV (2024) and Hammad et al.
(2025), who audit reporting but do not recompute. Ambiguities: "reproduced" needs a tolerance (fixed in
`work/PREREGISTRATION.md` §5); SMQ/HLT-level signals need MedDRA hierarchy files (licensed) and are excluded (E2).
Minimum publishable unit: ≥ 30 sampled papers (≥ 100 signals) with agreement statistics, ablation of named choices,
and an open pipeline.

## 2. Prior-art audit (§12)
The searches below were run 04:22–04:28 UTC, before the pre-registration and before any recomputation (first
outcome query 04:34:59 UTC). This section was written up ~05:00 UTC, after the pilot had used only a few CPU-minutes
(well under the brief's ~1 CPU-hour limit for an unwritten novelty gate).
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partly | Khouri et al. 2021 (100-study reporting audit) via Hammad 2025 quotation (FTS) | reporting audit, no recomputation |
| strongest current work | yes | READUS-PV 2024 (META/SN); Hammad et al. Front Pharmacol 2025 (FTS); faers R package medRxiv 2026 (FTS, lead record) | guideline + perspective; package validated on 2 studies |
| papers citing the strongest work | no | OpenAlex/Semantic Scholar chase of READUS-PV not done | open item |
| exact equations / distinctive numbers | n/a | — | — |
| equivalent formulations / older terminology | yes | "replication", "re-analysis", "reproducibility", "multiverse", "vibration of effects", tool comparisons (OpenVigil, AERSMine, openFDA vs quarterly) (SN) | only single-paper re-checks and single-topic re-analyses |
| recent preprints (24 months) | yes | medRxiv: faers package (Mar 2026), gemcitabine ROR preprint (Sep 2026, FT) | internal robustness checks only |
| theses / dissertations | no | — | open item |
| code and data repositories | partly | search hit for a GitHub DVC pipeline over all FAERS quarters (neksa/openfda-faers, not opened); Zenodo analysis-ready dataset (SN) | infrastructure, not an audit |
| author pages / errata | no | — | — |
| negative results | yes | PubMed: 31 + 11 + 70 titles from three structured queries (ABS for the closest: Shi 2026, İnkaya 2026, Janiczak 2025, Hung 2023) | none is a multi-paper recomputation audit |
| source posing the question verbatim | no | none found; Hammad 2025 calls for "harmonized best practices for post-detection validation" (FTS) | self-posed but tied to the literature (§5 lever 10 + lever 4) |
| competition (date checked) | yes, 2026-10-04 | as above; Retraction Watch Sep 2025 on a journal refusing FAERS papers (SN) | topic visible; no audit found |
| "assume it is already solved": 2–3 sources in full | partly | READUS-PV statement + E&E (FT keyword scan, PMC11116242/PMC11116264) and Fusaroli 2023 (FT keyword scan) contain no recomputation of published results; Khouri 2021 (J Clin Epidemiol) and the faers preprint replication section not read in full | residual risk |

Openness label: `OPEN_CONFIRMED_AS_OF_20261004` at search-and-abstract level (finding F01), with §12 step 11 open.

## 3. Feasibility pilot
Pre-registration first (`work/PREREGISTRATION.md`, sha256 32df0b1f… frozen 04:29:41Z; Amendment 1 c6d045db…
04:34:03Z; both before any recomputation). Sampling rule applied (`work/A1_pilot/draw_sample.py`): 484 PubMed PMIDs
(2025, PMC, FAERS + disproportionality), shuffled with seed 20261004; first 5 screened, 3 included (yield 3/5).
15 signals extracted. Pipelines: P1 openFDA (`work/A2_P1_openfda/`), P2 FAERS ASCII with FDA dedup in DuckDB on 2
threads (`work/A4_P2_ascii/`, ~15–20 s per 4-quarter run), agreement in exact rationals (`work/A3_agreement/`).

Results (details in findings F03–F06):
* Paper vs P1 (full paper windows, 15 signals): REPRODUCED 1, QUALITATIVELY_REPRODUCED 14, NOT_REPRODUCED 0,
  UNDER_SPECIFIED 0 (raw pre-registered classes). Restated after red_team/RT01 C3 (F08): 15/15 threshold agreement
  is uninformative; the 1 strict match is fortuitous (unit mismatch); 2/15 are not evaluable (exposure mismatch,
  carbidopa); 5/15 were run without the paper's IBD cohort by design. Threshold agreement is uninformative because
  the rule picked the strongest signals (F02);
  magnitudes: paper 40773444 a-ratio 1.07–1.19, ROR-ratio 1.23–1.31; paper 40115262 a-ratio 0.06–4.86, ROR-ratio
  0.90–2.70; paper 40008128 a-ratio 2.0–10.75, ROR-ratio 0.10–0.45.
* Pre-registered M5 (F07, computed by the integrator after RT01 C2, exact rationals): osilodrostat D = 1,078 reports
  is PRR-incompatible with the printed statistics 0/20, while D = 3,744 AEs is compatible 20/20. Upadacitinib's own
  Table 1 margins are compatible 0/5.
* Implied-table inference (exploratory): two papers' printed a/ROR/CI/PRR/chi-square imply report–PT rows as the
  contingency unit (implied drug totals ≈ their AE counts, not their report counts).
* Pipeline vs pipeline on the same 4 quarters (F06): for single-ingredient drugs, openFDA (receiptdate) and ASCII
  (FDA dedup, PS, whole-word ingredient) agree within a-ratio 0.77–1.04 and ROR-ratio 0.89–1.17 (10 signals); for
  levodopa combination products they diverge by up to ×30 in counts and ×0.07–×9.7 in ROR, driven by drug-name
  harmonisation and role coding.
* Pre-registered drug-matching rules failed on salts and combinations (F02) – a protocol lesson.
* Independent verification: streaming re-implementations of P2 (48 integers on 4-quarter windows, negative control
  detected; 40 integers on the 19-quarter window) agree after one real P2 bug they exposed was fixed (tab-suffixed
  CASEIDs in the 2020Q1 deleted list; N changed by 1, nothing else); ROR/CI cross-checked against scipy (32 rows).

## 4. Scores (0–5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | No sampled multi-paper recomputation audit found in ~10 web and 3 PubMed searches (F01), but step 11 full-text checks are open and the topic is visible. |
| Significance / impact if correct | 3 | A reproduction study that changes cited numbers (brief §8.2 scale 3). Corrected after RT01 C5: like-for-like ROR gaps are ×1.28–1.31 (osilodrostat) and ×0.58–1.42 (upadacitinib with the paper's cohort, exploratory P2). The wider ×0.1–2.7 range came mostly from P1 design mismatches. M5 (F07) shows that 2 of 3 papers' statistics do not fit their own printed margins. |
| Agent comparative advantage (§5) | 4 | Levers 2 and 4: one pipeline recomputes a signal in seconds (P2 4-quarter run 15–20 s) while the field publishes hundreds of unrecomputed FAERS papers a year. |
| Verification strength | 4 | Counts are integers from public files, re-derived by an independent implementation with 0/48 mismatches; ROR is an exact rational. |
| Compute feasibility | 4 | 6 quarters (400 MB zipped) processed in seconds on 2 threads; the full 2004–2025 history (~90 quarters, ~6 GB zipped) is a one-day, checkpointed job. |
| Data accessibility | 5 | openFDA and FAERS ASCII are public without credentials; PT strings are in the files (no MedDRA licence for PT-level work). |
| Time to first falsifiable result | 5 | First paper-vs-pipeline numbers within ~15 minutes of the pre-registration. |
| Path to minimum publishable unit | 3 | ≥ 30 papers is mechanical once extraction is semi-automated; partial results (e.g. the unit and normalisation effects) are publishable as a short methods note. |
| Prior-art saturation risk (5 = low) | 3 | Methods/reporting audits exist (Khouri 2021, READUS-PV) and FDA/academic PV groups could do this; no recomputation audit found. |
| Venue fit | 3 | Drug Safety, Pharmacoepidemiol Drug Saf, BMJ Open, Front Pharmacol (Drug Safety and Regulation) publish such methods research. |
| Reproducibility | 4 | All scripts are in the folder; raw zips are hashed; one command per step; P1 depends on a moving openFDA snapshot (last_updated 2026-07-30), which must be recorded. |
| Human-expert dependency (5 = low) | 1 | Publication in pharmacovigilance needs a domain co-author (brief §3.2), and framing the divergences fairly towards the audited authors needs PV judgment. |

Lead class (brief §5.1): exact re-checks of published claims (rank 1 class) in a biomedical field, which adds the
human-expert dependency. Gates for track P: comparative advantage 4 ≥ 3, verification 4 ≥ 3: pass.
EV per run (ordinal): P(correct and novel) moderate (~0.4: novelty audit incomplete, competition plausible) × value
moderate (a methods paper + open pipeline, track O) × P(terminal) limited by the co-author requirement (~0.3 without
a recorded partner) / ~8–12 remaining runs. Below the program's mathematical certificate leads, above most biomedical
leads.

## 5. Decision
Gates: safety PASS (no drug safety claims; hypothesis-generating statistics only); data ethics PASS (public,
de-identified, no record-level data committed, no narratives read); IP/employment: none; licences: openFDA terms,
FAERS public domain US-government data (UNVERIFIED_FROM_MEMORY for the exact licence wording); MedDRA not needed at PT
level.

High-ceiling test: not a high-ceiling problem (no verbatim open question; significance 3).

**Decision: KEEP_SCOUTING.** The pilot passed its pre-registered feasibility gates (G1 yield 3/5 ≥ 1/4; G2 P1 ran
for 15/15 signals; G3 P1 and P2 both ran end to end) and produced a real signal (large, attributable divergences).
It is not GO yet because (i) §12 step 11 is only partly done (Khouri 2021 full text, faers preprint replication section and a
citation chase are still missing), (ii) a v2 protocol must fix the two design flaws in F02 before the full sample is drawn, and (iii)
publication requires a pharmacovigilance co-author, which needs an owner decision (§3.2). GO when (i) and (ii) are
done and the owner records a route to a domain co-author in HUMAN_INPUT.md.

Kill criteria (pre-registered 2026-10-04; also in STATUS.md):
K1 a published or preprinted multi-paper (≥ 10 papers) recomputation audit of FAERS disproportionality signals is
found → PRIOR_ART_COLLISION, KILL or reframe as an extension.
K2 under the v2 protocol, fewer than 1 in 4 screened papers is includable, or fewer than 60% of extracted signals can
be run under P2 → PARK (infeasible at scale).
K3 the owner declines to seek a domain co-author → PARK for track P; consider track O (open pipeline release) only.
K4 full-window P2 cannot be built within 2 runs on this machine → PARK.

## 6. Red team and final decision (integrator, 2026-10-04)
Red team RT01 (`red_team/RT01_20261004.md`) gave the verdict SURVIVES_WITH_CORRECTIONS.
* All numbers stand: awk P2 55/55, awk stats 32/32, openFDA re-query 9/9, sample redraw identical.
* Its independent collision search found no collision.
* Corrections applied:
  - C1: the screening log for 40115262 now cites Table 4; no numeric change.
  - C2: the pre-registered M5 was computed (F07, verified independently of RT01's code).
  - C3: the headline was restated (F08) and S3.2/S3.4 reclassified as NOT_EVALUABLE.
  - C4: the deviations from the lead statement are disclosed (F02, STATUS).
  - C5: stale caveats and the significance evidence were fixed.
  - New sources L20–L23 were added.
* No refutation was rejected; the integrator's response is in `red_team/INTEGRATOR_RESPONSE_20261004.md`.
* Scores are unchanged. Significance stays 3: the impact evidence is now narrower, but M5 adds a cheap and
  falsifiable route.

Reasons:
* Not GO: novelty step 11 is unfinished; there is no reproduced baseline; the v2 protocol is unwritten; and the
  co-author question (K3) is open.
* Not PARK or KILL: no kill criterion has fired, and the pilot found attributable, verifiable divergences, including
  internal inconsistencies in 2 of 3 papers (F07).
* Pre-committed: if step 11 is not done in the next run on this lead, F01 becomes OPENNESS_UNCONFIRMED and the ladder
  goes to 0.

**Final decision: KEEP_SCOUTING** (ladder 1, label `OPEN_CONFIRMED_AS_OF_20261004` at search and abstract level).
