# F05 — fixed-(n,Delta) exact extremal audit

## Purpose
After the Gupta P2 collision, the surviving question was whether an exact extremal theorem at fixed graph size n and maximum degree Delta remained plausible.

## Exact method
`verification/fixed_n_delta_records.py` enumerates every connected labeled graph through n=6, computes:
1. exact optimal rooted spanning-tree energy by exhaustive spanning-tree enumeration;
2. exact P2/electrical-flow energy over Q by reduced-Laplacian Gaussian elimination;
3. ratio OPT_tree/P2;
4. maximum ratio grouped by (n,Delta).

This is certificate-generating arithmetic, not floating-point optimization.

## Analytic complete-graph baseline
For K_n with root 0 and unit demand at every other vertex:
- the optimal tree is the star, with energy n-1;
- by symmetry P2 sends direct/electrical flow with root potential 1 and every nonroot potential 0 under the reduced Laplacian convention for b=1, giving P2=(n-1)^2/n? 

CAUTION: this line must be checked against the solver's sign/normalization before use. The finite records show ratios K4=3/2 and K5=8/5, consistent with ratio 2(n-1)/n, hence P2=n/2 under the unit-demand convention. Do not publish the first informal potential sentence.

Correct derivation: K_n reduced Laplacian is n I - J on n-1 coordinates. For b=1, inverse sends b to 1*b, because (nI-J)1 = 1. Thus b^T L_red^{-1} b=n-1, apparently ratio 1, which conflicts with the finite record if root/nonroot demand convention differs. Therefore the complete-graph result is a mandatory implementation audit trigger rather than a theorem.

## Decision
Do NOT promote an extremal conjecture from the current small records until the P2 solver convention is reconciled analytically on K_n. The discrepancy is valuable: it indicates either the assumed electrical relaxation objective or the tree-flow demand orientation in the current exact miner is inconsistent.

This invalidates using the current fixed-(n,Delta) numerical records as publication evidence until repaired.

## Next gate
Unit tests on K3, K4, path, star, and cycle with hand-derived Laplacian energies; then rerun all records. Any earlier PS-L115 P2 ratios dependent on `split_energy` must be revalidated.
