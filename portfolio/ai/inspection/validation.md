# Reproducibility guide · Study 16

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inspection/study.zip)

## Claim for review

How closely can a fixed inspection order approach its own optimum, and how much can an inspector save by adapting the order?

For symmetric rules a polynomial approximation scheme handles unequal prices. Exact optimization is strongly NP-hard even for a central interval, near-fair bits and nearly equal prices. On read-once AND/OR formulas the worst unit-cost ratio is of order n / log² n.

**Example.** One fair 11-test formula has exact optimal costs of 3,567 / 1,024 adaptive and 5,597 / 1,024 fixed. The ratio 193 / 123 is sharp at that size. In a constructed tree of 20,840,446 tests the ratio exceeds 330.

## Evidence and scope

The worst-case construction has independent fair tests. A fixed list must pay for irrelevant tests through certification. The read-once bound permits distinct probabilities. The separate monotone DNF construction uses a probabilistic existence argument.

Exact optima for 10,551 fair shapes through 11 leaves. The approximation tests cover 588,256 assignments. The strong reduction was checked on 376 triple instances, 363 pair instances and 814 job permutations.

No skipping before certification. The approximation targets the best fixed order and involves large polynomials. The reduction uses two count boundaries and unequal prices. Its formal test count precludes a full search.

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
