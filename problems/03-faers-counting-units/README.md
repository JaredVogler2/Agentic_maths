# Counting units in FAERS studies

[All problems](../README.md) · [Sources](SOURCES.md) · [Parent project PS-L068](../../publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/README.md) · [Reproduce](REPRODUCE.md)

**Statistics and pharmacovigilance** · Pilot · 27 December 2026

## Research question

Can we flag ambiguous counting units from a published table alone? A [100-study preregistration](https://scispace.com/papers/how-reproducible-and-how-robust-are-published-faers-8rrz019iifpj?utm_source=chatgpt&utm_medium=tool) overlaps the broad [PS-L068 audit](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/STATUS.md). Treat it as planned work. Check for results before starting another broad replication.

## Evidence and limits

[F07](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L068_faers-disproportionality-reproducibility-audit/findings/F07_m5-internal-consistency/FINDING.md) tested specified totals. We instead bounded **every** possible common first-row total D under a simple unadjusted table. If a is the first cell, R the reporting odds ratio and P the proportional reporting ratio, then D = a(R−1)/(R−P). The overall database size cancels. Intersecting five rows per paper with ±0.005 rounding gives necessary ranges.

| Paper | Integer range | What survives |
|---|---:|---|
| [40773444](https://pubmed.ncbi.nlm.nih.gov/40773444/) | 3,740–3,784 | Includes 3,744 events, excludes 1,078 reports |
| [40008128](https://pubmed.ncbi.nlm.nih.gov/40008128/) | 4,858–4,991 | Excludes both 1,917 and 37,822 |

These exclusions persist at ±0.01. [Bounds and sensitivity](results/margins.txt) · [Assumptions](REPRODUCE.md). Calculations use the repository extraction. Compatibility alone cannot identify the authors’ actual counting process.

## Next test

Recheck source precision and labels, then blind-test the rule on papers with known counting units. Exclude adjusted ratios, continuity corrections and changing populations. Stop if known tables are falsely excluded. This is a reporting audit only.

## Files

- [Run instructions](REPRODUCE.md)
- Code — [margins.py](scripts/margins.py)
- Saved outputs — [margins.txt](results/margins.txt)
