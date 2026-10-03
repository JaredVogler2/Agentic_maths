# F02 Order 6: no instance above 48 found (annealing, regular-group enumeration, CP-SAT); negative probe result

Opportunity: PS-L041 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
No order-6 instance with more than 48 stable matchings was found by: (i) simulated annealing over all profiles,
22 completed restarts x 5M moves (random and Latin-48 starts), every restart ending at 44 or 48; (ii) exhaustive
enumeration of all profiles invariant under a regular simultaneous action of Z6 (max 28) or S3 (max 48); (iii)
CP-SAT for ">= 49 stable matchings with man-optimal / woman-optimal matchings differing by three 2-cycles": UNKNOWN
after 600 s. Every 48-instance found by annealing has the same stable-matching structure as the A351413 dihedral Latin
example (each person has 6 stable partners; pair multiplicities 5, 9, 10 each on 12 pairs). This is empirical
evidence consistent with the A357271 conjecture "a(6) ... conjectured to be exact" (M(6) = 48); it proves nothing.

## Evidence
`work/A1_backtrack_sa/runs/n6_*.log` and `*_best.txt`; `work/A2_group_symmetric/grp_6_*.out`;
`work/A4_cpsat/n6k49_222.out`; `latin48_n6.txt` (the A351413 instance, 48 by both counters).

## Verification
The 48-instances were recounted by both independent counters (`verification/verify_all.py` V4). 40/40 adjacent-swap
mutants of the Latin 48 instance have fewer than 48 (V3), i.e. it is a strict local maximum under adjacent swaps.

## Novelty
Novelty class (§10): none claimed (negative search result; consistent with an OEIS conjecture that the Ong et al.
2024-2025 hill climbing also did not refute).

## Caveats and open questions
What a better attack needs: an exact method. Options: (a) CP-SAT/SAT with the v2 symmetry breaking plus proof logging,
first proving M(5) = 16 (K = 17 UNSAT for both derangement types (5), (3,2)) to calibrate; n = 6 needs K = 49 UNSAT
for the 4 derangement types (6), (4,2), (3,3), (2,2,2) and is probably months of CPU without new structure;
(b) search over realizable rotation posets: #stable matchings = #down-sets of the rotation poset, so M(6) > 48 needs a
realizable poset with > 48 down-sets; enumerating posets on few rotations and testing realizability by SAT may be
much smaller than profile space.

## Provenance
PS-L041 probe agent, 2026-10-03. Disclosure status: private.

## Promotion
Not promoted.
