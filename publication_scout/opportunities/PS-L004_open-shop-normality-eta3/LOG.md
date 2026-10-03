# PS-L004 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-02 (orchestrator-assigned session; no git operations by this session)
- 21:52 UTC: folder created from templates. Pilot `DEEP_DIVES/pilots/eta3/` read in place (the orchestrator moves it to `work/A0_pilot/`).
- 22:05: C enumerator plus certified screen (`work/A1_exhaustive/enum_screen.c`). Canonical counts agree with an independent Python enumerator (50,701 for N<=4, K=3, r>=3; 1,299,190 for N<=5).
- 22:06–22:31: exact classification of C(4,3,3), C(5,3,3), C(6,3,3), C(7,2,5/2), C(9,2,5/2), C(5,4,13/4), C(5,5,17/5).
- 22:38: kill criteria pre-registered in STATUS.md before the C(6,4,13/4), C(7,3,10/3) and A3 results.

## 2026-10-02 (resumed session, max effort; no git operations by this session)
- 23:00 UTC resume. Background jobs found: `queue.sh` lane (C(5,5,17/5) and C(6,4,13/4)) had just finished
  (both summaries written; C(6,4,13/4): 835,255,017 canonical, 4,744 screen-unresolved, 17 abnormal, max 13/4,
  0 timeouts); A3 `climb.py` K = 8 and K = 10 finished (480 s each), K = 12 running (started 22:55, budget 480 s,
  allowed to finish). No job was killed, so no partial range exists.
- opportunity.json existed only as a placeholder (role "primary", next_gate "placeholder", F07 unlisted): rewritten
  per the task card (role "secondary"); interim README.md created (the folder had none).
- 23:07 UTC: A3 `climb.py` K = 12 finished normally (budget 480 s; best Lmax 45 = known family, ratio 3.75). All
  background jobs started by the stopped session are now finished; none was interrupted, so every recorded range is
  complete as written in its summary/result file.
