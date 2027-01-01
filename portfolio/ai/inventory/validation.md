# Reproducibility guide · Study 15

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inventory/study.zip)

## Claim for review

When does the cheaper policy switch as lead time or lost-sales penalty changes? What can an inaccurate forecast cost?

For a three-point demand law, the cheaper optimized policy switches twice as the penalty moves from 2.31 to 3.53. A separate exponential mixture makes every projection target lose at every positive lead.

**Example.** At penalty 5, optimized projection saves 17.85% at lead one and between 10.46% and 10.48% at lead two. A change in penalty alone can reverse the recommendation.

## Evidence and scope

Constructed laws, empty start and nonnegative real orders. The first comparison uses demand 1, 2 or 6. Separate examples cover a fixed discrete law, smooth narrow peaks, a uniform component with exponential excess and two combinations of exponentials. The proofs distinguish optimal adaptation from a one-parameter projection.

Two calculations check price inequalities on 43,981 states. The second evaluates 129,203 vertices and as many rays. The forecast-error check covers 21,648 demand histories.

Constructed demand laws. The switch counts hold over a specified penalty interval. The retail interpretation is illustrative. The mixture fills only 0.53% of mean demand and its cost difference is tiny.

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

1. **Try to disprove the result.** Recompute the relative error bound under exponential demand and the two-period residual inequality. In the tail example check both uniform estimates (T13) and (T14).
2. **Check the contribution.** Read the [source ledger](SOURCES.md) and seek overlapping statements, assumptions or counterexamples in revisions and unpublished manuscripts. The literature screen was selective.
3. **Develop the next test.** Compare the slopes in (Y3) and the matched cost reconstruction with Section 6 of Yuan, Guan and Jiang. Decide whether the inventory policy comparison or the rate question warrants a separate treatment, citing all shared proofs.

[Research origin and AI use](AI_USE.md) · [Citation metadata](CITATION.cff) · [Series evidence guide](https://github.com/JaredVogler2/Agentic_maths/blob/main/portfolio/ai/EVIDENCE.md)
