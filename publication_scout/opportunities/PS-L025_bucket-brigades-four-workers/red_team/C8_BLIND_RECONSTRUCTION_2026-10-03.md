# C8 blind independent reconstruction: PS-L025 Theorem A (n = 4, decreasing speeds)

Date: 2026-10-03 · Agent: Part C, C8 blind reconstruction subagent · Verdict: **NO_GAP** (and see the sharpening in §6)

## 0. Blindness protocol (what I read and what I did not)
Read: `lead.md`; `findings/F01_exact-map-baseline/FINDING.md` (all of it); the `## Claim` section of
`findings/F03_decreasing-speeds-standard-cycle/FINDING.md`. I stopped at the line `## Proof (draft)`, using
`sed -n '/## Claim/,/## Proof (draft)/p'`. Also read the source paper (below).
Not read: the F03 proof, `deep_dive.md`, `STATUS.md`, `work/` (none of it, A3 included), and any existing file in
`red_team/` (`REDTEAM_2026-10-03.md`, `replication/`). All code in `red_team/C8_blind/` is mine and imports nothing
from the project.

Source used:
- [S1] Y. Alghouass, A. Driouch, M. Lagmah, F. Meunier (2026). "Bucket Brigades: Uniqueness of the Fixed Point and
  Three-Worker Asymptotics". arXiv:2604.17127v1 [math.DS], submitted 2026-04-18. https://arxiv.org/abs/2604.17127.
  Accessed 2026-10-03. Inspection level: **full text** of Sec. 1-2.1 and the start of Sec. 2.2 (pdftotext of the PDF);
  metadata (authors, title, date) checked against the arXiv API. I used Sec. 1.2 (model, ODE in 1.2.2, reset
  function in 1.2.3), Theorem 1.3 (n = 3, v3 <= v2 < v1) and the fixed-point formula after Theorem 1.1.

## 1. Model and reset map (rebuilt from [S1] Sec. 1.2)
Workers 1..n are on [0,1] with constant speeds v_i and no overtaking. A free worker moves at v_i. A worker who has
caught worker i+1 moves at min(v_i, speed of i+1). When worker n reaches 1 there is a reset: worker n takes over
worker n-1's item at its position, ..., and worker 1 goes back to 0. The state just after a reset is
x = (x_1 = 0, x_2, ..., x_n), with 0 <= x_2 <= ... <= x_n <= 1.

**Derivation.** Write y_i(t) for the trajectories. Then y_n(t) = x_n + v_n t, and the reset comes at
T = (1 - x_n)/v_n. I claim y_i(t) = min(x_i + v_i t, y_{i+1}(t)) on [0,T], by downward induction. Suppose
y_{i+1} is concave and piecewise linear. While worker i is free it is on the line x_i + v_i t. Once it meets
y_{i+1}, it can leave again only if the slope of y_{i+1} rises above v_i, and concavity rules that out. So it stays
on y_{i+1}, and y_i is the min of a line and a concave function, hence concave. Put s := 1 - x_n (= v_n T) and
r_j := v_j / v_n. The positions at the reset are z_n = 1 and z_i = min(x_i + r_i s, z_{i+1}), and the new state is
x'_1 = 0, x'_{i+1} = z_i:

    x'_{i+1} = min( 1, min_{i <= j <= n-1} ( x_j + r_j (1 - x_n) ) ),  i = 1..n-1.

This agrees with the formula in F01. **Check:** `C8_blind/bbmap.py` has an independent event-driven exact simulator
of the ODE in [S1] 1.2.2 (it tracks clusters and catch-up events). It matches the closed form on 20,000 resets
(n = 2..6, half with arbitrary speed orders, 30% of starts with forced ties): 0 mismatches (`check_map.out`).

**Gap coordinates.** d_k = x_{k+1} - x_k for k = 1..n, with x_{n+1} = 1. So d_n = s, the gaps sum to 1, Z(x) = {k : d_k = 0}
and g = |Z|. A gap vector with g = n-1 is a unit vector e_k. Under the map, e_n (everyone at 0) goes to e_1, because
r_j > 1 sends everyone to 1. Each e_k with k < n has d_n = 0, so nothing moves and the gaps just rotate. These are
exactly the 4 states of the standard cycle.

## 2. Proof of Theorem A (written from scratch)
Assume v1 > v2 > v3 > v4 > 0, so r1 > r2 > r3 > r4 = 1. Let rot(k) = k+1 mod n, on {1..n}.

**Step 1 (zero gaps propagate: Z(x') ⊇ rot(Z(x))). PROVED, for all n, needing only v_k >= v_{k+1}.**
- Take k <= n-1 with d_k = 0, so x_k = x_{k+1}. Then z_{k+1} <= x_{k+1} + r_{k+1}s <= x_k + r_k s, which gives
  z_k = min(x_k + r_k s, z_{k+1}) = z_{k+1}, i.e. d'_{k+1} = 0.
- If d_n = 0, then s = 0 and z_1 = min(0, ...) = 0, i.e. d'_1 = 0.

So g is nondecreasing and bounded by n-1, and it is eventually constant, equal to g*. When |Z'| = |Z| the
inclusion becomes an equality, so from some time t0 on, Z_{t+1} = rot(Z_t) exactly.

**Step 2 (the map is linear when no new glue appears). PROVED, for all n.** Let L(i) be the leader of i's cluster,
the largest j >= i with d_i = ... = d_{j-1} = 0. If Z' = rot(Z), then z_i = x_i + r_{L(i)} s for every i.
Downward induction:
- A leader i < n has d_i > 0. If z_i = z_{i+1} we would get i+1 ∈ Z' = rot(Z), i.e. i ∈ Z, a contradiction. So
  z_i = x_i + r_i s.
- A non-leader has z_i = z_{i+1} by Step 1 and x_i = x_{i+1}.

In gap coordinates this means:
- If n ∈ Z, then d' = rot(d).
- Otherwise, d'_1 = r_{L(1)} d_n and d'_k = d_{k-1} + (r_{L(k)} - r_{L(k-1)}) d_n for k = 2..n.

Each step map preserves the sum of the gaps and depends only on Z. Every deviation from this formula (a cluster
catches the next one, possibly exactly at time T, or worker n-1's cluster reaches 1) creates a zero at a position
outside rot(Z). So the "no new glue" regime is exactly the set where this linear map gives strictly positive gaps at
every position outside rot(Z). Once Z' = rot(Z), there are no hidden case splits.

**Step 3 (there are four rotation classes of faces for n = 4).** Classes with |Z| <= 2:
- Z = ∅, period p = 1;
- {k}, p = 4;
- {k, k+1} (adjacent), p = 4;
- {k, k+2} (opposite), p = 2.

From time t0 on, the orbit sits at phase Z0 every p steps, and P = composite of the p step maps is one fixed affine
map of the face F(Z0) = {d_k = 0 for k ∈ Z0, Σd = 1} into itself.

**Step 4 (Lemma E for n = 4: every eigenvalue of P on the direction space of F has modulus > 1). PROVED.**
The characteristic polynomials (sympy, `faces.py`/`faces.out`; checked by exact finite differences of the true map
at v = (4,3,2,1), `fd_check.out`) are:
- Z = ∅: λ^3 + r3 λ^2 + r2 λ + r1. Its reversal q(μ) = 1 + r3 μ + r2 μ^2 + r1 μ^3 satisfies
  (1-μ)q(μ) = 1 + (r3-1)μ + (r2-r3)μ^2 + (r1-r2)μ^3 - r1 μ^4, and every coefficient is positive. If q(μ) = 0 with
  |μ| >= 1, then r1|μ|^4 <= 1 + (r3-1)|μ| + (r2-r3)|μ|^2 + (r1-r2)|μ|^3 <= r1|μ|^3 <= r1|μ|^4. Equality forces
  |μ| = 1 with all terms aligned, so μ = 1, but q(1) > 0. So every root has |μ| < 1 and every |λ| > 1. This is the
  Eneström–Kakeya argument, and it works verbatim for every n.
- Z = {k}: λ^2 - bλ + P with P = r1^2 r2 > 1 and b = 2r1r3 + r2^2 - r2 r3^2. If the roots are complex,
  |λ|^2 = P > 1. If they are real, both lie outside the unit disk iff P > 1 and |b| < 1 + P (Schur–Cohn). The
  identities below are checked symbolically in `lemmaE.py`:
  - 1 + P - b = (r2-1)(2r1r3 - r2 - 1) + r2(r1-r3)^2 > 0, because r1r3 > r2 >= 1 gives 2r1r3 > r2 + 1;
  - 1 + P + b = 1 + 2r1r3 + r2^2 + r2(r1^2 - r3^2) > 0.
- Z = {k, k+1}: λ = r1 r3 > 1.
- Z = {k, k+2}: λ = -r2, |λ| > 1.

**Step 5 (an orbit trapped on a face lands exactly; asymptotic-only convergence is impossible). PROVED.**
P is affine with linear part A, and A - I is invertible (1 is not an eigenvalue), so P has a unique fixed point d* in
the affine hull. For k >= 0, d_{t0+kp} - d* = A^k (d_{t0} - d*), and the left side stays bounded because the state
space is compact. All eigenvalues of A have modulus > 1, so ||A^{-k}|| → 0 and hence d_{t0} = d*. The orbit is
**exactly** on the periodic orbit from time t0 on, a finite time. It cannot approach an exceptional orbit only
asymptotically: such an orbit would eventually have constant g, and then it would already be on the orbit. The
candidate is admissible iff its p iterates all have strictly positive gaps off Z (`exceptional.py` tests this with
the true map). For Z = ∅ we have g* = 0, so g = 0 at all times and x_0 is the balanced fixed point; this is the
claim's "(and then it started there)".

**Step 6 (conclusion).** If g* = 3, the orbit has reached the standard 4-cycle after finitely many resets. If g* <= 2,
Steps 3-5 put the orbit exactly on the exceptional orbit of its rotation class after finitely many resets. Each class
has at most one such orbit, so there are at most four. The orbit periods are 1, 4, 4, 2: the Z-pattern has exact
period p, and the orbit's period is a multiple of p that divides p. This is exactly the statement of Theorem A
(a)/(b), including "no other asymptotic behaviour".

**Attacks that failed (no gap found):**
- Ties in Step 1 and boundary catches at time exactly T: these produce a zero gap, so they count as new glue.
- Worker n-1 reaching 1: this gives z_{n-1} = 1, d'_n = 0, which is new glue unless n-1 ∈ Z.
- Rotation steps with s = 0: their eigenvalues have modulus 1, but they are included in P, and P is what Lemma E
  covers.
- Faces with the same |Z| but a different class: this is impossible, because the class is invariant once Z' = rot(Z).

## 3. Steps proved / not proved
| Step | Status |
|---|---|
| Reset-map formula (min form) | PROVED (concavity induction) and cross-checked against an independent event simulator (20,000 resets) |
| Z' ⊇ rot(Z), g nondecreasing | PROVED (all n) |
| Leader formula on constant-Z regime; no hidden pieces | PROVED (all n) |
| Lemma E, n = 4, all 4 classes | PROVED (explicit polynomials; Eneström–Kakeya for ∅; Schur–Cohn plus two SOS-type identities for {k}) |
| Bounded + expanding ⇒ exact landing in finite time | PROVED |
| Exceptional orbits exist ("at most four") | Upper bound PROVED. Existence: fixed point always. Opposite (0,0,b,b) with b = r2/(1+r2) and adjacent (0,0,0,a) with a = r1(r3-1)/(r1r3-1) verified admissible by hand for all decreasing speeds. One-zero class: admissible at all 1500 random decreasing exact-rational speed vectors (`admissibility_scan.out`), not proved |
| Theorem B (general n) | Not attempted beyond noting that Steps 1, 2, 5 and the Z = ∅ case of Lemma E hold for all n. The remaining classes of Lemma E_n are the only open input, consistent with the Claim's "conditional" wording |

The characteristic polynomials come from a sympy computation of my own face formula. The only by-hand derivation is
the Z = ∅ case; the other three were confirmed independently by exact finite differences of the true map at one
speed vector. Errors in the symbolic face composition would therefore show up there. They did not.

## 4. Numerical test protocol (exact rationals, own code: `C8_blind/simulate.py`, output `simulate.out`)
**Speeds.** 16 decreasing speed vectors with v4 = 1:
- (4,3,2,1), (5,3,2,1), (10,3,2,1), (100,99,2,1), (3,2,3/2,1), (2,19/10,9/5,1);
- near ties: (11/10,21/20,101/100,1), (1003/1000,1002/1000,1001/1000,1), (7/2,3499/1000,2,1), (5,2,1999/1000,1),
  (5,3,1001/1000,1);
- 5 random rational vectors.

**Orbits per vector:**
- 150 uniformly random rational starts, with denominators 7, 60 or 997;
- 30 random starts on faces Z0 ∈ {{1},{2},{1,2},{2,3},{1,3},{2,4}};
- every exact exceptional point, plus a 10^-6 perturbation of it inside its face;
- exact preimages of exceptional points to depth 3, found by random back-solving and checked with the true map.

**Per orbit:** iterate the true map for up to 3000 resets. Classify as STD (g = 3, after which a period-4 closure is
asserted), EXC (an exact hit on a computed exceptional point, after which periodicity is asserted) or NEITHER. At
every step, also check (M) Z' ⊇ rot(Z) and (F) that the leader formula holds whenever Z' = rot(Z).

**Results (4048 orbits):**
| kind | STD | EXC (exact) | NEITHER within 3000 |
|---|---|---|---|
| random (2400) | 2370 | 10 | 20 |
| face starts (480) | 478 | 1 | 1 |
| exact exceptional points (176) | 0 | 176 | 0 |
| perturbed exceptional (176) | 165 | 0 | 11 |
| exact preimages, depth 1-3 (816) | 0 | 816 | 0 |

Totals: 3013 STD, 1003 EXC, 32 NEITHER.
- **Check violations (M)/(F): 0.**
- Maximum resets before reaching STD: 2918. Exceptional hits came at most 4 resets after the start.
- **All 32 NEITHER orbits are at the 0.1% near-tie vector** (1003/1000, 1002/1000, 1001/1000, 1), where expansion
  rates are about 1 + 10^-4. At step 3000 every one of them sat on some face and was exactly **different** from that
  face's candidate (exact test). Theorem A then forces it to leave the face.
- A NON-EXACT continuation (Decimal, 150 digits; zero gaps arise structurally through min/copy) took all 32 to the
  standard cycle within at most 10,551 further resets (`neither_states.json`). This continuation is float-like
  evidence only.
- No orbit converged to an exceptional orbit without landing on it.
- Example v = (4,3,2,1): the candidates computed independently from the face equations reproduce the Claim's four
  exceptional orbits **exactly**: fixed point (2/5,7/10,9/10); 2-cycle (0,3/4,3/4) ↔ (3/4,3/4,1); 4-cycle
  {(0,0,4/7),(6/7,6/7,6/7),(4/7,1,1),(0,4/7,1)}; 4-cycle {(0,4/9,7/9),(2/3,2/3,8/9),(4/9,8/9,8/9),(4/9,7/9,1)}.
  The true map confirms each periodic orbit. Linear parts at these orbits: one-zero trace 13, det 48 (complex pair,
  |λ| = √48); adjacent 8; opposite -3; fixed point charpoly λ^3 + 2λ^2 + 3λ + 4.

## 5. Caveats
- The only inputs to the proof are the closed-form map and elementary algebra. sympy was used to compose the face
  maps and to check the identities, and its output was cross-checked by exact finite differences at one speed vector.
- Random starts land exactly on exceptional orbits only through small-denominator coincidences (10 of 2400). For
  random rationals this is not measure-theoretically meaningful.
- I did not attempt a literature search. Novelty is out of scope for C8.

## 6. Verdict and suggested sharpening
**NO_GAP.** My blind reconstruction gives a complete proof of Theorem A as stated, including the literal
"lands after finitely many resets exactly". The argument (glue monotonicity, then a linear map once glue is
constant, then expansion, then exactness) rules out asymptotic-only convergence.

Suggested sharpening, optional: "at most four" can probably become "exactly four". The fixed point, adjacent and
opposite orbits are admissible for all v1 > v2 > v3 > v4 (closed forms above). The one-zero orbit was admissible in
1500/1500 exact random tests, but that case is unproved.

Code: `red_team/C8_blind/`:
- `bbmap.py` (map + event simulator), `check_map.py`;
- `faces.py`, `lemmaE.py`, `fd_check.py`;
- `exceptional.py`, `simulate.py`, `admissibility_scan.py`;
- outputs `*.out`, `neither_states.json`.

Reproduce: `python3 simulate.py 3000` (about 4 min on 1 core).

## Comparison with the project proof
Date 2026-10-03. Comparison and adversarial-review agent (not blind). I read the F03 `## Proof (draft)` through
`## Provenance`, `work/A3_glue_monotonicity/` (glue.py/.out, face_maps.py, face3.out, face4.out, face_ineq.py/.out,
face_numeric.py/.out) and `red_team/REDTEAM_2026-10-03.md`. Same model family as both authors, so agreement is
correlated evidence (brief §9.4). No literature was consulted for this section. No new sources.

### Step table
| # | Step | Project proof (F03) | Blind proof (§2 above) | Agreement / difference | Justified? |
|---|---|---|---|---|---|
| 0 | Reset map x'_{i+1} = min_{j>=i}(x_j + r_j s) | Imported from F01 (derivation in deep_dive.md) | Re-derived by concavity induction; event simulator, 20,000 resets | Same formula. The blind derivation is self-contained | Yes (both) |
| 1 | Glue is never lost: Z(Fx) ⊇ Z(x)+1 | Lemma 1, three cases (k<=n-2, k=n-1 via y_n = 1, k=n via s=0) | Step 1, same cases (z_n = 1 handles k=n-1) | Identical argument. Both use only v_k >= v_{k+1} | Yes |
| 2 | Rigid phase: constant g ⇒ Z' = rot(Z) and F = L_Z (leader/pattern map) | Lemma 2: "worker i blocked iff d_i = 0". The tie remark is in the red team (a tie in a free coordinate creates glue) | Step 2: leader formula by downward induction, with the explicit gap-coordinate formula; "no hidden case splits" | Same content. The blind version writes the gap formula explicitly. The project's is in x-coordinates (pattern p_i) | Yes. I re-tested it adversarially (below) |
| 3 | Rotation classes for n = 4 | {}, singletons, {12,23,34,41}, {13,24} | Same four classes, with periods 1, 4, 4, 2 | Same | Yes |
| 4a | Lemma E, Z = ∅ | One-step companion λ^3+r3λ^2+r2λ+r1. Eneström–Kakeya **cited from memory (UNVERIFIED_FROM_MEMORY)** | Same polynomial. **Self-contained proof** via (1−μ)q(μ), valid for every n | The blind step removes the project's only unverified citation. I re-checked that proof line by line: it is correct (equality forces abs(μ) = 1, the terms aligned and μ = 1, but q(1) > 0) | Yes. The citation dependency can be dropped |
| 4b | Lemma E, Z = {k} | λ^2 − Tλ + D from sympy (face_maps.py). Positivity of D−1, 1+D±T via the substitution r3=1+c, r2=r3+b, r1=r2+a with nonnegative coefficients | Same polynomial from own sympy. Positivity via two explicit identities | Different positivity certificates, same conclusion. Both are sympy-composed. **This was the blind agent's weakest step** (only finite-difference checks at one v) | Yes. Now independently confirmed (below) |
| 4c | Lemma E, adjacent pair | multiplier r1r3 (4-step return) | λ = r1r3 | Same | Yes |
| 4d | Lemma E, opposite pair | multiplier r2^2 (4-step return) | λ = −r2 (2-step return) | Consistent: (−r2)^2 = r2^2. The blind form also shows the orientation reversal | Yes |
| 5 | Bounded + expanding ⇒ exact landing at the unique fixed point of the face return | "Conclusion": x_{K+tn} = A_Z^t(x_K) bounded ⇒ fixed point | Step 5: same, with ‖A^{−k}‖ → 0 written out. It also states that asymptotic-only convergence is impossible | Same | Yes |
| 6 | Z = ∅ ⇒ the orbit started at the fixed point | g >= 0 is constant from time 0 | Same | Same | Yes |
| 7 | "At most four" | One orbit per class, from the uniqueness of the fixed point (1 is not an eigenvalue) | Same. Also proves existence for the fixed-point, adjacent and opposite classes | Same upper bound | Yes |
| 8 | Existence of the one-zero-gap 4-cycle | Not addressed (caveat "admissibility not written out") | Observed 1500/1500, not proved | Both open. **Closed here** (below) | Now yes |
| 9 | Exact enumeration (period <= 6) "finds exactly these five" (Claim text) | 646/311 singular words left unresolved. The red team resolved them only with a float LP | Not used | This is consistency evidence, not a premise of Theorem A. The wording "exact enumeration of *all* isolated periodic orbits" slightly over-states it. Suggest "nonsingular pattern words" | Not needed for the theorem |

Neither argument contains a step the other could not justify. The proofs are essentially the same proof, written
independently. They differ only in two places: the positivity certificate for Lemma E{k}, and the self-contained
Eneström–Kakeya step in the blind version.

### Attack on the weakest step (Lemma E for nonempty Z, and the rigid-phase lemma at ties)
All code is mine and imports neither the project's code nor the blind code. It is in the session scratchpad
(`.../scratchpad/c8cmp/`: hand.py, adm.py, truecheck.py, ties.py). That path is not persistent. The orchestrator may
copy it, but this section records the essential formulas so they can be reproduced.

1. **Singleton return map derived by hand** in gap coordinates (d1..d4, sum 1). Each formula comes from the leader
   rule z_i = x_i + r_{L(i)} s, with r4 = 1:
   - Z={1}: d' = (r2 d4, 0, d2 + (r3−r2)d4, d3 + (1−r3)d4);
   - Z={2}: d' = (r1 d4, d1 + (r3−r1)d4, 0, d3 + (1−r3)d4);
   - Z={3}: d' = (r1 d4, d1 + (r2−r1)d4, d2 + (1−r2)d4, 0);
   - Z={4}: d' = (0, d1, d2, d3).

   Composing Z4→Z1→Z2→Z3 and restricting to the direction space {d4 = 0, Σd = 0} gives exactly
   λ^2 − (2r1r3 + r2^2 − r2r3^2)λ + r1^2 r2. This matches the project and the blind result. Both identities in the
   blind §2 Step 4 hold symbolically.
2. **Finite differences of the true map at 400 random exact-rational strictly decreasing speed vectors.** The true
   map is computed directly as z_i = min(x_i + r_i s, z_{i+1}). Denominators are 7, 10, 97, 1000 and 10^6, which
   includes near-ties. Exact differences use ε = 10^−12, and linearity is checked at ε and 2ε, so the piece is
   unchanged in all 400 cases. Results: the trace and determinant of the singleton return equal T and D exactly; the
   adjacent multiplier equals r1r3; the opposite 2-step multiplier equals −r2. **0 mismatches.** This removes the
   "one speed vector only" caveat on the sympy polynomials.
3. **Rigid-phase lemma at engineered ties.** I tested 20,000 exact states. 9,627 of them were built so that a free
   worker catches his successor exactly at the reset time T. Across them, 4,307 steps had constant g, and in every
   one F(x) equals the leader formula. Glue was never lost. **0 violations.** Every exact catch at T created a new
   zero gap, as both proofs require.
4. **Existence of the one-zero-gap 4-cycle for all v1 > v2 > v3 > v4 (closes the blind open issue 1).** The unique
   fixed point of the singleton return on the face {d4 = 0} has gaps (a, b, c, 0) with common denominator
   Δ = 1 + D − T = r1^2 r2 − 2r1r3 − r2^2 + r2r3^2 + 1. The numerators are:
   - a: r1(r1r2 − r1r3 − r2 + r3^2 − r3 + 1);
   - b: r1^2 r3 − r1^2 + r1r2 − r1r3^2 − r2^2 + r2r3^2 − r2r3 + r2;
   - c: r1^2 − r1r3 − r1 + r2r3 − r2 + 1.

   The nonzero gaps of the other three phases have numerators:
   - r2·(numerator of c);
   - r1r2r3 − 2r1r3 + r1 − r2^2 r3 + r2^2 + r2r3^2 − r2r3 − r2 + r3;
   - (r2−1)(r1−r2+r3−1);
   - r1(r2−1)(r1−r2+r3−1);
   - r1^2 + r1r2^2 − r1r2r3 − r1r2 − r1 − r2^2 + r2r3^2 + r2 − r3^2 + r3;
   - r1r2 − r1r3 − r2 + r3^2 − r3 + 1.

   After the substitution r3 = 1+γ, r2 = r3+β, r1 = r2+α, the denominator and every numerator become nonzero
   polynomials with **only nonnegative coefficients** (sympy, adm.py), so each is strictly positive for
   α, β, γ > 0. Every gap off rot(Z) is therefore strictly positive in every phase, and the leader formula is the
   true map along the orbit. This is confirmed directly: at all 400 speed vectors of item 2, the true map closes the
   orbit exactly with period 4, singleton Z-sets and four distinct phases. At v = (4,3,2,1) it reproduces the
   Claim's orbit {(0,4/9,7/9),(4/9,7/9,1),(4/9,8/9,8/9),(2/3,2/3,8/9)}. The same 400 vectors also confirm the blind
   closed forms for the other classes: the balanced fixed point (all gaps > 0); the adjacent orbit from (0,0,a),
   a = r1(r3−1)/(r1r3−1); and the opposite 2-cycle from (0,b,b), b = r2/(1+r2). These are exact-rational tests of the
   blind agent's hand proofs, not new proofs.
   **Consequence:** "at most four" can be sharpened to **"exactly four"** exceptional periodic orbits for every
   strictly decreasing speed vector. This is proved symbolically here, by the same model family, and still needs a
   human check.
5. **The 32 NEITHER orbits at (1003,1002,1001,1000)/1000.** These are no evidence against the theorem. Each was
   exactly off its face's candidate point, and the expansion rate there is about 1 + 10^−4, so leaving the face takes
   about 10^4 resets. I did not re-run them exactly (rational denominators grow by a factor of about 10^3 per reset).

### Literal wording of Theorem A
- *Finite-time exact landing:* fully supported by Steps 1, 2, 5 in both proofs. Asymptotic-only convergence to an
  exceptional orbit is impossible.
- *At most four exceptional orbits:* supported. With item 4 above (and the blind existence proofs for the other
  three classes) it is in fact exactly four.
- *Strict speeds:* used where needed. Lemma E{k} needs r1r3 > r2 >= 1 and D > 1; the opposite class needs r2 > 1;
  Lemma E∅ needs positive coefficients in the (1−μ)q form. F05 (v = (2,1,1,1), neutral family) shows strictness is
  necessary, so the hypothesis is not cosmetic.
- *"(each exists only if its unique candidate point is admissible)"* is true but now superfluous: all four are
  admissible for every strictly decreasing v.
- Minor wording outside the theorem: the "exact enumeration ... finds exactly these five" sentence should say
  "nonsingular words"; singular words were excluded only by a float LP (red team) or left unresolved (project).

### Recommended edits to F03 (for the orchestrator; not made here)
1. Replace the Eneström–Kakeya citation with the self-contained (1−μ)q(μ) argument from §2 Step 4. This removes the
   only UNVERIFIED_FROM_MEMORY dependency in the proof.
2. Add the hand-written gap-coordinate step maps (item 1) so that Lemma E{k} does not rest on sympy alone.
3. Optionally strengthen to "exactly four", with the admissibility polynomials of item 4 and the blind closed forms.

### Final verdict
**NO_GAP (level 4 justified).** The project proof and the blind reconstruction agree step by step. The weakest step
was the sympy-only face polynomials for nonempty Z. It survived an independent hand derivation and exact
finite-difference checks of the true map at 400 speed vectors. The rigid-phase lemma survived 9,627 engineered tie
states. No counterexample was found. The one remaining unverified item in the project text, the Eneström–Kakeya
citation, is not a gap: the blind report supplies a complete elementary proof of that step. Caveat: every reviewer so
far is the same model family, so a human reading is still required before any higher claim.
