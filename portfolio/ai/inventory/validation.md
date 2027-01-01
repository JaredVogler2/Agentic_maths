# Reproducibility guide · Study 15

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inventory/study.zip)

## Claim for review

Can a single new observation force a change in the cheaper ordering policy, regardless of its value?

With four observations of a specified shape and a two-period lead, constant ordering wins. Adding any nonnegative fifth value and refitting the empirical law makes projected inventory cheaper.

**Example.** With values 0, 1, 1, 6 and costs 1 and 2.5, constant ordering saves over 0.027 per period. After any fifth value, projection saves over 0.0013. A separate result bounds errors from fitting the wrong model.

## Evidence and scope

A public Maryland sales panel illustrates a hypothetical model with independent demand and real orders. The proof covers every nonnegative fifth observation for the specified four values. Separate results compare fully adaptive ordering and projection, including the case of a fitted forecast.

Two calculations check all 14 target certificates and eight intervals. The field screen used 118,899 rows. A second calculation using integer SQL tests matched the item codes and the November counts.

Sales can be censored. The pattern was rare. The proof assumes independent draws from the equally weighted empirical law and real orders. No realized saving is inferred. The theorem followed the data check.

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

1. **Try to disprove the result.** Recompute the lower supports and rounded upper bounds at the seven knots. Try to break the two unbounded ray arguments in Theorem 16.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Compare the adaptive error bound under exponential demand with the question in Xin and Goldberg. Check the signed-order relaxation in the separate sensitivity analysis before relying on it.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
