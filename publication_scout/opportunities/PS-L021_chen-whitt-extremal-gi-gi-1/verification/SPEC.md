# PS-L021 verification spec

## Objects (from Chen & Whitt preprint Extremal_Opt_040421sub.pdf, Sect. 2.1–2.2; see ../STATUS.md)
* U ~ F (interarrival), V ~ G (service), all independent, i.i.d. across customers; E[U] = 1, E[V] = ρ < 1.
* W_0 = 0, W_{i+1} = max(W_i + V_i − U_i, 0); W = steady-state limit (n = ∞).
* P_2(1, c², [0, M]): laws on [0, M] with mean 1 and second moment 1 + c² (M > 1 + c²).
* F_0 = { 0 : c²/(1+c²),  1+c² : 1/(1+c²) };  F_u = { 1 − c²/(M−1) : (M−1)²/(c²+(M−1)²),  M : c²/(c²+(M−1)²) }.
* Claim tested (line 1 of display (1)): for all G, all n in {1, 2, …, ∞}, all k >= 2,
  E[W_n(F_u,G)^k] <= E[W_n(F,G)^k] <= E[W_n(F_0,G)^k] for every F in P_2(1,c²,[0,M]).

## Checkers
| file | method | checks |
|---|---|---|
| `verify_transient.py` | sympy Rationals; full joint enumeration with the reversed max-of-partial-sums identity W_n = max(0, X_{n−1}, X_{n−1}+X_{n−2}, …) | P_2 membership of F, F_0, F_u; E[V] = ρ; the strict violation for each certificate in `certificates.json`; negative controls (n = 1 must not violate; mutated F must fail membership) |
| `../work/A1_exact_lindley/exact.py` `moment_A`, `moment_B` | Fractions; distributional Lindley recursion (A) and pathwise Lindley over the joint support (B) | agreement A = B = C recorded in `cross_impl_ABC.out` |
| `monte_carlo.py` | numpy PCG64, seeds 1000+2i / 1001+2i, R = 2e7 | MC estimates vs exact values; resolves the C1, C2 gaps (z ≈ 17); C3, C4 gaps too small to resolve by MC |
| `smoothing_bound.py` | exact rational perturbation bounds | C1, C2 survive replacing F and G by laws with continuous densities (ε = δ = 1e−5) |
| `verify_steady_state.py` (+ `../work/A2_steady_state/ss_certify.py`) | exact integer fixed-point arithmetic with directed rounding: lower chain T^n 0, upper chain T^n b from Kingman's bound b(x) = exp(−θx), θ checked by interval arithmetic | rigorous enclosures of E[W^k], k = 1..4; checks S1–S3 strictly |
| `ss_spitzer_check.py` | float64 Spitzer identity κ_j(W) = Σ_m E[(S_m^+)^j]/m (random-walk method, independent of the Lindley iteration) | values fall inside the rigorous enclosures |

## One command
`bash verify_publication.sh` (about 3 minutes on one core).
