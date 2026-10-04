# PS-L071 verification specification (Part C, C5)

Written 2026-10-03 (claude/jolly-faraday-tnc5k0). The reviewer-sized checker `minimal_checker.py` implements exactly
the pseudocode below with the Python standard library only (`fractions`, `math`, `itertools`, `json`); it imports no
project code. All acceptance decisions are exact integer / rational computations; floats appear only in an
illustrative printout of the angles.

## 1. The system (from the definition)

Kuramoto / lossless power-flow equilibria on the complete graph K4 with symmetric couplings b_ik = b_ki and
injections (natural frequencies) P_1..P_4 with P_1 + P_2 + P_3 + P_4 = 0:

    P_i = sum_{k != i} b_ik sin(theta_i - theta_k),      i = 1..4.                                    (EQ)

* **Gauge.** (EQ) is invariant under theta -> theta + const; equilibria are counted modulo this rotation by fixing
  theta_4 = 0 (node 4 = reference / slack bus).
* **Redundancy.** Summing (EQ) over i gives 0 = 0 (antisymmetry of b_ik sin(theta_i - theta_k)); with
  P_4 = -(P_1 + P_2 + P_3) the i = 4 equation follows from i = 1, 2, 3, so only i = 1, 2, 3 are imposed.
* **Polynomial form.** Variables x = (s1, c1, s2, c2, s3, c3) with s_i = sin theta_i, c_i = cos theta_i, s4 = 0,
  c4 = 1, sin(theta_i - theta_k) = s_i c_k - c_i s_k:

      E_i(x) = sum_{k != i} b_ik (s_i c_k - c_i s_k) - P_i = 0,       i = 1, 2, 3
      C_i(x) = s_i^2 + c_i^2 - 1 = 0,                                  i = 1, 2, 3

  I = <E_1, E_2, E_3, C_1, C_2, C_3> in Q[x].
* **Equilibrium.** A point of V(I) = { x in C^6 : all six polynomials vanish }. Complex angles correspond
  bijectively: for complex theta_i, (s_i, c_i) = (sin theta_i, cos theta_i) satisfies C_i; conversely any (s, c) in C^2
  with s^2 + c^2 = 1 has z = c + i s != 0 (since (c + i s)(c - i s) = 1), and theta = -i log z (mod 2 pi) gives back
  (s, c). So "complex equilibria modulo rotation" = V(I), with no points at infinity involved (the count is affine).
* **Real.** A point of V(I) is real iff all six coordinates are real, i.e. iff all theta_i are real (mod 2 pi).
* **The claim (F05).** For the rational parameters in `findings/F05_twenty-real-positive-coupling/certificate_params.json`
  (all six b_ik > 0, P = (-7/50000, -49/25000, 213/100000)), |V(I)| = 20 (all simple: I is radical) and every one of
  the 20 points is real. 20 = C(6, 3) is the Baillieul–Byrnes bound for n = 4, so all complex equilibria are real.
* **Secondary (F08).** The same statement for b = N^3 + N(-7, 7, -8, 7, -7, 8), P = (6, 9, -27) at the sampled N
  (frozen: N = 20, `findings/F08_integer-family-twenty-real/family_N20.json`; the gate also rebuilds N = 18 and N = 30
  from the formula).

## 2. Counting method (pseudocode)

```
input: rationals b12,b13,b14,b23,b24,b34, P1,P2,P3; integer vector u = (u1..u6)
F  := [E1, C1, E2, C2, E3, C3]                     # from the definition above, denominators cleared
G  := Buchberger(F, grevlex s1>c1>s2>c2>s3>c3)     # fraction-free integer arithmetic
G  := minimal(G)                                   # drop elements with redundant leading monomials
# S2 audit (does not trust the pair-selection criteria used inside Buchberger)
assert for all g != h in G: NF(Spoly(g, h), G) == 0        # Buchberger criterion => G is a Groebner basis of <G>
assert for all f in F: NF(f, G) == 0                       # I subset <G>; <G> subset I by construction
# S3 finiteness and the upper bound
assert every variable x_j has a pure power x_j^a among LM(G)   # zero-dimensional
B  := standard monomials (not divisible by any LM(G));  D := |B|
# |V(I)| <= dim_Q Q[x]/I = D
# S4 cyclic vector / minimal polynomial / RUR
v_k := coordinates of NF(u^k) in basis B, k = 0..D       (u = sum u_j x_j)
A   := matrix with columns v_0..v_{D-1};  assert A invertible
solve A a = v_D          -> chi(T) := T^D - sum_k a_k T^k    (minimal polynomial of u, degree D)
solve A g_j = coord(x_j) -> x_j == g_j(u) mod I, deg g_j < D   (rational univariate representation)
# S5
assert gcd(chi, chi') == 1                                # chi squarefree: D distinct roots
# S6 back-substitution, directly against the definition
assert for all f in F: f(g_1(T), .., g_6(T)) == 0 mod chi(T)
assert sum_j u_j g_j(T) == T mod chi(T)
#   => each root r of chi gives the solution x(r) = (g_j(r)) with u(x(r)) = r: D distinct solutions; with S3,
#      |V(I)| = D exactly (and I is radical).
# S7 reality
R := number of distinct real roots of chi by a Sturm sequence (exact rationals; sign changes at -inf and +inf)
#   r real => x(r) real (g_j in Q[T]); r non-real => u(x(r)) = r non-real => x(r) non-real.  So #real = R.
output D, squarefree, R; accept the F05 claim iff D == 20 and squarefree and R == 20
```

The S6 step is independent of how chi and g_j were obtained: it alone proves at least deg(chi) distinct complex
solutions, and R of them real, from the definition. S2–S3 supply the matching upper bound D. If u happened not to be
separating the solve in S4 fails loudly (no silent fallback); a different u can be passed with `--u`.

## 3. Negative controls (must be reported with their own counts, not 20)

| file | expected | source of expectation |
|---|---|---|
| `work/A3_discriminant_search/cert/cand20_pos_den10000.json` (= F04 neighbour; F05's point rounded to 10^-4) | D = 20, 16 real | F05 rounding control |
| `findings/F02_certified-18-real-p0/certificate_params.json` | D = 20, 18 real | F02 |
| `findings/F04_positive-coupling-16-real/certificate_params.json` | D = 20, 16 real | F04 |
| `work/A3_discriminant_search/cert/third20_posP_s22_maxcv_den1000.json` | D = 20, 14 real | A3 rounding control |
| F08 formula at N = 17 (built in the gate) | D = 20, 18 real | F08 family scan |
| F05 with b12 replaced by 2*b12 (built in the gate) | must not be reported as 20 real (observed: 10) | mutation |
| tamper `rur`: g_1 + 10^-30 T | S6 assertion must fire | certificate mutation |
| tamper `drop_gb`: last element of the minimal Groebner basis removed | S2 assertion must fire | certificate mutation |

## 4. Cross-implementation checks (AI-written algorithmic cross-checks, not independent human verification)

* `verification/exact_count.py` (sympy Groebner + python-flint; two separating forms) — run in the gate when the pinned
  versions are installed (CI installs them).
* `verification/krawczyk_angles.py` (interval Krawczyk in angle variables, independent of any Groebner basis).
* Recorded msolve / Singular / PARI outputs in `findings/F05_*/` and `red_team/rt_A3/` (hashed in the manifest; not
  re-run in CI).

## 5. Hidden assumptions audited

* theta_4 = 0 gauge and dropping the i = 4 equation: justified in §1; the gate (`negative_controls.py --stage audit`)
  builds E_4 from the definition with P_4 = -(P_1 + P_2 + P_3) and checks E_1 + E_2 + E_3 + E_4 == 0 identically as
  a polynomial.
* F08: the frozen file `family_N20.json` is checked to equal the formula at N = 20.
* Positivity of the couplings is checked exactly from the JSON (all six b_ik > 0).
* The F05 instance is near a fold (smallest Jacobian singular value ~3e-5): any re-implementation must use the exact
  rationals; the minimal checker never rounds.
