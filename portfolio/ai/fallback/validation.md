# Reproducibility guide · Study 17

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/fallback/study.zip)

## Claim for review

Would a third attempt still be worth its cost if the replay had to preserve the request?

Pairwise trial tables can leave the decision unresolved. A sharp bound measures how much changing requests before stopping can alter the value of any fixed cascade.

**Example.** The planned AndroidWorld comparison favored stopping at a quarter price under both designs. One secondary order reversed. Requiring the same goal through stopping removed every reversal across 39 cases.

## Evidence and scope

Separate 2025 retail and telecom, 2026 banking and October–December voice panels. The December 28 mobile release uses four harnesses around one October 17 DeepSeek build. Equivalent goal text need not imply identical device state. All assignments use stored outcomes.

Two solvers check 78 mobile endpoints. The mismatch tests include 55,980 small cascades. Other checks cover 174 text endpoints, 24 distance witnesses and 256 voice decisions.

Of 13,783 scores audited, 4,400 are shared with Study 18 and 80 serve only as aggregate checks. The December mobile release uses one October model across four harnesses. Equal goal text can hide state differences. No live retries or verifier errors were measured.

Studies 17 and 18 share 1,300 text records and 3,100 voice scores. The 13,783 and 10,800 audited records give 20,183 distinct scores after subtracting the 4,400 in common. Of these, 80 mobile scores only check a published aggregate. The studies address different questions on overlapping data.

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

1. **Try to disprove the result.** Repeat the held-out voice comparisons and reconstruct the AndroidWorld denominators. Check how the result changes when only equal goal strings are allowed.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Randomize retries with common tasks, declared state resets and a measured verifier. Keep the same target, grader and execution device.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
