# PS-L069 status

Track(s): P, O · Ladder level: 0 (baseline reproduced; openness unverified; red team SURVIVES_WITH_CORRECTIONS) · Label: `OPENNESS_UNCONFIRMED` · Status: parked · Role: none · Lead class
(brief §5.1): open benchmark instances
Responsible human: Jared Vogler · Conception record: n/a

**Frozen statement (quote the source's wording):** S1 Sec. 3: "The objective function to be minimized is the weighted
sum of three components ... total distance travelled ... total tardiness ... maximum tardiness"; Sec. 5.1:
"lambda1 = lambda2 = lambda3 = 1/3". Double services: "the second service operation must start at a time within the
interval [t + delta_i^min, t + delta_i^max]". Full statement in `deep_dive.md` §1.

**Why an agent can win here (§5):** weak - see `lead.md` comparative-advantage paragraph.

**Strongest prior art (with inspection level):**
- Montemanni, Ceschia, Schaerf, EJCO 13 (2025) 100101 (full text).
- Reula et al., EJOR 327(3) 2025 (abstract only; this is the blocker).
- Ceschia et al., ITOR 33(1) 2026 (full text, grep). It comes from the same group as S1, so it is not independent.
- van Montfort, Leitner, Paradiso, arXiv:2604.16064 (2026; full text). It is an exact price-cut-and-enumerate method for
  this problem class, tested on Solomon-based instances, not Mankowska.
- Qiu et al., Annals OR 2025 (metadata only).

**Attack strategies:**
- A1, CP-SAT circuit model + big-M MILP (HiGHS/SCIP), 2 threads: dead at this compute.
  - Set A is closed (known).
  - The B1 LB is weak.
  - B6/B9/B10: see F03. A red-team model is equally weak.
- A2, branch-and-price with synchronisation branching: not started. It is already implemented by another group (S11). Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** K1 S4 or another source proves B6, B9, B10 optimal; K2 4 CPU-hours of
the best available formulation do not improve any published LB on B6/B9/B10; K3 no formulation idea that raises set-B LBs
by >= 10 % over S1's CP-SAT LB within one work block. Review date: when the owner has read S4. Red-team recommendation:
KILL by K1, or otherwise by K3 unless the owner requests A2.

**High-ceiling budget and milestones:** n/a

**High-value signal (brief §9.6):** none

**Evidence so far:**
- Verification: `verification/check_solution.py` (hardened after red-team case M9), `verification/mutation_test.py`
  (158/158 mutants rejected), `verification/verify_all.sh` (84/84 solutions feasible), and
  `verification/adversarial_rerun_after_fix.txt` (14/14 cases correct).
- Original-data check: `verification/orig_diff_rerun_finalizer.txt`.
- Solver results: `work/A1_cpsat_compact/results_*.jsonl`.
- Reproduction notes: `reproduction/REPRODUCTION.md`.
- Red team: `red_team/RED_TEAM_2026-10-03.md` and `red_team/replication/`.

**Next gate:** zero further agent compute. The owner reads S4's per-instance tables (needs institutional or browser access), then apply K1, or K3 if S4 does not close the three instances.

**Human-only items:** obtain the PDF of Reula et al., EJOR 327(3):791-807 (2025), doi:10.1016/j.ejor.2025.05.055
(open access CC BY-NC-ND per Unpaywall, but every route was blocked from this container).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 0 | openness unconfirmed (S4 unread) so level 1 not reached; baseline F02 reproduced and banked |
| 2026-10-03 | 0 → 0 | finalizer after red team (SURVIVES_WITH_CORRECTIONS): corrections I1-I9 applied, F04 added; no finding falsified; level 1 still unmet (S4 unread) |
