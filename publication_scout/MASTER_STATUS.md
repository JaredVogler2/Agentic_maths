# MASTER STATUS — publication_scout

**Last update:** 2026-09-27 10:45 UTC. **Session:** branch `claude/relaxed-euler-glw42o` (Agentic_maths), PR #98.

## Commits
* Agentic_maths base `main` = `3539c84`; this branch head: see `git log`. Agentic_solvers `main` = `e993242`.
  Opus_research `main` = `2036763`.

## Counts
* Raw leads: **54** (`RAW_LEADS.md`): 12 canonical fields, 40 IE/OR, 48 not in the earlier repositories. PS-L031 and
  PS-L040 duplicate one question (3-player PoS).
* Scouting was cut short: all five scout subagents stopped at ~01:56 UTC on an account session limit; the session
  itself was paused until ~10:37 UTC. Each field was covered only partially (6–10 leads per scout).
* Deep-dive candidates: selection in progress (target 10–15). Active projects: none yet.

## Phase
Steps 1–3 done (audit, scouting, IE/OR emphasis). Step 4 (deep dives) starting.

## Pilots already run (exploratory, not results)
* Open-shop normality Nor(3) (PS-L004) and Sviridenko's conjecture (PS-L010): exact CP-SAT oracles; naive searches
  reproduce only known bounds (`DEEP_DIVES/pilots/eta3/`).
* Chen–Whitt withdrawn theorems (PS-L021): exact Lindley-recursion moments; 76 comparisons, no violation
  (`DEEP_DIVES/pilots/chen_whitt/`).

## Blockers / risks
* Account usage limits: at most two concurrent subagents from now on; every agent writes to disk incrementally.
* Springer, ScienceDirect, HAL and Columbia pages often block direct download; WebFetch sometimes gets through.

## Next three actions
1. Deep dives (prior art + pilot + 12 scores) on the shortlist, highest expected value first.
2. `CANDIDATE_MATRIX.md` + CSV; select primary / secondary / exploratory projects.
3. Reproduce baselines for the selected projects and start the attacks.

## What a fresh agent should do first
Read this file, `README.md`, `REPO_LESSONS.md` §10, then `RAW_LEADS.md`. Do not edit files outside
`publication_scout/`. Re-run `python3 publication_scout/tools/build_leads.py` after adding lead files.
