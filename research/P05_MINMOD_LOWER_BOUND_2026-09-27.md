# IRDCS with large minimum modulus: a 3.87·M lower bound, and least lengths below 4M − 3

Scheduled run of 2026-09-27 (P05 side results). These results are **not** part of the frozen P05 theorem package
(`a2b0b34`), which is unchanged. They concern the *opposite* direction to P05: how large the minimum modulus of an
IRDCS of length n can be, i.e. the least length L(M) of an IRDCS with minimum modulus M. No human review yet.

| # | result | label |
|---|---|---|
| A | **Theorem LB.** Every IRDCS of [1, n] has minimum modulus M ≤ λ(n + 1) + 2.16, where λ = (2√10 − 4)/9 ≈ 0.25828. Equivalently, L(M) ≥ ((6 + 3√10)/4)(M − 2.16) − 1 > 3.8717·M − 9.37. | `PROOF_DRAFT`. Two independent agent audits found it sound: `research/P05_MINMOD_LB_AUDIT_2026-09-27.md` (PR #107) and the red-team section below. The proof is analytic for n ≥ 376. For 2 ≤ n ≤ 376 it uses exact rational certificates (375 of them, all checked after the M′ fix). |
| B | **Exact least lengths L(M) for 10 ≤ M ≤ 39 and M = 42, 44, 45, 47..51** (tables below; updated 2026-10-02). L(M) = 4M − 3 for 10 ≤ M ≤ 17, 4M − 4 for 18 ≤ M ≤ 23, 4M − 5 for 24 ≤ M ≤ 32, 4M − 6 for 33 ≤ M ≤ 39, 4M − 7 for M = 42, 44, 45, 47 and 4M − 8 for M = 48..51. L(40) ∈ {154, 155}. | `VERIFIED_FINITE_RESULT`. Upper bounds are covers accepted by the independent Python and C verifiers. Lower bounds are exact rational LP-dual certificates, re-checked by a second implementation from n = M + 1. Where the LP is feasible below L(M) (M = 17, n = 64; M = 32, n = 122; M = 40, n = 153) the case is closed by an exact LP-probing certificate (`probe_exact.py`, checked by two independent checkers), and for M = 17 also by an exact branch-and-bound tree. |
| C | **Conjecture 5.1 of Emanuel's thesis holds for 10 ≤ M ≤ 60.** An IRDCS of length exactly 4M − 3 with minimum modulus exactly M exists at every such M. The thesis did this for M < 20 and found no example at M = 20. | `VERIFIED_FINITE_RESULT` (certificates in `certs51/`; the run continues beyond 60). |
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
so that λ = 1/3 − d*. Then d* − d = (M* − λN)/N ∈ (2.16/N, 3.16/N]. Since
d* − 1/15 = 0.0083827…, N ≥ 377 > 3.16/(d* − 1/15) = 376.97 gives 1/15 ≤ d < d*. Also 4M* > n − 1, so no class
with h ≥ 5 has modulus ≥ M*. Put κ = (1 − d)/2,
K = ⌊κN⌋, θ = 1/12 + 3d/4 and Θ = θN.

Define T(m) = N − 2m + K − 3Θ, Q(m) = 2N − 4m − 4Θ and P(m) = N − m − 2Θ. These are the bounds of Lemma 2
minus hΘ, for h = 3, 4 and 2.

* For M* ≤ m < N/3, pairs are impossible. Also T(m) − Q(m) = 2m − N + K + Θ ≥ N(1/4 − 7d/4) − 1 > 0, since
  d < d* gives 1/4 − 7d/4 > 0.1186. Also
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

  C > (√10/6)(2.16)N − (13/12)N − 3.5 = 0.0551N − 3.5 > 0  for N ≥ 64.

By Lemma 1, no IRDCS of [1, n] has all moduli ≥ M*. Every IRDCS therefore has minimum modulus ≤ M* − 1 ≤ λN + 2.16.
This proves the theorem for n ≥ 376.

*Where the constant comes from.* The pair (κ, θ) is the stationary point of the continuous certificate. The value
λ = 1/3 − d* is the root of F. `symbolic_check.py` verifies all of this with sympy.

**Small n (2 ≤ n ≤ 376, overlapping the analytic range at n = 376).** For every such n, `verify_lb.py --small 376`
finds an integer K and a rational Θ at
M' = ⌊λN + 2.16⌋ + 1 for which the certificate, computed exactly, is positive. The computation uses Fractions, and
z_m is the exact maximum over all classes. At n ≤ 4, M' > n − 1 and the statement is vacuous. Result: 0 failures
(`small.log`). For n = 1 the theorem is trivial.

**Audit correction (2026-09-27, PR #107).**
* A separate independent audit (`research/P05_MINMOD_LB_AUDIT_2026-09-27.md`) found the same `m_prime` defect
  described in the next paragraph and fixed it the same way, by an exact integer test.
* Its own exact checker (`audit/audit_exact.py`) certifies every n in 5..600 using the proof's tent choice of K
  and Θ.
* The two fixes are equivalent. The repository keeps this branch's version of `verify_lb.py`, which also provides
  `first_unexcluded_n` to the least-length scripts.

**Red-team (2026-09-27, independent subagent; its scripts do not import the repository's code).**
* No mathematical error was found in Lemmas 1–2, in the domination claims, in the sum–integral bounds or in the
  algebra. The exact T integral is (dN + 1)[N(1/3 + κ − 3θ + d) + 1], so the constant 2 above is conservative.
* One real defect was found in `verify_lb.py`: its `m_prime` sometimes returned M* + 1 instead of M*. For 23
  values of n ≤ 376 (n = 6, 33, 37, 64, …, 370), `small.log` had therefore certified a weaker statement.
  * Fixed: `m_prime` now computes ⌊λN + 2.16⌋ exactly, in integers, by squaring. It agrees with a 60-digit
    Decimal computation for every N ≤ 300,000.
  * Re-run after the fix: `--small 376` has 0 failures, `--analytic 377 3000` has 0 failures, and the spot checks
    pass.
  * The red-team had independently found positive certificates at the true M* for all 23 of those n.
  * The least-length scripts now take their start point from the same exact function. Every recorded start point
    was unchanged.
* The red-team's brute force for n ≤ 29 reproduces Emanuel's least lengths. The optimal tent certificate is exactly
  0 wherever a cover exists and positive at M = max + 1, so the tent is tight at those n.
* Minor wording fixes were applied: the side condition is now d < d* rather than d ≤ 1/7, the value N ≥ 377 is
  computed explicitly, and the small-n range is stated once.

**Checks of the analytic part.** `verify_lb.py --analytic 377 3000` evaluates the closed-form certificate of the proof
exactly for every N in [377, 3000] and checks its side conditions: 0 failures. Spot checks at N = 5000, 12345, 50000,
100003 and 200000 all pass, and the margin grows linearly as predicted. There is also a soundness smoke test. Take
eight (n, M) for which covers are known: n = 4M − 3 with M = 10, 11, 12, 14, 18, and (17, 4), (18, 5), (22, 6). The
certificate search finds no positive certificate for any of them, as it must not.

## B. Least lengths L(M), 10 ≤ M ≤ 52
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
* **M = 26..39 (`least_length_fast.py`, `template_defect.py`; updated by the scheduled run of 2026-09-27 evening).**
  For every M in this range, every n from Theorem LB's bound up to the LP threshold − 1 has an exact LP dual
  certificate. The cover at the threshold was accepted by both the Python and the C verifier.

  | M | 26 | 27 | 28 | 29 | 30 | 31 | 33 | 35 | 37 | 38 | 39 |
  |---|---|---|---|---|---|---|---|---|---|---|---|
  | L(M) | **99** | **103** | 107 | 111 | 115 | 119 | **126** | **134** | **142** | **146** | **150** |
  | 4M − L(M) | 5 | 5 | 5 | 5 | 5 | 5 | 6 | 6 | 6 | 6 | 6 |
  | found by | defect template, 8 s | defect template, 40 s | CP-SAT | template | template | template | template | template | defect template | defect template | template |

  * **L(26) = 99 and L(27) = 103** were open before this run. The plain template needs r = n − 3(T − M) to be even,
    where T = ⌈(n + 1)/3⌉, so it does not apply at these thresholds. `template_defect.py` keeps the template's
    structure: the moduli form a consecutive block [M, U]; there are triples below T and pairs above T; at most D
    moduli carry a different number of points (2, 3 or 4). With D = 1 it solved both cases. In both covers the single
    defect is the modulus T carrying a triple: (16, 34) for M = 26, and (16, 35) for M = 27.
    Certificates: `certs/M026_n99_defect.json` and `certs/M027_n103_defect.json`.
  * L(M) = 4M − 6 for M = 33, 35, 37, 38, 39, so the gap 4M − L(M) keeps growing, as Conjecture D predicts.
  * **L(34) = 130 and L(36) = 138 (scheduled run, 2026-09-27 night).** Both equal the LP threshold, i.e. 4M − 6.
    `bb_progress.py 130 34` reached a cover after 191 nodes (11 s): `certs/M034_n130.json`, moduli exactly 34..93,
    10 triples and 50 pairs. `bb_progress.py 138 36` reached one after 276 nodes (8 s): `certs/M036_n138.json`,
    moduli in [36, 102] with gaps, 12 triples and 51 pairs. Both are accepted by `verify_certs.sh` and by a third,
    independent definition check. So M = 32 is the only open case with M ≤ 39 (entry below).
  * **L(32) = 123 = 4M − 5, one above the LP threshold: the second integrality gap after M = 17 (scheduled run,
    2026-10-02).** The n = 122 exclusion is proved by exact LP probing (`probe_exact.py`, see the entry *Exact LP
    probing* below): 2,406 classes are eliminated, each by an exact rational dual certificate of the residual
    instance, and the LP over the remaining 819 classes is then infeasible (exact certificate). The certificate
    `probe_N122_M032.json.gz` is accepted by `probe_exact.py --check` and by `audit/probe_check_independent.py`, which
    shares no code with it. Before this, the plain branch-and-bound at n = 122 did not finish: 409,063 nodes in one hour
    (`bb_122_32.log`); a depth-3 split into 1,440 parallel tasks (`bb_parallel.py`) finished 1 task in 30 minutes; and
    CP-SAT (2 workers, 3600 s) returned UNKNOWN (`cpsat_122_32.log`). History of this entry:
  * **L(32) ∈ {122, 123} (scheduled run, 2026-10-02, earlier).** `bb_progress.py 123 32` reached a cover after 164 nodes
    (5 s): `certs/M032_n123.json`, 56 moduli in [32, 89], accepted by `verify_certs.sh` (Python definition mode and C;
    88 certificates, 0 failures) and by a third inline definition check. Every n < 122 has an exact LP dual
    certificate, so L(32) is 122 (= 4M − 6, the LP threshold) or 123. The exact search at n = 122 (`bb_progress.py
    122 32`) and a single-worker CP-SAT run were started in this run; see the log `bb_122_32.log` when present.
  * **Previously open (before the night run):** M = 32, 34, 36. The LP thresholds are 122, 130 and 138. At the threshold the template, the one-defect
    template and CP-SAT all failed within 300 s. For M = 32 the one-defect template is proved infeasible. So
    L(32) ∈ [122, 125], L(34) ∈ [130, 133] and L(36) ∈ [138, 141]; the upper ends come from the Conjecture 5.1
    covers in `certs51/`.
  * **Exact LP probing (`probe_exact.py`, scheduled run 2026-10-02).** Keep a set A of allowed classes. A class c is
    eliminated when the residual instance after fixing c (its points covered, its modulus used, the classes of A that
    miss c and have another modulus) has an infeasible LP relaxation, witnessed by an exact rational dual certificate
    (Lemma 1); then every cover by classes of A avoids c. After a round of eliminations the LP over the remaining
    classes is tested. This is how CP-SAT closes M = 40, n = 153 with zero conflicts (probing plus root cuts), but
    every step here is an exact LP-dual check. Results:
    * M = 17, n = 64: closed in one round (738 eliminations, 12 s), against the 22,778-node tree of `bb_exact.py`;
    * **M = 40, n = 153: closed** (4,957 eliminations, 284 s; `probe_N153_M040.json.gz`). So **L(40) ∈ {154, 155}
      exactly**, no longer conditional on CP-SAT;
    * **M = 32, n = 122: closed** (2,406 eliminations, 205 s), so L(32) = 123 (above);
    * soundness checks: probing does not close the feasible instance M = 17, n = 65 (66 eliminations, then a fixpoint),
      and the independent checker rejects a certificate with a corrupted final vector.
  * **M = 40: an integrality gap (with M = 17 and M = 32); superseded in part by the probing entry above.** The LP relaxation is feasible at n = 153, and every smaller
    n has an exact LP dual certificate. CP-SAT reports n = 153 INFEASIBLE in about 2 s. n = 154 is UNKNOWN (300 s),
    and n = 155 has a cover (`certs/M040_n155.json`, both verifiers). So L(40) ∈ {154, 155}, provided the CP-SAT
    infeasibility at 153 is confirmed. `bb_exact.py 153 40` did not finish in 50 minutes, so the exclusion of 153
    is **not** exactly certified. The status is: L(40) ∈ [153, 155] exactly, and L(40) ∈ {154, 155} if CP-SAT is
    trusted. Next step: a DRAT proof, or a longer branch-and-bound run.
  * The one-defect model with D = 2 (3 workers, 500 s each) also returned UNKNOWN for M = 32, 34 and 36
    (`template_defect.jsonl`).
* **M = 41..52 (`sweep_probe.py`, scheduled run 2026-10-02).** For each M, every n from M + 1 upwards is tested in
  order: an exact LP dual on the whole instance; at and above the LP threshold, exact LP probing (5 rounds); then
  `bb_progress.py` for 900 s as the cover search. Results in `sweep_probe.jsonl`, covers in `certs/` (all accepted by
  `verify_certs.sh`, 95+ certificates, 0 failures). The lower-bound steps for M = 41..50 were re-checked by
  `audit/lp_recheck_independent.py` (1,282 instances, all with a positive exact gap;
  `audit/lp_recheck_independent_41_50.jsonl`).

  | M | 41 | 42 | 43 | 44 | 45 | 46 | 47 | 48 | 49 | 50 | 51 |
  |---|---|---|---|---|---|---|---|---|---|---|---|
  | LP threshold | 157 | 161 | 165 | 169 | 173 | 177 | 181 | 184 | 188 | 192 | 196 |
  | L(M) | [157, 161] | **161** | [165, 169] | **169** | **173** | [177, 181] | **181** | **184** | **188** | **192** | **196** |
  | 4M − L(M) | | 7 | | 7 | 7 | | 7 | 8 | 8 | 8 | 8 |

  * Every settled entry equals the LP threshold (zero integrality gap). The upper ends of the open entries are the
    Conjecture 5.1 covers of length 4M − 3 in `certs51/`.
  * M = 41, 43, 46: at the threshold the probing reaches a fixpoint without closing, and neither the 900 s
    branch-and-bound nor the free template (`template_free.py`, 200 s per U, every feasible U; M = 40: infeasible for U = 91..98, 111..116, UNKNOWN for U = 99..110; M = 41: infeasible for U = 93..100, 113..118, UNKNOWN for U = 101..112; M = 43: infeasible for U = 97..105, 119..124, UNKNOWN for U = 106..118; `tf_open.log`) finds a cover. These are open.
  * M = 40, n = 154 is open in the same way (probing fixpoint after 418 eliminations; 1,800 s one-defect template
    UNKNOWN; 1.6 h of `bb_progress.py` without a cover, `bb_154_40.log`).
  * The gap 4M − L(M) reaches 8 at M = 48, as Conjecture D predicts (L(M)/M is 3.83 to 3.84 for M = 48..51).
  * M = 52: the LP threshold is 200; probing does not close it and the 900 s search finds no cover, so
    L(52) ∈ [200, 205] (upper end from `certs51/`).
* **M = 28, 29, 30 (`least_length_fast.py`):** L(28) = 107, L(29) = 111, L(30) = 115, i.e. 4M − 5 each time.
  * In each case every smaller n from Theorem LB's bound up has an exact LP dual certificate.
  * At the threshold, M = 28 was solved by generic CP-SAT; M = 29 and 30 were solved by the template model in a few
    seconds.
  * So L(M) equals the LP threshold here too.
* **M = 27: L(27) = 103 = 4M − 5, the LP threshold (scheduled run, 2026-09-27 evening; found independently by two runs).**
  * The LP is exactly infeasible for every n from Theorem LB's bound to 102 (`least_length_fast.jsonl`).
  * At n = 103 the exact branch-and-bound search (`bb_progress.py 103 27`, the `bb_exact.py` branching with cover
    capture) reached a full cover after 114 nodes and 3 s: `certs/M027_n103.json`, moduli exactly 27..73. It is
    accepted by `verify_certs.sh` (Python definition mode and C verifier). The parallel run found a different cover,
    `certs/M027_n103_defect.json`.
  * Generic CP-SAT (1200 s) and the relaxed template at U = 73 (900 s) had both returned UNKNOWN at this instance.
* **M = 26: L(26) = 99 (settled by the one-defect template; see the table above).** History: the previous run had
  L(26) ∈ {99, 100}, with a cover of length 100 (`certs/M026_n100.json`, moduli exactly 26..71, found by
  `template_free.py`). At n = 99 that template (moduli exactly [M, U], classes with 2 or 3 points) is INFEASIBLE for
  U = 71..74 and UNKNOWN for U = 69, 70 (`tf_99_26.log`); the n = 99 cover `certs/M026_n99_defect.json` uses moduli
  26..70 with the modulus 34 carrying a triple, which is how it escapes that template. The `bb_progress.py 99 26` and
  2400 s CP-SAT runs of that session are superseded (`bb_99_26.log`, `cpsat_99_26.log`).
* **Tools added in this run.**
  * `template_free.py`: moduli exactly [M, U], each class with 2 or 3 points, and the choice of triples free. The
    earlier template fixed triples below N/3, which forces a parity condition that fails at these n. The same
    template also gives covers of length 104 for M = 27 (`certs/M027_n104.json`).
  * `template_sat.py`: the same template encoded for CaDiCaL 1.9.5 via PySAT. It was slower than CP-SAT: it did
    not solve the known-feasible M = 28, n = 107, U = 76 instance within 300 s.
  * The branch-and-bound on the most constrained point, used by `bb_exact.py` for proofs, is also an effective
    *construction* heuristic at the LP threshold.
* **Independent re-check of the lower bounds for M = 26..40 (scheduled run, 2026-09-27 night).**
  `audit/lp_recheck_independent.py` is a second implementation that shares no code with `lp_exact.py` or
  `verify_lb.py`. For every M in 26..40 and **every** n with M < n < (LP threshold of M), it finds a GLOP dual,
  rounds it to denominator 10^6, and checks the weak-duality inequality in exact `Fraction` arithmetic. All
  1,385 instances have a positive exact gap (`audit/lp_recheck_independent.jsonl`). The range starts at n = M + 1,
  not at Theorem LB's bound, so the lower halves of the entries for M = 26..40 do not depend on Theorem LB, which
  is still a `PROOF_DRAFT`. For n ≤ M no class has two points.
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

## C. Conjecture 5.1 at 10 ≤ M ≤ 60
`conj51.py` asks CP-SAT for an IRDCS of [1, 4M − 3] with all moduli ≥ M and the modulus M used. It found one for every
M from 10 to 60 (`conj51.jsonl`, certificates `certs51/`), each checked by the literal definition when written. At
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
* `template_free.py` (CP-SAT) and `template_sat.py` (CaDiCaL): the relaxed consecutive-moduli template; logs
  `tf_*.log`. `bb_progress.py`: a progress-reporting driver for `bb_exact.py`; logs `bb_*.log`.
* `drat_minmod.py`: the DRAT route. It is kept for future use; the M = 17, n = 64 run was stopped unfinished.

## Next steps (for later runs)
1. **Explicit construction.** Build a cover of length about 3.8717·M for every large M. This would prove
   Conjecture D (together with Theorem LB) and answer MPS question (1).
   * Start from the fluid template above: consecutive moduli, triples below N/3 with middle points in the central
     plateau, and pairs above N/3 matching points ≤ κN to points ≥ (1 − κ)N.
   * A useful primitive is the orthomorphism x ↦ 2x mod t (t odd). As x ranges over [0, t − 1], the displacement
     (2x mod t) − x takes each integer value in [−(t−1)/2, (t−1)/2] exactly once. So one can match a block of t
     consecutive moduli to a block of t consecutive middle points (or t lower points to t upper points) and get
     consecutive differences.
   * For triples, at most two of the three point sets (firsts, middles, thirds) can be intervals. Requiring all three
     gives a sum-of-squares contradiction, so the thirds or firsts must interleave with pair blocks.
   * **Queens reformulation of the triple block.** Take triples with moduli M + i (column i) and middle points s_i in
     a central block (row s_i). They are pairwise compatible exactly when rows, columns, diagonals (s − m = first
     point) and anti-diagonals (s + m = third point) are all distinct. So the triple block is a set of non-attacking
     queens. Maximality (a ≤ m and a + 3m ≥ N) adds a wedge condition: |s_i − N/2| ≤ 2(M + i) − N/2.
     * The torus solution s_i = 2i mod t (valid when gcd(t, 6) = 1) violates the wedge. Checked for M = 30,
       115 ≤ n ≤ 125: no multiplier c with gcd(c(c−1)(c+1), t) = 1 gives a valid block.
     * So an explicit queens solution whose early columns sit in the middle rows is needed.
     * The pairs are "semi-queens": lower points, upper points and differences must each be distinct.
   * The template is solvable at the LP threshold for M = 24, 25 and 30 (CP-SAT; `least_length_fast.py` records
     more).
2. **L(M) = LP threshold?** (Updated 2026-10-02: equality holds for every settled M in 18..51 except M = 32, which has a gap of 1 (as M = 17 does); M = 40 has a gap of 1 or 2. Open: M = 40, 41, 43, 46, 52. Exact LP probing (`probe_exact.py`) is the tool that settled M = 32; it reaches a fixpoint without closing at all five open thresholds.) Earlier text: equality holds for 18 ≤ M ≤ 25 and 27 ≤ M ≤ 31, and M = 17 has a gap of 1. M = 26 is
   open with a gap of 0 or 1. `least_length_fast.py`
   extends this to M ≥ 26.
3. **Lean.** Lemma 1 and Lemma 2 are elementary. A rational-parameter version of Theorem LB (for example
   M ≤ (31/120)(n + 1) + C) would avoid √10 and suit the repository's Lean CI.

## Prior-art status
The sources checked were Emanuel's thesis Chapter 5 (primary, read 2026-09-27), MPS 2007/2009 (via the earlier
audits), and web searches on 2026-09-27. They contain no lower bound beyond Lemma 5.1, no least length beyond M = 15,
and no instance of Conjecture 5.1 beyond M = 19. Label: `NO_PRIOR_STATEMENT_FOUND_2026-09-27`. This was a quick check,
not the full P05-style audit; a specialist bibliographic check is required.
