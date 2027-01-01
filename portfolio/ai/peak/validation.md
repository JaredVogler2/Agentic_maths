# Reproducibility guide · Study 12

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/peak/study.zip)

## Claim for review

How many requests can a safe launch lose if a few outputs exceed their nominal lengths?

With at least two tokens per page, one extra token on any one job can cost asymptotically the square root of the batch size. The sharp bound assumes a synchronous launch, positive prompts, no sharing and individual cap feasibility.

**Example.** At 16 tokens per page, a 100-job example loses eight admissions. For 32 jobs with one possible one-token overrun, a minimum prompt of 480 guarantees at most one deletion. At 479, all 32 single deletions can fail.

## Evidence and scope

The FreeInference agent trace supplies request lengths. The experiment constructs simultaneous launches and imposes overruns. A separate finite example uses a 16-token page. The observed frequencies refer to the constructed batches.

Tests cover 18,360 profiles, 6,270 threshold examples and 21,492 clipping runs. Moving the charge changed 1,202 of 5,946 simulated group outcomes. Deferring the largest prompt maximized the common extra tokens per survivor in 5,883 groups.

The 2026 groups use recorded lengths and artificial simultaneous launches. Shared prefixes, hybrid state, additional arrivals and measured forecasting errors could change the practical risk.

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

1. **Try to disprove the result.** Construct the 479-token boundary case and exhaust all single deferrals. Shift page charging one tick and repeat. Keep the memory convention explicit in the claim.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Fit the distribution of output prediction errors on a separate time period. Replay on a serving system with measured page lifetime, prefix sharing and subsequent admissions. Account for prediction and scheduling cost.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
