# PS-L007 status

Track(s): P · Ladder level: 2 · Label: `REPRODUCED_BASELINE` · Status: parked · Role: none · Lead class
(brief §5.1): computer-assisted finite certificates in a crowded niche
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** Böhm–Simon (arXiv:2001.01125, §1): "there is a guarantee (known
beforehand) that all the input items can be packed into m bins of a given size g. The objective is to minimize the load
of the largest bin. The performance measure (here named the stretching factor) of an online algorithm is the maximum
for all inputs of the load of the largest bin divided by g." Goal: narrow [LB(m), UB(m)] for fixed m ≥ 3.

**Why an agent can win here (§5):** no credible advantage (comparative advantage scored 1; `deep_dive.md` §4). The
competitors' edge is software (pruning/DP engineering; their 15/11 bounds ran on a 16 GB desktop), not hardware.

**Strongest prior art (with inspection level):** Böhm–Simon 2022 (full text arXiv), Lhomme et al. 2022 (full text
arXiv), Lieskovský 2022/2024 (arXiv full text; LATIN version not read; exact LATIN fractions via the Lhomme thesis), Böhm et
al. 2024 (intro), Lhomme et al. 2025 (full text), Lhomme PhD thesis UGA 2025, HAL tel-05732592 (relevant parts; found
by the red team), Böhm binstretch README (full). See `literature/sources.md`.

**Attack strategies:** A1 own exact minimax solver + independent tree checker: baseline reproduced (F01), scaling wall
of this solver (F03, `OBSERVED_PATTERN`); RT red-team second solver + CP-SAT checker agree with F01; A2 calibration of the public competitor code (to price the unclaimed cell 15/11 at m = 9): NOT run (external
code execution not permitted this session; repository has no license). Explored regions: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** K1 Böhm's 41/30 (m = 3) or 19/14 (m = 9–12), or any new small-m bound
by either group (including a journal version of Lhomme et al. 2022 or of the 2025 thesis that adds cells), appears in
print → KILL. K2 if unparked, a solver with canonical hashing and the published prunings
cannot reach 15/11 for m = 6 within 25 min on 2 cores → KILL. K3 any candidate cell found listed in a competitor
README/paper → drop that cell.

**High-value signal (brief §9.6):** none.

**Evidence so far (files in this folder, checkers, CI runs):** `work/A1_minimax/` (solver, trees, run logs),
`verification/check_tree.py` → `verification/check_tree.out` (5 trees VALID; negative controls),
`verification/manifest.sha256`, `reproduction/REPRODUCTION.md`, red-team cross-check `work/RT_redteam/` and
`red_team/RED_TEAM_2026-10-03.md` (SURVIVES_WITH_CORRECTIONS; every issue verified by the finalizer and applied, none
rejected). All checks are agent-only (same model family): correlated evidence; no Coq run. No CI.

**Next gate:** falsifiable milestone if unparked: calibrated estimate (public code, owner-approved) that 15/11 for m = 9
completes in ≤ 4 h on 2 cores; otherwise re-check literature in 2027-04.

**Human-only items:** decision whether running competitors' public (unlicensed) search code locally for calibration is
acceptable.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | Openness verified: every m ≥ 3 open as of 2026-10-03 (F02; arXiv 2024–2026, READMEs) |
| 2026-10-03 | 1 → 2 | 4/3 and 19/14 (m = 3, 4) reproduced with own solver; trees VALID under independent checker (F01) |
| 2026-10-03 | 2 → 2 | Red team SURVIVES_WITH_CORRECTIONS: Lhomme thesis (2025-12 / HAL 2026-08) added, openness unchanged; F03 relabelled `OBSERVED_PATTERN`; compute feasibility 1 → 2; decision PARK unchanged |
