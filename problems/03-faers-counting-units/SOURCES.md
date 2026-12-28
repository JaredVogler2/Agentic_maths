# Sources for Counting units in FAERS studies

[Problem](README.md) · [Screening method](../../publication_scout/scouts/2026-12-27-cross-disciplinary/SOURCES.md)

## Research and data links

- [100-study preregistration](https://scispace.com/papers/how-reproducible-and-how-robust-are-published-faers-8rrz019iifpj?utm_source=chatgpt&utm_medium=tool)
- [PS-L068 audit](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/STATUS.md)
- [F07](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/findings/F07_m5-internal-consistency/FINDING.md)
- [40773444](https://pubmed.ncbi.nlm.nih.gov/40773444/)
- [40008128](https://pubmed.ncbi.nlm.nih.gov/40008128/)

## Literature search

SciSpace, 27 December 2026. Each query returned 20 records. Screening used titles and selected abstract excerpts. Publication status and priority need confirmation.

- Which replication studies recompute disproportionality statistics across published FAERS articles and compare deduplication and reporting-unit choices?
- Do published reporting odds ratios and proportional reporting ratios in FAERS papers mathematically imply counting units inconsistent with distinct reports? Are results available from Farquhar's replication study?

### Selected records

- [How reproducible and how robust are published FAERS disproportionality signals? A reproduction-and-correction meta-research study](https://scispace.com/papers/how-reproducible-and-how-robust-are-published-faers-8rrz019iifpj?utm_source=chatgpt&utm_medium=tool) — 2026 · Hayden Farquhar · Journal Article
- [The reporting odds ratio and its advantages over the proportional reporting ratio.](https://scispace.com/papers/the-reporting-odds-ratio-and-its-advantages-over-the-13qwbubx4v?utm_source=chatgpt&utm_medium=tool) — 2004 · Kenneth J. Rothman, Stephan Lanes, Susan Sacks · Pharmacoepidemiology and Drug Safety · Journal Article

## 27 December 2026 · Follow-up evidence

- [archived extraction](../../publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/work/A1_pilot/extracted_signals.csv)

## 28 December 2026 · Original tables

[Wang et al., Frontiers in Pharmacology (2025)](https://doi.org/10.3389/fphar.2025.1436183) · [PMC11851071](https://pmc.ncbi.nlm.nih.gov/articles/PMC11851071/) · [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11851071/fullTextXML). The XML retrieved for this audit had SHA-256 `da0669c88d076aa302dab0ad512e475247d08aded356cddbb103810ff5681f9a`. The article is about upadacitinib in inflammatory bowel disease. Table 1 gives population counts. Table 2 specifies the formulas. Tables 4, 5 and 6 report preferred-term results overall, for ages ≥65, and for ages 18–65 respectively, using the article’s labels. We model those tables separately, with no assumption that the age groups partition the study. The audit uses only aggregate published statistics.

## 28 December 2026 UTC · Independently labelled aggregates

Li L and Zhao W (2025), [Safety assessment of Osilodrostat: The adverse event analysis based on FAERS database by means of disproportionality analysis](https://doi.org/10.1371/journal.pone.0329088), PLOS ONE 20(8), e0329088. [PMID 40773444](https://pubmed.ncbi.nlm.nih.gov/40773444/) · [PMC12331061](https://pmc.ncbi.nlm.nih.gov/articles/PMC12331061/) · [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12331061/fullTextXML) · [Figure 1](https://doi.org/10.1371/journal.pone.0329088.g001).

- [Numeric extract](results/li_zhao.csv) adapted from Tables 2–4, © 2025 Li and Zhao, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We retained numerical columns and original decimal places, replaced names with the first table and row number sharing that label, and split compound fields. Rows are numbered from one after the heading. The CSV includes 26 organ classes and 60 preferred-term rows, 15 repeated between rankings. The XML had SHA-256 `3894f2b9e9755608401c82cb2e637f81dfc781e9004daa789c4b0475f869d104`. The derived CSV has SHA-256 `d89c5413e14a992772aff17412e0a34b09074ffdf194f3836e31111e15c12b46`.
- We read the [publisher's flowchart image](https://journals.plos.org/plosone/article/figure/image?size=medium&id=10.1371/journal.pone.0329088.g001) separately. Its boxes give REAC 54,336,884, target events 3,744, deduplicated DEMO 18,278,243 and target reports 1,078. The image had SHA-256 `1d1a9badeb77d44c888ed20437632e908ae01774b91c376e3a08dde4d646023a`. The Results text also distinguishes the 1,078 reports from 3,744 events. These are comparison values. No raw FAERS data were used.
- The [decimal module reference](https://docs.python.org/3.12/library/decimal.html) describes the adjacent-number operations and rounding used in the endpoint checks.
