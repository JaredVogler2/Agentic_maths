# IRDCS with large minimum modulus: a 3.87·M lower bound, and least lengths below 4M − 3

Scheduled run of 2026-09-27 (P05 side results). These results are **not** part of the frozen P05 theorem package
(`a2b0b34`), which is unchanged. They concern the *opposite* direction to P05: how large the minimum modulus of an
IRDCS of length n can be, i.e. the least length L(M) of an IRDCS with minimum modulus M. No human review yet.

| # | result | label |
|---|---|---|
| A | **Theorem LB.** Every IRDCS of [1, n] has minimum modulus M ≤ λ(n + 1) + 2.16, where λ = (2√10 − 4)/9 ≈ 0.25828. Equivalently, L(M) ≥ ((6 + 3√10)/4)(M − 2.16) − 1 > 3.8717·M − 9.37. | `PROOF_DRAFT`, one independent agent audit: SOUND (`research/P05_MINMOD_LB_AUDIT_2026-09-27.md`). The proof is analytic for n ≥ 376. For n ≤ 375 it uses exact rational certificates, all 375 checked (re-run after the audit fixed the M′ computation; see below). |
| B | **Exact least lengths L(M) for 10 ≤ M ≤ 25** (table below). L(M) = 4M − 3 for 10 ≤ M ≤ 17, L(M) = 4M − 4 for 18 ≤ M ≤ 23, and L(M) = 4M − 5 for M = 24, 25. | `VERIFIED_FINITE_RESULT`. Upper bounds are covers accepted by the independent Python and C verifiers. Lower bounds are exact rational LP-dual certificates. The one case where the LP is feasible, M = 17 and n = 64, is closed by an exact branch-and-bound tree with LP-dual leaves (`bb_N064_M017.json.gz`, re-checked). |
| C | **Conjecture 5.1 of Emanuel's thesis holds for 10 ≤ M ≤ 44.** An IRDCS of length exactly 4M − 3 with minimum modulus exactly M exists at every such M. The thesis did this for M < 20 and found no example at M = 20. | `VERIFIED_FINITE_RESULT` (certificates in `certs51/`; the run continues beyond 44). |
| D | **New conjecture.** L(M) = ((6 + 3√10)/4)·M + O(1) ≈ 3.8717·M. So the "4M − 3" pattern of Emanuel's table is not the asymptotic least length. | `CONJECTURE`, supported by B and by the LP thresholds below. |

## Background and exact prior statements
P. R. Emanuel, *Covering systems*, PhD thesis, Macquarie 2011, Chapter 5. It was downloaded and re-read on 2026-09-27
(figshare file 34541747), pages 59–68.
* Its table gives the least length for M = 3..15: 11, 17, 18, 22, 26, 30, 34, 37, 41, 45, 49, 53, 57. That is 4M − 3
  for 10 ≤ M ≤ 15.
* **Conjecture 5.1** ([23] in the thesis): "For all sufficiently large M there exists an IRDCS of length 4M − 3 with
  minimum modulus M." This is an existence statement at length 4M − 3, not a least-length statement. Our audit notes
  (`research/PRIOR_ART_AUDIT_2026-09-25.md` §3) paraphrased it as "least length conjecturally 4M − 3". The thesis
  does treat 4M − 3 as the "conjectured formula for length" (§5.2). It checks M = 16..19 at 4M − 3 by Dancing Links,
  but says it has "not confirmed that these are the shortest possible lengths". For M = 20 it found no IRDCS of
  length 77 after long runs, found one of length 78 in about 10 hours, and left 77 undecided.
* **Lemma 5.1:** an IRDCS with minimum modulus M has length n ≥ 2M + 6. This was the best lower bound we found.
* MPS question (1), "can the smallest modulus be arbitrarily large?", remains open (see "Exploratory work" below).
  Conjecture 5.1 would imply a positive answer.

## A. Theorem LB and its proof
Notation. N = n + 1. A class (a, m) of an IRDCS has 1 ≤ a ≤ m, and S(a, m) = {x ∈ [1, n] : x ≡ a (mod m)} has
h ≥ 2 elements. Its first element is a ≤ m, and its last element z = a + (h − 1)m satisfies z + m ≥ N. The moduli
are pairwise distinct, and 2 ≤ m ≤ n − 1.

**Lemma 1 (weak LP duality).** Let w : [1, n] → ℝ, and let z_m ≥ 0 for M ≤ m ≤ n − 1. Suppose that
Σ_{x ∈ S(a,m)} w(x) ≤ z_m for every class (a, m) with M ≤ m ≤ n − 1 and |S(a, m)| ≥ 2. Suppose also that
Σ_{x=1}^{n} w(x) > Σ_{m=M}^{n−1} z_m. Then no IRDCS of [1, n] has all moduli ≥ M.

*Proof.* Such an IRDCS partitions [1, n]. So Σ_x w(x) = Σ_classes Σ_{x∈S} w(x) ≤ Σ_classes z_m. The right-hand side
is ≤ Σ_{m=M}^{n−1} z_m, because the moduli are distinct and z ≥ 0. ∎

This is the dual of the LP relaxation of the exact-cover formulation. The weights below form a "tent". They were read
off the numerical LP dual (`lp_dual.py`), and the tent family comes within 1% of the LP threshold at n = 400.

**Weights.** For a real K, put G(x) = min(x, N − x, K) and w(x) = G(x) − Θ. Note that G(x) ≤ x, G(x) ≤ N − x and
G(x) ≤ K.

**Lemma 2 (one class).** Let (a, m) be a class with h points.
* h = 2: Σ G ≤ a + (N − z) = N − m. Also 3m ≥ N, from a ≤ m and a + 2m ≥ N.
* h = 3: Σ G ≤ a + K + (N − z) = N − 2m + K. Also 4m ≥ N and 2m ≤ n − 1.
* h = 4: Σ G ≤ a + (N − z) + s₁ + (N − s₂) = 2N − 4m, where s₁ = a + m and s₂ = a + 2m. Also 3m ≤ n − 1.
* h ≥ 5 needs 4m ≤ n − 1.

**Choice of M, K, Θ.** Let N ≥ 377 and M* = ⌊λN + 2.16⌋ + 1. Write M* = (1/3 − d)N, and let d* = (7 − 2√10)/9,
so that λ = 1/3 − d*. Then d* − d = (M* − λN)/N ∈ (2.16/N, 3.16/N]. Since N ≥ 377, this gives
1/15 ≤ d ≤ 1/7, and 4M* > n − 1, so no class with h ≥ 5 has modulus ≥ M*. Put κ = (1 − d)/2,
K = ⌊κN⌋, θ = 1/12 + 3d/4 and Θ = θN.

Define T(m) = N − 2m + K − 3Θ, Q(m) = 2N − 4m − 4Θ and P(m) = N − m − 2Θ. These are the bounds of Lemma 2
minus hΘ, for h = 3, 4 and 2.

* For M* ≤ m < N/3, pairs are impossible. Also T(m) − Q(m) = 2m − N + K + Θ ≥ N(1/4 − 7d/4) − 1 > 0, and
  T(m) ≥ T(N/3) ≥ N(7/12 − 11d/4) − 1 > 0. So z_m := T(m) is admissible in Lemma 1.
* For m ≥ N/3, quads are impossible. Also P(m) − T(m) = m − K + Θ ≥ N(5d/4 − 1/12) ≥ 0, because d ≥ 1/15. So
  z_m := max(0, P(m)) is admissible.

**Sums.** T and P are decreasing and linear, and T > 0 on [M* − 1, N/3]. Since Σ_{m=A}^{B} f(m) ≤ ∫_{A−1}^{B} f for
decreasing f,
* Σ_{M* ≤ m < N/3} T(m) ≤ ∫_{M*−1}^{N/3} T ≤ N²[(1 + κ − 3θ)d − d(2/3 − d)] + N(7/12 − 3d/4) + 2;
* Σ_{m ≥ N/3} P(m)⁺ ≤ ∫_{N/3−1}^{N−2Θ} P = N²(1 − 3d)²/8 + N(1/2 − 3d/2) + 1/2.

On the other side, Σ_{x=1}^{n} G(x) = K(N − K), by counting the points where the cap K is active. The map
K ↦ K(N − K) is increasing for K ≤ N/2, and K ≥ κN − 1, so K(N − K) ≥ κ(1 − κ)N² − dN − 1. Hence
Σ_x w(x) ≥ κ(1 − κ)N² − θN² − dN − 1.

**Conclusion.** Substitute κ and θ. The certificate value is at least

  C ≥ N²·F(d) − N(13/12 − 5d/4) − 3.5,  where F(d) = 1/24 − 7d/12 + 3d²/8 = (3/8)(d* − d)(d₂ − d)

and d₂ = (7 + 2√10)/9 (checked by `symbolic_check.py`). For d ≤ d*, d₂ − d ≥ 4√10/9, so
F(d) ≥ (√10/6)(d* − d). Now (d* − d)N = M* − λN > 2.16. So

  C > (√10/6)(2.16)N − (13/12)N − 3.5 = 0.05508…·N − 3.5 > 0  for N ≥ 64.

By Lemma 1, no IRDCS of [1, n] has all moduli ≥ M*. Every IRDCS therefore has minimum modulus ≤ M* − 1 ≤ λN + 2.16.
This proves the theorem for n ≥ 376.

*Where the constant comes from.* The pair (κ, θ) is the stationary point of the continuous certificate. The value
λ = 1/3 − d* is the root of F. `symbolic_check.py` verifies all of this with sympy.

**Small n (2 ≤ n ≤ 375).** For every n ≤ 376, `verify_lb.py --small 376` finds an integer K and a rational Θ at
M' = ⌊λN + 2.16⌋ + 1 for which the certificate, computed exactly, is positive. The computation uses Fractions, and
z_m is the exact maximum over all classes. At n ≤ 4, M' > n − 1 and the statement is vacuous. Result: 0 failures
(`small.log`). For n = 1 the theorem is trivial.

**Audit correction (2026-09-27).** The independent audit found that the first version of `verify_lb.m_prime`
returned ⌊λN + 2.16⌋ + 2 instead of + 1 whenever its rational bracket straddled an integer (23 values of n ≤ 376,
e.g. n = 6), so the first `small.log` certified a slightly weaker statement at those n. `m_prime` now decides
k ≤ λN + 2.16 exactly (225k − 486 + 100N ≤ 50√10·N, by squaring) and agrees with the audit's exact routine for every
N ≤ 200000. `small.log` was regenerated with it (0 failures for 2 ≤ n ≤ 376), and `--analytic 377 3000` again gives
0 failures (`analytic_fixed.log`). The audit's own exact checker (`audit/audit_exact.py`) independently certifies
every n in 5..600 using the proof's tent choice of K and Θ.

**Checks of the analytic part.** `verify_lb.py --analytic 377 3000` evaluates the closed-form certificate of the proof
exactly for every N in [377, 3000] and checks its side conditions: 0 failures. Spot checks at N = 5000, 12345, 50000,
100003 and 200000 all pass, and the margin grows linearly as predicted. There is also a soundness smoke test. Take
eight (n, M) for which covers are known: n = 4M − 3 with M = 10, 11, 12, 14, 18, and (17, 4), (18, 5), (22, 6). The
certificate search finds no positive certificate for any of them, as it must not.

## B. Least lengths L(M), 10 ≤ M ≤ 25
`least_length.py` scans n upward from Theorem LB's bound.
1. If the LP relaxation is infeasible at n, there is no cover at n. `lp_exact.py` re-proves every such step with an
   exact rational dual certificate (Lemma 1), so these steps do not rely on the LP solver.
2. Otherwise CP-SAT is run. The first n where it finds a solution is L(M), and that cover is written to
   `certs/M###_n###.json`.
3. Every certificate listed here was accepted by `verifiers/p05_verify.py --min-modulus M` (Python, definition
   mode) and by `verifiers/p05_verify.c`.

| M | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L(M) | 37 | 41 | 45 | 49 | 53 | 57 | 61 | 65 | **68** | **72** | **76** | **80** | **84** | **88** | **91** | **95** |
| 4M − L(M) | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 4 | 4 | 4 | 4 | 4 | 4 | 5 | 5 |

* M ≤ 15 agrees with Emanuel's table.
* For every M in the table except M = 17, the LP relaxation is infeasible at every n < L(M). So L(M) equals the least
  n at which the LP relaxation is feasible: the integrality gap is zero.
* For M = 17, the LP is already feasible at n = 64. CP-SAT reports n = 64 INFEASIBLE in about 4 s. CaDiCaL on the
  plain CNF (`drat_minmod.py`) did not finish in 33 minutes, so the run was stopped. The case is instead proved by
  `bb_exact.py 64 17`. This is a branch-and-bound on the uncovered point with the fewest usable classes, and it is
  exhaustive. It has 22,778 nodes. Each of the 18,850 LP leaves carries an exact rational dual certificate, and the
  4 other leaves have an uncovered point with no usable class. The stored tree `bb_N064_M017.json.gz` is re-checked
  in exact arithmetic by `bb_exact.py --check`, which trusts neither the LP solver nor CP-SAT.
* Emanuel reported lengths 69 for M = 18 and 73 for M = 19, "not confirmed shortest". Both are one more than the true
  least length. For M = 20 he found 78, did not find 77, and did not find the true value 76.

**LP thresholds for larger M** (GLOP, floating point; exploratory). The least n with a feasible LP, by bisection
(`lp_threshold.py`):

| M | 30 | 40 | 50 | 70 | 100 |
|---|---|---|---|---|---|
| threshold | 115 | 153 | 192 | 270 | 386 |
| ratio | 3.833 | 3.825 | 3.840 | 3.857 | 3.860 |

The bisection assumes the LP is monotone in n, which is not proved. The ratio climbs towards (6 + 3√10)/4 ≈ 3.8717,
and Theorem LB shows that this is the limit of the tent certificates. Together with the zero integrality gap in the
table, this is the evidence for Conjecture D.

**Why the tent is (asymptotically) optimal — heuristic.** Complementary slackness predicts the shape of an optimal
cover at the threshold:
* every modulus in [λN, (1 − 2θ)N] ≈ [0.258N, 0.721N] is used, and no larger modulus;
* triples take the moduli below N/3, and their middle points fill the central plateau [κN, (1 − κ)N] ≈
  [0.4625N, 0.5375N];
* pairs take the moduli above N/3; their lower points are ≤ κN and their upper points are ≥ (1 − κ)N.

The counts fit exactly: 3d* + 2(2/3 − 2θ) = 1. The CP-SAT optimum for M = 25, n = 95 has exactly this shape:
* triples use the moduli 25..31, with middle points in [44, 51];
* pairs use the moduli 32..68, and 68 ≈ 0.72·96.

This template is the natural starting point for a general construction, which would prove Conjecture D and answer MPS
question (1).

## C. Conjecture 5.1 at 10 ≤ M ≤ 44
`conj51.py` asks CP-SAT for an IRDCS of [1, 4M − 3] with all moduli ≥ M and the modulus M used. It found one for every
M from 10 to 44 (`conj51.jsonl`, certificates `certs51/`), each checked by the literal definition when written. At
M = 20, `certs51/M020.json` (length 77) was also accepted by `verifiers/p05_verify.py --min-modulus 20`; this is the
length the thesis left open. The run continues for larger M and appends to the same files.

## Exploratory work on MPS question (1) (negative or inconclusive; `EXPERIMENTAL`)
* **Lane lifting cannot do it by itself (heuristic count, not a theorem).** The P05 recursions put several covers
  on lanes whose moduli sets must be pairwise disjoint. When disjointness comes from p-adic valuations, a split mod p
  needs p − 2 disjoint families besides the single class and the self-lane. The number of families this generates
  grows only like log p, while splits mod q ≥ M are needed for minimum modulus M.
* **Covers near 4M − 3 are rigid.** With consecutive moduli [M, M + K − 1] and only pairs and triples, CP-SAT finds
  covers of length 4M − 3 only for K = (7M − 2)/4 (checked M = 14, 18, 22). A triple block with odd first and third
  points works for M = 14, 18, 22 and is infeasible at M = 26.
* A parametric search for run designs affine in M found nothing, and so did a "triple super-block + CP-SAT pairs"
  family and greedy backtracking. The fluid template above is the better lead.
* For comparison, the LP relaxation of the minimum-hits-≥-3 problem (P04) is feasible for every n in 11..79, so LP
  duality gives no obstruction there.

## Artifacts (`results/P05/minmod_lower_bound/`)
* `verify_lb.py`: the exact small-n certificates, and the exact evaluation of the proof's closed-form certificate.
  Its output for n ≤ 376 is in `small.log`.
* `symbolic_check.py`: the sympy check of F(d), d*, λ, (κ, θ) and the margin constant.
* `lp_dual.py`: the numerical LP dual. `lp_exact.py`: exact rational dual certificates.
* `least_length.py`, `least_length.jsonl` and `certs/`: the least-length table.
* `lp_threshold.py`, `lp_threshold.log`: LP thresholds.
* `conj51.py`, `conj51.jsonl` and `certs51/`: Conjecture 5.1 instances.
* `bb_exact.py` and `bb_N064_M017.json.gz`: the exact branch-and-bound proof for M = 17, n = 64.
* `drat_minmod.py`: the DRAT route. It is kept for future use; the M = 17, n = 64 run was stopped unfinished.

## Prior-art status
The sources checked were Emanuel's thesis Chapter 5 (primary, read 2026-09-27), MPS 2007/2009 (via the earlier
audits), and web searches on 2026-09-27. They contain no lower bound beyond Lemma 5.1, no least length beyond M = 15,
and no instance of Conjecture 5.1 beyond M = 19. Label: `NO_PRIOR_STATEMENT_FOUND_2026-09-27`. This was a quick check,
not the full P05-style audit; a specialist bibliographic check is required.
