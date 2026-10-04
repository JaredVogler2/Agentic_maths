# PS-L059 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-03 (claude/jolly-faraday-03q2px, randomized draw seed 38d739bc2577a3f6)
- Did: created folder; novelty gate (S1 full text via Europe PMC; S3, S5 full text; SI.jl benchmarks.jl v0.5.18;
  Benchmarking_files and Local-Global-Models clones; 59 S1 citers screened); installed Julia 1.11.7 + SI.jl 0.5.34
  (pkg server works with JULIA_SSL_CA_ROOTS_PATH set to the proxy CA bundle); wrote own mod-p local test (A2), exact
  transcription diff (A3), exact symmetry checks; ran SI.jl on 6 model variants (1 thread each, <= 2 concurrent).
- Found: PK 2 already settled (F01, reproduced); JAK-STAT 2 inputs differ across tools (F02); exact non-id sets for NFkB 1,
  JAK-STAT 2 (both variants) (F03); Competition fully non-identifiable with identifiable functions (F04); A. thaliana
  three scaling symmetries (F05). SI.jl global OOM-killed: JAK-STAT 2 reference (anon-rss 12.6 GB) and NFkB 1 (6.9 GB, while
  the other job was running) — dmesg "Memory cgroup out of memory: Killed process 5302 (julia) ... anon-rss:12634328kB" and
  "... 6535 (julia) ... anon-rss:6920920kB".
- Commits / CI: none (orchestrator commits).
- Next: S7 full text; Bachmann SBML check; global runs after symmetry quotient or on a >= 32 GB runner; extend the
  two-method table to the other 20 benchmark models (K3).
- Later same run: A. thaliana lift global timed out (20 min, 10.6 GB). NFkB 1 global rerun alone OOM-killed again
  (anon-rss 13.9 GB, after ~2.5 min). Built `work/models/NFKB1_quotient.jl` (x15 and c_*c removed, c4 = 1): own mod-p test
  gives rank 39/39 (fully locally identifiable), confirming the 5 non-identifiable parameters are exactly the symmetry
  directions; SI.jl global on the quotient launched with a 12-min limit (result in `work/A1_SIjl_global/NFKB1_quotient.txt`).
- NFkB 1 quotient global: also OOM-killed (anon-rss 13.9 GB, ~3 min; local step completed, all 25 params + 14 states
  locally identifiable, agreeing with the mod-p test). Conclusion for this machine (~14 GB usable): SI.jl 0.5.34 global
  is infeasible for NFkB 1 and JAK-STAT 2; next block needs a larger-memory runner or a different global method.

## 2026-10-03 22:21 UTC run claude/jolly-faraday-03q2px: finalizer
- Did:
  - Read deep_dive.md, F01-F05 and red_team/RED_TEAM_2026-10-03.md (verdict SURVIVES_WITH_CORRECTIONS) and applied every valid correction.
  - Retried the IEEE Access 2023 full text. It failed: ieeexplore stamp and ielx7 PDF both return HTTP 418, and CORE has 0 hits. Metadata came from DOAJ, OpenAlex and Semantic Scholar (gold OA, CC BY-NC-ND).
- Changes:
  - F01: scope restricted to the 7-parameter SI.jl/Pharm variant of PK 2 (I1).
  - F02: broadened to the PK 2 variant mismatch. The input assumption is now stated: reference {t8,t25} with time-varying inputs, {t8,t11,t14,t25,t26} with constant inputs (I2). "Caused" was weakened to "at least partly; causal link not demonstrated". Added the red-team result that K2 was resolved by the Bachmann SBML in favour of STRIKE-GOLDD, and the blind second implementation.
  - F03: added a constant-input row, the third implementation, and S7 as a likely partial collision for NFkB 1 (I4).
  - F04: novelty class changed to probable rediscovery (I4).
  - F05: corrected the false claim that STRIKE-GOLDD omits p2. The symmetries also survive with known zero initial conditions (I3).
  - Added F06, a negative result (SI.jl global OOM or timeout, INFEASIBLE_WITH_CURRENT_RESOURCES).
  - Ladder 2 -> 1 (I5).
  - Status parked, decision KEEP_SCOUTING, role none.
- Commits / CI: none (the orchestrator commits).
- Next: S7 full text (owner), SIAN-Julia or a >= 32 GB global run, the constant-input symmetry question, and the input audit of 23 more cases (K3; decide by 2026-10-17).
