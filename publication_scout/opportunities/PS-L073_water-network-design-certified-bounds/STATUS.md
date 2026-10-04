# PS-L073 status

Track(s): P, O · Ladder level: 2 · Label: `PARTIAL_PRIOR_ART` · Status: parked · Role: none · Lead class
(brief §5.1): rank 2, open benchmark instances (certificate route weak for lower bounds)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (provenance class AI-core)

**Frozen statement (quote the source's wording):** Lead PS-L073: "compute certified global optima or tighter lower
bounds for the instances still open after Tasseff et al.: foss_poly_1 (LB 27,269.65 / UB 28,462.34), pescara
(LB 1,708,090.52 / UB about 1,790,000 [Zheng et al. 2017]), modena (LB 2,206,914.89 [Raghunathan 2013] / UB about
2,560,000 [Artina et al. 2012]); and Balerma". Source S1 §7.1: large instances "cannot be solved, even given
substantial time (i.e., days)". Model: MINLPLib waternd_* files (deep_dive.md §1); definitions differ across papers.

**Why an agent can win here (§5):** weakly. Upper bounds are cheap to verify (F02) and published numbers can be
audited (F03), but closing the open instances is limited by global-solver strength (lead.md).

**Strongest prior art (with inspection level):** S1 Tasseff et al. 2020 (full text); S3 MINLPLib pages (full; pescara
closed, primal = SCIP dual = 1,837,440.41); S2 Choudhary-Dey-Sahinidis 2026 (full text; heuristic UBs).
`literature/sources.md`.

**Attack strategies:** A1 content/co-content MICP + outer approximation in HiGHS: too slow (F04). A2 SCIP via
pyscipopt: not tried. A3 audit of published bounds with the independent checker: done for the 11 MINLPLib points
(F02, F03). `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-04):** K1 foss_poly_1 or modena closed by others before 2027-04-04 →
PRIOR_ART_COLLISION. K2 if reopened, a 20 CPU-minute SCIP run on fosspoly1 fails to beat MINLPLib's dual 26,582 →
KILL for track P. K3 feasible designs (checked at strict tolerance) below S1's LB 27,269.65 appear → reopen as a
correction of S1.

**High-ceiling budget and milestones (brief §8.5; campaigns only):** n/a.

**High-value signal (brief §9.6):** none.

**Evidence so far:** `work/A1_oa_micp/` (wnd_instance.py, checker.py, check_minlplib_points.py,
minlplib_points_check.json, sol_residuals.py, oa_solve.py, shamir_run.log, fp1_root_bound.py/.log);
`work/data/` (MINLPLib CC-BY 4.0 instances and reference points).

**Next gate:** parked. On reopening: pip install pyscipopt and run K2; obtain WaterModels.jl pescara data to resolve
the S1-vs-MINLPLib pescara discrepancy.

**Human-only items:** see README "Owner tasks".

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | openness gate written; pescara found closed in MINLPLib, foss_poly_1 and modena open (F01) |
| 2026-10-04 | 1 → 2 | independent checker reproduces 8 published feasible designs incl. shamir 419,000 and hanoi 6,109,620.9 (F02) |
| 2026-10-04 | 2 (parked) | track-P comparative-advantage gate fails (deep_dive.md §4-5) |
