# PS-L026 verification spec

Model: one server, FCFS, punctual customers 1..n at t_1 = 0 <= t_2 <= ... <= t_n, gaps x_i = t_{i+1} - t_i >= 0,
service times i.i.d. Exp(1), no no-shows.
F(x) = wW sum_{i=1}^n E W_i + wI sum_{i=2}^n E I_i + wO E (C_n - T)^+ (V1: wO = 0, wW = 1 - omega, wI = omega).
Weights and T are the exact binary64 values stored in the JSON rows (e.g. wW = 1 - 0.99 = 0.010000000000000009).

Dome: no i < j with x_{i+1} - x_i < 0 and x_{j+1} - x_j > 0.

Claim type: finite (each listed instance): "the unique global minimiser of F over x >= 0 lies in the stated ball of
radius 1e-40 around the stored midpoint and is dome-shaped".

Proof structure per instance (work/A3_certify/certify.py):
1. F is convex in x (Lindley: W_i, C_n pathwise maxima of affine functions of t; sum I_i = t_n + W_n - sum_{j<n} S_j).
2. Krawczyk operator over the ball (arb, 240 bits; exact gradient/Hessian enclosures by hyper-dual numbers over arb)
   lies in the interior of the ball, so grad F (free coordinates) has exactly one zero there; active coordinates
   (x_i = 0) have dF/dx_i > 0 on the ball. Hence a KKT point, hence the global minimiser, unique.
3. The sign of every difference x_{i+1} - x_i is decided on the ball enclosures; no certified valley, and every pair
   i < j has d_i >= 0 or d_j <= 0 certified.

Independent checks (verification/):
* `check_values.py`: chain objective vs the symbolic Lindley convolution closed form (sympy; no Poisson chain, no
  memorylessness shortcut) at 46 random rational points, n = 3..5, V1 and V2 weights; agreement to 1e-40; 46 negative
  controls (perturbed points must disagree); Monte Carlo sanity (2e6 replications, n = 6).
* `check_optima.py`: for every certified optimum with n <= 5 (V1) and n <= 4 (V2, t_n < T), KKT residual < 1e-20 and
  positive-definite Hessian from the symbolic closed form, own dome test; negative controls: a 1e-6 perturbation and a
  wrong weight must fail KKT.

Limits: the symbolic cross-check covers n <= 5 only; for n >= 6 the certificate rests on one code base
(chain.py + certify.py), cross-checked numerically with float L-BFGS-B (A2) at all instances.
Re-run: `bash verification/run_all.sh` (about 5-10 minutes on one core).
