# Reproducibility guide · Study 17

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/fallback/study.zip)

## Claim for review

After two failed attempts, can pairwise trial tables tell us whether a third attempt is worth its cost?

In a finite replay with one common label law across tasks, the sharp recovery interval can cross break-even even when all three pair tables are fixed. A contrast test characterizes when this ambiguity disappears.

**Example.** In retail, product recovery is 91/185. To reach half-value break-even, the minimum total variation is 1/32 with single labels uniform, 9/256 with the first pair also uniform and 3/32 with all pairs uniform. The last recovery range is 86/185 to 96/185.

## Evidence and scope

The June 2025 retail and telecom observations and 2026 banking observations are separate finite panels. Pairing trial labels changes the replay distribution. Four November and December 2026 voice packages supply a separate test of hiding higher-order counts, with one trial per task and model. The method requires an explicit verifier and a defensible model of retries.

Exact checks cover 174 ratio endpoints and 24 distance witnesses. A 1,552-run banking panel needs fractional schedules. Two integer methods agree in 169 voice cases. At quarter value the domain rule moves from a 0.25 guarantee to −4 on held-out task families.

The voice audit uses single-trial outcomes with deliberately suppressed counts. The 8,488 scores include 3,100 shared with the resource-limits study. Live retries can carry state and may lack reliable verification.

Studies 17 and 18 share 1,300 text records and 1,800 voice scores. The 8,488 and 5,700 analyzed records give 11,088 distinct scores after subtracting the 3,100 in common. The two studies answer different questions and should not be treated as independent replications.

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
