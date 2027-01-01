# Reproducibility guide · Study 20

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/calibration/study.zip)

## Claim for review

Can an automated panel reproduce every model’s human point total yet disagree on thousands of individual comparisons?

Counting weak votes as ties, matching all human scores takes at least two or three judges on the two Arena panels, choosing a judge separately per battle. Both minima are three when weak votes count as quarter preferences or full wins.

**Example.** On 18,927 battles the specified trio permits every disagreement count from 8,300 to 13,736 at an exact score match. A single rule on the seven shared judges’ votes needs 0.589917% tolerance across both panels, in expectation.

## Evidence and scope

The 2026 Soft-Elo release supplies judge assessments of earlier Arena comparisons. The 18,927 cases are a common-coverage subset. The MT-Bench application uses older records again. Assignment uses human results in hindsight.

Exact interval checks, 32 mixture solutions and 16 sensitivity boundaries. Separate checks of the common tolerance and tie histograms use all 17 original files.

Selectors can use hindsight. The 2026 judge release uses earlier answers. Reproducing local histogram bounds requires the original files. No result ranks current systems.

**Verification boundary.** The offline checks start from supplied derived observations. Reconstructing them from the upstream releases is a separate operation. The [study guide](README.md) and [sources](SOURCES.md) specify the inputs and available controls.

## Reproduce the calculations

Extract the ZIP and enter its study directory. Python 3.12.14 was used with assertions enabled. Both checks use the Python standard library. Optional source reconstruction and plotting may require other software as specified in the study guide.

```sh
python -B quickcheck.py
python -B replay.py
```

Compare the [short output](checks/quickcheck.txt) and [full output](checks/replay.txt). The project ran both in fresh copies and checked that the files were unchanged. Exact rational decisions, floating-point illustrations and proof arguments have distinct roles. A successful run tests the supplied instances and implementation. It cannot establish an unrestricted proof or novelty.

On systems with GNU Coreutils, the following checks every file in the extracted directory against its recorded SHA-256 digest, apart from the manifest itself.

```sh
sha256sum -c SHA256SUMS
```

The [manuscript](paper.md) and [editable LaTeX](paper.tex) accompany the PDF. To rebuild the typeset manuscript locally, compile the LaTeX twice with XeLaTeX from the study folder. The edition uses Noto Serif, Noto Sans, Latin Modern Math and DejaVu Sans Mono.

## Open research questions

1. **Try to disprove the result.** Recompute the human totals and the two extreme witness flows. Change the weak-vote conversion and hold the overlap set fixed. Check the one-vote projection correction before applying the likelihood argument.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Prespecify a judge router with no access to test human votes. Evaluate it prospectively on current models, including unjudged cases and subgroup disagreements. Compare both point totals and individual errors.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
