# PS-L079 Certified exact-AC optima for distribution-network reconfiguration benchmarks

**Status:** parked (KEEP_SCOUTING) · **Track(s):** P, O · **Ladder level:** 1 · **Label:** `PARTIAL_PRIOR_ART` · **Portfolio role:** none

## The question
For the standard radial DNR test systems (33/69/84/119/136-bus), what is the loss-minimising radial configuration under
the exact AC power-flow equations, certified rigorously for every AC solution, and which published "optimal" loss values
are reproducible?

## Why it matters
DNR papers compare against benchmark values that circulate in several data variants and are often produced by
metaheuristics or approximate models. Certified numbers for each pinned data variant would make those comparisons trustworthy.

## Why an agent can win here (§5)
Enumeration or branch-and-bound plus rigorous ball-arithmetic certificates is mechanical and checkable; the 33-bus
certifies in 8 s. A literature audit of published values is tedium an agent can do.

## Where things stand
* 33-bus (MATPOWER case33bw): {7,9,14,32,37} is the unique optimum over all 50,751 trees and all AC solutions, with
  loss in [139.551347221053, 139.551347231650] kW (F03). This was certified by two agent-written implementations
  using different existence methods (correlated, all agents).
* The optimum itself is old. It was found by brute force by Morton & Mareels in 2000 and again by Bohigas-Daranas et al. in 2026
  (arXiv:2511.22957, float only) (F01). The bounding technique belongs to known radial load-flow theory (Chiang-Baran 1990).
  The 33-bus work is therefore *certified verification of a known claim*.
* The red team's verdict was SURVIVES_WITH_CORRECTIONS, and all corrections have been applied.
* Main open risk (K1): Hijazi-Thiebaux 2014 claims AC solutions with provable gaps, including some global optima. That paper, Taylor-Hover 2012 and
  Jabr 2012 are unread (F06).

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | PARTIAL_PRIOR_ART | 33-bus brute force already published twice (Morton & Mareels 2000; arXiv:2511.22957, 2026) |
| F02 | REPRODUCED_BASELINE | 50,751 trees (matrix-tree); BFS and NR agree to 2.1e-7 kW; 139.5513 / 202.6771 kW; replicated blind |
| F03 | VERIFIED_FINITE_RESULT | unique optimum {7,9,14,32,37}, loss in [139.551347221, 139.551347232] kW for all AC solutions |
| F04 | VERIFIED_FINITE_RESULT | 6,071 trees have no AC solution; no tree admits min\|V\| >= 0.95 p.u. (max 0.941287) |
| F05 | OBSERVED_PATTERN | Gautam et al.'s 139.1 / 202.3 kW is below the certified values; no tested data variant explains it |
| F06 | OPENNESS_UNCONFIRMED | negative: the K1 sources (Hijazi-Thiebaux 2014, Taylor-Hover 2012, Jabr 2012) could not be read |

## Next gate
* Read the K1 papers in full.
* Pin citable 69/84/119/136-bus data, and make the kW unit explicit in `work/common/mpcase.py`.
* Certify the 69-bus case.
* Attempt a 119-bus tree branch-and-bound with the monotone LB (4 CPU-hours).

Kill criteria are in `STATUS.md`.
