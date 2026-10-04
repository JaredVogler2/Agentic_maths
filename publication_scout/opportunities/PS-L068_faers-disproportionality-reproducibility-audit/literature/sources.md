# PS-L068 sources (accessed 2026-10-04 unless stated)

Inspection levels: FT = full text read (or key sections), FTS = full text via fetch summary (a model summarised the
page; quotes are as returned, not re-read verbatim), ABS = abstract (PubMed efetch), SN = search snippet, META =
metadata only. No copyrighted full texts are stored here.

## Novelty / competition sources
| id | citation | venue / status | level | relevance |
|---|---|---|---|---|
| L1 | Hammad TA, Naylor M, Ely DM, Davies S. Exploring the complexities of disproportionality analysis in pharmacovigilance: reflections on the READUS-PV guideline and a call to action. doi:10.3389/fphar.2025.1573353 (9 Apr 2025) | Front Pharmacol, peer-reviewed perspective | FTS (also FT in lead record 2026-10-02) | quotes Khouri et al. 2021 audit of 100 DA studies (reporting/methods only: "78% of studies lacked clear definitions ...; 32% did not specify signal detection thresholds"); no recomputation of published results; no call for recomputation audits found by the fetch |
| L2 | Fusaroli M, et al. READUS-PV statement, Drug Saf 2024, doi:10.1007/s40264-024-01421-9 (PMC11116242) and explanation & elaboration, doi:10.1007/s40264-024-01423-7 (PMC11116264) | peer reviewed, CC BY | FT keyword scan of both (Europe PMC XML, 46k and 75k characters), 2026-10-04 | statement: "over 75% of published disproportionality studies failed to report essential elements needed to understand and reproduce the analyses and results"; 14 body items incl. 14d data/code/protocol statement; E&E: "Replication studies should be carefully justified as efforts to offer an additional novel complementary perspective" (about re-running signals, not meta-research). Neither recomputes published results |
| L3 | Wang Z, Peng Y, Zhou J-G, et al. faers: a high-fidelity framework and R/Bioconductor package ... medRxiv doi:10.64898/2026.03.26.26349444 (Mar 2026) | preprint, not peer reviewed | FTS (lead record 2026-10-02) + SN today | replicates 2 published studies (ICI cardiotoxicity, CAR-T) as package validation; not a sampled multi-paper audit |
| L4 | Dang Z, et al. Reporting Odds Ratio Analysis of Gemcitabine-Based Chemotherapy Regimens ... medRxiv doi:10.64898/2026.09.24.26363686 (posted 27 Sep 2026) | preprint | FT (pdftotext, first pages + grep) | single-drug study that itself runs openFDA API and ASCII PS-only dedup paths and reports ROR 19.36 vs 19.70; internal robustness check, not an audit of others |
| L5 | Shi J, Xia J, Li H, Zhang S, Shi B. A manufacturer-aware cross-system benchmark for pediatric pharmacovigilance signal concordance. Front Pharmacol 2026;17:1900271, doi:10.3389/fphar.2026.1900271, PMID 42769231 | peer reviewed | ABS | cross-database concordance benchmark (FAERS vs Canada Vigilance); not a reproduction of published papers |
| L6 | İnkaya A, Güngör HS. Empirical-Null Calibration Challenges Comparative CNS Safety Signals for Androgen-Receptor Pathway Inhibitors: A FAERS Re-Analysis. Pharmaceuticals 2026;19(8):1213, doi:10.3390/ph19081213, PMID 42653711 | peer reviewed | ABS | re-analysis of one drug class with empirical-null calibration; shows verdicts depend on analytic design; single topic |
| L7 | Janiczak S, et al. An Evaluation of Duplicate Adverse Event Reports Characteristics in FAERS. Drug Saf 2025;48(10):1119-1126, doi:10.1007/s40264-025-01560-7, PMID 40467832 | peer reviewed (FDA authors) | ABS | 901/2297 (39%) of a convenience sample were duplicates; coded fields often differ within duplicate sets (16% concordant on 7 elements) |
| L8 | Hung E, Hauben M, Essex H, Zou C, Bright S. More extreme duplication in FAERS detected by literature reference normalization and fuzzy string matching. Pharmacoepidemiol Drug Saf 2023;32(3):387-391, doi:10.1002/pds.5555 | peer reviewed | ABS | literature-derived duplicates escape standard dedup (66-87% duplicates in extreme groups) |
| L9 | Commentary: Adverse event profiles of PARP inhibitors (Front Pharmacol 2023, doi:10.3389/fphar.2023.1241524; PMC10468970) | peer reviewed commentary | SN | single-paper re-check: niraparib-LAM 16 reports (ROR 471.20) vs 6 after Vigilance Workbench dedup |
| L10 | Retraction Watch, 16 Sep 2025, "Journal bans drug safety database papers as they flood the literature" | news | SN | Expert Opin Drug Saf published 174 FAERS DA studies in 2024 (~60% of its papers) and stopped accepting unsolicited ones; context for significance |
| L11 | Khouri C, et al. 2021 (audit of 100 DA studies; cited by L1) — identified as L15 | peer reviewed | ABS (see L15) | reporting/methods audit, no recomputation per L1 |
| L12 | "High prevalence of spin was found in pharmacovigilance studies using disproportionality analyses to detect safety signals: a meta-epidemiological study", J Clin Epidemiol 2021, PMID 34186195 (title/venue/year from PubMed esummary; first author Mouffak UNVERIFIED_FROM_MEMORY) | peer reviewed | META | spin/reporting audit; the ">75% failed to report essential elements" figure is from a search snippet, not verified |
| L13 | Rathod M, et al. Safety of immune checkpoint inhibitors: a systematic review of disproportionality analysis studies. Eur J Clin Pharmacol 2026;82(2):35 | peer reviewed | META (PubMed title) | systematic review of DA results; not a recomputation |
| L15 | Khouri C, Revol B, Lepelley M, Mouffak A, Bernardeau C, Salvo F, Pariente A, Roustit M, Cracowski JL. A meta-epidemiological study found lack of transparency and poor reporting of disproportionality analyses for signal detection in pharmacovigilance databases. J Clin Epidemiol 2021;139:191-198, doi:10.1016/j.jclinepi.2021.07.014 | peer reviewed | ABS | the "100 studies / 78%" audit (= L11); random sample of 100 DA studies; methods/reporting only, no recomputation |
| L16 | Khouri C, Nguyen T, Revol B, Lepelley M, Pariente A, Roustit M, Cracowski JL. Leveraging the Variability of Pharmacovigilance Disproportionality Analyses to Improve Signal Detection Performances. Front Pharmacol 2021;12:668765, doi:10.3389/fphar.2021.668765 | peer reviewed | ABS | closest methodological relative: on a 399-pair reference set, "both positive and negative SDR could be generated for 60% of all drug-event pairs depending on the model"; reference set, not published papers |
| L17 | Fusaroli M, Salvo F, Bernardeau C, Idris M, Dolladille C, Pariente A, Poluzzi E, Raschi E, Khouri C. Mapping Strategies to Assess and Increase the Validity of Published Disproportionality Signals: A Meta-Research Study. Drug Saf 2023;46(9):857-866, doi:10.1007/s40264-023-01329-w | peer reviewed | ABS + FT keyword scan (Europe PMC PMC10442263, 47.5k chars; no recomputation of published values found) | random 100 published DA studies; maps validity strategies; no recomputation |
| L18 | Revol B, Khouri C, Raschi E. Disproportionality analysis to investigate fatal adverse events with immune checkpoint inhibitors: Proceed with extreme caution. PNAS 2026;123(37):e2608648123, doi:10.1073/pnas.2608648123 | peer reviewed letter | FT (first ~3,500 characters) | single-paper critique of design/interpretation; no recomputation in the part read |
| L19 | Khouri C, Hlavaty A, Fusaroli M, Joshi N, Salvo F, Bate A, Pariente A, Raschi E. The Rising Misuse of Pharmacovigilance Reporting Systems: A Threat to Evidence-Based Medicine. Clin Pharmacol Ther 2026;119(2):318-321, doi:10.1002/cpt.70180; and Khouri C et al. Redundant pharmacovigilance disproportionality analyses. Headache 2026;66(8):1718-1719, doi:10.1111/head.70128 | peer reviewed commentaries | ABS / META (Headache full text: Europe PMC HTTP 500) | the Grenoble–Bologna group (Khouri, Raschi, Fusaroli, Salvo, Pariente) is the most active meta-research group on this topic in 2026: the main competition risk |
| L14 | openFDA drug/event field definitions https://open.fda.gov/fields/drugevent.yaml | FDA | FT | receivedate = first version received; receiptdate = most recent; openFDA shows only the most recent version |

## Searches run (2026-10-04)
* Web: "reproducibility of FAERS disproportionality analyses replication published signals audit" (extended);
  FAERS dedup impact; READUS-PV adherence meta-research; openFDA vs quarterly discrepancy (extended);
  OpenVigil/AERSMine comparison; faers medRxiv 2026; "how reproducible"/"reproducibility crisis" (extended);
  systematic review of DA methodological quality; multiverse / vibration of effects in DA; "could not be reproduced"
  / re-analysis letters.
* PubMed E-utilities: (FAERS OR AERS) AND (reproducib* OR replicat* OR re-analysis) AND disproportionality [31 hits,
  all titles screened]; FAERS AND dedup/duplicate AND impact AND signal [11]; disproportionality AND (meta-research
  OR systematic/methodological/scoping review) AND (FAERS OR pharmacovigilance) [70].
* Added later in the run: PubMed author search Khouri C[au] AND (disproportionality OR pharmacovigilance) (~45 titles, 7 abstracts read: L15–L19).
* Not done (open items for §12 step 11): full-text reading of Khouri 2021 (L15; not attempted), and the faers
  preprint's replication section; Semantic Scholar/OpenAlex citation chase of READUS-PV; OSF/protocols.io registries
  for pre-registered FAERS audits; GitHub (neksa/openfda-faers DVC pipeline seen in search results, not opened).

## Sampled papers (pilot; read in full via Europe PMC fullTextXML, not committed)
| PMID | PMCID | citation | decision |
|---|---|---|---|
| 40069893 | PMC11895172 | BMC Pharmacol Toxicol 2025, elacestrant, doi:10.1186/s40360-025-00887-2 (+ Supplementary File 1 docx read) | excluded (I3) |
| 40773444 | PMC12331061 | PLoS One 2025, osilodrostat, doi:10.1371/journal.pone.0329088 | included |
| 40115262 | PMC11922873 | Front Pharmacol 2025, benserazide vs carbidopa motor complications, doi:10.3389/fphar.2025.1529932 | included |
| 40888754 | PMC12629535 | Oncologist 2025, ADC-associated ILD, doi:10.1093/oncolo/oyaf228 | excluded (E2) |
| 40008128 | PMC11851071 | Front Pharmacol 2025, upadacitinib in IBD, doi:10.3389/fphar.2025.1436183 | included |

## Added by integrator after red_team/RT01 (2026-10-04)
| id | source | type | level (access 2026-10-04) | relevance |
|---|---|---|---|---|
| L20 | Jiao XF, Zhang Z, ... Zhang L. The quantity, reliability, transparency, reporting, and interpretation of pharmacovigilance signal detection studies in pregnancy: a meta-epidemiological study. Eur J Clin Pharmacol 2025;81(2):309-319, doi:10.1007/s00228-024-03790-7, PMID 39690247 (author list abbreviated as in RT01; not re-read by integrator) | peer reviewed | ABS (via RT01 PubMed efetch) | 33 studies; reports heterogeneity in data processing (population restriction, comparator, drug-name standardisation, drug role, counting unit). Partial prior art for the F03/F06 "unit / role / naming" observations as a reporting finding; no recomputation |
| L21 | "Investigating the accuracy of the openFDA API using the FDA Adverse Event Reporting System (FAERS)" (ResearchGate 282199989) | unknown | SN only (page 403); authors and year UNVERIFIED | direct prior art for the topic of F06 (openFDA vs FAERS files); must be read before F06 is used anywhere |
| L22 | Khouri C, Fusaroli M, Joshi N, Salvo F, Bate A, Pariente A, Raschi E, et al. Zenodo record 17116885 (14 Sep 2025), preprint of L19 | preprint | FTS (RT01 WebFetch summary) | per the summary, no systematic recomputation; same group, competition risk |
| L23 | Annals of Pharmacotherapy 2025 letter and reply on a TMP/SMX FAERS study (PMC12541101) | letter | FTS (RT01) | single-paper critique; no recomputation |
