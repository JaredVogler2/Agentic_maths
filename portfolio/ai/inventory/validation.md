# Reproducibility guide · Study 15

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inventory/study.zip)

## Claim for review

Can a single projected inventory target always match the best constant order when demand is lost at stockouts?

The optimal projection costs 2.07146% more than the best constant order at lead one. A second fixed law separates them at every lead. At strict order kinks we derive the exponential rate of the gain from full adaptation.

**Example.** Demand is 1, 2 or 6 with probabilities 1/6, 1/2 and 1/3. Holding costs 31 per unit and a lost sale costs 61. The best target is 2.5. The best constant order is 2.

## Evidence and scope

Constructed demand laws with exact costs. The first law uses demand 1, 2 or 6. The all-lead example uses 1, 2 or 66. Both comparisons use an empty start and permit real orders. Numerical parameter choices were exploratory.

Checks include 254 polygons, 41,041 projection decisions, 585 dynamic-program starts, 42,880 varying-slope comparisons and 2,844 checks of the periodic projection. Three recursions agree on 15 short-lead bounds.

The examples are designed. The threshold estimate needs a bounded integer walk with upward jumps of at most one. The broader rate assumes a strict interior kink and positive probability that demand falls below the order.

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

1. **Try to disprove the result.** Reconstruct the one-period polygon certificate. Verify the two signs at reflection and the conditional history in the fixed-law bound. Test the finite-horizon supporting inequality at arbitrary real orders.
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Check the latest full projection-policy working papers. Seek a fixed smooth density preserving the strict direction, or state what additional regularity rules it out. Distinguish the known queue equivalent from the two optimized policy gaps.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
