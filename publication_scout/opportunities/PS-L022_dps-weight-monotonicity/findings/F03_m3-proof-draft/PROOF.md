# Proof draft: the Kim-Kim monotonicity conjecture for three classes

Status: `PROOF_DRAFT` (agent-written, 2026-10-03; not yet red-teamed by a separate agent or reviewed by a human).
Every identity and inequality below was checked in exact rational arithmetic on 599 random instances
(`verification/check_m3_proof_steps.py`), and a second, computer-algebra argument (coefficient positivity, F04 /
`work/A4_symbolic/`) proves the same statement independently of steps 5-6. Novelty is NOT confirmed: the 2022
open-problem note (Kim, Queueing Syst. 100) and Kim-Kim-Kim (ORL 2013) could not be read (see `literature/SOURCES.md`).

## Setting

M/M/1 DPS queue with M classes: Poisson arrival rates lambda_k > 0, exponential work with rate mu_k > 0, loads
rho_k = lambda_k/mu_k, rho = sum_k rho_k < 1, a := 1 - rho > 0. Weights g_k > 0. Put

    theta_k = mu_k g_k,   p_jk = theta_j/(theta_j + theta_k)   (p_jk + p_kj = 1, p_kk = 1/2),
    q_jk = rho_k p_jk (j != k).

T_k is the mean sojourn time of class k and E[N] = sum_k lambda_k T_k (Little), T^DPS = E[N]/lambda.

**Theorem 1 (M = 3).** Let mu_1 >= mu_2 >= mu_3 and let alpha, beta be weight vectors such that
mu_1 alpha_1 >= mu_2 alpha_2 >= mu_3 alpha_3 and mu_1 beta_1 >= mu_2 beta_2 >= mu_3 beta_3 (this holds in particular
when alpha_1 >= alpha_2 >= alpha_3 and beta_1 >= beta_2 >= beta_3, the hypothesis of the Kim-Kim conjecture). If
alpha_{i+1}/alpha_i <= beta_{i+1}/beta_i for i = 1, 2, then E[N](alpha) <= E[N](beta), equivalently
T^DPS(alpha) <= T^DPS(beta).

## Step 1: the FMI system in theta-form

FMI (1980), as quoted by Osipova (2008, eq. (1)):
T_k (1 - sum_j C_kj) - sum_j C_kj T_j = 1/mu_k with C_kj = lambda_j g_j/(mu_j g_j + mu_k g_k). Since
lambda_j g_j = rho_j theta_j, C_kj = rho_j p_jk, so

    (A T)_k := T_k - sum_j rho_j p_jk (T_k + T_j) = 1/mu_k.                                   (1)

A is a Z-matrix and the vector of mean sojourn times T > 0 satisfies A T = (1/mu_k)_k > 0, so A is a non-singular
M-matrix (standard criterion); hence T depends smoothly (rationally) on the weights and E[N] is a smooth function of
x = (x_1, ..., x_{M-1}), x_i = log(g_{i+1}/g_i). (Validated: `verification/ctmc_check.py`, CTMC vs FMI to 2.4e-15.)

## Step 2: reduction to partial derivatives (work/A0_reformulation.md, Lemmas 1-3)

Condition (4) is x^alpha <= x^beta coordinatewise. The hypothesis "mu_k g_k non-increasing" is the box
x_m <= log(mu_m/mu_{m+1}), m = 1, ..., M-1, a product of half-lines. On a box, order preservation follows from
monotonicity in each coordinate (move one coordinate at a time; intermediate points stay in the box). So Theorem 1
follows from: dE[N]/dx_m >= 0 at every point with theta_1 >= theta_2 >= theta_3, for m = 1, 2. Here d/dx_m
multiplies the weights of the block {m+1, ..., M} by a common factor.

## Step 3: adjoint formula (A0 Lemma 4)

Let w solve A^T w = lambda and y_k = mu_k w_k/lambda_k. Then

    dE[N]/dx_m = sum_{i <= m < j} K_ij (y_i - y_j),     K_ij = q_ij q_ji (T_i + T_j) > 0,          (2)

and y solves

    a y_j + sum_k q_jk (y_j - y_k) = mu_j,    j = 1, ..., M.                                     (3)

Proof of (2): d(lambda.T) = -w.(dA)T and (dA T)_k = -sum_j dC_kj (T_k + T_j). With g_j -> g_j e^{s_j x}
(s = indicator of the block), dC_kj/dx = lambda_j mu_k g_j g_k (s_j - s_k)/(theta_j + theta_k)^2, non-zero only for
pairs across the cut; pairing (i, j) and (j, i) gives (T_i + T_j) g_i g_j (w_i lambda_j mu_i - w_j lambda_i mu_j)
/(theta_i + theta_j)^2 = K_ij (y_i - y_j), using lambda_i lambda_j g_i g_j/(theta_i+theta_j)^2 = q_ij q_ji.
Proof of (3): write A^T w = lambda row by row, substitute w_k = lambda_k y_k/mu_k, multiply row j by mu_j/lambda_j
and use sum_l rho_l p_lj = rho - sum_l rho_l p_jl. (Both identities checked exactly: V7 in
`work/A1_exact_fmi/validate_fmi.py`, S1 in `verification/check_m3_proof_steps.py`.)

Remark (probabilistic reading): (3) says y = (aI + L)^{-1} mu, L the generator of the Markov chain on classes with
rates q_jk; that chain is reversible with respect to pi_k = rho_k/theta_k (pi_j q_jk = rho_j rho_k/(theta_j +
theta_k) is symmetric), and y_j = E_j[mu(X_tau)]/a with tau ~ Exp(a).

## Step 4: ordering lemma

**Lemma 5.** If mu_k >= mu_l and theta_k >= theta_l then T_k <= T_l.

Proof. Subtract (1) for l from (1) for k:
(T_k - T_l)(1 - sum_j rho_j p_jk) = (1/mu_k - 1/mu_l) + sum_j rho_j (p_jk - p_jl)(T_l + T_j).
Here 1 - sum_j rho_j p_jk >= 1 - rho > 0, 1/mu_k - 1/mu_l <= 0, and p_jk - p_jl = theta_j/(theta_j + theta_k)
- theta_j/(theta_j + theta_l) <= 0 for every j (including j = k, l), while T > 0. So T_k - T_l <= 0. QED.

In Theorem 1's setting (mu and theta both non-increasing) this gives T_1 <= T_2 <= T_3.

## Step 5: the M = 3 difference system

Write D_12 = y_1 - y_2, D_23 = y_2 - y_3, D_13 = D_12 + D_23, Delta_1 = mu_1 - mu_2 >= 0, Delta_2 = mu_2 - mu_3 >= 0.
Subtracting the equations (3) pairwise gives

    alpha_1 D_12 + beta_1 D_23 = Delta_1,        -beta_2 D_12 + alpha_2 D_23 = Delta_2,

with alpha_1 = a + q_12 + q_21 + q_13 > 0, alpha_2 = a + q_23 + q_31 + q_32 > 0,
beta_1 = q_13 - q_23 = rho_3 (p_13 - p_23) >= 0 (theta_1 >= theta_2), beta_2 = q_21 - q_31 = rho_1 (p_21 - p_31) >= 0
(theta_2 >= theta_3). With det = alpha_1 alpha_2 + beta_1 beta_2 > 0, Cramer's rule gives

    D_12 = (alpha_2 Delta_1 - beta_1 Delta_2)/det,
    D_23 = (alpha_1 Delta_2 + beta_2 Delta_1)/det >= 0,
    D_13 = ((alpha_2 + beta_2) Delta_1 + (alpha_1 - beta_1) Delta_2)/det >= 0,

since alpha_2 + beta_2 = a + q_21 + q_23 + q_32 > 0 and alpha_1 - beta_1 = a + q_12 + q_21 + q_23 > 0.
D_12 can be negative (F02): Osipova's sufficient condition "y non-increasing" fails in general.

## Step 6: signs of the two derivatives

Cut m = 2 (pairs (1,3), (2,3)): dE[N]/dx_2 = K_13 D_13 + K_23 D_23 >= 0.

Cut m = 1 (pairs (1,2), (1,3)):

    det * dE[N]/dx_1 = Delta_1 [K_12 alpha_2 + K_13 (alpha_2 + beta_2)] + Delta_2 S,
    S = K_13 (a + q_12 + q_21 + q_23) - K_12 (q_13 - q_23).

The Delta_1 bracket is >= 0. For S, drop a + q_21 + q_23 >= 0:

    S >= K_13 q_12 - K_12 beta_1
      = rho_1 rho_2 rho_3 p_12 [ p_13 p_31 (T_1 + T_3) - p_21 (p_13 - p_23)(T_1 + T_2) ].

By Lemma 5, T_1 + T_3 >= T_1 + T_2 > 0. It remains to show p_13 p_31 >= p_21 (p_13 - p_23) (the right side is
>= 0). Since p_13 - p_23 = theta_3 (theta_1 - theta_2)/((theta_1 + theta_3)(theta_2 + theta_3)), after multiplying by
(theta_1 + theta_3)^2 (theta_1 + theta_2)(theta_2 + theta_3)/theta_3 > 0 the inequality reads

    theta_1 (theta_1 + theta_2)(theta_2 + theta_3) >= theta_2 (theta_1 - theta_2)(theta_1 + theta_3),

and the difference of the two sides is theta_1^2 theta_3 + 2 theta_1 theta_2^2 + theta_2^2 theta_3 > 0. Hence
S >= 0 and dE[N]/dx_1 >= 0.

Both partial derivatives are non-negative on the box, so by Step 2 Theorem 1 holds. QED (draft).

## Remarks

1. **M = 2** (known: Verloop-Ayesta-Borst 2010, Prop. 6.1): here (3) gives y_1 - y_2 = Delta_1/(a + q_12 + q_21)
   >= 0 for all weights, so dE[N]/dx_1 = K_12 Delta_1/(a + q_12 + q_21) >= 0 over the whole range of g_2/g_1
   (no ordering of weights needed), in agreement with the closed form in F01.
2. **Where the difficulty is.** Osipova's proof (2008, Lemmas 7-8) needs y_1 >= ... >= y_M, which she obtains only
   under mu_{j+1}/mu_j <= 1 - rho. For M = 3, y_1 < y_2 occurs (e.g. mu_1 = mu_2 > mu_3 with g_1 > g_2: then
   D_12 = -beta_1 Delta_2/det < 0). The proof above does not need y monotone: the negative pair term
   K_12 D_12 is dominated by K_13 D_13. The infimum of [K_12 D_12 + K_13 D_13]/[K_12|D_12| + K_13|D_13|] found
   numerically is 1/3, approached when mu_1 = mu_2 ~ mu_3, g_2 = g_3 << g_1, rho -> 1 (F05/F06).
3. **Slight strengthening.** Only theta = (mu_k g_k) non-increasing is used, not g non-increasing.
4. **General M.** Steps 1-4 hold for every M; Step 5-6 are specific to M = 3. F04 certifies M = 4 by coefficient
   positivity of explicit polynomials; F06 records the general-M reduction and numerical evidence up to M = 6.

## What a referee should check first

* Step 3's derivative formula (sign conventions) - also verified against exact finite differences of E[N].
* That the FMI system (1) is the correct mean-value system for exponential DPS (FMI 1980; checked against a
  truncated CTMC for M = 2, 3, 4 in `verification/ctmc_check.py`).
* Step 2's box argument with the theta-box.
