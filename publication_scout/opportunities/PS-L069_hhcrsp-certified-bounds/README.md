# PS-L069 HHCRSP (Mankowska et al. 2014 benchmark): open instances and certified bounds

**Status:** parked · **Track(s):** P, O · **Ladder level:** 0 · **Label:** `OPENNESS_UNCONFIRMED` · **Portfolio role:** none

The card stays at level 0. The baseline is reproduced, but level 1 ("openness verified") is not reached because S4 is
unread, and levels cannot be skipped. Red team (2026-10-03): SURVIVES_WITH_CORRECTIONS, and all corrections are applied.

## The question
The Mankowska-Meisel-Bierwirth (2014) benchmark has 70 home health care routing and scheduling instances, with
synchronised or precedence-constrained double services. The objective is (travel + total tardiness + max tardiness)/3.
Which of these instances still lack a proven optimum after the 2024-2026 exact work? And can an agent with 2 cores close
any of them with a certified bound?

## Why it matters
Closing an instance would be a small table entry for the HHC operations-research community.

## Why an agent can win here (§5)
It mostly cannot.
- The only small open instances are B6, B9 and B10 (25 patients). They survived CPLEX for 2 h and CP-SAT with 12 threads
  for 1 h.
- A 2025 EJOR paper (Reula et al., unread) claims further optima.
- Four exact-method groups are active: Uniud/Unimore, Southampton/Valencia, VU Amsterdam and PolyU.

## Where things stand
* **F01 `OPENNESS_UNCONFIRMED`.** As of Montemanni et al. EJCO 2025 (full text), the open instances are B6, B9, B10 and
  all 50 C-G instances. C-G gaps run from 14.0 % to 61.6 %; C8 and C4 are the closest to closure. Reula et al. EJOR
  2025 is unread because every route was blocked.
* **F02 `REPRODUCED_BASELINE`** (on the IOLab 3-decimal instance version). All 70 published best-known solutions pass two
  independently written exact checkers. Set A optima were reproduced by CP-SAT, HiGHS, SCIP and a red-team CP-SAT model;
  these optima are uncertified.
* **F03 `OBSERVED_PATTERN`** (negative). On B6, B9 and B10, 2-worker CP-SAT for 450 s gives LBs at 38-67 % of the
  published ones. A second, independent model is equally weak. There is no progress.
* **F04 `OBSERVED_PATTERN`.** The IOLab JSON rounds the original distances to 3 decimals. Under the original distances,
  0 of the 40 A-D best-known solutions are strictly feasible (each violation is below 5e-4).

Correlated-agent caveat: every implementation here was written by agents of the same model family.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | OPENNESS_UNCONFIRMED | B6, B9, B10 and all of C-G lack proven optima per S1; S4 unread |
| F02 | REPRODUCED_BASELINE | 70 BKS verified exactly (IOLab version); set A optima reproduced by 3 solvers |
| F03 | OBSERVED_PATTERN | 2-worker CP-SAT 450 s on B6/B9/B10: no LB or UB progress (negative) |
| F04 | OBSERVED_PATTERN | IOLab distances are rounded; the BKS violate the original distances by < 5e-4 |

## Next gate
No further agent compute is planned. The owner reads Reula et al. 2025 (open access; needs a browser or institutional
access).
- If it closes B6, B9 and B10: KILL (K1).
- Otherwise: KILL (K3), unless the owner explicitly asks for an A2 branch-and-price implementation.

## Existing material elsewhere in the repositories
None.
