# Reproducibility guide · Study 19

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/triage/study.zip)

## Claim for review

What can model scores tell a workshop about the urgent cases it will reach if only a fixed number of assessments can be made?

For 5,045 test trucks, keeping the nominal confusion matrix and improving all 80 checkpoint losses still permits 0 to 37 urgent cases to be reached in 253 slots. Matching the measured three-decimal displays as a group instead fixes all the counts on the fitted lists.

**Example.** Two queues each reach six of 60 urgent trucks. Another 31 raised an alert below the capacity cutoff. The remaining 23 had no alert.

## Evidence and scope

Scania Component X supplies real vehicle histories truncated at random readouts and a repair-based event label. The workshop queue is hypothetical. Separately, five predictors in a July 2026 release reuse 102 urgent simulated NASA engines, giving 510 predictor cases.

The checks cover 742 feasible pairs of truck counts. In the separate engine simulations, requiring five forecasts to share one life per engine permits 11 to 401 misses across 510 urgent forecast cases, or 27 to 99 with quartile counts.

Trucks are real. Evaluation histories are randomly truncated, repair labels are proxies and capacities are hypothetical. The simulated engine linkage uses order within cohort without engine IDs.

**Verification boundary.** The offline replay verifies the aggregate service comparisons, rounded witnesses and finite controls. To reproduce the original forecast pairing and the exact-equality result, run the separate pinned source checks in the [study guide](README.md). Source checks include 96 uniqueness comparisons.

## Reproduce the calculations

Extract the ZIP and enter its study directory. Python 3.12.14 was used with assertions enabled. Both checks use the Python standard library. Optional source reconstruction and plotting may require other software as specified in the study guide.

```sh
python -B quickcheck.py
python -B replay.py
```

Compare the [short output](checks/quickcheck.txt) and [full output](evidence/replay.txt). The project ran both in fresh copies and checked that the files were unchanged. Exact rational decisions, floating-point illustrations and proof arguments have distinct roles. A successful run tests the supplied instances and implementation. It cannot establish an unrestricted proof or novelty.

On systems with GNU Coreutils, the following checks every file in the extracted directory against its recorded SHA-256 digest, apart from the manifest itself.

```sh
sha256sum -c SHA256SUMS
```

The [manuscript](paper.md) and [editable LaTeX](paper.tex) accompany the PDF. To rebuild the typeset manuscript locally, compile the LaTeX twice with XeLaTeX from the study folder. The edition uses Noto Serif, Noto Sans, Latin Modern Math and DejaVu Sans Mono.

## Open research questions

1. **Try to disprove the result.** Check the fixed confusion matrix, the overlap of the two 253-truck queues and the witnesses improving all 80 scores.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Use a time-ordered fleet cohort and fix the service limit before estimating urgent coverage. Include drivers of different readout frequencies and informative censoring.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
