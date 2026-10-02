# PS-L004 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-02 (orchestrator-assigned session; no git operations by this session)
- 21:52 UTC: folder created from templates. Pilot `DEEP_DIVES/pilots/eta3/` read in place (the orchestrator moves it to `work/A0_pilot/`).
- 22:05: C enumerator plus certified screen (`work/A1_exhaustive/enum_screen.c`). Canonical counts agree with an independent Python enumerator (50,701 for N<=4, K=3, r>=3; 1,299,190 for N<=5).
- 22:06–22:31: exact classification of C(4,3,3), C(5,3,3), C(6,3,3), C(7,2,5/2), C(9,2,5/2), C(5,4,13/4), C(5,5,17/5).
- 22:38: kill criteria pre-registered in STATUS.md before the C(6,4,13/4), C(7,3,10/3) and A3 results.
