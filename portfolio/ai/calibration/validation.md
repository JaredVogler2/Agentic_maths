# Reproducibility guide · Study 20

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/calibration/study.zip)

## Claim for review

Can an automated panel reproduce every model’s human point total yet disagree on thousands of individual comparisons?

Counting weak votes as ties, matching all human scores takes two or three judges on the two Arena panels, choosing per battle. On JudgmentBench, exact human recovery means and pooled scores allow at most 24 of 30 unchanged task likelihoods with machine votes alone.

**Example.** On 18,927 Arena battles the stated trio permits 8,300 to 13,736 disagreements at identical scores. On 1,530 JudgmentBench ballots, matching both means, every pooled pair histogram and 24 task likelihoods allows exactly 300 to 918 disagreements in steps of two.

## Evidence and scope

Soft-Elo (2026) scores earlier Arena outputs. The 18,927 battles form a common-coverage subset. JudgmentBench adds 1,530 lawyer choices on 2026 answers from three prompted profiles of one model. The May release was expanded to eight automatic judges in November. Selectors can use hindsight.

Exact interval checks, 32 blend optimizations and 16 sensitivity boundaries. Independent algorithms verify the minimum 17 direct overrides for all task likelihoods plus both exact JudgmentBench means, or 16 at printed precision. With hidden links, 10 plans attain the sharp guarantee of 10602/157 complete triple matches. Two enumerations exclude nine.

The new game permutes all 510 cases. The other selectors may use hindsight. Arena judges rated older answers. JudgmentBench uses 2026 outputs from three profiles of one generator. The results do not rank current systems. Linked rescoring requires source files.

**Verification boundary.** The offline checks start from supplied derived observations. Reconstructing them from the upstream releases is a separate operation. The [study guide](README.md) and [sources](SOURCES.md) specify the inputs and available controls.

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

1. **Try to disprove the result.** Reproduce the Arena total-score extremes and JudgmentBench integer certificates. Test the effect of requiring one more unchanged task likelihood.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Freeze a selector before seeing human votes on a new panel. Report coverage, individual errors, point totals and disagreement by task. Test on answers from multiple current generators.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
