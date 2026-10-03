# PS-L025 publication gate: specification of the computationally certified steps

Scope: Theorem A (n = 4, v_1 > v_2 > v_3 > v_4 > 0) and Theorem A′ (v_1 > v_2 ≥ v_3 ≥ v_4, v_2 > v_4) of
`manuscript/THEOREM_A_WRITEUP.md`. This file states, from the definitions, the exact property that each
computer-verified step checks. `check_minimal.py` was written from this file only (standard library,
`fractions.Fraction`; it imports no project code). `theorem_a_certificates.py` (sympy) and `verify_all.py` are the
pre-existing checkers; the gate runs all three. Written 2026-10-03 by an AI agent; every checker in this gate was
written by agents of one model family, so agreement between them is correlated evidence, not independent proof.

The gate checks computation only. It does not check the hand proofs (Prop. 2.1 uniqueness, Lemmas 1–4,
Corollary 5, the Eneström–Kakeya and Schur–Cohn arguments as written), novelty, or fidelity to [S1].

## 0. Definitions (from the write-up, Sec. 1–2; model of ADLM 2026, arXiv:2604.17127v1, Sec. 1.2)

- Workers 1..n on [0,1], order preserved, constant speeds v_i > 0. A worker strictly behind its successor moves at
  v_i; a worker at its successor's position moves at min(v_i, successor's current velocity); worker n moves at v_n.
  When worker n reaches 1 (first t with x_n(t) = 1; t = 0 if x_n = 1), the reset gives x'_1 = 0, x'_{i+1} = x_i(T).
- State: x = (x_1 = 0, x_2, x_3, x_4), 0 ≤ x_2 ≤ x_3 ≤ x_4 ≤ 1. Gaps d_k = x_{k+1} − x_k (x_5 := 1), Σd = 1.
  Zero set Z(x) = {k : d_k = 0}, glue count g = |Z|. rot(Z) = {k mod 4 + 1 : k ∈ Z}.
- r_j = v_j / v_4, s = 1 − x_4.
- Closed form (Prop. 2.1): z_n = 1, z_i = min(x_i + r_i s, z_{i+1}) (i = n−1..1), F(x) = (0, z_1, …, z_{n−1}).

Pseudocode used by every check below:

```
event_map(x, v):                         # definition-level simulation, exact rationals
    loop:
        vel[n] = v[n]; for i = n-1..1: vel[i] = v[i] if x[i] < x[i+1] else min(v[i], vel[i+1])
        t_end = (1 - x[n]) / vel[n]
        t = min(t_end, min over i with x[i] < x[i+1] and vel[i] > vel[i+1] of (x[i+1]-x[i])/(vel[i]-vel[i+1]))
        x = x + vel * t;  assert x non-decreasing (no overtaking)
        if t == t_end: return (0, x[1], ..., x[n-1])
closed_map(x, v): s = 1 - x[n]; z[n] = 1; for i = n-1..1: z[i] = min(x[i] + v[i]/v[n]*s, z[i+1]); return (0, z[1..n-1])
```

## 1. Certified steps and the exact property checked

| id | write-up step | exact property | where checked |
|---|---|---|---|
| S1 | Prop. 2.1 (closed form = blocking motion at the reset) | `closed_map(x,v) == event_map(x,v)` exactly, for every (x, v) in a finite rational sample (n = 2..5; decreasing and arbitrary speeds; forced coincidences x_i = x_{i+1}) | C0 (3000), V1 (3000, n = 2..6), M1 |
| S2 | Standard 4-cycle (Sec. 1, Sec. 8) | for every grid v with v_1 ≥ v_2 ≥ v_3 ≥ v_4: F(0,0,0,0) = (0,1,1,1), F(0,1,1,1) = (0,0,1,1), F(0,0,1,1) = (0,0,0,1), F(0,0,0,1) = (0,0,0,0) | V5 (n = 3..6), M2 |
| S3 | Face step maps M_Z (Lemma 2 table, Sec. 4) | symbolic: derived from the min formula under the rigid-phase branch choice, equal to leader formula and hand table, sum-preserving, face-invariant (11 sets Z). Numerical-exact: at regime points (all gaps off rot Z positive after M_Z), M_Z d equals the gap vector of the true map | C1 (symbolic), C5(b)/C5N/C5T (regime points) |
| S4 | Lemmas 1–2 along true orbits | Z(F x) ⊇ rot Z(x) at every step; if g(Fx) = g(x) then gaps(Fx) = M_{Z(x)} gaps(x) | C5(c), C5N, C5T, V7 (glue count, n = 3..6), M5 (Lemma 1) |
| S5 | Characteristic polynomials χ_∅, χ_1, χ_adj, χ_opp | symbolic: charpoly of every class × phase return map = (λ−1)·χ_class. Exact at grid v: the linear part of F^p restricted to the face, obtained by exact finite differences at the exceptional orbit point (two step sizes must give the same matrix, i.e. the map is affine there), has charpoly (λ−1)·χ_class(λ) with χ_∅ = λ³ + r_3λ² + r_2λ + r_1, χ_1 = λ² − Tλ + D (T = 2r_1r_3 + r_2² − r_2r_3², D = r_1²r_2), χ_adj = λ − r_1r_3, χ_opp = λ + r_2 | C2, M4 |
| S6 | Lemma E_4 (expansion) | symbolic: the Schur–Cohn quantities D−1, 1+D−T, 1+D+T, r_1r_3−1, r_2−1 and the (1−μ)q(μ) coefficients become polynomials with nonnegative coefficients after r_3 = 1+γ, r_2 = r_3+β, r_1 = r_2+α; also on the tie faces β = 0, γ = 0. Exact at grid v: the reversed polynomial μ^m χ(1/μ) passes the exact Schur–Cohn test (all roots in the open unit disk), i.e. every root of χ has modulus > 1 | C3, C4T, M4 |
| S7 | Existence and closed forms of the four exceptional orbits (Sec. 7) | symbolic: unique fixed point of each return map equals the closed form; every off-Z gap is a ratio of nonnegative-coefficient polynomials in (α,β,γ); hand decompositions of Γ, N_G, N_B, N_C, N_E, N_F, N_H. Exact at grid v: the closed-form phase vectors, iterated with the true map, are periodic with minimal period p (1, 4, 4, 2), have zero set rot^t(Z_0) in phase t, all off-Z gaps > 0, and the true-map image of phase t equals phase t+1 | C4, C5(a), C5N, C5T, C6, M3 |
| S8 | Theorem A′ tie faces | symbolic: as S6/S7 on β = 0 and γ = 0, exactly the 4 O_adj gaps carrying r_3−1 vanish at γ = 0; exact: at tie v with v_3 = v_4 every O_adj phase is a unit gap vector (on the standard cycle), and the other three orbits exist as in S7 | C4T, C5T, M3 |
| S9 | Theorem A conclusion (observed only on samples) | for random rational starts x, the exact orbit reaches g = 3 (standard cycle) or equals a state of one of the exceptional orbits, within a reset cap. Not a proof step: the theorem is proved by hand; this is a falsification test (kill criterion 4 of STATUS.md) | C5(c) (observed), M5 |
| S10 | Scope: v_2 = v_3 = v_4 excluded | at v = (2,1,1,1), (0,0,a,a) is 4-periodic for a = k/40 (C6) or a = k/10 (M6): a continuum of periodic orbits, so the exclusion is necessary | C6, M6 |
| S11 | F02 certified attracting cycles (not part of Theorem A, but in verify_all) | exact closure, minimal period, local affinity of F^p by exact difference quotients at two step sizes, ‖J^m‖_∞ < 1 for some m ≤ 64 | V4 |

## 2. Closed forms checked (write-up Sec. 7), as polynomials in r = (r_1, r_2, r_3)

```
S = r1 + r2 + r3 + 1;  x* gaps = (r1, r2, r3, 1)/S                                  # class empty, Z0 = {}
a = r1(r3-1)/(r1 r3 - 1)
O_adj phases (Z = {1,2},{2,3},{3,4},{4,1}):
   (0,0,a,1-a), (r3(r1-1), 0, 0, r3-1)/(r1 r3 - 1), (a,1-a,0,0), (0,a,1-a,0)
b = r2/(1+r2);  O_opp phases (Z = {1,3},{2,4}): (0,b,0,1-b), (b,0,1-b,0)
Γ  = r1² r2 − 2 r1 r3 − r2² + r2 r3² + 1
N_G = r1 r2 − r1 r3 − r2 + r3² − r3 + 1
N_B = r1² r3 − r1² + r1 r2 − r1 r3² − r2² + r2 r3² − r2 r3 + r2
N_C = r1² − r1 r3 − r1 + r2 r3 − r2 + 1
N_E = r1 r2 r3 − 2 r1 r3 + r1 − r2² r3 + r2² + r2 r3² − r2 r3 − r2 + r3
N_F = r1² + r1 r2² − r1 r2 r3 − r1 r2 − r1 − r2² + r2 r3² + r2 − r3² + r3
N_H = (r2 − 1)(r1 − r2 + r3 − 1)
O_1 phases (Z = {4},{1},{2},{3}), times Γ:
   (r1 N_G, N_B, N_C, 0), (0, r1 N_G, N_B, N_C), (r2 N_C, 0, N_E, N_H), (r1 N_H, N_F, 0, N_G)
```

`check_minimal.py` stores these polynomials as coefficient dictionaries {(e1,e2,e3): c} so that a single coefficient
can be mutated (negative control N3).

## 3. check_minimal.py (M1–M6) pseudocode

```
GRID  = strictly decreasing rational v with v4 = 1: all triples r1 > r2 > r3 > 1 from
        {11/10, 5/4, 3/2, 2, 5/2, 3, 4, 7, 10} (84 vectors) + near ties (1+1/1000 steps)
TIES  = v1 > v2 >= v3 >= v4, v2 > v4, at least one equality (v2 = v3 or v3 = v4)
M1: for 2000 random (n, v, x) [decreasing and arbitrary speeds, coincidences forced]: closed_map == event_map
M2: for v in GRID + TIES: standard cycle e4 -> e1 -> e2 -> e3 -> e4 (closed_map and event_map)
M3: for v in GRID + TIES, for class in (empty, one, adjacent, opposite):
        if class == adjacent and v3 == v4: assert every phase is a unit gap vector; continue
        phases = closed forms at v (Sec. 2); assert phases[t] >= 0, sum = 1, zero set == rot^t(Z0) exactly
        for t: assert gaps(F(x(phases[t]))) == phases[t+1 mod p]    (F = closed_map; also event_map)
        assert minimal period == p
        also: x* == (v1, v1+v2, v1+v2+v3) / Σv   (ADLM p. 3 formula, n = 4)
M4: for v in GRID + TIES, each existing class: B = [d*, d* + h w_1, ..., d* + h w_{m-1}] in free coordinates
        (w_j = e_{f_j} − e_{f_m}, directions in the face, sum 0); B' = F^p applied (true map);
        Q_h = B' B^{-1}; assert Q_h == Q_{h/3} (affine there);
        assert charpoly(Q) == (λ − 1)·χ_class(λ) exactly; assert Schur–Cohn(reverse(χ_class)) (all |λ| > 1)
        (opposite class at v2 = v4 is outside the hypothesis and not in TIES)
M5: for v in GRID (84) + 8 tie vectors, 8 random rational starts each: iterate closed_map up to 3000 resets;
        at each step assert Z(Fx) ⊇ rot Z(x) (Lemma 1); stop when g = 3 (STD) or x is an exceptional state (EXC);
        assert no orbit is UNDECIDED (on this grid; near ties are excluded from M5 because they are slow)
M6: v = (2,1,1,1): (0,0,a,a) has period 4 for a = k/10, k = 1..9 (scope check, S10)
Every stage counts its objects; the script exits 1 if any count is 0 or any check fails, and prints
"CHECK_MINIMAL PASS" last.
```

### Negative controls (`check_minimal.py --mutate KIND`, each must print `REJECT` and exit 1)

| KIND | mutation | expected rejection |
|---|---|---|
| `speeds_order` | M3 run on 4 vectors with v_2 < v_3 (precondition guard disabled) | the O_1 and O_adj closed forms fail (negative gap or not periodic). Note: x* and O_opp still pass there, as expected (their existence uses only Lemma 3 and positivity, which hold for these vectors); this is not a counterexample to anything claimed |
| `speeds_guard` | a non-decreasing vector given to the input guard | precondition guard rejects |
| `orbit_point` | every phase of every exceptional orbit moved inside its face (+1/10^6 on its first nonzero gap, −1/10^6 on its second) | every perturbed orbit (60 of 60 on the sample) is rejected: not periodic / x* formula mismatch |
| `poly_coeff` | coefficient of r1·r2 in N_B changed from 1 to 2 | O_1 phases not a periodic orbit (sum ≠ 1 or image mismatch) |
| `trace` | T replaced by T + r_1 in χ_1 | M4 charpoly mismatch |
| `no_blocking` | closed_map replaced by min(x_i + r_i s, 1) (no blocking) | M1 mismatch with event_map |
| `schur` | Schur–Cohn test applied to (λ − 1/2)(λ − 3) | not expanding |

The gate additionally greps the outputs of `theorem_a_certificates.py` (its own C7: 5 planted errors) and
`verify_all.py` (V1 no-blocking control, V4 perturbed start, V7 non-monotone speeds) for their controls.
