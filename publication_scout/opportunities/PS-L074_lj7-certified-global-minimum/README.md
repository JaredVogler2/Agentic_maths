# PS-L074 Certified global minimum of LJ7 (and LJ8) by rigorous interval branch-and-bound

**Status:** parked · **Track(s):** P, O · **Ladder level:** 2 · **Label:** `INFEASIBLE_WITH_CURRENT_RESOURCES` ·
**Portfolio role:** none

## The question
Give a machine-checkable certificate that the pentagonal bipyramid (E = -16.505384168...) is the global minimum of the
7-atom Lennard-Jones cluster, then LJ8 (-19.821489...). Deterministic certificates exist only for N <= 6:
- N = 5 by Charibde (Vanaret et al. 2014/15);
- N = 5, 6 by BARON (Kuznetsov & Sahinidis, JOGO 2025).

Lecomte (arXiv:2607.09555, Jul 2026): "For N >= 7 no certificate is known."

## Why it matters
It is a classical milestone of deterministic global optimisation (posed since Hoare & Pal 1971; S1 calls it "elusive
for all but the smallest clusters"). It also serves as a benchmark for interval and spatial branch-and-bound. The
physical value is small, since nobody doubts the LJ7 structure.

## Why an agent can win here (§5)
Weakly at best. The certificate format is cheap to verify, but the bottleneck is relaxation strength, not tedium
(`lead.md`).

## Where things stand
- Openness confirmed as of 2026-10-04: S1 and S3 were read in full; citing works, arXiv, GitHub and Zenodo were
  searched.
- Baseline reproduced:
  - CCD values for N = 3..8 with exact upper bounds (F01);
  - an independently checked eps-certificate V*_5 >= -9.113852 (F02, 4.05e6-node tree, exact checker, 9/9 negative
    controls rejected).
- The prototype's node count grows ~500x per atom (F03), consistent with S1 (588x) and S3 (memory wall at N = 6).
  Extrapolated N = 7 cost is ~5,000 CPU-hours (1e3-6e4).
- Pre-registered K2 fired -> parked.
- A red-team pass was started (code in `red_team/replication/`) but never run to completion; the run died. Recorded by
  the salvage run claude/jolly-faraday-yp0iq0 on 2026-10-04.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | REPRODUCED_BASELINE | CCD putative energies N = 3..8 reproduced; exact-rational upper bounds (e.g. V*_7 <= -16.505384168012) |
| F02 | REPRODUCED_BASELINE | Exactly checked bisection-tree certificate: V*_5 >= -9.113852 (eps = 1e-2); audit note on Charibde's domain |
| F03 | OBSERVED_PATTERN | Pair-interval B&B grows ~455-532x from N = 5 to 6; N = 7 extrapolates to ~5,000 CPU-hours (negative) |

## Next gate
None scheduled (parked). Reopen only if:
- (a) a coupled relaxation (LP over the S1 coordinate-space convex envelope, or Cayley-Menger cuts) cuts the N = 6
  eps = 0.3 node count (2.26e8) by >= 100x in a <= 2-block side experiment; or
- (b) the owner allocates >= 5,000 CPU-hours.

## Existing material elsewhere in the repositories
None.
