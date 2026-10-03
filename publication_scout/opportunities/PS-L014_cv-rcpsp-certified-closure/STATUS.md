# PS-L014 status

Track(s): P · Ladder level: 2 · Label: `RETIRE_OR_REFRAME` · Status: killed · Role: none · Lead class
(brief §5.1): benchmark frontier / certified computation
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** OR&S CV dataset info file (July 2022): "the CV dataset consist of 623
HARD PROJECT INSTANCES. This is a call to researchers to try to solve these instances to optimality!" Open = LB-lit <
UB-lit in the OR&S best-known workbook (v6, Feb 2025).

**Why an agent can win here (§5):** it cannot, on present evidence. Only 4 CV + 4 RG30 instances remain open (F01) after
the owners' 20 h SAT campaign (confirmed on the live SolutionsUpdate portal, 2026-10-03); neither our 2-core CP-SAT
nor the red team's 1-core SAT/CaDiCaL encoding made progress (F03). Certifying the 2,400 already-closed instances
is feasible but low value and needs no special advantage (Pumpkin proof logging with cumulative is public; a plain
time-indexed SAT encoding with CaDiCaL proves many CV optima in seconds, so a DRAT-certified re-closure is routine).

**Strongest prior art (with inspection level):** Coelho & Vanhoucke 2026 C&OR 186:107308 (full text, CC BY); OR&S
workbook v6 (full); Heinz-Vilim-Hanzalek arXiv:2508.20056 (full text); Klein et al. PMS 2026 (abstract full text); OR&S SolutionsUpdate
portal RCPSP table (full HTML, 2026-10-03); Flippo et al. CP 2024 (full text via red team).
See `literature/sources.md`.

**Attack strategies:** A1 CP-SAT optimisation reproduction on 12 closed CV instances: done (F02). A2 CP-SAT decision
tests on the 8 open instances (60 s each): no progress (F03). A3 HiGHS time-indexed MIP as second solver for one
optimality claim (cv111): T=44 feasible, T=43 undecided in 240 s. Red team (RT-A1): independent time-indexed CNF +
CaDiCaL 1.9.5, 1 core: 6/12 sample optima proved in <= 30 s per test (superset of CP-SAT's 3/12, incl. cv111 T=43 UNSAT
in about 1 s); 13 distinct decision problems on the open 8 at 90 s and cv108 T=46 at 480 s all UNKNOWN. Ledger:
`work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03, before the A2 runs):**
* K1: if the owners' 2026 paper or workbook shows <= 10 CV instances open, the "close CV" goal is dead for a 4-CPU
  agent unless a pilot cracks at least one open instance in <= 1 CPU-hour. TRIGGERED (4 open; A2 cracked none).
* K2: if a public proof-logging CP/SAT solver supporting cumulative exists, the "certified closure" angle has no
  comparative advantage and is track-O at best. TRIGGERED (Pumpkin, Flippo et al. CP 2024; the red team read the full text and confirmed proof-logged cumulative with
time-table filtering and checkable RCPSP optimality proofs. Nuance: VeriPB-style cumulative logging in the Glasgow line
is still listed as future work, McIlree 2026 thesis, but Pumpkin plus SAT+DRAT already cover the need).
* K3: if CP-SAT with 2 workers cannot prove known optima on >= half of a random sample of closed CV instances in 30 s,
  larger sets (RG300, J120, DC2) are out of reach. TRIGGERED FOR CP-SAT ONLY (3/12). Corrected after red team
  (2026-10-03, verified from `work/RT_A1_sat/sample_30s.log`): a time-indexed SAT encoding with CaDiCaL on 1 core proves
  6/12 (exactly half) in <= 30 s per test, so K3 reflects the solver choice, not the instances. K3 is no longer used as
  evidence that RG300/J120/DC2 are unreachable. The KILL rests on K1, K2 and the comparative-advantage gate (score 1 < 3).

**High-value signal (brief §9.6):** none.

**Evidence so far:** F01 (literature identification; workbook v6, S1 Table 18 and the live portal agree), F02
(reproduced baseline, 12 schedules checked, 48/48 negative controls rejected; second-solver agreement from CaDiCaL on
the 3 CP-SAT optimality claims, still uncertified, no DRAT log), F03 (negative; 13 distinct decision problems, 16 CP-SAT
runs plus 13 SAT runs, all UNKNOWN). `verification/check_schedule.py`, `verification/negative_controls.py`; red-team C++
checker `work/RT_A2_checker/` (194 mutated schedules, both checkers agree).
Red-team report: `red_team/RED_TEAM_2026-10-03.md` (verdict SURVIVES_WITH_CORRECTIONS; all corrections applied).
Caveat: every check (search, checkers, negative controls, red team) was written by agents, so this is correlated
evidence, not independent human verification.

**Next gate:** none (killed). Reopen only if (a) the owner asks for a track-O certified-closure data release of
CV/RG30 with proof logs, or (b) an in-repo proof-logged SAT/CP pipeline built for another lead can be pointed at the 8
open instances for free; falsifiable milestone then: close or improve >= 1 of the 8 within 4 CPU-hours.

**Human-only items:** none. (Any improved bound would be submitted via the OR&S SolutionsUpdate portal, which is a
public action needing owner approval; none arose.)

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | open count confirmed from S1 Table 18 and workbook v6 (F01) |
| 2026-10-03 | 1 → 2 | CP-SAT baseline reproduced on 12 CV instances with independent checker (F02) |
| 2026-10-03 | killed | K1, K2 and comparative-advantage gate (K3 for CP-SAT only); see deep_dive.md §5 |
| 2026-10-03 | label REPRODUCED_BASELINE → RETIRE_OR_REFRAME (level stays 2) | finalizer after red team: question answered in print (F01); terminal label per §8.3/§10 |
