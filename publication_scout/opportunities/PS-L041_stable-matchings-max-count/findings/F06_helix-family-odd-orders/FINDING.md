# F06 A "helix" family of odd-order instances: 1790 (n = 11), 8048 (n = 13), 35525 (n = 15), 666498 (n = 19)

Opportunity: PS-L041 · Date found: 2026-10-03 · Label: `CANDIDATE_CONSTRUCTION` · Track(s): P

## Claim
For k >= 1 and n = 2k+1, let H(R; k, k+1) be the poset on {0, ..., R-1} in which t covers t-k and t-k-1 (when those are
>= 0). The explicit swap-schedule instance S_k of order n (construction below, files `instance_helix_n{n}.txt`) has,
for k = 1..9, exactly as many stable matchings as H(2k^2; k, k+1) has ideals, and its rotation poset is isomorphic to
H(2k^2; k, k+1) (Hasse-diagram labelling found for every k = 1..9; poset taken from rp.c's explicit precedence,
`work/A6_structure/helix_iso_summary.out`):

| n | 3 | 5 | 7 | 9 | 11 | 13 | 15 | 17 | 19 |
|---|---|---|---|---|---|---|---|---|---|
| #stable of S_k | 3 | 16 | 81 | 388 | **1790** | **8048** | **35525** | 154684 | **666498** |
| best published | 3 (=M) | 16 (=M) | 81 | 365 | 1690 | 7123 | 27059 | 200832 | 637336 |

Bold entries exceed the best published lower bound we found (Ong et al. 2025 file for n = 7..15; A357271 = Thurber
2002 Appendix C for n = 17, 19). So M(11) >= 1790, M(13) >= 8048, M(15) >= 35525, M(19) >= 666498
(computationally certified counts of explicit instances; lower bounds only). For n = 17 and n >= 21 the family is
below A357271 (154684 < 200832; 2848096 < 3506880 at n = 21, abstract count only): the per-order growth of the family
falls from 2.31 towards about 2.07, below the 2.28^n of Irving-Leather/Knuth, so it is a small-n phenomenon.

The construction (search-free, `work/A7_helix_family/helix_explicit.py`): M0 = {(i, i)}. Rotation t = 0..2k^2-1 takes
couple X_t (put on track 0 by rotation t-k, or the next unused initial couple) and Y_t (put on track 1 by rotation
t-k-1, or the next initial couple), and swaps the women: X_t = (a, w), Y_t = (b, w') -> (a, w') on track 0 and (b, w)
on track 1. Man lists: his partners in order of formation, then the other women by index; woman lists: her partners
in reverse order, then the other men by index. So k "lag-k" men and k+1 "lag-(k+1)" men; each lag-k man meets all
2k+1 women, which is why R stops at 2k^2. No couple is formed twice (asserted for k = 1..40).

Structure (the "structure" asked for by kill criterion 4): the published 81 (Ong et al., n = 7), our 388 (F04,
n = 9), the M(5) = 16 extremal instances found by CP-SAT (A4) and the annealer's own 1790 at n = 11 (seeded from Ong
1690, independent of this construction) all have rotation poset exactly H(2k^2; k, k+1); all their rotations have
size 2. The published 365, 1690 and 7123 instances have the same R (32, 50; 71 vs 72) but defective boundaries. Our
order-7 85 (F03) is NOT a helix (R = 20), so the helix is not optimal at n = 7; boundary defects can beat it.

## Evidence
* Instances: `instance_helix_n{3,5,7,9,11,13,15,17,19}.txt`; stable-matching listings for n = 11, 13
  (`instance_helix_n11_stable_matchings.txt`, 1790 lines; `..._n13_...`, 8048 lines).
* Builders: `work/A7_helix_family/helix_build.py` (backtracking schedule search; it never needed to backtrack) and
  `helix_explicit.py` (deterministic rule above; byte-identical output for k = 1..9).
* Abstract counts: `work/A6_structure/helix.py` (transfer DP over a window of b elements, checked against brute force
  on 108 small cases); isomorphism test `work/A6_structure/helix_iso.py` (outputs `helix_iso.out`, `helix_iso_summary.out`).
* Annealing corroboration: `work/A5_rotation_poset/runs/n11_ong_s1112_best.txt` (1790, found by annealing from the
  Ong 1690 instance; its poset is H(50;5,6)). Annealing from S_k (n = 9, 11: 1.5M moves; n = 13: 240 s) found nothing above
  388 / 1790 / 8048.

## Verification
* `python3 verification/check_helix.py` (output `verification/check_helix.out`): for n = 3..17, (1) the
  definition-level lattice counter `verification/smp.py` (each reached matching re-checked) with every listed matching
  re-tested by an inline O(n^2) blocking-pair test (200535 matchings); (2) the red team's DFS counter
  `red_team/rt_count.py` (different algorithm, different author session) for all n = 3..17; (3) the red team's C brute
  force over all n! matchings `red_team/rt_brute.c` for n <= 11 (39916800 matchings at n = 11). All agree with the
  claims. Negative controls: 60 single-swap mutants (lattice == DFS on all; 58 change the count); 799 random
  non-listed matchings rejected.
* `python3 verification/check_helix_n19.py` (output `check_helix_n19.out`): n = 19, lattice counter 666498 (each of
  the 666498 matchings re-tested). The search counter `work/A5_rotation_poset/rp.c` gives the same with two algorithms.
* None of these counters is the search/builder code; but all were written by AI agents of one model family
  (correlated evidence). Not yet red-teamed for this finding.

## Novelty
§9.6 openness check, 2026-10-03, in the discovery's own terms (about 30 min): OEIS searches "3,16,81,388,1790",
"1,3,16,81,388", "16,81,388", "81,388,1790", "388,1790,8048", "1790,8048,35525", "8048,35525,154684",
"stable matchings 8048", "48,81,268,365,1000,1690": no results (saved in `literature/openness_2026-10-03_wave2/`).
A357271 (rev. #23, May 2025) and A357269 (rev. #30) unchanged; A371810 / A069124 / A069156 have no larger values at
n = 11, 13, 15, 19 (A371810 a(19) = 650736, a pseudo-Latin count flagged as likely incorrect). arXiv API searches
("number of stable matchings", "rotation poset", stable marriage lower bound; newest Ishida 2026, arXiv:2607.10306
and arXiv:2609.17418, abstracts read: group templates and shield number, no such counts). Web searches for
helix/2-rotation poset constructions and for the Biola group's follow-ups (Biola news item 2025-03-10, read: no
numbers) found nothing. Not checked: Thurber 2002 full text, the Ong et al. poster (JSTOR), Eilers' unpublished
work, Gusfield-Irving 1989 book (the idea of realising a poset by 2-rotations may be classical: UNVERIFIED).
Novelty class (§10): new result (improved lower bounds for n = 11, 13, 15, 19 and an explicit family explaining the
81 and 388 instances), pending red team and bibliographic confirmation.

## Caveats and open questions
* Lower bounds only. That every S_k realises H(2k^2; k, k+1) is verified for k <= 9, not proved; a proof should be
  short (no repeated couple by a residue argument; each man's consecutive stable partners are adjacent on his list,
  so there are no type-2 precedences; the type-1 precedences are exactly t-k and t-k-1). That is the next step.
* The family is beaten at n = 7 (85, F03) and is below Thurber for n = 17 and n >= 21, so it is not the answer to
  Knuth's question; it is a good small-n template. Local defects (as in the 85) may improve n = 11, 13.
* Any OEIS update is a public action for the owner (§3.4).

## Provenance
PS-L041 follow-up agent (Claude, AI), 2026-10-03, run claude/jolly-faraday-hmxakl wave 2. Reproduce:
`python3 work/A7_helix_family/helix_explicit.py 9 && python3 verification/check_helix.py`. Provenance class: AI-core.
Disclosure status: private.

## Promotion
Not promoted. Together with F03/F04 it forms one small paper-sized unit ("a helix family of stable marriage
instances and improved lower bounds for odd n <= 19"); decide after red team and a proof of the family.
