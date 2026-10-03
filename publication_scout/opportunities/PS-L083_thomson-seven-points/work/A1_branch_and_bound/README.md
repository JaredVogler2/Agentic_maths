# A1 prototype interval branch and bound (cost probe, not a certificate)

Files: `bnb.py` (exact BFS branch and bound, float64 numpy, no directed rounding), `knuth_estimate.py` (stratified
Knuth tree-size estimator for the same tree), `runs_N4.jsonl`, `runs_N5.jsonl`, `progress_N5_1e-3.log`,
`knuth_estimates.jsonl`, `est_N5_1e-4_big.out`, `est_N7_1e-6.out`.

## Model being costed
Normalised space (dimension 2N-3): p0 at the north pole, p1 = nearest point to p0 on the meridian phi = 0, the rest in
increasing phi. A full proof would be (i) a local certificate on U = metric balls of radius rho = sqrt(4 delta/lambda)
around every normalised copy of the minimiser (lambda = smallest Riemannian Hessian eigenvalue mod SO(3): tetrahedron
0.6889, TBP 0.2501, octahedron 0.6035, PBP 0.009197) and (ii) a global B&B proving E > E_min + delta on every box not
inside U. Lower bound per box = max(naive pair bound, Taylor bound).

Taylor bound: E(x) >= E(c) - sum_k |dE/du_k(c)| h_k - 1/2 sum_pairs M_p |h_p|^2 with
M_p = 4/r_min^3 + 2/r_min^2. Derivation: for f = 1/|x_i - x_j|, the Euclidean Hessian on R^6 is
[[A, -A], [-A, A]], A = 3dd^T/r^5 - I/r^3, norm 2 * max|eig A| = 4/r^3; the angle Jacobian of each point has orthogonal
columns of norm <= 1; the second-derivative term of the angle chart, contracted with the point gradient (norm 1/r^2),
is a 2x2 matrix with entries bounded by 1/r^2, norm <= 2/r^2.

## Results (2026-10-03, one core)
| N | dim | delta | method | evaluated boxes | note |
|---|---|---|---|---|---|
| 4 | 5 | 1e-2 | exact BFS | 708,473 | closes in 1.4 s |
| 4 | 5 | 1e-6 | exact BFS | 1,249,139 | closes; growth with log(1/delta) only (+~15%/decade) |
| 4 | 5 | 1e-8 | exact BFS | 1,588,859 | closes |
| 4 | 5 | 0.1 | exact BFS | > 25M, open | does not close: delta near the square saddle gap (0.154) |
| 4 | 5 | 1e-2 / 1e-6 | stratified Knuth | 710,864 / 1,249,540 | estimator validated against exact counts (0.3% / 0.03%) |
| 5 | 7 | 1e-3 | exact BFS, stopped | 42,768,407 at level 35, 17.5M open | did not close in ~400 s |
| 5 | 7 | 1e-4 | stratified Knuth, frontier 1.3e5 | 1.7e10 (reps 5.9e9-3.5e10) | heavy tail |
| 5 | 7 | 1e-4 | stratified Knuth, frontier 1.5e6 | reps 5.4e11, 1.4e14, 3.2e11 (mean 4.8e13) | larger frontier finds deeper subtrees: estimates are lower bounds in practice |
| 6 | 9 | 1e-4 | stratified Knuth, frontier 1.1e5 | 5.1e10 | |
| 7 | 11 | 1e-4 | stratified Knuth, frontier 1.1e5 | 1.2e13 (reps 4.4e12-1.7e13) | |
| 7 | 11 | 1e-6 | stratified Knuth, frontier 1.1e5 | 1.9e13 (reps 1.6e13-2.1e13) | |

Throughput of the float prototype: about 1.4e5 boxes/s/core for N = 5 (numpy, vectorised), about half that for N = 7.
The N = 5 runs show that the small-frontier estimates undercount by 1-4 orders of magnitude, so the N = 7 figure
(about 2e13 boxes) is a floor, not a central estimate.
