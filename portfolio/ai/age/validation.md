# Reproducibility guide · Study 14

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/age/study.zip)

## Claim for review

Does the Whittle polling rule stabilize from arbitrary starting ages for every pair of unreliable links?

For two fixed classes with success probabilities in (0,1), fluid allocations converge geometrically. For strictly increasing unbounded costs of at most polynomial growth, the per-user gap to the relaxation is O(1/sqrt(N)) and exponentially small at interior cuts.

**Example.** At reliabilities 1/8 and 63/64, even after the initial bound takes effect, slow-class attempts fall from 0.1645483833 to 0.1432162036. Some failures must lose priority. A separate two-slot example increases the short width by a factor of 129/128.

## Evidence and scope

Mathematical inputs and generated histories. Reliability is independent across devices and attempts. The long-run bounds fix the parameters. The synchronized-start example also permits reliability to vary with population size.

Checked 432 parameter settings and 720 additional cut calibrations. Another replay checks 15,822 fluid and 1,424 noisy long blocks plus 3,560 comparisons with deterministic restarts. Independent sweeps reproduce the delayed loss of priority. The synchronized-count comparison covers 72,779 exact transitions.

The general contraction can be slow. Fixed class tie precedence and independent transmissions matter. Perfect links admit a 5/126 relative gap. The square-root lower bound is against the relaxation.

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

1. **Try to disprove the result.** Attempt an adversarial interleaving of the priority lists and asymmetric transmission probabilities. Check the one-sided update and the block contraction before relying on the finite-population rate.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Compare the argument with the full journal and dissertation treatments identified in the source ledger. Check the constants on actual telemetry traces and separate the hard optimum from the relaxation.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
