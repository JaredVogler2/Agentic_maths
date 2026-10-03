# F04 Every election with at most 7 candidates has a Condorcet winning set of size 3 (exact certificate)

Opportunity: PS-L039 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
For every m <= 7 and every profile of strict rankings over m candidates with any finite number of voters (equivalently
every rational, indeed every real, distribution x over the m! rankings), there is a 3-set S such that for every
y not in S strictly fewer than half of the voters rank y above all members of S. So no election with <= 7 candidates
has Condorcet dimension >= 4. Computationally certified (exact integer certificates), for m = 5, 6, 7 separately
(m <= 3 is trivial: the whole candidate set is a CWS of size <= 3; m = 4 follows from m = 5 by appending a candidate
ranked last by every voter, which does not change which 3-sets of the original candidates are CWS — the new
candidate is never above anything — cf. Geist 2014 Observation 1).

## Evidence
Branch-and-Farkas search `work/A3_farkas_branch_search/search2.py m out.json` (HiGHS LP, single thread):
dimension >= 4 iff some challenger map f (3-set W -> c not in W) admits x with P_x(f(W),W) >= 1/2 for all W.
The tree branches on f; leaves carry integer LP-dual (Farkas) certificates y with
max_s sum_r y_r a_r(s) < (1/2) sum_r y_r, where rows are either pair constraints of f or the valid aggregated
constraints sum_{c not in W} P_x(c,W) >= 1/2; isomorphic maps are reused with an explicit relabelling.
Trees: `tree2_m5.json` (1 leaf), `tree2_m6.json` (3 internal, 4 cert, 3 iso), `tree2_m7.json` (132 internal nodes,
390 certificate leaves, 7 iso leaves; search 3.5 s). Hashes: `verification/HASHES.txt`.

## Verification
`verification/check_tree.py` (independent of the search code: recomputes coverage from all m! full rankings, not
prefix classes; checks branching completeness, that every pair row belongs to the path's map, exact integer
inequality for every ranking, and isomorphism leaves against earlier validated nodes). m=7: all 390 certificates
checked against 5040 rankings each. Negative controls: 20/20 mutated trees rejected (dropped child, truncated
certificate, altered challenger, perturbed relabelling) for m = 6, 7. Positive control: the same method at k = 2 finds
a dimension-3 profile at m = 6 and refutes m <= 5 (F02), matching the literature.
Completeness argument: root fixes f({0,1,2}) = 3 by renaming candidates; every internal node branches over all
challengers of the chosen committee; so every map f extending the root is covered.
Correlated-verification caveat: search and checker written by the same agent on the same day.

Red team 2026-10-03 (independent replicator; did not read search2.py / check_tree.py): verdict **CONFIRMED**.
Own checker `red_team/F04_replicator/rt_check_tree.py` (position-vector representation, all m! rankings, exact
int64) accepts tree2_m5/m6/m7 (m=7: 390 certificates x 5040 rankings, 132 internal, 7 iso leaves); 53/54 mutated
trees rejected (the accepted one drops a redundant row and is still valid). Aggregated rows, root WLOG, iso reuse
(either sigma or sigma^-1 is sound; 3 iso leaves need sigma^-1), strict 2*max < sum boundary, and the m=4 reduction
all audited as sound. Second exact methods: full enumeration of all 1024 maps at m=5 gives alpha*(5,3) = 3/10
exactly; a differently designed DFS (pair rows only, no iso) refutes all maps at m=5 and m=6 with exact integer
Farkas certificates; MILP gives alpha* = 1/4, 3/10, 1/3 for m=4,5,6, matching 2604.19851v1 Table 3. At m=7 the second methods were inconclusive (MILP hit its 20 min limit with dual bound
0.5000 and an exact incumbent of 6/17; the DFS without aggregated rows timed out), so m=7 rests on the re-checked tree
alone. Note for
Novelty: that paper's Table 3 proved (floating-point Gurobi) upper bound 0.429 < 1/2 at m=7, k=3 already implies
the claim numerically, so "stronger or certified verification" is the correct and only novelty class. Report:
`red_team/RT_F04_2026-10-03.md`. Same-model-family caveat applies.

## Novelty
Zilberstein et al. (arXiv:2604.19851v1) Table 3 reports, from Gurobi with a 720 s timeout, alpha*(m=7,k=3) in
[0.345, 0.429] (floating point, no certificate) and exact MILP values for m <= 6; Geist (2014) SAT only for fixed small n.
This finding gives an exact, independently checkable certificate for all electorate sizes at m <= 7.
Novelty class: stronger or certified verification.

## Caveats and open questions
Uses the threshold convention "overthrow iff >= 1/2" (dimension >= 4 is the harder-to-satisfy reading; under ">"
the claim is implied). The search computes with floats but every pruning is re-verified exactly; nodes whose
rounded certificate fails exact verification are branched further (none occurred).

## Provenance
2026-10-03 pilot. Reproduce: `python3 work/A3_farkas_branch_search/search2.py 7 t.json && python3
verification/check_tree.py t.json --negative-controls`.

## Promotion
Not promoted (stepping stone; m = 8 is the next case, see F05).
