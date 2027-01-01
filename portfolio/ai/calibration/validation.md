# Reproducibility guide · Study 20

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/calibration/study.zip)

## Claim for review

What can summary scores certify about individual decisions or the best use of a fixed inspection budget?

On a completed robot batch, separate task and verdict tables guarantee 17 failures for a fixed list of 39. Eleven uniform lists raise the guarantee to 245/11 on average. Requiring twelve lowers it to 263/12. Each list has exactly 39 inspections.

**Example.** Among 389 attempts accepted by the first judge, the second judge vetoed 54 failures and 142 genuine successes. Separately, on 18,927 Arena comparisons a trio can reproduce every point total with 8,300 to 13,736 disagreements.

## Evidence and scope

Soft-Elo (2026) scores earlier Arena outputs. The 18,927 battles form a common-coverage subset. JudgmentBench adds 1,530 lawyer choices on 2026 answers from three prompted profiles of one model. The May release was expanded to eight automatic judges in November. Selectors can use hindsight. A separate paired test uses November 2026 judgments on real robot attempts. The task mix was selected, with one human label per attempt. The inspection optimization uses retrospective outcome summaries.

1,472 real robot attempts, 29 verified sections of four inspection curves and four complete menus. Checks include vote assignments on two Arena panels and 1,530 JudgmentBench lawyer choices.

The robot optimization uses outcomes reported for a past batch. Each attempt has one human label. The Arena answers are older and the legal comparisons use three profiles of a single generator. Results cannot rank future systems.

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
