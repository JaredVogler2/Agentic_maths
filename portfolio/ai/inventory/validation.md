# Reproducibility guide · Study 15

[Working paper](paper.pdf) · [One-page guide](validation.pdf) · [Code and instructions](README.md) · [Standalone ZIP](https://raw.githubusercontent.com/JaredVogler2/Agentic_maths/main/portfolio/ai/inventory/study.zip)

## Claim for review

Can the best projection lose to a constant order at every lead? How quickly does the gain from full adaptation shrink?

A fixed two-exponential mixture makes every projection target lose at every positive lead with integer costs. A family of sums gives the opposite sign. Theorem 7 gives the sharp rate of the improvement from full adaptation under explicit density assumptions.

**Example.** At lead one, projection costs 2.07146% more on the first example. On the three-point law of Yuan, Guan and Jiang it saves 17.85429%. Both optimize over all real targets and constant orders. The best targets happen to coincide.

## Evidence and scope

Constructed laws, empty start and nonnegative real orders. The first comparison uses demand 1, 2 or 6. Separate examples cover a fixed discrete law, smooth narrow peaks, a uniform component with exponential excess and two combinations of exponentials. The proofs distinguish optimal adaptation from a one-parameter projection.

Checks include 254 polygons, 3,520 survival coefficients, 536,064 lattice identities and 9,180 histories. The reanalysis uses 1,600 exact terms and 14,046 derivative transitions.

Constructed demand laws. The retail interpretation is illustrative. The integer-cost mixture fills only 0.53% of mean demand and the cost difference is tiny. Prior work already proves general exponential convergence.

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
