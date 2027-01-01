# Reproducibility guide · Study 16

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inspection/study.zip)

## Claim for review

How closely can a fixed inspection order approach its own optimum, and how much can an inspector save by adapting the order?

The largest fixed-to-adaptive cost ratio is of order n / log² n for read-once AND/OR formulas with independent unit-cost tests. With unequal costs a polynomial approximation scheme also covers symmetric functions. Exact optimization is NP-hard for one interval rule.

**Example.** One fair 11-test formula has exact optimal costs of 3,567 / 1,024 adaptive and 5,597 / 1,024 fixed. The ratio 193 / 123 is sharp at that size. In a constructed tree of 20,840,446 tests the ratio exceeds 330.

## Evidence and scope

The worst-case construction has independent fair tests. A fixed list must pay for irrelevant tests through certification. The read-once bound permits distinct probabilities. The separate monotone DNF construction uses a probabilistic existence argument.

Exact optima for 10,551 fair shapes through 11 leaves. A separate solver checks 148 of them. The approximation tests cover 588,256 assignments. The complexity reduction matched 351 exact optimizations.

A fixed order pays for every test through certification. The approximation targets the best fixed order and involves large polynomials. The hardness proof uses two count boundaries and unequal prices.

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

1. **Try to disprove the result.** Verify first entry into a subtree, especially after a sibling was tested. Check the estimate by child counts in (11) and the contraction in (13) of the read-once supplement.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Compare prior definitions of nonadaptive evaluation. Quantify the effect of permitting irrelevant tests to be skipped. For shared controls distinguish term count from total literal count.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
