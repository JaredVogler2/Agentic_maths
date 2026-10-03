# PS-L021 red-team replication: scope of Theorem 1 vs Theorem 3 / display (1) (2026-10-03)

Independent replicator (§9.4), agent session. **This agent belongs to the same model family as the discovery agent, so
our agreement is correlated evidence and not independent confirmation.** No human has checked this report.

## Claim attacked
"Published Chen-Whitt QUESTA 97 Theorem 1 (p.105) is steady-state only. The transient orderings appear only through
Theorem 3 (p.111, ≤_{2,2} order) and the QUESTA 101 display (1). PDF sha256 816924b2..."

Working assumption: the claim is false. I re-fetched the sources and re-derived the numerics without the discovery code.

## 1. Source check (fetched fresh 2026-10-03, pdftotext)
| file | sha256 (prefix) | matches `literature/pdf_SHA256SUMS` |
|---|---|---|
| columbia.edu/~ww2040/Extremal_T_Questa_pub.pdf (QUESTA 97:101–124, 24 pp.) | 816924b23f59… | yes |
| ~ww2040/Chen_Whitt_Opt_2022.pdf (Crossref: vol 101, pp. 197–220) | ebc3996100… | yes |
| ~ww2040/correction_note_2022.pdf | d7d9d605f4… | yes |

Verbatim checks:
* **Theorem 1 (p.105)** has the title "(higher steady-state moments)". W(F,G) is "the steady-state waiting time" (p.106).
  Part (a) reads: G fixed satisfying (9), F ∈ P_{a,2}(1,c_a²,M_a), k ≥ 2, E[W(F_u,G)^k] ≤ E[W(F,G)^k] ≤ E[W(F_0,G)^k] (10).
  There is no index n and no transient part. **Confirmed.**
* **Theorem 3 (p.111)** is titled "(Order for transient and steady-state waiting times)". It covers systems that start
  empty or with W_{1,0} ≤_{2,2} W_{2,0}, under U_1 ≥_{3-cx} U_2 and V_1 ≤_{3-cx} V_2, and concludes W_{1,n} ≤_{2,2} W_{2,n}
  for n ≥ 1 (37) and W_1 ≤_{2,2} W_2 (38). (33) defines ≤_{2,n} "for all t ∈ ℝ". **Confirmed.**
* **QUESTA 101, Sect. 1, display (1)** states, "for interarrival-time and service-time distributions with bounded
  support, Theorems 1 and 3 of [7] show … for all n, 1 ≤ n ≤ ∞ … and k ≥ 2: (a) E[W_n(F_u,G)^k] ≤ E[W_n(F,G)^k] ≤
  E[W_n(F_0,G)^k] for all G". **Confirmed.**
* The correction says "Theorems 1–3 become conjectures remaining to be proved or disproved". **Confirmed.**
* I grepped every occurrence of "transient" in P1 (11 hits). Theorem 3 is the only formal statement of a transient
  *ordering*. Theorem 7 is about transient continuity, not ordering. The other hits are prose: the p.105 proof plan,
  the Fig. 1 simulation "sanity check" (p.111), and **the Sect. 9 Conclusions (p.122), which say the paper identifies
  cdfs that "maximize or minimize the transient and steady-state moments"**. This prose is an informal restatement and
  not a separate theorem, so it does not invalidate the claim. "Only through Theorem 3" should still be read as
  "the only formal statement".

### Hidden assumptions and misreadings examined
* The t → −∞ limit of (33) gives the mean ordering (F06). E[((X−t)^+)^2] = t² − 2tE[X] + E[X²] for t below the support,
  so ≤_{2,2} forces E[X_1] ≤ E[X_2]. The argument is correct, and the k = 1 failures cited on p.105 therefore already
  contradict Theorem 3 as stated.
* Setting t = 0 in (33) and using ≤_{2,2} ⇒ ≤_{2,n} (stated on p.110) gives E[W^k] ordered for k ≥ 2 from Theorem 3.
  This reading is correct.
* F_0 and F_u are rebuilt from the formulas on p.104. The claim omits one relevant statement. **Theorem 8(a)
  (p.117)**, which is also steady-state only, asserts E[W(F,G)²] ≤ E[W(F_0,G)²] for all F ∈ P_{a,2}(1,c_a²) when G has a
  finite third moment. S1 at k = 2 contradicts it as well. `HYPOTHESIS_MATCH` §3 does not list it. This adds a target
  and does not refute anything.

## 2. Numerical replication (own code, different algorithms)
Code and output are in `red_team/replication_2026-10-03/`.
* `rt_transient_maxsum.py` checks the transient certificates exactly with Fractions. It enumerates n-tuples of X = V−U
  and uses W_n =d max(0,S_1..S_n). An independent exact Lindley recursion is asserted equal. All 5 certificates
  C1, C2, C3a, C3b, C4 satisfy every hypothesis (exact class membership of F, F_0, F_u; 1+c² < M; E[G] = ρ < 1) and are
  **violated exactly**. The gaps match the discovery values (C1 2.558e-3, C2 2.189e-3, C3a 3.04e-5, C3b 1.04e-3,
  C4 1.39e-3). In all 5, the mean is violated on the same side (agrees with F07).
  * Negative control at n = 1: 300 random exact instances, 1800 comparisons, **0 violations**.
* `rt_steady_wh_roots.py` handles the steady state with a Wiener–Hopf root method. It works on the lattice Z/L, solves
  for the boundary masses from the roots of z^a(A(z)−1) inside the disk, and expands R/P at z = 1. It runs in mpmath at
  80 digits. It is floating-point and not rigorous; the linear-system residual is ≤ 2e-83.
  * S1: E[W(F_C)^k] > E[W(F_0)^k] for k = 2, 3, 4 (1.3148952192935 > 1.3090761362148; 3.93848 > 3.92513;
    15.65001 > 15.61697).
  * S2: E[W(F_B)²] = 3.1379923842758 < E[W(F_u)²] = 3.1907394376840.
  * S3: 3.1884567437567 < 3.1907394376840.
  * **5/5 claimed steady-state violations are reproduced.** Every value lies inside the discovery agent's rigorous
    enclosures. Lower side for k = 3, 4 holds in S2 and S3, as F02 states.
  * Controls: a geometric closed form (X ∈ {−1,+1}, 3 cases, error ≤ 1e-78), and a float Lindley iteration for S2's
    F_B and F_u that agrees to 1e-12 (this one exercises the interior-root conditions).
* Totals checked: 5 transient certificates, 5 steady-state violations, 1800 negative-control comparisons, 5 control
  values. Compute used was about 40 s on 1 core.

## 3. Verdict
* **Not refuted.**
* **Reproduced:**
  * Theorem 1 is steady-state only.
  * Theorem 3 (37) is the only formal transient ordering in P1, together with the published QUESTA 101 display (1).
  * The PDF hash and page numbers (p.105, p.111) match.
* Caveats:
  1. P1's Sect. 9 Conclusions also claim transient extremality, in prose.
  2. Theorem 8(a) (p.117) is a further steady-state k = 2 statement that S1 contradicts. The hypothesis table should add it.
  3. My steady-state check is high-precision floating point, not interval-rigorous.
  4. The agreement is correlated, because both agents are from the same model family.
