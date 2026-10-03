# Red team report: attack NOV (novelty audit 2026-10-03b), PS-L071

Red-team agent, 2026-10-03. Starting assumption: every NOV claim is false. Scratch files are in `red_team/rt_NOV/`.

## What was re-checked

1. **Independent exact recount of F02 and F04** on the committed `certificate_params.json`, using msolve.
   - msolve does real root isolation with its own Groebner/RUR engine. NOV's chain used sympy Groebner, Sturm and Krawczyk instead.
   - Inputs: `rt_NOV/mk.py` (expanded, integer-cleared polynomials) and `rt_NOV/count.py`.
   - F02: msolve isolates **18 real** solutions. 8 are trivial (x = ±1, y = 0) and 10 are non-trivial, in 5 ±theta pairs. The RUR eliminant has degree **20**.
   - F04: msolve isolates **16 real** solutions with RUR eliminant degree **20**.
   - Objects checked: 2 parameter points, 34 real solutions isolated.
   - Caveat on a first attempt: msolve silently misparsed un-expanded input written as `(c)*(...)`. It returned `[-1]` (positive dimension) for F02 and a wrong 4-solution answer for F04. That input was discarded. Only expanded input was used for the counts above.
2. **verification/exact_count.py against msolve on 3 random rational points** (`rt_NOV/rand3.py`, seed 20261003; one point at P = 0, two at P != 0, signed b).
   - Real counts: 10/10, 10/10, 12/12. D = 20 and squarefree in every case.
   - Objects checked: 3 points, 3/3 agree.
3. **Literature spot-checks** (local copies in `literature/src/`, grepped and read at the cited lines):
   - NNA arXiv:2302.08585v2 (7 Mar 2024), lines 1653-1656. The quote is verbatim: "It remains unknown if all 20 complex equilibria can be real." The model (25) has general omega_i and k_ij = k_ji, with no sign restriction.
   - LZBL arXiv:2010.03069v1, lines 1163-1166. The quote is verbatim. Table XII (K4) gives a maximum of 10 *nontrivial* real solutions, at frequency 4e-6, which is 8 + 10 = 18 in total. Susceptances are sampled uniformly on the unit sphere (signed) with zero injections. No parameters are printed.
   - MNMH arXiv:1603.05908: the abstract (line 27), Sec. III (line 720) and Sec. IV (line 735) quotes are verbatim. The phrase "positive (inductive), negative (capacitive) or zero" is at line 267, and "P2, P3, P4 may be positive, negative, or zero" is at line 265.
   - Coss et al. arXiv:1705.06568v2: the "arbitrary coupling matrix kappa" and "open question (first posed in [2, Question 5.1])" quotes are verbatim (lines 176-191). The n = 4 rank-one bound of 14 is at line 1693.
   - Lindberg thesis (UW-Madison 2022): no "18 real", "20 real" or "n >= 4 ... tight" string appears. Lemma 2.4.7 (uniform K_n, infinitely many real solutions) is at line 1511. The heuristic quote is verbatim at lines 1548-1551. K4 appears only in Fig. 2.5 and Fig. 2.6.
   - Zimmer et al. arXiv:2603.15914 and Ergür-Lindberg-Miller arXiv:2603.05673 exist with the stated authors and dates. Neither makes a K4 claim.
4. **Collision search by the red team** (2 web queries). These found two sources that NOV did not list:
   - arXiv:2111.02568, Nguyen et al., Kuramoto equilibria by an algebraic approach.
   - arXiv:2603.17376, Neupane-Cui, cycle-based solvability.
   Both were downloaded and grepped. Neither contains a K4 maximum or a 16/18/20 claim, so there is no collision.

## Verdicts

| # | NOV claim | verdict | reason |
|---|---|---|---|
| 1 | 20-question open (OPEN_CONFIRMED_AS_OF_20261003) | **SURVIVES** | Quotes verified verbatim. The red team's own extra searches found no collision. The claim is still bounded by search coverage: TPWRS version, MathSciNet and the Allerton papers unread, as NOV itself states. |
| 2 | Thesis has no explicit 18 instance; near-uniform heuristic is prior art | **SURVIVES** | Grep and reading confirm this. Small point: the heuristic is stated for perturbing the uniform cases of Lemmas 2.4.6/2.4.7 (cycles and K_n), with no K4 count. |
| 3 | F02 = certified verification of a known claim | **SURVIVES** | msolve independently confirms 18 real of 20 on the committed rational parameters. LZBL Table XII backs "18 known numerically" (max 10 nontrivial, so 18 total, with no parameters printed). The NNA survey juxtaposes 16 and 18. |
| 4 | F04 = minor new result (NEW_RESULT_MINOR); "no published record exists" for heterogeneous positive coupling at n = 4 | **WEAKENED** | The count is right: msolve confirms 16 real of 20. The novelty label is stronger than the evidence, for four reasons (a-d below). It should stay OPENNESS_UNCONFIRMED / "new, pending T1-T4" rather than NEW_RESULT_MINOR. |
| 5 | MNMH wording and scope (covers P != 0) | **SURVIVES** | All quotes are verbatim, and the injection scope is confirmed (line 265). "Only the arXiv version exists" was not independently re-verified, but NNA (2024) still cites it as arXiv. |
| 6 | BB Question 5.1 not read; sign assumption UNVERIFIED | **SURVIVES** | Correctly labeled. The paraphrases in Coss and MNMH are verified. |

Reasons for the WEAKENED verdict on claim 4:

- **(a) Sources not checked.** F04's own FINDING lists sources that NOV did not check: Bronski/DeVille/Ferguson, the full text of Xin et al. (ACC 2016), and the heterogeneous examples in Mehta et al. (Chaos 2015).
- **(b) BB's 14 has unknown signs.** NNA says BB "constructed 14 real equilibria" for K4. The signs of that construction are unknown (T1).
- **(c) LZBL's 18 may be a positive-coupling instance.** LZBL sample signed susceptances on the sphere. Up to switching (theta_j -> theta_j + pi on a cut) and the global flip b -> -b with theta -> -theta, which preserves every P, 16 of the 64 sign orthants are equivalent to all-positive coupling. So LZBL's unpublished 18 at P = 0 could itself be a positive-coupling instance. That would not collide with F04's printed values, but it weakens "no record above 16". F04's own caveat reports a positive-coupling best of only 14 at P = 0, so this is a possibility, not a demonstrated collision.
- **(d) Paywalled and figure-only material.** The Allerton 2018/2019 papers are paywalled. LZBL Fig. 7 plots K4 solution regions with positive b01, b02, b03, but the figure has no legend that can be read off. Its counts were rendered (`rt_NOV/lzbl_p8-08.png`) and are not extractable.

## Minor inaccuracies (no verdict change)

- The audit says Zimmer et al. found "192 nontrivial real vs 120 by sampling". The source says "at most 120 (nontrivial) feasible states" for sampling but "192 feasible states" for the search, without the word nontrivial.
- F04's gauge remark ("positive couplings = balanced sign pattern") misses the global flip b -> -b, theta -> -theta. All-negative patterns are also equivalent to positive coupling. The claims are unaffected.
- "Superseded internally by A3" in claims 3 and 4 depends on A3, which this red team did not check.

## Files

`rt_NOV/mk.py`, `rt_NOV/count.py`, `rt_NOV/rand3.py`, `rt_NOV/*.ms`, `rt_NOV/*.out`, `rt_NOV/rand{0,1,2}.json`, `rt_NOV/lzbl_p8-08.png`, `rt_NOV/2111.02568.{pdf,txt}`, `rt_NOV/2603.17376.{pdf,txt}`.
