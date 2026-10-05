# PS-L018 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-04 (claude/jolly-faraday-q88f9i)
- Did:
  - Randomized draw (seed 6bd19ff748313cd5); first work on this lead.
  - Verified that arXiv:2609.28751 exists (v1 only) and read all 38 pages.
  - Froze claims C1-C7 and wrote the novelty gate (deep_dive §1-2) and kill criteria K1-K3 before any solver run.
  - Implemented the construction literally, plus a generic exact DP (C++), a SCIP time-indexed MIP, an exact LP-dual bound
    and a definition-level checker with negative controls.
  - Audited all graphs with n <= 4 (exact), n = 5 (SCIP), n = 6 (SCIP, all 156 graphs) and 52 random Delta arrays.
  - Ran the phase-grid audit on 14.3M instances (C++) plus an independent Python reference.
- Found:
  - No discrepancy anywhere. OPT = (29) for every tested instance; Theorem 2, the q-refinement, Lemma 6 and
    Proposition 3 all hold, and the ratio bound is attained.
  - The hand reading found no gap. The Table 5 exponents are loose but valid.
  - CP-SAT could not prove bounds at n = 3, and the DP does not scale to n = 5.
  - K1 triggered, so the lead is KILLED.
- Commits / CI: none by this agent (the orchestrator commits). No CI.
- Next: none. Reopen on a v2 of the preprint, an expert-reported gap, or an owner request for certified n = 5-6.

## 2026-10-04 (salvage by claude/jolly-faraday-yp0iq0)
- Run claude/jolly-faraday-q88f9i died mid-way; state recorded as found; no new research.
- Found in the folder: a complete red-team report (`red_team/RED_TEAM_2026-10-04.md`, SURVIVES_WITH_CORRECTIONS) never
  integrated, and a stale `red_team/README.md` saying no pass had been done.
- Did: integrated the red team as F06 (`OPENNESS_UNCONFIRMED`: missed Bouma 2009 thesis claiming polynomial
  solvability, snippet level; HiGHS corroboration; time-indexed LP fractional on n = 3, 4) plus notes in F02/F03;
  SOURCES S11-S12; README, STATUS, opportunity.json, red_team/README.md updated. Red-team scripts not re-run (they need
  a C++ build and several minutes; F06 marked unverified WIP from a dead run).
- Status: killed, ladder 2, `REPRODUCED_BASELINE` (unchanged; the red team says nothing changes the KILL).
- Next: none; optional owner reading of the Bouma thesis (about 30 min).
