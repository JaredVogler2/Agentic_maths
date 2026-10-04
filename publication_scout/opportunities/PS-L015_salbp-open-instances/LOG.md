# PS-L015 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-04 run claude/jolly-faraday-ydip6g
- Did: created the folder. Competition gate first: read PrecPack (arXiv:2609.17368) in full; downloaded the Otto data
  (sha256 pinned) and the public BBR code from assembly-line-balancing.de; arXiv API listing and web searches; GitHub
  (PrecPack repo), UPCommons and OpenAlex blocked (403 / budget). Wrote an independent SALBP-1 checker, a CP-SAT model,
  a topological renumbering helper; patched the BBR build for n=1000 (MAX_N_TASKS; the standard variant uses char
  station counters and cannot handle > 127 stations).
- Found: F01 (aggregate openness, ~175 Otto-1000 instances, active competitor), F02 (baseline reproduced, two solvers),
  F03 (2013 xlsx open flags stale), F04 (20-min BBR on instance_n=1000_26, no closure).
- Compute: about 0.6 CPU-hours, at most 2 cores.
- Decision: PARK (track-P gate fails: comparative advantage 1).
- Next: owner tasks in README; reopen only under deep_dive.md §5 conditions.
- Red team (same run, 2026-10-04): independent C ideal-DP re-proved all 525 Otto n=20 optima (525/525 checker-accepted, 1575/1575 negative controls rejected) and recounted xlsx flags (4/846/170/339 of 6825); F01-F04 SURVIVE; F01 amended (upper-bound reading via Pereira 2015; SALBP-2 76.5% snippet; missed competitor ZIB Report 26-03 massively parallel DIDP). No label changes; PARK stands. See red_team/RED_TEAM_2026-10-04.md.
