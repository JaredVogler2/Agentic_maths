# PS-L060 status

Track(s): P, O · Ladder level: 2 · Label: `REPRODUCED_BASELINE` · Status: parked · Role: none · Lead class
(brief §5.1): rank 2, open benchmark instances with a certificate route (health-care operations)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (no track I)

**Frozen statement (quote the source's wording):** Barkel, Colley, Delorme, Manlove, Pettersson, "Operational
research approaches and mathematical models for kidney exchange: A literature survey and empirical evaluation",
arXiv:2504.04091v2 / EJOR 331 (2026) 325-350, Sec. 4.3: "Some instances remain unsolved, in particular weighted
instances with many RDPs, few NDDs and/or high maximum cycle or chain length limits." KE-Opt (Sec. 3.1): "a feasible
solution is defined as a set of exchanges, that is, a collection of vertex-disjoint cycles and chains respecting their
respective length limits. The objective of KE-Opt is to find a feasible solution of maximum weight." Chain length
counts the arc to tau. Lead question: close the instances of the 4,320-instance benchmark that no method solved, with
certified optimal values or tightened certified bounds. Full statement and ambiguities: `deep_dive.md` §1.

**Why an agent can win here (§5):** levers 5 and 2 (open benchmark instances, tedium); cheap verification of primal
solutions and exact LP bounds. Weakened: the open regime defeats all published exact methods, our solver is HiGHS on
one core, and the per-instance open list is not public (`lead.md`).

**Strongest prior art (with inspection level):** S1 full text (arXiv v2); S5 Petris et al. IJOC 2025 BPC (abstract +
detailed results file); S6/S7 branch-and-price codes (metadata). `literature/SOURCES.md`.

**Attack strategies:** A0 census of the public results app: done (F01). A1 independent PIEF/CF + HiGHS
reproduction: done (F02). A2 LP dive + reduced-cost fixing + HiGHS MIP on the smallest open-candidate group: piloted
on 2 instances (F03). Not tried: exact SCIP + VIPR proof logs; certified branch tree of exact LP duals; stronger
formulations for weighted LP gaps. Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03, apply if re-opened):** kill if within 3 runs no instance listed as unsolved
by S1 is closed with a checker-verified primal and a certified bound (LP floor or a verified proof log); kill if the S1
or S5 groups publish closures first.

**High-ceiling budget and milestones:** not applicable (not a campaign).

**High-value signal (brief §9.6):** none.

**Evidence so far:** F01 (`findings/F01_open-instance-census/`, open_groups.csv), F02
(`findings/F02_reproduced-published-optima/`, compare_published.out), F03 (`findings/F03_pilot-open-group-500/`);
checkers `verification/check_solution.py`, `check_all.py`, `negative_controls.py`, `independent_optimum_cpsat.py`.

**Red team (2026-10-03):** `red_team/REDTEAM_2026-10-03.md`. All three findings survive independent replication.
One F02 sub-claim (the sum 4297 "pinned exactly") was corrected. Labels and ladder level are unchanged.

**Next gate (only if re-opened):** obtain S1's per-instance status for group (500, 0.10|R|, 4, 8, weighted) and the
other |R| = 500 groups, or install an exact MIP solver with proof logging; then close one S1-unsolved instance with a
certificate.

**Human-only items:** deciding whether to ask the S1 authors for per-instance results (owner, §3.4); any licence for a
commercial solver.

## Level history
| date | from -> to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 -> 1 | openness verified at group level: 296-371 weighted instances without proven optimum, no follow-up closes them (F01, deep_dive §2) |
| 2026-10-03 | 1 -> 2 | baseline reproduced: 50 instances, group means match S1, checker + CP-SAT cross-check (F02) |
| 2026-10-03 | parked at 2 | track-P gate fails (comparative advantage 2 < 3); deep_dive §5 |
