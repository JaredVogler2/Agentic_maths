# PS-L074 status

Track(s): P, O · Ladder level: 2 · Label: `INFEASIBLE_WITH_CURRENT_RESOURCES` · Status: parked · Role: none · Lead class
(brief §5.1): the computation stopped early (pattern 3) + transfer of interval methods (6)
Responsible human: Jared Vogler · Conception record: n/a (track P)

**Frozen statement (quote the source's wording):**
- S1 (Kuznetsov & Sahinidis, JOGO 2025): "the question of solving this problem to global optimality has remained
  elusive for all but the smallest clusters".
- S3 (Lecomte, arXiv:2607.09555): "For N >= 7 no certificate is known."
- Target: a rigorous certificate that V*_7 = E(pentagonal bipyramid) = -16.505384168... (eps-version and exact version,
  `deep_dive.md` §1).

**Why an agent can win here (§5):** weakly (score 2); see `lead.md`.

**Strongest prior art (with inspection level):**
- S1, full text: N = 5, 6 by BARON; N = 6 took 31.7 h.
- S3, full text: an interval B&B needs 1.5-2.0e6 nodes at N = 5; N = 6 exhausts memory.
- S6, full text: Charibde N = 5, 1436 s, eps = 1e-9.

**Attack strategies:**
- A0, local optimisation N = 3..8: done (F01).
- A1, interval B&B with exact pair ranges, subset bounds, gauge fixing, a replayable certificate and an exact checker:
  done at pilot scale (F02, F03).
- A1-MV, mean-value bound: weak (-28 %).
- Not tried: coupled relaxations (convex-envelope LP, Cayley-Menger cuts); interval-Hessian/Krawczyk neighbourhood.

Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-04, 01:10Z, before the pilot):**
- K1 (prior art): a certificate of LJ7 global optimality (any rigorous method, any eps <= 1e-6) is found in print,
  preprint or code -> KILL as PRIOR_ART_COLLISION. **Not fired.**
- K2 (cost): the pilot's measured node counts N = 5 -> 6 at a fixed eps, extrapolated geometrically, put the N = 7
  eps <= 1e-4 certificate above 2,000 CPU-hours with the best bound implemented here, and no bound improvement found in
  the pilot cuts the N = 6 count by >= 10x -> PARK as INFEASIBLE_WITH_CURRENT_RESOURCES (KILL if also K3).
  **FIRED:** about 5,000 CPU-hours at eps = 1e-3 (more at 1e-4); the best improvement is 9.3x (subset bound), and it
  is already included.
- K3 (method): the A1 prototype cannot produce an independently checked eps <= 1e-3 certificate for N = 5 within 30
  CPU-minutes -> the coordinate interval B&B route is dead at this budget.
  **Partly fired:**
  - The search closed eps = 1e-3 in 27 s, but the exact check of that 1.19e8-node tree (about 70 min in Python) was not
    run.
  - The checked certificate is eps = 1e-2.
  - The post-hoc reading is that K3 is not fired for the search and is open for the checker. It does not change the
    decision.

**Red team:** started by q88f9i (`red_team/replication/rt.c`, `exact_sample.py`, written from SPEC.md) but unfinished
when the run died: no outputs, no report (noted by salvage run claude/jolly-faraday-yp0iq0, 2026-10-04). F02's
independent check is `verification/check_cert.py` only.

**High-ceiling budget and milestones:** n/a

**High-value signal (brief §9.6):** none

**Evidence so far:**
- Literature: `literature/SOURCES.md`, `deep_dive.md`.
- Search code and logs: `work/A0_local_opt/` and `work/A1_interval_bnb/` (`ljbb.c`, `runs_N5.txt`, `runs_N6.txt`,
  `runs_N7_probe.txt`).
- Verification: `verification/SPEC.md`, `check_cert.py`, `check_putative.py`, `negative_controls.sh` (9/9 rejected),
  `check_N5_eps0.01.txt` (PASS, 4,053,893 nodes), `verify_publication.sh`.
- Reproduction: `reproduction/REPRODUCTION.md`.

**Next gate:** none (parked). Reopen if:
- (a) a coupled relaxation cuts the N = 6 eps = 0.3 node count (2.26e8) by >= 100x in a <= 2-work-block side
  experiment; or
- (b) the owner allocates >= 5,000 CPU-hours.

Priority risk is high (three active groups, plus AI-proof teams on adjacent problems).

**Human-only items (each <= 10 min, optional):**
1. Read Vanaret et al. GECCO 2014 (arXiv:2003.09867 / HAL hal-00996713) and say whether the LJ5 domain
   [-1.2,1.2]^3 with "fourth atom in the first octant" is justified. This is the F02 audit note.
2. Open the AIChE 2022 abstract "10a New results global minimization molecular potential energy functions" (403 from
   the container) to check for any N >= 7 claim.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | Openness gate: S1, S3, S6 read in full; citing works, arXiv, GitHub and Zenodo searched; no LJ7 certificate exists (S3, Jul 2026, says so explicitly) |
| 2026-10-04 | 1 → 2 | Baseline reproduced: F01 (CCD values, exact upper bounds); F02 (independently checked eps = 1e-2 certificate for N = 5, 9/9 negative controls rejected) |
| 2026-10-04 | 2 → 2 (parked) | K2 fired: F03 extrapolates N = 7 to ~5,000 CPU-hours with the implemented bounds |
