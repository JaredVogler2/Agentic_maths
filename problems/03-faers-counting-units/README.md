# Counting units in FAERS studies

[All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Parent project PS-L068](../../publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/README.md) · [Reproduce](REPRODUCE.md)

**Statistics and pharmacovigilance** · Computational follow-up · 28 December 2026

## Research question

Can we flag ambiguous counting units from a published table alone? A [100-study preregistration](https://scispace.com/papers/how-reproducible-and-how-robust-are-published-faers-8rrz019iifpj?utm_source=chatgpt&utm_medium=tool) overlaps the broad [PS-L068 audit](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/STATUS.md). Treat it as planned work. Check for results before starting another broad replication.

**Current result.** A [check against a labelled flowchart](LABELLED_CHECK.md) recovers the published target count of 3,744 adverse events and narrows the grand total to 12 consecutive integers including the published 54,336,884 reaction entries. The alternative of counting reports fails the same arithmetic test.

## Next test

Before looking at another paper's flowchart, fix the rounding convention and test on studies with both report-level and event-level analyses. Seek the actual analysis definitions for Wang et al. and check which classes enter the comparison pool.

## Progress log

### 2026-12-28 UTC · Testing the method against labelled counts

[Li and Zhao](SOURCES.md) distinguish reports from adverse events in Figure 1. We inferred margins from 45 distinct preferred terms in Tables 3 and 4. ROR, PRR and Pearson χ² allow 42 integer pairs. Requiring both ROR limits at z = 1.96 leaves 26. The organ-class percentages in Table 2 leave **D = 3,744 and N = 54,336,884–54,336,895**. The event pair in Figure 1 fits. The 1,078 target reports and 18,278,243 deduplicated DEMO records do not. Removing the five pilot terms leaves 14 pairs, still including the event pair.

This check depends on printed precision. Reading a single one-decimal χ² as accurate to ±0.005 eliminates every pair. The 26 displayed organ classes also cannot exhaust the comparison pool under the fitted model. These are conditional results from one previously examined study. A [separate direct search](scripts/check_labelled.py) reproduced all three counts and [the comparison shortfalls](results/check_labelled.txt). We also compared all 86 extracted rows to the published XML and read the figure independently. The exact analysis procedure remains unknown.

The [new bound](LABELLED_CHECK.md) avoids assuming an EBGM formula. For Wang et al. it recovers the same 1,048 main-table pairs using just the three statistics. [Li and Zhao results](results/li_zhao.txt) · [Wang comparison](results/three_stats.txt) · [Offline replay](REPRODUCE.md).

### 2026-12-28 · Reconstructing common margins from every printed row

We recovered the first two rows from the [original XML](SOURCES.md) and tested all 86 rows of Tables 4–6, treating each table separately. The [integer inversion](DENOMINATORS.md) uses ROR, PRR, Pearson χ² and the reported EBGM formula. At ±0.005 per point estimate, Table 4 admits grand totals between **19,687,458 and 19,803,503** and first-row totals from **4,923 to 4,952**. Those are ranges over a discrete set. They differ from the 7,037,004 and 37,822 in the article’s Table 1. The arithmetic cannot identify the observational unit or establish that the authors made an error.

| Table | Rows | Compatible margin pairs | Also match both ROR endpoints in every row at z = 1.96 |
|---|---:|---:|---:|
| 4 | 50 | 1,048 | 350 |
| 5 | 11 | 56 | 36 |
| 6 | 25 | 53 | 27 |

The endpoint column is a floating-point sensitivity check. An independent enumeration caught an error in the first version of this check. Considering only one feasible comparison count per row missed all 36 compatible Table 5 pairs. The [revised search](scripts/denominators.py) allows all such counts. Using the normal quantile 1.959963984540054 instead of the paper’s rounded 1.96 gives 0, 14 and 0 pairs respectively. The [output](results/denominators.txt) also covers twice the point-estimate tolerance and gives integer witnesses.

Use Python 3.12 and assertions. Some printed values have fewer than two decimal places. The uniform tolerance assumes omitted trailing zeros.

```bash
curl -fsSL https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11851071/fullTextXML -o article.xml
python3 -B scripts/denominators.py article.xml | diff -u results/denominators.txt -
```

### 2026-12-27 · Integer counts change the interpretation

The previous ranges allowed the comparison cell to be fractional. This check requires **all four cells to be positive integers**. With first cell a, first-row sum D and grand total N fixed, the second-row first cell c must lie in the intersection of the intervals obtained by inverting both rounded ratios. The exact functions are R = a(N−D−c)/((D−a)c) and P = a(N−D)/(Dc). Both decrease in c. The script rounds lower bounds up and upper bounds down, then checks every candidate D shared by the five rows.

- For [40008128](https://pubmed.ncbi.nlm.nih.gov/40008128/) at the reported N = 7,037,004, **none of the 134 candidate D values** admits all five rows. Each row fits individually. The first two already conflict, even widening the rounding tolerance to ±0.01. This result depends on the [archived extraction](../../publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/work/A1_pilot/extracted_signals.csv), the assumed common population and unadjusted ratios.
- For [40773444](https://pubmed.ncbi.nlm.nih.gov/40773444/), N is unknown. Of 45 candidate D values, 6, 6, 0 and 24 survive at N = 12, 17, 22 and 60 million respectively. D = 3,744 fails at those four totals but works at **N = 12,003,009**. This example demonstrates compatibility only. It does not recover the authors' actual N.

The [integer checker](scripts/integer_margins.py) agreed with brute force on 4,096 synthetic tables with cells 1–8. The [log](results/integer_margins.txt) includes witnesses and pairwise exclusions. This tests arithmetic, not clinical safety or the correctness of the papers. Recheck the printed precision, subtraction rules and study populations against the originals before interpreting discrepancies.

Run with Python 3.12 in this folder from a full repository checkout.

```bash
python3 scripts/integer_margins.py ../../publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/work/A1_pilot/extracted_signals.csv
```

### 2026-12-27 · Initial pilot

[F07](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/findings/F07_m5-internal-consistency/FINDING.md) tested specified totals. We instead bounded **every** possible common first-row total D under a simple unadjusted table. If a is the first cell, R the reporting odds ratio and P the proportional reporting ratio, then D = a(R−1)/(R−P). The overall database size cancels. Intersecting five rows per paper with ±0.005 rounding gives necessary ranges.

| Paper | Integer range | What survives |
|---|---:|---|
| [40773444](https://pubmed.ncbi.nlm.nih.gov/40773444/) | 3,740–3,784 | Includes 3,744 events, excludes 1,078 reports |
| [40008128](https://pubmed.ncbi.nlm.nih.gov/40008128/) | 4,858–4,991 | Excludes both 1,917 and 37,822 |

These exclusions persist at ±0.01. [Bounds and sensitivity](results/margins.txt) · [Assumptions](REPRODUCE.md). Calculations use the repository extraction. Compatibility alone cannot identify the authors’ actual counting process.

#### Original pilot files

- [Run instructions](REPRODUCE.md)
- Code — [margins.py](scripts/margins.py)
- Saved outputs — [margins.txt](results/margins.txt)
