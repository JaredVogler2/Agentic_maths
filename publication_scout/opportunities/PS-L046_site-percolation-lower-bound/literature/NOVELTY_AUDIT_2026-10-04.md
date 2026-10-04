# PS-L046 novelty and priority audit — 2026-10-04

Question: has a rigorous lower bound for nearest-neighbor Bernoulli site percolation on the square lattice surpassed van den Berg–Ermakov's 1996 bound 0.556 before this project?

## Strongest evidence located

1. **van den Berg & Ermakov (1996), Random Structures & Algorithms 8(3):199–212.**
   Their theorem proves the square-lattice site threshold is larger than 0.556. The CWI and Wiley records agree on the statement and bibliographic identity.

2. **Oberly & Wierman, "A New Upper Bound for the Site Percolation Threshold of the Square Lattice", Springer Proceedings in Mathematics & Statistics 462 (2024 publication record; DOI 10.1007/978-3-031-62166-6_9).**
   In their historical review they state that van den Berg–Ermakov's 0.556 lower bound was the most recent lower-bound improvement and that the rigorous bounds had not been improved since 1996 before their work. Their new result changes the **upper** bound, not the lower bound.

3. **Wierman, "Percolation Theory" reference article.**
   It records the rigorous interval with lower endpoint 0.556 and attributes the lower endpoint to van den Berg–Ermakov.

4. **Recent/adjacent growth-process literature.**
   Yu & Wierman (2021) use a growth-process method to improve an upper bound for cubic-lattice **bond** percolation. Wierman/Oberly's later square-lattice program is also directed at upper bounds. These are method-adjacent and should be cited, but they do not collide with a new square-site lower bound.

5. **Targeted search dated 2026-10-04.**
   Queries for "0.556788", rigorous lower bounds, van den Berg–Ermakov forward references, and 2024–2026 square-lattice site bounds found no paper claiming a rigorous lower bound above 0.556. Searches did locate later papers still using/citing 0.556 as the rigorous lower bound.

## Novelty assessment

**No prior-art collision found.** The defensible claim is narrow:

> An exact computer-assisted extension of the van den Berg–Ermakov growth-process comparison gives
> (p_c^{site}(Z^2) >= 0.556788).

The contribution is not a new percolation framework. The specific new mechanism is:
- condition on the entire adaptive tested-edge history;
- exploit that this history forms a tree, so the selected vertex's posterior is exact belief propagation;
- certify a finite invariant family of cavity-belief boxes that contains every arbitrary-depth history;
- verify stochastic domination over those boxes with exact rational arithmetic.

This is directly motivated by van den Berg–Ermakov's remark that retaining additional conditioning information could improve their result.

## Residual bibliography risk

The following should remain a human/expert gate before external novelty language:
- full forward-citation review of the 1996 article in MathSciNet/zbMATH/Google Scholar;
- primary reading of Menshikov–Pelikh 1989 for overlap in the multi-parent/growth-process mechanism;
- full reading of Yu–Wierman 2021 and related Johns Hopkins growth-process work to phrase method novelty conservatively.

Recommended wording before that gate: **"apparently improves the published rigorous lower bound; no later rigorous lower bound was found in our search."**
