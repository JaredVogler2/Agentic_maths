# F07 Merge lemma: abnormality is inherited by job merges; extremal witnesses can be taken merge-irreducible

Opportunity: PS-L004 · Date found: 2026-10-02 · Label: `PROOF_DRAFT` · Track(s): P

## Claim
Let I be an O3||Cmax instance with T = max(Lmax, dmax) and omax as in STATUS.md. Let j != k be two jobs with
p_ij + p_ik <= omax for every machine i, and d_j + d_k <= T. Let I' be I with j and k replaced by one job of
operation lengths p_ij + p_ik. Then Lmax(I') = Lmax(I), omax(I') = omax(I), T(I') = T(I), and
**I' normal implies I normal** (equivalently, I abnormal implies I' abnormal, with the same Lmax/omax).
Corollary: if some abnormal instance has ratio r, then some *merge-irreducible* abnormal instance with ratio r and no
more jobs exists. So the maximal abnormal ratio over a class closed under merges (such as C(N,K,cut)) is attained by
a merge-irreducible instance. Special cases: two single-operation jobs on different machines can always be merged
when T >= 2 omax, so an irreducible instance with Lmax >= 2 omax has single-operation jobs on at most one machine;
and Sevastyanov's 10-job family merges down to the 4-job proportionate family.
Status: proved (short written proof below). The proof has been checked by its author only.

## Evidence
Proof. Loads: machine i gains p_ij + p_ik from the new job and loses p_ij and p_ik, so the loads are unchanged. The
new operations are <= omax, and the old maximal operation keeps its value or is merged with a 0, so omax is unchanged.
The new job length d_j + d_k <= T, so T is unchanged. Take a schedule S' of I' with makespan T. On each machine i,
the merged operation occupies [s_i, s_i + p_ij + p_ik). Give job j the piece [s_i, s_i + p_ij) and job k the piece
[s_i + p_ij, s_i + p_ij + p_ik). Machine occupancy is unchanged, so no machine conflict appears. Job j's pieces lie
inside the merged job's intervals, which are pairwise disjoint, so job j never runs two operations at once, and the
same holds for job k. All other jobs are untouched. This is a feasible schedule of I with makespan T, so I is normal. ∎
Pruning use (attack A2): mergeability of a pair in a partial multiset persists when jobs are added (omax and T only
grow), so a whole enumeration subtree can be cut. Implemented in `work/A2_merge_irreducible/irr_screen.c`.
Canonical irreducible counts: 711,507 (N<=5, K=3, r>=3; full class 1,299,190), 5,688,856 (N<=6, K=3, r>=3; full
18,539,984), 16,769,533 (N<=5, K=4, r>=13/4; full 25,267,583). Screen-unresolved: 31, 86 and 444.

## Verification
Consistency check (`work/A2_merge_irreducible/consistency.py`, see its output file): every abnormal instance found in
the full classes either is merge-irreducible or merges to an abnormal instance of the same class. The test is run on
the merged instance with both oracles. The proof itself has not been checked by an independent human or formal tool
(correlated agent-only check).

## Novelty
Not searched specifically. Splitting and merging arguments are standard in open-shop normality work (for example
the "irreducible bin packing" / instance-reduction papers of Chernykh et al., known only by title and snippet).
Treat as folklore until checked. UNVERIFIED_FROM_MEMORY: similar job-merging reductions appear in the
Sevastyanov school.

## Caveats and open questions
Pruning is weak for small K: op sums exceed K too easily, so pairs are rarely mergeable. The lemma matters more for
large K and many jobs. It does not reduce the operations of a single job.

## Provenance
Found by the PS-L004 session on 2026-10-02 (orchestrated run). Reproduce the counts with
`work/A2_merge_irreducible/irr_screen N K num den 60 1 1`.

## Promotion
Not promoted.
