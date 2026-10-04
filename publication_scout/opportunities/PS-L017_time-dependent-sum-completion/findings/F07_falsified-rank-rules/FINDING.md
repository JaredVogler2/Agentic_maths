# F07 Three rank-pattern rules for optimal V-shapes are false (negative)

Opportunity: PS-L017 · Date found: 2026-10-04 · Label: `FALSIFIED` · Track(s): P

## Claim
We posed three hypotheses ourselves, suggested by S1's Examples 1-4 and the regular family (F05). Each is refused by an
exact counterexample. Here c_1 > c_2 > ... are the remaining coefficients after a_0, and the "rank pattern" says which
branch holds each c_i.
- **H1: the period-4 pattern R L L R R ... is always optimal.** False: only 101 of 300 uniform {2..99} instances
  follow it (`work/A2_structure/s_u99.txt`). Smallest listed counterexample: N = 7, a = (97, 87, 61, 55, 53, 29, 2),
  with optimal pattern RLRLL.
- **H2: no three consecutive ranks lie on one branch.** False on 12 of 400 log-uniform instances
  (`s_other.txt`). Example: N = 6, a = (70.8, 55.5, 8.4, 3.5, 3.0, 1.5) (a = b/10), with optimal pattern RLLL.
- **H3 (PAIR): positions k and n+1−k hold the ranks {2k−1, 2k} while both branches are non-empty.** False on 374 of
  8,004 optima, mostly clustered instances (`layers_out.txt`). Example: N = 8, a = b/10 with
  b = (155, 117, 27, 25, 23, 21, 20, 12).

## Evidence
C enumeration (exact, int128) driven by `work/A2_structure/structure.py` and `layers.py`. The C code agrees with the
Python checker on 990 instances (F02).

## Verification
The three listed counterexamples were re-checked by brute force over all N! orders in exact Fractions with
`verification/pdef.py` (5,040 / 720 / 40,320 orders; each has exactly two optimal orders, a mirror pair, with the
stated pattern). Agent-only check.

## Novelty
Novelty class (§10): new result (negative, about self-posed rules; minor). Recorded so that the rules are not retried.

## Caveats and open questions
P4 (F06) is the only rank rule tested here that survived.

## Provenance
claude/jolly-faraday-q88f9i, 2026-10-04.

## Promotion
Not promoted.
