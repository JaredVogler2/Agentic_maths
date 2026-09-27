# Deep dive PS-L032 — Birnbaum-importance pattern conjectures for Lin/Con/k/n systems

**Date:** 2026-09-27 (orchestrator). **Status after this dive:** `CANDIDATE_COUNTEREXAMPLE` for conjecture (2.34)
(exact, two independent implementations agree); `VERIFIED_FINITE_RESULT` (exact, all p ∈ (0,1)) for conjectures
(2.32), (2.33), (2.35)–(2.39) on the ranges below. Not peer reviewed; no human has checked it.

## 1. Frozen statement

Linear consecutive-k-out-of-n:F system (fails iff at least k consecutive components fail), i.i.d. component
reliability p, q = 1 − p. Birnbaum importance I_n(i) = ∂R/∂p_i. Relations (Q. Yao, *Birnbaum Importance Patterns and
Their Applications in the Component Assignment Problem*, PhD thesis, Univ. of Tennessee 2011, §2.1–2.3, full text
from the TRACE repository, text bitstream sha256 `6fcd0b43…c47b6`):
* i ≻u j iff I_n(i) > I_n(j) for all 0 < p < 1; i ≻c j iff I_n(i) > I_n(j) at p = 1/2;
* all statements concern components in the first half: "the default range of n is assumed so that each component i
  involved is in the first half part of the system, i.e., n ≥ 2i"; results for F systems also hold for G systems.

Conjectures (§2.3.2; (2.32)–(2.36), (2.38) from Chang, Chen & Hwang 2002 (J. Comb. Optim. 6), (2.37), (2.39) new in
Yao 2011 / Zhu, Yao & Kuo, IIE Transactions 44(4) 2012): (2.32) 2k−1 ≻c 2k+1 for k ≥ 4; (2.33) i+1 ≻c i for
2k < i < 3k−1; **(2.34) i ≻c tk+1 for i > tk+1 and t ≥ 2**; (2.35) i ≻u 2k+1 for i > 2k+1; (2.36) i ≻u k+1 for
i > k+1; (2.37) 2k+2 ≻u 2k+1; (2.38) 2k+1 ≻u k+1; (2.39) 3k+2 ≻u 3k+1. Yao: "We neither prove nor find
counterexamples to disprove them." Tested range there: 3 ≤ k ≤ 20, 2k+1 ≤ n ≤ 10k+1, p on the grid 0.01..0.99
(Chang et al. 2002: 3 ≤ k ≤ 8, n ≤ 50 and n = 60, 70, …, 200).

## 2. Prior-art audit

| step | finding (inspection, date 2026-09-27) |
|---|---|
| origin | Chang, Chen & Hwang 2002, J. Comb. Optim. 6 (snippet via scout) |
| strongest work | Yao 2011 thesis (full text); Zhu, Yao & Kuo 2012 IIE Trans. 44(4) (snippet; journal 403) |
| later work | WebSearch 2013–2026: citing papers are component-assignment metaheuristics (GA, ACO, PSO) and other system types; no resolution of (2.32)–(2.39) found |
| exact values | the thesis' own examples (Examples 1, 3) reproduced exactly by our code |
| not read | IIE Transactions journal version; Kuo & Zhu (2012) book *Importance Measures in Reliability, Risk, and Optimization* — must be checked for any later statement |

Openness: `OPEN_CONFIRMED_AS_OF_2026-09-27` for (2.34) as far as accessible sources show.

## 3. Computation (`pilots/birnbaum/`)

* `bi.py`: exact I_n(i) as integer polynomials in p (python-flint) from R(m) = R(m−1) − p q^k R(m−k−1) and
  I_n(i) = (R(i−1) R(n−i) − R(n))/q; ≻c by exact evaluation at 1/2; ≻u by exact counting of distinct real roots in
  (0,1) (square-free part, Möbius transform + Descartes, Vincent–Collins–Akritas bisection; unit-tested).
* Validation: reproduces Yao's Examples 1 and 3 to all printed digits; symmetry I(i) = I(n+1−i); proven Lemma 1(v)
  holds; **positive controls** — the five published disproofs ((2.18), (2.21), (2.28), (2.29), (2.31)) are all flagged
  (1–2 roots in (0,1)); `bi_count.py` (independent run-length counting DP at p = 1/2, no polynomials) agrees exactly
  with `bi.py` on 8,815 (n, k, i) cases; brute-force enumeration of all 2^n states agrees on small cases.
* Yao's range reproduced exactly: k = 3..20, 2k+1 ≤ n ≤ 10k+1: 125,934 checks, **0 failures** (uniform checks now
  cover all p ∈ (0,1), not only a 0.01 grid).
* Extended range k = 3..12, n ≤ min(30k+1, 400) (`run_k3-12_f30.log`, `conj_k3-12_f30.jsonl`): **(2.34) fails** for
  every k tested, first at (k, n) = (3, 72), (4, 78), (5, 96), (6, 114), (7, 134), (8, 166), (9, 188); e.g. k = 3,
  n = 72: I(36) < I(34) = I(11k+1) exactly, relative gap 1.96e−14 (strict, not a tie; verified by both
  implementations). Failures always involve i near n/2 and t ≈ 9–11; gaps shrink from ~1e−14 (k = 3) to ~1e−29
  (k = 9) — invisible to double-precision studies. All other conjectures: 0 failures in the range computed so far.
* Mechanism (hypothesis, to be proved): at p = 1/2, R(m) = Σ_j c_j λ_j^m over roots of x^{k+1} − x^k + 2^{−(k+1)};
  far from the ends, I_n(i) − I_n(j) is governed by the subdominant complex roots, so its sign oscillates with an
  exponentially small amplitude. This predicts failure of (2.34) for every k ≥ 3 and infinitely many n.

## 4. Scores

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | A 2002 conjecture, restated as open in 2011/2012, is disproved exactly; no later resolution found. |
| Publication significance | 3 | Corrects a published conjecture and explains why numerical studies missed it; the reversals are exponentially small, so reviewers may see the correction as technical unless paired with the asymptotic theorem. |
| LLM/coding-agent tractability | 5 | Found within an hour; the asymptotic proof is standard linear-recurrence analysis. |
| Verification strength | 5 | Exact integer/rational arithmetic, two independent implementations, positive controls. |
| Compute feasibility | 5 | Minutes on one CPU. |
| Data accessibility | 5 | Synthetic. |
| Time to first falsifiable result | 5 | Done. |
| Path to minimum publishable unit | 4 | Certified counterexamples + exact verification of the other seven conjectures on large ranges + mechanism; a theorem would strengthen it. |
| Prior-art saturation risk (5 = low) | 4 | Niche, little activity since 2012; the journal version and the Kuo–Zhu book still need checking. |
| Venue fit | 4 | IEEE Trans. Reliability, Naval Research Logistics, Reliability Eng. & System Safety, OR Letters, Statistics & Probability Letters. |
| Reproducibility | 5 | Pure Python + python-flint; deterministic. |
| Human-expert dependency (5 = low) | 4 | A reliability expert should confirm the conventions (first-half, strictness) match the authors' intent. |

Competition 2024–2026: low.

## 5. Decision

**PROMOTE** (secondary-project candidate). Kill criteria: the authors' intended meaning excludes near-middle
components or allows ties (check the IIE version); or a later publication already reports these reversals.
Next: finish the extended run; certify the first counterexample for each k with a standalone verifier; prove the
asymptotic statement; push uniform conjectures to larger n (they are the more consequential ones).
