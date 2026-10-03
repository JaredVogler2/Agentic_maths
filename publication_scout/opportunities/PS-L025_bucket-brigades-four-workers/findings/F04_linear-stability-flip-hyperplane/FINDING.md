# F04 Local stability of the balanced fixed point for n workers; n = 4 region; neutral 2-cycle families on the flip hyperplane

Opportunity: PS-L025 · Date found: 2026-10-03 · Label: `PROOF_DRAFT` · Track(s): P

## Claim
(i) (all n) The balanced fixed point x* = (v1, v1+v2, ...)/sum(v) lies strictly inside the no-blocking cell
(at x*, the gap between workers i and i+1 changes linearly from v_i T to v_{i+1} T > 0). The linear part there is
the companion matrix with characteristic polynomial p(lam) = lam^{n-1} + r_{n-1} lam^{n-2} + ... + r_2 lam + r_1,
r_j = v_j/v_n (symbolic check n = 2..7, work/A2_linear_theory/linear_checks.py). Hence x* is locally
asymptotically stable iff p is Schur stable. Consequences: p(0) = r_1 gives BBE99 Lemma 1 (v1 < vn necessary);
p(-1) = 0 iff v1 - v2 + v3 - ... = 0 for the alternating sum with the sign pattern of the coefficients
(n = 3: v2 = v1 + v3, the Region 1/2 boundary of BBE99; n = 4: v1 + v3 = v2 + v4).
(ii) (n = 4, Jury criterion) x* is locally asymptotically stable iff
     v1 < v4,   v1 + v3 < v2 + v4,   v4^2 - v1^2 > |v1 v3 - v2 v4|.
(20,000 random parameter checks agree with the numerical spectral radius.) In particular "last worker fastest"
is not sufficient for n = 4 (e.g. v = (0.9, 0.1, 0.99, 1) violates the second condition), confirming BBE99's
remark that such examples are "easily found".
(iii) On the flip hyperplane v1 + v3 = v2 + v4 the fixed point is not isolated as an asymptotic state: for
v = (1,2,4,3), the segment x* + t w, w = (r1, r2 - r1, 1), |t| <= 3/100, consists of exact period-2 points
(verified exactly at 13 points), and generic orbits converge to *different* members of this family depending on
the start (float, work/A1_exact_reset_map/neutral.out). Several orders of the arithmetic speed sets used in the
sweep (F02) lie on this hyperplane, which explains their "singular" period-2 outcomes.

## Evidence
work/A2_linear_theory/linear_checks.py/.out; verification V6; work/A1_exact_reset_map/neutral.py/.out.

## Verification
Symbolic (sympy) for (i) up to n = 7 plus the general companion-matrix argument; random checks for (ii); exact
rational checks for (iii). Elementary; single-agent work.

## Novelty
Novelty class: probably rediscovery-level for (i)-(ii) (standard linearisation; BBE99 did eigenvalue analysis for
n = 3 and Lemma 1 for general n); (iii) not seen in the sources read. Low significance; useful as a lemma.

## Caveats and open questions
Local only; says nothing about global convergence (cf. ADLM Sec. 3.2 open Region-1 question for n = 3).

## Provenance
Run claude/jolly-faraday-7qhvlh, 2026-10-03. Reproduce: `python3 work/A2_linear_theory/linear_checks.py`.

## Promotion
Not promoted (lemma for a paper built on F03).
