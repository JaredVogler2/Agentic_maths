# PS-L069 lead record

Source: `publication_scout/raw_leads.json` (lead_id PS-L069, scout_id BHO-13, file scout_tierC_biomed_healthops.jsonl),
copied in substance on 2026-10-03.

**Title:** Home health care routing and scheduling (HHCRSP): certified optima / lower bounds for the open Mankowska et al.
(2014) benchmark instances and the 2025 unified-framework instances.

**Field:** Health-care operations; HHCRSP with synchronisation/precedence (VRPTW with temporal dependencies).
Tier C (health-ops bridge; Tier A methods). Tracks P, O. Scout promise 2. Safety screen PASS.

**Question (scout wording):** "For the widely used Mankowska-Meisel-Bierwirth (2014) HHCRSP benchmark (and the newer
instance sets with validator infrastructure from the Uniud 'unified framework' paper and Reula et al. EJOR 2025),
determine which instances still lack proven optima and close them (exact B&P/B&C or CP-SAT with synchronization
handling), publishing certified bounds."

**Scout's strongest known result:** Reula et al. (2025) MILP proves more optima and stronger bounds than prior formulations
on the benchmark; metaheuristics dominate for upper bounds.

**Why maybe unresolved (scout):** synchronisation/precedence constraints break standard VRP decompositions; most literature
is heuristic. OPENNESS_UNCONFIRMED: the per-instance open list must be extracted from Reula et al. tables and the Uniud
framework's leaderboard (if any).

**Minimal publishable improvement (scout):** closure of a set of open instances with certificates and an ablation; EJOR /
C&OR short note or Health Care Management Science.

**Reasons to reject quickly (scout):** if the remaining open instances are the large ones (e.g. 300 patients), exact closure
may be infeasible with 4 CPUs; overlaps with BHO-01/BHO-05.

Sources listed by the scout (abstract/snippet level, 2026-10-02): Reula et al. EJOR 327(3):791-807 (2025)
doi:10.1016/j.ejor.2025.05.055; Uniud record air.uniud.it/handle/11390/1321406; arXiv:2407.06215 (nested B&P, robust
variant); Mankowska et al. HCMS 17 (2014) (citation only).

## Corrections to the lead record (2026-10-03)

1. The Uniud record 11390/1321406 is Ceschia, Da Ros, Di Gaspero, Mancini, Maniezzo, Montemanni, Rosati, Schaerf,
   "A unified formulation for home healthcare routing and scheduling problems", ITOR (2025/2026), doi:10.1111/itor.70140
   (full text read). It explicitly does **not** re-report Mankowska-benchmark results (Sec. 7.1: "already reported by
   Ceschia et al. (2026) for SA and by Montemanni et al. (2025) for the MILP model").
2. The strongest exact work on this benchmark that we could read in full is Montemanni, Ceschia, Schaerf, "A compact model
   for the HHCRSP", EURO J. Comput. Optim. 13 (2025) 100101 (CP-SAT, 12 threads, 1 h). Its Tables 3-4 show: all of set A
   easy; set B 7/10 closed (B6, B9, B10 open: LB 405.6/330.3/421.0 vs UB 440.9/402.7/462.7); sets C-G (50-300 patients)
   all open with large gaps (e.g. C1 LB 499.0 vs UB 943.7; G LBs ~40% of UBs).
3. Reula et al. 2025 could be read only at abstract level (ScienceDirect, Southampton eprints, CORE all blocked
   2026-10-03). Its per-instance table is therefore unknown; it may have closed B6/B9/B10.
4. The instance data and 70 best-known solutions are public under MIT (github.com/iolab-uniud/hhcrsp, commit d4b8e9b,
   2025-11-27).

## Comparative-advantage paragraph (§5)

The only small open instances (B6, B9, B10; 25 patients) resisted CPLEX for 2 h (Kummer et al.) and CP-SAT with 12
threads for 1 h (Montemanni et al.), and possibly Reula et al.'s MILP (unknown). With 2 cores an agent has no compute
advantage; it could win only through a stronger formulation (e.g. branch-and-price with synchronisation branching, or
strong valid inequalities for the min-max tardiness term), which is a research project, not a cheap closure. On sets C-G
the gaps (14.0-61.6 % per red team I1; mostly > 25 %) are far beyond what any exact method on 4 CPUs will close. The certification angle (independent
checker + two exact solvers agreeing) is cheap but adds little value for instances already closed by others. Verification
of upper bounds is easy (exact rational checker written here; IOLab validator exists).
