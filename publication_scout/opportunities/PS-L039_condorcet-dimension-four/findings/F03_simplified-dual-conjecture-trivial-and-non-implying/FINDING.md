# F03 The simplified dual LP of arXiv:2604.19851 has value exactly 1/(k+1) and does not bound the Condorcet margin

Opportunity: PS-L039 · Date found: 2026-10-03 · Label: `PROOF_DRAFT` · Track(s): P

## Claim
Let u*_k(m) be the optimum of the "simplified dual linear program" of Zilberstein-Berker-Li-Martins
(arXiv:2604.19851v1, §5.3, eqs. (14)-(15)), in the form of their Conjecture 5.2: gamma a probability distribution on
pairs (W, c) with |W| = k, c in C \ W, and u(gamma) = max over rankings s of sum{gamma_{W,c} : c >_s W}.
Then for every m >= k+1:

1. u*_k(m) = 1/(k+1) exactly. Hence Conjecture 1.1/5.1/5.2 (u*_k <= 2/k) is true, for a trivial reason.
2. The paper's statement "By weak duality, proving this conjecture would immediately imply that alpha <= 2/k, meaning
   that Condorcet winning sets of size 4 always exist" is incorrect: u*_k does not upper-bound
   alpha*_k = max_x min_W max_{c not in W} P_x(c,W). By LP duality u*_k = max_x min_W min_{c not in W} P_x(c,W)
   <= alpha*_k, i.e. the inequality goes the other way. Concretely for k = 2: u*_2 = 1/3, while the Geist profile
   gives alpha*_2 >= 1/2 (and the paper's own Table 3 reports alpha* = 0.524 at m = 7, k = 2), so a feasible point of
   (14)-(15) with value 1/3 is not an upper bound on alpha*.
3. If (14) is read literally (c ranging over all of C, including c in W), u*_k = 0, since a pair (W, c) with c in W
   is covered by no ranking.

Status: items 1-3 are proved below (short proofs) and checked by exact computation for 3 <= m <= 7, all k < m.

## Evidence (proof)
(1, upper) Fix a (k+1)-set T and put gamma uniform on the k+1 pairs (T \ {c}, c), c in T. In any ranking s exactly one
c in T is above all other members of T, so each ranking covers exactly one pair: u(gamma) = 1/(k+1).
(1, lower) For any gamma, the average over a uniformly random ranking s of sum gamma[c >_s W] equals
sum gamma Pr[c is top of W + c] = 1/(k+1); the maximum is at least the average.
(2) The LP dual of min{u : u >= A^T gamma pointwise, sum gamma = 1, gamma >= 0} is max{alpha : x in Delta(S),
P_x(c,W) >= alpha for all pairs (W,c)} = max_x min_{W,c} P_x(c,W) <= max_x min_W max_c P_x(c,W) = alpha*_k.
Since 1/(k+1) <= 2/k for every k >= 1, if the paper's claimed implication held, it would prove that size-4 CWS always
exist, and at k = 2 it would give alpha*_2 <= 1/3, contradicting the existence of dimension-3 profiles (F02).

## Verification
`work/A2_dual_conjecture_lp/dual_lp.py` (output `dual_lp_output.txt`): exact integer verification of both certificates
(each ranking covers exactly one pair of the T-certificate; each pair is covered by exactly m!/(k+1) rankings) for
3 <= m <= 7 and every 1 <= k < m; HiGHS floating optimum agrees (m <= 6). Literal-(14) reading checked at m=4, k=2.
Correlated-verification caveat: same agent wrote proof and check.

**Red team, 2026-10-03: CONFIRMED.** The red team re-fetched arXiv:2604.19851v1 and quotes eqs. (1), (10)-(15),
Conjectures 5.1/5.2 and Table 3 verbatim in `red_team/RT_F03_2026-10-03.md`. It then wrote its own verifier without
reading A2's code (`red_team/F03_replicator/rt_verify.py`: position-vector representation, exact Fractions, HiGHS
threads=1, negative controls).

- Items 1-3 were reproduced:
  - exact certificates for 2 ≤ m ≤ 7 and all k < m (35147 objects);
  - LP optima equal to 1/(k+1) for m ≤ 6;
  - literal c ∈ C reading gives 0.
- α* > u*_k was shown exactly for k = 1 (2/3 > 1/2), for k = 2 (α*(4,2) = 2/5 > 1/3, matching the paper's Table 3)
  and for k = 3 (cyclic m = 7: 2/7 > 1/4).
- Wording refinement R1: call the weak-duality *inference* invalid. Do not suggest that α ≤ 2/k is false; that
  bound is open for k ≥ 3.
- Extra observation O1: the paper's §5.2 premise that the LP relaxation value is independent of large Q fails for
  m − k ≥ 2 (the value grows linearly in Q). This is not part of F03.
- Same-model-family correlated-verification caveat applies.

## Novelty
Read arXiv:2604.19851v1 in full (2026-10-03). Its only citing paper (2608.27653) cites it for computational evidence
only. No erratum or v2 found on arXiv (API, 2026-10-03). Novelty class: correction of a published claim.

## Caveats and open questions
This does not affect the paper's search results (MILP/infMILP), only its §5 "path towards an upper bound". A correct
dual approach would have to handle the inner max over challengers (e.g. via the MILP's branching, as the paper's
observed node bounds <= 2/k suggest), not the LP relaxation simplified as in §5.3. Courteous route: notify the authors.

## Provenance
2026-10-03 pilot. Reproduce: `python3 work/A2_dual_conjecture_lp/dual_lp.py`.

## Promotion
Not promoted (a short note/comment at most; probably best communicated privately to the authors).
