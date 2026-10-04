# PS-L069 log

Append-only.

## 2026-10-03 (claude/jolly-faraday-03q2px)
- Did: created folder; deep dive started.
- Found: Montemanni-Ceschia-Schaerf EJCO 2025 (full text) + Ceschia et al. ITOR 2026: B6, B9, B10 and all C-G open;
  Reula et al. EJOR 2025 abstract-only (all full-text routes blocked) -> F01 OPENNESS_UNCONFIRMED. Instances + 70 BKS
  from iolab-uniud/hhcrsp (MIT) verified with a new exact checker; set A optima reproduced by CP-SAT/HiGHS/SCIP and the
  official validator (F02). CP-SAT 2 workers 450 s on B6/B9/B10: no progress (F03).
- Decision: PARK (track-P gate fails: comparative advantage 1). Kill criteria K1-K3 in deep_dive.md.
- Compute: about 0.9 CPU-hour, max 2 threads. Note: highspy and ortools 9.15 cannot be loaded in one Python process
  (HiGHS symbol clash) - MIP runs go through run_mip.py subprocesses.
- Commits / CI: none (orchestrator commits).
- Next: human obtains Reula et al. 2025 PDF; apply K1.

## 2026-10-03 22:21 UTC run claude/jolly-faraday-03q2px: finalizer
- **Read:** deep_dive.md, F01-F03, and the red-team report. Red-team verdict: SURVIVES_WITH_CORRECTIONS.
- **F01.** Corrected the C-G gap range to 14.0-61.6 % (I1). Removed the claim that S3 is independent (I2). The label
  stays `OPENNESS_UNCONFIRMED`, because S4 is still unread (I3).
- **F02.** Scoped it to the IOLab 3-decimal instance version (I4). Changed the novelty class to rediscovery (I8). Added
  the red-team blind replication.
- **Checker (I5).** `check_solution.py` now checks caregiver uniqueness and `departure_time`. `mutation_test.py` gained
  a duplicate-caregiver class. `verify_all.sh` result: 84/84 feasible, 158/158 mutants rejected. The red-team
  adversarial cases are now 14/14 correct (12/14 before).
- **Model (I6).** Replaced the flawed horizon argument in the `hhc_model.py` docstring with a valid one, which holds on
  70/70 instances.
- **F03 (I7).** Added the independent red-team CP-SAT replication: B6 LB 144.3, UB 440.93. That UB is a rediscovery.
- **F04 (new, from I4).** The IOLab JSON rounds the original distances. The red-team diff was re-executed: 0/40 A-D
  best-known solutions are strictly feasible under the original distances.
- **Sources (I9).** Added S11-S16 to SOURCES.md.
- **Decision.** Unchanged: PARK, ladder 0, zero further agent compute until the owner reads S4. Then KILL by K1, or by
  K3 unless the owner asks for A2.
- **Compute.** Under 1 CPU-minute.
- **Commits.** None; the orchestrator commits.
