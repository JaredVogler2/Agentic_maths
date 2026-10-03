# PS-L014 Certified closure of the CV RCPSP dataset (and RG30)

**Status:** killed · **Track(s):** P · **Ladder level:** 2 · **Label:** `RETIRE_OR_REFRAME` · **Portfolio role:** none

## The question
How many of the 623 "impossible" CV RCPSP instances (Coelho & Vanhoucke 2020) still lack a proven optimum, and can a
4-CPU agent close them, ideally with machine-checkable proofs? Same for RG30 and other OR&S sets.

## Why it matters
The OR&S datasets are standard RCPSP test beds; closing the last instances or certifying the claimed optima would
tidy a maintained best-known table. Impact is modest (extra table entries).

## Why an agent can win here (§5)
It cannot on current evidence: see `lead.md` and `deep_dive.md`.

## Where things stand
The owners' 2026 SAT paper (C&OR 186:107308, read in full) closed 18 of the last 22 CV instances; 4 CV and 4 RG30
instances remain open (F01). CP-SAT with 2 workers reproduces known optima as upper bounds on 10/12 sampled CV
instances and proves optimality on 3/12 (F02, schedules checked by an independent definition-level checker with
negative controls); 60 s decision tests made no progress on any of the 8 open instances (F03). The live SolutionsUpdate portal (2026-10-03)
confirms 4 CV + 4 RG30 open. A red team (`red_team/RED_TEAM_2026-10-03.md`, SURVIVES_WITH_CORRECTIONS) re-did the pilot
with a SAT/CaDiCaL encoding: it proves 6/12 sample optima (CP-SAT 3/12) but also moves none of the 8 open instances.
Decision: KILL (K1, K2, comparative-advantage gate). All checks are agent-written: correlated evidence.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | OPEN_CONFIRMED_AS_OF_20261003 | 4/623 CV and 4/1,800 RG30 instances open (cv108, cv365, cv373, cv542; Pat42/81 set 1, Pat22/26 set 4); paper, workbook and live portal agree; literature identification |
| F02 | REPRODUCED_BASELINE | CP-SAT 2w/30 s matches UB-lit on 10/12 closed CV instances, proves optimality on 3/12 (CaDiCaL agrees; uncertified); 12 schedules checked |
| F03 | OBSERVED_PATTERN | 13 distinct decision problems (16 CP-SAT runs at 60 s, 13 SAT runs at 90 s) on the 8 open instances: all UNKNOWN |

## Next gate
None (killed). Reopen conditions in `STATUS.md`.

## Existing material elsewhere in the repositories
None.
