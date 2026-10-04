# PS-L068 lead record

Source: `publication_scout/raw_leads.json` (lead_id PS-L068, scout_id BHO-12, tier C, scout file scout_tierC_biomed_healthops.jsonl), copied verbatim below on 2026-10-04.

```json
{
 "scout_id": "BHO-12",
 "title": "Pre-registered meta-reproducibility audit of published FAERS disproportionality signals: how often do reported ROR/PRR signals survive independent, transparent deduplication and drug-name normalization?",
 "field": "Pharmacovigilance / biostatistics",
 "subfield": "Spontaneous-report disproportionality analysis (FAERS), research reproducibility",
 "tier": "C",
 "tracks": [
  "P",
  "O"
 ],
 "question": "Sample (by a pre-registered, random rule) recent (2023-2026) published FAERS disproportionality papers that report specific drug-event ROR/PRR/IC values; re-compute every reported signal from the public FAERS quarterly files under two or more independent, documented pipelines (case-level deduplication per FDA guidance; RxNorm-normalized active ingredient; MedDRA PT/SMQ as stated); quantify agreement (case counts, ROR ratios, threshold crossings) and identify which undocumented analytic choices drive divergence. This is a reproducibility study, not a safety assessment of any drug.",
 "sources": [
  {
   "citation": "Hammad T.A., Naylor M., Ely D.M., Davies S. 'Exploring the complexities of disproportionality analysis in pharmacovigilance: reflections on the READUS-PV guideline and a call to action', Front. Pharmacol. 16:1573353 (Apr 2025), CC BY, peer reviewed perspective",
   "url": "https://www.frontiersin.org/journals/pharmacology/articles/10.3389/fphar.2025.1573353/pdf",
   "inspection_level": "full text (PDF text extracted; header and key passages)",
   "date_checked": "2026-10-02",
   "title": "Hammad T.A., Naylor M., Ely D.M., Davies S. 'Exploring the complexities of disproportionality analysis in pharmacovigilance: reflections on the READUS-PV guideline and a call to action', Front. Pharmacol. 16:1573353 (Apr 2025), CC BY, peer reviewed perspective",
   "inspection": "full text (PDF text extracted; header and key passages)",
   "accessed": "2026-10-02"
  },
  {
   "citation": "Wang Z., Peng Y., Zhou J.-G., et al. 'faers: A High-Fidelity Framework and R/Bioconductor Package for Precision Adverse Event Surveillance', medRxiv 10.64898/2026.03.26.26349444 (Mar 2026), preprint - replicated only two published studies; e.g. 212 vs 295 cases after deduplication",
   "url": "https://www.medrxiv.org/content/10.64898/2026.03.26.26349444v1.full",
   "inspection_level": "full text (fetch summary)",
   "date_checked": "2026-10-02",
   "title": "Wang Z., Peng Y., Zhou J.-G., et al. 'faers: A High-Fidelity Framework and R/Bioconductor Package for Precision Adverse Event Surveillance', medRxiv 10.64898/2026.03.26.26349444 (Mar 2026), preprint - replicated only two published studies; e.g. 212 vs 295 cases after deduplication",
   "inspection": "full text (fetch summary)",
   "accessed": "2026-10-02"
  },
  {
   "citation": "Khaleel M.A. et al. 'A Standardized Dataset of a Spontaneous Adverse Event Reporting System' (Healthcare/2022; PMC8954498) - states different cleaning strategies can materially change results (UNVERIFIED_FROM_MEMORY for authors/venue)",
   "url": "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8954498/",
   "inspection_level": "snippet",
   "date_checked": "2026-10-02",
   "title": "Khaleel M.A. et al. 'A Standardized Dataset of a Spontaneous Adverse Event Reporting System' (Healthcare/2022; PMC8954498) - states different cleaning strategies can materially change results (UNVERIFIED_FROM_MEMORY for authors/venue)",
   "inspection": "snippet",
   "accessed": "2026-10-02"
  },
  {
   "citation": "READUS-PV guideline (Drug Safety 2024, doi 10.1007/s40264-024-01421-9) - reporting guideline for disproportionality analyses",
   "url": "https://dx.doi.org/10.1007/s40264-024-01421-9",
   "inspection_level": "metadata (publisher page behind redirect/login; DOI resolved only)",
   "date_checked": "2026-10-02",
   "title": "READUS-PV guideline (Drug Safety 2024, doi 10.1007/s40264-024-01421-9) - reporting guideline for disproportionality analyses",
   "inspection": "metadata (publisher page behind redirect/login; DOI resolved only)",
   "accessed": "2026-10-02"
  }
 ],
 "strongest_known_result": "READUS-PV (2024) gives reporting standards; commentaries document exponential growth of FAERS disproportionality papers with transparency problems; single-paper replications exist (faers package 2026 replicated two studies). No large, pre-registered, multi-pipeline reproducibility audit of published FAERS signals was found in this quick search (OPENNESS_UNCONFIRMED).",
 "why_maybe_unresolved": "Tedious: needs a full FAERS ETL with deduplication, drug-name normalization and per-paper re-specification; academics have little incentive; industry PV groups do this internally.",
 "agent_advantage": "Blocked by tedium and scale (pattern 2) and unreproduced computational claims (pattern 4): an agent can build a fully scripted pipeline, extract signal specifications from dozens of papers, and re-run each one deterministically, with the analysis plan committed before outcomes are computed (brief §11 pre-registration). Verification is cheap per signal (2x2 table recomputation); the contribution is scale plus transparency.",
 "minimal_publishable_improvement": "A pre-registered audit of >= 50 published signals with agreement statistics and a released open pipeline; Drug Safety / Pharmacoepidemiology and Drug Safety / BMJ Open methods-research paper (needs a pharmacovigilance co-author).",
 "public_data_or_benchmarks": "FAERS quarterly data extract files (FDA, public; US government work) and openFDA drug/event API (public; openFDA terms of service; data CC0-like per openFDA - UNVERIFIED_FROM_MEMORY). MedDRA is licensed (free for academic/non-commercial via MSSO subscription? - must check; FAERS files contain MedDRA PT text so PT-level work may avoid the licence, SMQs may not). No credentials or DUA for FAERS.",
 "verification_route": "Pre-registration commit; two independent pipelines (Python and the R 'faers' package); negative controls (drug-event pairs with no expected association); permutation of drug labels; report effect sizes with CIs; multiple-comparison handling; explicit statement that disproportionality is hypothesis-generating only.",
 "required_tools": "Python (pandas, duckdb), R (faers Bioconductor package for cross-check), RxNorm (NLM, free UMLS-free RxNorm files - RxNorm full release requires UMLS licence; the 'RxNorm current prescribable content' subset does not - UNVERIFIED_FROM_MEMORY).",
 "compute_scale": "Medium: FAERS full history tens of GB; DuckDB on 2 cores feasible; ~17 GB peak RAM reported for the R package on one year.",
 "literature_saturation": "High for individual FAERS papers; low for systematic reproducibility audits.",
 "competition_2024_2026": "Checked 2026-10-02: READUS-PV 2024; Hammad et al. Apr 2025; faers package Mar 2026. No large audit found in quick search.",
 "safety_screen": "PASS",
 "ip_notes": "None; pipeline code open source. Must not publish individual case narratives; FAERS data are de-identified public releases (no re-identification attempted).",
 "beneficiary": "Pharmacovigilance researchers, journal editors and regulators assessing the reliability of published signals.",
 "likely_venue_type": "Drug Safety, Pharmacoepidemiology and Drug Safety, BMJ Open, Clinical Pharmacology & Therapeutics (methods/reproducibility)",
 "reasons_to_reject_quickly": "MedDRA/RxNorm licensing constraints; heavy domain dependency; papers may under-specify methods so badly that re-specification is ambiguous (which is itself a finding, but weakens the comparison); requires a domain co-author for publication.",
 "scout_promise": 3,
 "_file": "scout_tierC_biomed_healthops.jsonl",
 "likely_publication_type": "Drug Safety, Pharmacoepidemiology and Drug Safety, BMJ Open, Clinical Pharmacology & Therapeutics (methods/reproducibility)",
 "independent_verification_possible": "Pre-registration commit; two independent pipelines (Python and the R 'faers' package); negative controls (drug-event pairs with no expected association); permutation of drug labels; report effect sizes with CIs; multiple-comparison handling; explicit statement that disproportionality is hypothesis-generating only.",
 "lead_id": "PS-L068"
}
```

## Comparative-advantage paragraph (brief §5)
Levers 2 (tedium and scale) and 4 (unreproduced published computations). Each published FAERS disproportionality
signal is a 2x2 table that anyone can, in principle, rebuild from public FDA files, but nobody re-runs them: the
ETL (deduplication across ~90 quarterly extracts, deleted-case lists, salt/combination drug names, PT spelling,
role codes, report vs report–PT units, indication filters) is tedious, and the field publishes hundreds of such
papers a year (one journal alone printed 174 in 2024 before refusing them; Retraction Watch, Sep 2025). An agent can
write the pipelines once, extract specifications from many papers, recompute every signal under several documented
variants in seconds per signal (P2 on 4 quarters: ~15–20 s on 2 threads), and attribute divergence to named choices
by ablation. Verification per signal is cheap and exact (integer counts, rational ROR). What the agent cannot supply:
pharmacovigilance judgment for the publication (a domain co-author, brief §3.2) and MedDRA-licensed hierarchy work
(PT-level work only uses PT strings already in the public files).

## Pilot outcome (2026-10-04)
See `deep_dive.md` and findings F01–F06.
