# PS-L039 Is there an election of Condorcet dimension 4?

**Status:** parked · **Track(s):** P · **Ladder level:** 3 · **Label:** `VERIFIED_FINITE_RESULT` (stepping stones;
main question `OPEN_CONFIRMED_AS_OF_20261003`) · **Portfolio role:** exploratory

## The question
Does some profile of strict rankings (any number of voters) have no Condorcet winning set of size 3, i.e. every
3-set S is overthrown by an outside candidate preferred to all of S by at least half of the voters? Posed by Elkind
et al., restated by Geist (2014), listed as unsolved by Epoch AI (FrontierMath open problems). Known: dimension 3 is
attained; size 5 always suffices (Song-Nguyen-Lin).

## Why it matters
A dimension-4 election would disprove the Charikar et al. conjecture (size 3 always suffices); a proof that 3 or 4
suffices would close a central gap in multiwinner social choice.

## Why an agent can win here (§5)
Only for cheap certified stepping stones and audits; the main question appears to need very large instances or a new
proof idea, and is already targeted by theory groups and AI labs.

## Where things stand
- F03 (`PROOF_DRAFT`, correction): the "simplified dual" conjecture of arXiv:2604.19851 §5 has value exactly 1/(k+1),
  so it is trivially true and, contrary to the paper, does not imply size-4 Condorcet winning sets.
- F04 (`VERIFIED_FINITE_RESULT`): every election with at most 7 candidates has a size-3 Condorcet winning set (exact
  Farkas-tree certificate, checked by an independent checker).
- F05/F06: cyclic profiles and the general m = 8 case (see findings).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | OPEN_CONFIRMED_AS_OF_20261003 | dimension-4 existence open as of 2026-10-03 |
| F02 | REPRODUCED_BASELINE | Geist 6x6 profile has dimension 3; search rediscovers dimension-3 profiles (m=6; cyclic m=7) |
| F03 | PROOF_DRAFT | 2604.19851 dual conjecture: u*_k = 1/(k+1); claimed implication to CWS is invalid |
| F04 | VERIFIED_FINITE_RESULT | no dimension >= 4 with m <= 7 candidates (certified) |

## Next gate
Red-team F03 and F04; complete/check the m = 8 certificate; decide on contacting the authors of 2604.19851.
