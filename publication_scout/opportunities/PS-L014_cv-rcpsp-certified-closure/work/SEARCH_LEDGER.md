# PS-L014 search ledger

| date | attack | region / parameters | method | outcome | where |
|---|---|---|---|---|---|
| 2026-10-03 | A1 reproduction | 12 closed CV instances, random.seed(20261003) | CP-SAT 9.x interval+cumulative, 2 workers, 30 s, minimise makespan | UB-lit matched 10/12; OPTIMAL 3/12 (cv111, cv307, cv53); 12/12 schedules PASS checker | work/A1_cpsat/repro_30s.log, runs_repro/ |
| 2026-10-03 | A2 decision tests | 8 open (cv108, cv365, cv373, cv542, RG30 S1 Pat42, S1 Pat81, S4 Pat22, S4 Pat26), T = UB-1 and T = LB | CP-SAT feasibility, 2 workers, 60 s each | 16/16 runs UNKNOWN (13 distinct problems) | work/A2_cpsat_decision/decide_60s.log |
| 2026-10-03 | A3 second solver | cv111, T = 44 (sanity) and T = 43 | HiGHS pulse time-indexed MIP, 2 threads | T=44 feasible (106 s); T=43 time limit 240 s, undecided: no second-solver confirmation | work/A3_highs_ti/ |
| 2026-10-03 | RT-A1 (red team) | same 12-instance sample; 8 open instances (13 distinct problems), cv108 T=46 | time-indexed CNF + own PB encoding, CaDiCaL 1.9.5, 1 core, 30 s / 90 s / 480 s | sample: UB-lit 11/12, optimum proved 6/12; open: 13/13 UNKNOWN at 90 s, cv108 UNKNOWN at 480 s | work/RT_A1_sat/ |
| 2026-10-03 | RT-A2 (red team) | 12 CP-SAT + 11 SAT schedules, 194 mutations | C++ event-sweep checker | 23/23 PASS; both checkers agree on all 194 mutations | work/RT_A2_checker/ |
| — | not tried | proof-logged SAT (CaDiCaL + DRAT) or Pumpkin on CV | — | not started (killed: low value) | deep_dive.md §5 |
