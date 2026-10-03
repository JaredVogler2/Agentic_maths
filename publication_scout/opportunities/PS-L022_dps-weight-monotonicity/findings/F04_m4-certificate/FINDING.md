# F04 Computer-assisted certificate: the Kim-Kim conjecture holds for four classes (M = 4), and again for M = 3

Opportunity: PS-L022 · Date found: 2026-10-03 · Label: `PROOF_DRAFT` · Track(s): P

## Claim
For M = 4 (and M = 3): if mu_1 >= ... >= mu_M, rho < 1 and the weights satisfy mu_k g_k non-increasing (in particular
g non-increasing), then dE[N]/dx_m >= 0 for every m, hence the Kim-Kim inequality E[N](alpha) <= E[N](beta) holds
for every pair alpha, beta admissible in this sense with alpha_{i+1}/alpha_i <= beta_{i+1}/beta_i.
Status: computer-assisted proof draft. The argument is: reduction (F03 Steps 1-4, valid for every M) + exact
coefficient positivity of explicit integer polynomials.

## Evidence
Write mu = mu_M 1 + sum_l Delta_l 1_[1..l] (Delta_l = mu_l - mu_{l+1} >= 0) and
T = T_1 1 + sum_k (T_{k+1} - T_k) 1_[k+1..M] (non-negative coefficients by the ordering lemma). By F03 Step 3,
dE[N]/dx_m = sum_l Delta_l C_{m,l} with C_{m,l} = sum_{i<=m<j} q_ij q_ji (T_i + T_j)(h^l_i - h^l_j),
h^l = (aI + L)^{-1} 1_[1..l]. Each C_{m,l} is linear in T, so it suffices that each "T-part"
C^w_{m,l} (T replaced by w in {1, 1_[2..M], ..., 1_[M..M]}) is >= 0. With theta_M = 1, theta_k = 1 + u_k + ... +
u_{M-1} (u >= 0; degree-0 homogeneity), a = 1 - rho and rho_k free positive variables, and the explicit positive
common denominator Z = prod_{i<k}(theta_i + theta_k), the numerators
N^w_{m,l} = Z^M det(B_d) C^w_{m,l} and det(B_d Z) are integer polynomials in (a, rho_1..rho_M, u_1..u_{M-1}).
`work/A4_symbolic/positivity_ring.py M` expands them (sympy sparse rings over ZZ) and counts negative coefficients:

| M | polynomials | largest (terms) | negative coefficients | time |
|---|---|---|---|---|
| 3 | det + 12 C-parts | 278 | 0 | <1 s |
| 4 | det + 36 C-parts | 89,287 | 0 | 66 s |

Logs: `work/A4_symbolic/positivity_ring_M3.log`, `positivity_ring_M4.log`. A polynomial with non-negative
coefficients is >= 0 on the positive orthant, and det(B_d Z) is not identically zero, so det(B_d) > 0 and every
C^w_{m,l} >= 0 for all a > 0, rho > 0, u >= 0 (a wider set than the feasible one).

## Verification
* `verification/check_certificate_consistency.py M` (M = 3: 96 point/(m,l,w) cases and 20 cuts; M = 4: 108 cases and
  30 cuts): the certificate polynomials, evaluated at random positive integer points, equal Z^M det(B_d) C^w_{m,l}
  computed independently by exact Gaussian elimination on aI + L; and sum_l Delta_l C_{m,l} (with the FMI T)
  equals the exact adjoint derivative and matches exact difference quotients of E[N] at random DPS instances.
* The exact M = 4 grid (975,000 comparable pairs, F05) and 1.39M float samples show no violation.
* Caveat: the certificate rests on the same reduction (F03 Steps 1-4: FMI system, box argument, Lemma 4, Lemma 5).
  The polynomial expansion was done by one CAS (sympy); a second CAS (e.g. Singular, Mathematica, FLINT) re-expansion
  is a cheap independent check still to do.

## Novelty
As F03 (searched 2026-10-03; S1 and S4 unread). Novelty class (§10), provisional: new result (special case of a
published open question), unconfirmed.

## Caveats and open questions
M = 5: attempted with the same code (see `work/A4_symbolic/positivity_ring_M5.log`; outcome recorded in LOG.md).
The method is fixed-M only; the polynomial size grows quickly with M.

## Provenance
PS-L022 agent run, 2026-10-03. Reproduce: `python3 work/A4_symbolic/positivity_ring.py 4` (about 1 minute, one core)
and `python3 verification/check_certificate_consistency.py 4` (about 3.5 minutes). Disclosure: private.

## Promotion
Not promoted; part of the same minimum publishable unit as F03.

**Red team 2026-10-03 (separate session, same model family - correlated evidence).** positivity_flint.py and
positivity_ring.py re-run for M = 3, 4 with python-flint 0.9.0 / sympy 1.14.0: output identical to the committed
logs (0 negative coefficients). Flint polynomials matched C^w * Lm * det/s_l computed from the definitions at 180
random points (0 mismatches). M = 5 flint run completed: 81 of 81 polynomials, 0 negative coefficients
(`work/A4_symbolic/M5_flint_2026-10-03/`; single implementation). The "second CAS still to do" caveat above is
stale. See `red_team/REDTEAM_PROOF_2026-10-03.md`.
