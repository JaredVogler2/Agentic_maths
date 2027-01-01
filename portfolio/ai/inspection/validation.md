# Reproducibility guide · Study 16

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inspection/study.zip)

## Claim for review

How much can an inspector save by changing the next test after observing previous outcomes?

For independent fair tests the worst ratio has order n / log² n on binary trees and n / log n on positive DNF. A budget of N literal occurrences alone gives order N (log log N)² / (log N)^(5/2).

**Example.** On a constructed tree of 20,840,446 tests, every fixed sheet costs more than 12,544 tests in expectation. Exploring only reachable branches costs fewer than 38, certifying a factor above 330.

## Evidence and scope

Explicit families, exhaustive small trees and probabilistic existence arguments. All unit-cost fair constructions have independent 50% outcomes. A fixed list pays for irrelevant tests until the system answer is determined.

Exact optimizers cover 380 tree models and 498 padded formulas. Other checks cover 95,489 failure certificates, 548,864 sparse-formula cases and 215,424 literal-budget cases.

Fixed sheets cannot skip tests before certification. The joint literal-budget theorem uses at most n variables. A sharp upper bound for general read-once formulas remains open here.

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

1. **Try to disprove the result.** Check the conditional probability shift and the rare-term bound in Theorem 4. Then examine the event where the identity of a compulsory final test is uniform in the tree construction.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Compare with the exact definition of nonadaptive evaluation in the prior work. Check both term count and total literal count. A second project could allow skipping already irrelevant tests and quantify how much of the lower bound survives.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
