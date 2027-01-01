# Reproducibility guide · Study 19

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/triage/study.zip)

## Claim for review

Can a maintenance team infer urgent inspection coverage from two error scores, and how much does the number of digits matter?

For five fitted models on four simulated cohorts, the sharp maximum number of missed urgent cases is 488 with no worse scores, 487 matching both to three decimals and 52 under exact real equality. Forecast and target lists stay fixed in each panel.

**Example.** The five predictors miss 52 of 510 urgent predictor-engine cases. Giving true-life histograms by forecast quartile cuts the three-decimal maximum to 192. On FD003 the Transformer can miss nine with both displayed scores unchanged. Ten is impossible.

## Evidence and scope

The engineering benchmark uses simulated NASA C-MAPSS engines. A July 2026 forecast release supplies five predictors. The same 102 urgent engines enter five comparisons, giving 510 predictor–engine cases. The precision policies are counterfactual reporting scenarios.

Forty reassignment witnesses pass at both forecast precisions. A dual certificate excludes the tenth miss. Exact equality gives a unique assignment of target values in 96 source checks. Synthetic pairs with identical error histograms miss zero versus 102.

The three-decimal rule is hypothetical. Exact real equality is specific to these forecast lists. Five predictors share the same 102 urgent engines, with at most 15 cycles left and capacity rounded up to one fifth.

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

1. **Try to disprove the result.** On FD003, verify one nine-miss reassignment and the certificate excluding a tenth. Check that a rounded report and exact equality are being treated as distinct constraints.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Estimate missed urgent inspections on an independent fleet at a prespecified capacity. Evaluate direct service counts or coarsened tables against the cost of a missed intervention. Keep original unit-level records with the data owner.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
