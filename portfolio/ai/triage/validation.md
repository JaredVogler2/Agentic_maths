# Reproducibility guide · Study 19

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/triage/study.zip)

## Claim for review

Can a maintenance team infer urgent inspection coverage from two error scores, and how much does the number of digits matter?

On 510 urgent predictor–engine cases, the sharp maximum under two score ceilings is 488 with separate lists. Linking five forecasts to one life per engine permits exactly 11–401 misses, or 27–99 with true-life histograms by forecast quartile.

**Example.** Five predictors miss 52 cases on the same 102 urgent simulated engines. On separate lists, matching both error scores to three decimals allows up to 487 misses. Exact equality as real numbers permits only 52.

## Evidence and scope

Simulated NASA C-MAPSS engines, a July 2026 release and five fitted predictors of remaining life. The 510 cases count 102 engines five times. A separate audit keeps the five forecasts on each engine linked. Precision policies are hypothetical.

Checked 40 separate lists at both precisions. The linked ranges use 33 shared assignments and 296,015 price inequalities. A second implementation proves all three ranges unchanged with 0.01 extra on both ceilings.

The position match within cohorts has pipeline support but no engine IDs. The rule inspects the lowest fifth and uses 15 cycles as the urgency cutoff. These are simulations. Display policies are hypothetical.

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

1. **Try to disprove the result.** Check the alignment of all five forecasts in the source rows and the FD002 price certificates. Compare separate reassignments with a single assignment for each cohort.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Prespecify capacity and the urgent horizon on another fleet. Compare direct service counts with guarantees obtained from coarsened error reports. Keep individual records with their owner.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
