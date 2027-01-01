# Reproducibility guide · Study 15

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inventory/study.zip)

## Claim for review

Can a fifth observation force a change of policy that looks cheaper in the fitted model and raises the actual ordering cost?

With four specified observations and a two-period lead, constant ordering wins. Any fifth value makes projection cheaper in the refitted model. Under one true law, every possible fifth draw increases cost in service.

**Example.** For 0, 1, 1, 6 and costs 1 and 2.5, take true probabilities 1/4, 1/2, 1/4 on 0, 1, 6. Given those starting counts, the conditional mean increase after refitting exceeds 5%.

## Evidence and scope

The June–September 2026 Maryland warehouse sales panel illustrates a particular four-observation event. The learning curves and order-grid results use constructed independent demand laws. Offline training on uncensored demand, online learning from sales and known-demand comparisons have different information assumptions.

A second calculation checked 9,998 states and 29,994 vertex and ray pairs. Twelve of 7,422 warehouse sales histories matched the pattern. Eleven fitted choices switch at 2.48 and all twelve at 2.50.

The service cost comparison assumes independent uncensored demand and conditions on a specified event of probability 3/16. County sales may be censored. The analysis followed the data screen. No realized cost is inferred.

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

1. **Try to disprove the result.** Reconstruct the five-sample cost curve. In the censored model, challenge the rounding of cumulative orders and the assumption that arbitrarily small positive sales are observed exactly.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Test nonzero minimum measurement precision, batch commitments and dependent demand. Compare the positive-lead proofs with recent censored-inventory results.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
