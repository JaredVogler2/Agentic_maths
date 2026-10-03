# F01 Published lower bounds 4/3 (m = 2, 3) and 19/14 (m = 3, 4) reproduced with an own solver and an independent tree checker

Opportunity: PS-L007 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
In the integer lower-bound game G(m, S, T) of Online Bin Stretching (items are integers in [1, S]; after every item the
multiset must fit into m bins of capacity S; the algorithm must keep every load ≤ T − 1), the adversary has a winning
strategy for (m, S, T) = (2, 3, 4), (3, 3, 4), (3, 14, 19) and (4, 14, 19). Hence s*(2), s*(3) ≥ 4/3 and
s*(3), s*(4) ≥ 19/14. All four are known results (Kellerer et al. 1997; Azar–Regev 2001; Gabay–Brauner–Kotov 2017;
Böhm et al. 2017; Böhm–Simon 2022). Computationally certified (finite trees checked by a separate checker).
Also reproduced as game values: the algorithm wins G(2, 9, 13), G(2, 6, 9), G(3, 16, 22) and G(3, 19, 26), consistent
with s*(2) = 4/3 and with the "No" entries 22/16 and 26/19 in Böhm et al. 2014/2017, Table 1 (these "No" values are
not certified: no algorithm certificate was produced).

## Evidence
`work/A1_minimax/bs.cpp` (own exact minimax solver, from the definition); trees `work/A1_minimax/tree_m2_4_3.txt`
(5 nodes, equal to the 5-node tree in Böhm–Simon Table 2), `tree_m3_4_3.txt` (6), `tree_m3_19_14.txt` (160-node DAG,
0.83 s, 466,361 states), `tree_m3_19_14_mon2.txt` (161), `tree_m4_19_14.txt` (182-node DAG, 40 s, 9.5M states);
run logs `work/A1_minimax/runs*.out`; hashes in `verification/manifest.sha256`.

## Verification
`verification/check_tree.py` (stdlib only; output `verification/check_tree.out`): recomputes loads and items from the
root along every edge (stored states not trusted), checks each item in [1, S], offline feasibility of the full multiset
at every node with a configuration-set DP (the solver uses DFS bin packing: different algorithm), exact coverage of all
algorithm responses (all m bins enumerated, canonicalised by sorting), and that leaves admit no legal placement. Counts
printed: 5/6/160/161/182 nodes checked, 2/2/48/49/56 leaves. Negative controls: T + 1 and S − 1 rejected for every
tree; random item-size mutations and deleted child edges rejected in 145/148 cases; the 3 accepted mutations were
inspected and are genuinely valid strategies (a leaf item reduced by 1 that still fits nowhere, e.g. loads (14,6,6),
item 14 → 13). Caveat: solver and checker were written by the same agent in one session (different languages and
feasibility algorithms) — correlated evidence; no Coq check was run.
Red-team cross-check (`red_team/RED_TEAM_2026-10-03.md`, `work/RT_redteam/`): a second solver written without reading
bs.cpp (dense-array feasibility DP) reproduced the same outcomes and node counts (5, 6, 160, 182) and the four
algorithm-win controls, plus boundary controls G(3, 14, 20) and G(4, 14, 20) (algorithm wins, as the published UBs
require); a third checker (`rt_check.py`, CP-SAT feasibility, recomputes all path-states from the root) found all 5
folder trees VALID (5/6/160/161/182 path-states) and rejected 32/32 controls per tree. Still agent-only (same model
family, same frozen statement and tree format): correlated evidence.

## Novelty
Novelty class (§10): stronger or certified verification of a known claim — here only a reproduction; no novelty.

## Caveats and open questions
Our "monotonicity" convention (item ≥ previous − mon) needs mon = 2 for 19/14 at m = 3, while Böhm–Simon report
monotonicity 0; their definition evidently differs (not investigated further).

## Provenance
PS-L007 deep-dive agent, run claude/jolly-faraday-rc4neg, 2026-10-03. Reproduce:
`cd work/A1_minimax && g++ -O2 -std=c++17 -o bs bs.cpp && ./bs 3 14 19 -1 t.txt && python3 ../../verification/check_tree.py t.txt`.
Disclosure status: private.

## Promotion
Not promoted.
