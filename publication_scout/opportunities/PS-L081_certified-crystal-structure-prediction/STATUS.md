# PS-L081 status

Track(s): P, O · Ladder level: 2 · Label: `REPRODUCED_BASELINE` · Status: parked · Role: none · Lead class
(brief §5.1): computational reproduction / optimisation benchmark
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** "For compositions beyond the five archetypes certified in Gusev
et al. ... can one certify the global minimum allocation (with fixed cell and force field) ... using symmetry-reduced
encodings and open-source solvers, and bound rigorously the energy gap between the discretized optimum and the
continuous global minimum?" (lead record TCPE-11). See `deep_dive.md` §1 for definitions and ambiguity.

**Why an agent can win here (§5):** on reproduction, audit and cheap exact certification in symmetric settings
(F01-F05, F07). Comparative advantage re-scored 2 -> 3 after the red team (`red_team/RED_TEAM_2026-10-03.md`). Not on
P1 certification, which is hard for every method (F03; Gurobi fails in 24 h per arXiv:2604.23921).

**Strongest prior art (with inspection level):** Gusev et al., Nature 2023 (metadata this run; scout read full text
2026-10-02); lrcfmd/ipcsp code (full); Gerolymatos, Brubaker, Schuetz, Gusev arXiv:2604.23921 (full text); exact
lattice-ordering line: Huang et al. PRB 2016 (arXiv:1604.06722), Larsen, Jacobsen, Schiøtz PRL 2018
(arXiv:1712.07427), pymatgen EwaldMinimizer (metadata/red-team source inspection; `literature/sources.md` S14-S18).

**Attack strategies:** A1 exhaustive enumeration (done, F01); A2 orbit-file audit (done, F05); A3 HiGHS orbit IP
(done for SrTiO3 Z=8/27, F02; P1 fails, F03); RT exhaustive orbit DFS (red team, F07: certifies four symmetric rows in
<= 3.6 s). Not tried: P1 with translation symmetry breaking/RLT/CP-SAT, new compositions, gap bounds.
Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03; K1 replaced after red team the same day):**
- K1 (replaces the original K1, which named MgAl2O4_3 as "F-43m" although ipcsp uses group 196 = F23, and which
  could not fail: 120 feasible allocations, certified in < 0.01 s, F07): if, when unparked, no open method
  (enumeration with translation fixing, HiGHS, SCIP or CP-SAT, any formulation) certifies the SrTiO3 Z=8 P1 g=8
  instance (40 atoms on 512 sites; reported unsolved by Gurobi in 24 h in arXiv:2604.23921, S3) within 25 minutes on
  2 cores -> KILL the P1 certification route, which is the only route with novelty left.
- K2: if a 2026-27 paper from the Liverpool group (or others) reports certified optima for new compositions or an
  open-solver pipeline -> KILL (prior art).
- K3: if no finite (interval/Lipschitz) reduction for a discrete-to-continuous bound at fixed cell, WITH the
  closeness (hard-core) constraint carried into the continuum (without it the problem is unbounded below, F08), is
  found in one work block -> drop that sub-goal.

**High-value signal (brief §9.6):** none.

**Evidence so far:** F01 (exhaustive optimum, checker ALL_PASS), F02 (HiGHS certifies SrTiO3 Z=8 and Z=27),
F03 (negative: P1 gap not closed, one formulation), F04 (IP-objective self-image double count; GULP constant), F05
(orbit files are refinements), F06 (openness/competition gate, with red-team additions), F07 (exhaustive orbit
enumeration certifies the hardest symmetric published rows in seconds), F08 (continuum unbounded without hard core).
Checkers: `verification/check_energy.py` -> `check_energy.out`; red-team independent re-implementations in `work/RT_*`;
finalizer re-run in `work/FZ_verify/`. All checks are agent-written: correlated evidence, no human review.

**Red-team review:** `red_team/RED_TEAM_2026-10-03.md`, verdict SURVIVES_WITH_CORRECTIONS. Both major issues
accepted after the finalizer re-ran the DFS and confirmed that ipcsp ships CO8G196 and no CO8G216 file. One red-team
citation error corrected (Larsen et al. is arXiv:1712.07427, not 1704.02887).

**Next gate (falsifiable):** unpark only with owner interest in a track-O reproducibility/benchmark note or an upstream
report (public action, owner authorisation). If unparked for track P, first step is the new K1 test (SrTiO3 Z=8, P1,
g=8, 25 min, 2 cores; done-criterion: an open method returns an allocation and a matching lower bound, i.e. a
certified P1 optimum; the P23 value -1267.3573 eV (F02, F07) is only an upper bound in P1).

**Human-only items:** decide whether F04/F05 should be reported upstream to lrcfmd/ipcsp (public contact needs
owner approval) and whether a track-O note is wanted.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness/competition gate (F06, deep_dive.md §2) |
| 2026-10-03 | 1 → 2 | SrTiO3 baselines reproduced with independent checker (F01, F02, reproduction/REPRODUCTION.md) |
| 2026-10-03 | 2 → 2 | red team SURVIVES_WITH_CORRECTIONS: PARK reason rewritten, comparative advantage 2→3, K1 replaced, F07/F08 added; level unchanged |
