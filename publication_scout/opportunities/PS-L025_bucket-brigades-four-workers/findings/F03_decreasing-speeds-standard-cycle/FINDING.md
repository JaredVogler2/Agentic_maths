# F03 Fastest-to-slowest teams: a four-worker analogue of ADLM Theorem 1.3 (proof draft), and a reduction for all n

> **Superseded in part (2026-10-03, run claude/jolly-faraday-ajtslt; statement-fidelity check).** "At most four" exceptional
> orbits is sharpened to "exactly four" by F06. The n = 3 claims below ("Lemma E_n is proved for n = 3", "n = 3
> (re-derivation of ADLM)") are working notes only: the write-up `manuscript/THEOREM_A_WRITEUP.md` does not re-derive
> n = 3 and the theorem statements do not depend on it. The current statements are in the write-up and F06/F07.


Opportunity: PS-L025 · Date found: 2026-10-03 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` (was `PROOF_DRAFT`; 2026-10-03 ajtslt: blind C8 reconstruction, F07 referee NO_GAP, CI gate run 37140337785) · Track(s): P

## Claim
Setting: no-station bucket brigade, constant speeds, instantaneous walk-back, blocking (ADLM 2026, Sec. 1.2).
Write x_1 = 0 <= x_2 <= ... <= x_n <= x_{n+1} := 1 for the positions just after a reset, and call gap k
(k = 1..n) the quantity d_k = x_{k+1} - x_k. Let Z(x) = {k : d_k = 0} and g(x) = |Z(x)| (the "glue count").
The **standard n-cycle** is (0,...,0) -> (1,...,1) -> (0,1,...,1) -> ... -> (0,...,0,1) -> (0,...,0)
(listing x_2..x_n); its n states are exactly the states with g = n-1.

**Theorem A (n = 4, proof draft).** Let v1 > v2 > v3 > v4 > 0. Every orbit of the reset map either
(a) reaches the standard 4-cycle after finitely many resets, or
(b) lands after finitely many resets exactly on one of at most four exceptional periodic orbits:
    the balanced fixed point (and then it started there); a 4-cycle with one zero gap; a 4-cycle with two adjacent
    zero gaps; a 2-cycle with two opposite zero gaps (each exists only if its unique candidate point is admissible).
There is no other asymptotic behaviour.
Example v = (4,3,2,1): all four exceptional orbits exist: fixed point (2/5,7/10,9/10); 2-cycle
(0,3/4,3/4) <-> (3/4,3/4,1); 4-cycle {(0,0,4/7),(0,4/7,1),(4/7,1,1),(6/7,6/7,6/7)}; 4-cycle
{(0,4/9,7/9),(4/9,7/9,1),(4/9,8/9,8/9),(2/3,2/3,8/9)}. Exact enumeration of *all* isolated periodic orbits of
period <= 6 at v = (4,3,2,1) and (5,3,2,1) finds exactly these five orbits among nonsingular pattern words (singular words excluded only by a float LP in the red team; wording corrected 2026-10-03) (standard + four exceptional) -- an
independent consistency check of Theorem A.

Contrast with n = 3 (ADLM Thm 1.3: fixed point, standard 3-cycle, one theta-cycle): for n = 4 the exceptional set
contains a **2-cycle**, so the n = 3 statement "periods 1 and n only" does not extrapolate verbatim.

**Theorem B (all n, conditional).** Let v1 > v2 > ... > vn. If Lemma E_n below holds, then the same
dichotomy holds for n workers, with at most one exceptional periodic orbit per rotation class of zero-gap sets
Z (|Z| <= n-2). Lemma E_n is proved for n = 3, 4; numerically it holds in 40,200 random (speeds, face) pairs
for n = 4..7 (smallest eigenvalue modulus 1.005; float, EXPERIMENTAL_SIGNAL).

## Proof (draft)
Let r_j = v_j / v_n and s = 1 - x_n. By F01, x'_{i+1} = y_i := min_{j >= i}(x_j + r_j s) and x'_1 = 0.

*Lemma 1 (glue is never lost; needs only v1 >= v2 >= ... >= vn).* If d_k = 0 with k <= n-1 then
d'_{k+1} = 0; if d_n = 0 then d'_1 = 0. Proof: d_k = 0 means x_k = x_{k+1}, so x_k + r_k s >= x_{k+1} + r_{k+1} s
and y_k = min(x_k + r_k s, y_{k+1}) = y_{k+1}, i.e. x'_{k+1} = x'_{k+2}. If d_n = 0 then s = 0 and
x'_2 = y_1 = min_j x_j = 0 = x'_1. Hence Z(F(x)) contains the cyclic shift Z(x)+1 and g is non-decreasing.

*Lemma 2 (rigid phase).* If g(F(x)) = g(x) then Z(F(x)) = Z(x)+1 and F is given at x by the single affine map
L_Z with pattern "worker i blocked iff d_i = 0, otherwise free" (a free worker that just reaches his successor
would create a new zero gap). So if g is constant from time K on, x_{K+n} = A_Z(x_K) where A_Z = L_{Z+n-1} ... L_Z
is affine and maps the face {d_k = 0, k in Z} into itself.

*Lemma E_n (expansion).* For every Z with |Z| <= n-2, all eigenvalues of the linear part of A_Z restricted to
the face have modulus > 1.
- Z empty, every n: the one-step linear part is the companion matrix with characteristic polynomial
  lam^{n-1} + r_{n-1} lam^{n-2} + ... + r_2 lam + r_1 (F04). Its reversal 1 + r_{n-1} mu + ... + r_1 mu^{n-1} has
  positive increasing coefficients, so by the Enestrom-Kakeya theorem all its zeros satisfy
  |mu| <= max(1/r_{n-1}, r_{n-1}/r_{n-2}, ..., r_2/r_1) < 1; hence |lam| > 1. (Enestrom-Kakeya recalled from the
  standard literature: UNVERIFIED_FROM_MEMORY as a citation, but numerically confirmed on 20,000 random cases,
  work/A2_linear_theory/linear_checks.out.)
- n = 4, |Z| = 2: the face is a segment; the return multipliers are r1 r3 (Z in the class {12,23,34,41}) and r2^2
  (class {13,24}); both > 1.
- n = 4, |Z| = 1: characteristic polynomial lam^2 - T lam + D with T = 2 r1 r3 + r2^2 - r2 r3^2, D = r1^2 r2
  (sympy, work/A3_glue_monotonicity/face4.out). Both roots have modulus > 1 iff D > 1 and |T| < 1 + D (Schur-Cohn
  on D mu^2 - T mu + 1). With r3 = 1+c, r2 = 1+c+b, r1 = 1+c+b+a (a,b,c > 0), the polynomials D-1, 1+D-T and
  1+D+T expand with all coefficients non-negative and at least one positive monomial (face_ineq.out), so they are
  positive.
- n = 3 (re-derivation of ADLM): Z empty by Enestrom-Kakeya, |Z| = 1 multiplier r1 r2 (face3.out), as in ADLM.

*Conclusion.* g is a non-decreasing integer <= n-1, so it is eventually constant. If the constant is n-1, the orbit
is on the standard cycle. Otherwise, from some K on, x_{K+tn} = A_Z^t(x_K) stays in the bounded simplex; with all
eigenvalues of modulus > 1 on the face, this forces x_K to be the unique fixed point of A_Z on the face, i.e. the
orbit has landed exactly on the exceptional periodic orbit attached to the rotation class of Z. For Z empty this is
the balanced fixed point, and since g >= 0 is already constant from time 0, the orbit started there. For n = 4 the
rotation classes with |Z| <= 2 are: {}, the four singletons, {12,23,34,41}, {13,24}: at most four exceptional orbits.

## Evidence
- work/A3_glue_monotonicity/glue.py/.out: 1,022 exact orbits (n = 3..6), glue count never decreased; all reached
  g = n-1 (max 36 resets).
- work/A1_exact_reset_map/decr.py, decr3/4/5.out: 4,600 exact rational orbits with random decreasing speeds
  (n = 3: 1,960; n = 4: 1,840; n = 5: 800) all reach the standard cycle exactly.
- work/A1_exact_reset_map/enum_cycles.py, enum_4321_K6.out, enum_5321_K6.out: exact enumeration of isolated periodic
  orbits of period <= 6 (646 resp. 311 singular words not resolved).
- work/A3_glue_monotonicity/face_maps.py (face3.out, face4.out), face_ineq.py (face_ineq.out), face_numeric.py
  (face_numeric.out).

## Verification
verification/verify_all.py V5 (standard cycle, n = 3..6) and V7 (Lemma 1 on 12,000 exact steps with the independent
event simulator; negative control with non-monotone speeds breaks it). The proof itself has been checked only by
its author (an AI agent); it needs an independent reading, in particular: the rigid-phase claim of Lemma 2 at ties,
the face-restriction computation in face_maps.py (it asserts invariance of the face), and the Enestrom-Kakeya
citation. Correlated-evidence caveat applies.

## Red-team replication (2026-10-03)
red_team/REDTEAM_2026-10-03.md: Lemmas 1, 2, E_4 and the conclusion re-derived; no gap found (Lemma 2 needs no
strictness: a tie in a free coordinate creates glue). Face polynomials reproduced by independent sympy code. 671
adversarial exact orbits: 666 reach the standard cycle, 5 land exactly on a listed exceptional orbit after one reset
(so the exceptional basins are larger than the orbits themselves, which matters for the measure-zero part). An
independent pattern-word enumeration (period <= 6) at four decreasing speed vectors finds exactly the 5 predicted
orbits, with singular words excluded by float LP only. **Hypothesis boundary:** at v = (2,1,1,1) a continuum of
neutral 4-cycles captures 20/40 orbits (F05), so strict speeds are essential. Same model family: correlated evidence.

## Novelty
Searched 2026-10-03 (literature/SOURCES.md): no n >= 4 asymptotic classification found; ADLM (Apr 2026, v1 only)
poses n >= 4 as open (p. 9). BBE99 asserts (without proof) the standard 3-cycle in Region 3 for n = 3 only.
Forward citations of ADLM could not be checked through a citation index (API rate limits): open risk.
Red team 2026-10-03: the *generic* conclusion is informal folklore. Bartholdi-Eisenstein's teaching note "Bucket
brigades: a self-organizing scheme for sharing work" (26 Feb 1998, author site, full text) says that with workers
sequenced faster to slower "Eventually the faster workers will be constantly blocked by the slowest worker". It
gives no proof and no exceptional orbits, and ADLM show the literal n = 3 version is false. The Semantic Scholar
citations endpoint returns 0 citing papers for S1 (OpenAlex still blocked).
Novelty class: new result (rigorous classification with complete exception list; the generic behaviour is folklore
since 1998), pending expert review and a full forward-citation check.

## Caveats and open questions
- Strict inequalities assumed; ADLM allow v3 = v2. Ties v_i = v_{i+1} (and v_{n-1} = v_n) are not covered.
- Theorem A gives the list of possible asymptotic behaviours (as ADLM Thm 1.3 does); it does not yet prove that the
  exceptional set has Lebesgue measure zero (plausible; a Fubini argument through rank-deficient pieces is needed).
- Existence conditions (admissibility) of the exceptional orbits as functions of v are not yet written out.
- Lemma E_n for n >= 5 is open (numerical evidence only).

## Provenance
Run claude/jolly-faraday-7qhvlh, deep-dive agent, 2026-10-03; not directed by the owner. Reproduce:
`cd work/A3_glue_monotonicity && python3 face_maps.py 4 && python3 face_ineq.py && python3 glue.py`.

## Promotion
Candidate minimum publishable unit (with measure-zero statement, tie cases and ideally general n). Not promoted yet.
