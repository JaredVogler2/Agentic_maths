# A0: local reformulation of the Kim-Kim conjecture (written 2026-10-03; elementary, checked numerically by V5)

Notation as in `deep_dive.md` §1. Fix lambda > 0 and mu_1 >= ... >= mu_M with rho < 1. E[N](g) depends on g only
through the ratios, so write g_1 = 1, g_{i+1} = g_i e^{x_i}, x = (x_1, ..., x_{M-1}) in R^{M-1}, and
Phi(x) = E[N](g(x)).

**Lemma 1 (order).** (a) g non-increasing iff x lies in the box B = (-inf, 0]^{M-1}. (b) Condition (4),
alpha_{i+1}/alpha_i <= beta_{i+1}/beta_i for all i, iff x^alpha <= x^beta coordinatewise (log is increasing).
Hence KK at (lambda, mu) says exactly: Phi is order-preserving on B for the product order.

**Lemma 2 (coordinatewise suffices).** Phi is order-preserving on B iff Phi is non-decreasing in each coordinate
separately on B. Proof of the non-trivial direction: for x <= y in B, let z^i agree with y in coordinates <= i and
with x in the others; every z^i lies in B (each coordinate comes from x or y), z^0 = x, z^{M-1} = y, and z^{i-1},
z^i differ only in coordinate i, where z^{i-1}_i = x_i <= y_i = z^i_i. Chain the one-coordinate inequalities.

**Lemma 3 (derivative form).** Phi is smooth on R^{M-1} (the FMI matrix A(g) is non-singular for rho < 1; its
solution is the unique vector of finite class means, FMI 1980; numerically confirmed by V1-V6 and the CTMC check).
So KK at (lambda, mu) iff dPhi/dx_m >= 0 on B for m = 1, ..., M-1. A strictly negative value at some x* in B gives
a counterexample: alpha = x* - h e_m, beta = x* (or x* and x* + h e_m when x*_m < 0) for small h > 0; both are in B
and satisfy (4).

**Lemma 4 (adjoint formula; generalises Osipova 2008 Lemma 7 to unequal lambda).** Write the FMI system as
(A T)_k = T_k - sum_j C_kj (T_k + T_j) = 1/mu_k with C_kj = lambda_j g_j/(mu_j g_j + mu_k g_k). Let w solve
A^T w = lambda and put y_k = mu_k w_k / lambda_k. Then

    dE[N]/dx_m = sum_{i <= m < j} K_ij (y_i - y_j),   K_ij = lambda_i lambda_j g_i g_j (T_i + T_j)/(mu_i g_i + mu_j g_j)^2 > 0.

Proof: d(lambda.T) = -w.(dA)T and (dA T)_k = -sum_j dC_kj (T_k + T_j). Multiplying the weights of the block
{m+1..M} by e^x gives dC_kj/dx = lambda_j mu_k g_j g_k (s_j - s_k)/(mu_j g_j + mu_k g_k)^2, s = indicator of the
block; only pairs (i, j) with i <= m < j contribute, and they combine to K_ij (y_i - y_j).
Consequences: (i) y_1 >= ... >= y_M at g implies dPhi/dx_m >= 0 for every m (Osipova's sufficient route);
(ii) KK can fail at g only if y is not monotone across some cut m; (iii) the M = 2 case reduces to the sign of
y_1 - y_2.

**Corner case.** Kim-Kim 2006 (as reported by S2, S3) is Phi(x) <= Phi(0) for x in B: the comparison of any
ordered weight vector with PS (beta = (1, ..., 1), the corner x = 0).
