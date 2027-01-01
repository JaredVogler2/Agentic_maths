# Reproducibility guide · Study 14

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/age/study.zip)

## Claim for review

When does Whittle polling of two classes stabilize, and how fast can the costs of stale information grow?

For two noisy links, fluid allocations converge geometrically. Finite mean cost under continuous individual service suffices for a per-user gap to the relaxation of order at most 1/sqrt(N) for large N, exponentially small at an interior cut.

**Example.** With M attempts per slot the kth highest priority score has all moments below min(k,M), a sharp guarantee for any fixed population. Two attempts suffice for finite Whittle cost. One attempt can give infinite optimal cost even with two identical links.

## Evidence and scope

Mathematical inputs and generated histories with independent successes. The population limit fixes two classes and tie precedence. A separate finite-population result permits more classes and population-dependent constants.

Checked 432 models, 720 cut calibrations and 17,246 long blocks. Matched 61,479 no-reset state masses. Tested 59,956 suffix bounds and 58,564 transitions with three link probabilities.

Independent noisy successes. Two classes and fixed tie precedence for the population limit. Moment constants may depend on population size. Perfect links admit a 5/126 relative gap.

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

1. **Try to disprove the result.** Check asymmetric links, the one-sided update and the second compulsory user in the tail argument. Reproduce the perfect-link counterexample before varying reliability.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Compare the journal and dissertation results cited in the ledger. Estimate costs on telemetry traces and separate the hard optimum from the relaxation.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
