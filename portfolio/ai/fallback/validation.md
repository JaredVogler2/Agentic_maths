# Reproducibility guide · Study 17

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/fallback/study.zip)

## Claim for review

Can a backup still be worth its cost when the primary agents or requests change?

Even all pairwise trial tables can leave the decision to fund a third attempt unresolved. A separate 2026 voice replay measures what happens when request families are held out.

**Example.** One backup went from last on the earlier pair’s 106 definite joint failures to first on the December pair’s 45. Withholding one family changed the total by five net units.

## Evidence and scope

The 2025 retail and telecom panels and 2026 banking panel are separate. The extended analysis of eight October to December 2026 voice packages reuses the same four backups against two primary pairs. These are retrospective assignments of recorded outcomes.

The text checks cover 174 endpoints and 24 distance witnesses. An independent solver retests 256 voice decisions. With two or three affected families, a fourth call adds under 0.0895 success units over 900 requests at a quarter price in the stated audit model.

The 12,075 scores include 4,400 shared with Study 18. Each voice package supplies at most one outcome per request. The same backups appear in both comparisons. No live retries or audit errors were observed.

Studies 17 and 18 share 1,300 text records and 3,100 voice scores. The 12,075 and 5,700 analyzed records give 13,375 distinct scores after subtracting the 4,400 in common. The studies address different questions on overlapping data.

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

1. **Try to disprove the result.** Reconstruct the recovery numerator and denominator for each schedule. Check that the marginal restrictions and the single coupling across tasks match the deployment question.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Randomize a new retry experiment with common tasks, declared state resets and a measured verifier. Record codependencies across the three attempts and compare the observed rescue rate with the finite bounds.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
