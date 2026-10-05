# F06 Red team: computations survive; a missed unrefereed 2009 thesis claims the problem is polynomially solvable

Opportunity: PS-L018 · Date found: 2026-10-04 · Label: `OPENNESS_UNCONFIRMED` · Track(s): P

## Claim
(i) The q88f9i red team (`red_team/RED_TEAM_2026-10-04.md`) reproduced every computational claim of F02-F04 with
independent code (C++ __int128 Hungarian-based decision search with positive and negative controls, Python Fraction,
HiGHS) and found no discrepancy with arXiv:2609.28751v1. Verdict SURVIVES_WITH_CORRECTIONS.
(ii) Correction to the openness audit (F01): a master's thesis, H. W. Bouma (Groningen, 2009, supervisor B.
Goldengorin), claims polynomial solvability of 1|p_j=p;r_j|sum w_jT_j via a TDI argument (seen only at snippet / slide-
transcript level). Unless P = NP, it conflicts with Chen-Hall Theorem 1. Kühn et al. (J. Sched. 2024, abstract) still
call the problem open, so the field treats the thesis claim as unestablished. The label records that the pre-2026
openness of the problem is contested at snippet level, not that it is resolved.
(iii) Scope corrections: the n <= 4 certified tables do not exercise Lemma 1's margin parameters (mutation panel: Q
without +1, or guard weight K, still give OPT = formula at n <= 4); the discovery agent's V2 check lacks a positive
control (UB = value returns the value) on the reduction instances.
(iv) The standard time-indexed LP relaxation is fractional on all 15 constructed instances with n = 3, 4 (HiGHS,
solver-reported; gaps 0.5P to 6P), so any integrality claim would have to rest on a different formulation.

## Evidence
`red_team/replication/` (rt.cpp, driver.py, crosscheck_tables.py: 69/69 rows re-certified; threshold31.py: 1170 pairs, 0
failures; highs_ti.py: n = 5 34/34, n = 6 sample; lp_relax.py → results/lp_relax.txt; results/mutation_panel.txt).

## Verification
Red-team agent only (same model family as the discovery agent; independence is in code, not in the reader). The
salvage run claude/jolly-faraday-yp0iq0 did not re-run these scripts and did not read the thesis: unverified WIP from a
dead run, integrated as found.

## Novelty
Literature identification (§10 novelty class: literature identification). Bouma 2009 inspected at snippet level only
(access 2026-10-04 by the red team). Whether Chen-Hall's p. 5 remark on an "LP-conversion argument" refers to it is
UNVERIFIED.

## Caveats and open questions
Owner task (about 30 min): obtain the thesis and read its model chapter. If its LP is no stronger than the time-indexed
LP, the constructed instances are explicit counterexamples to its integrality claim (a possible small "correction of a
published claim", though the thesis is unrefereed). This does not change the KILL decision.

## Provenance
Red team of claude/jolly-faraday-q88f9i, 2026-10-04; integrated by claude/jolly-faraday-yp0iq0 (salvage). Reproduce:
see `red_team/RED_TEAM_2026-10-04.md` "Reproduce". Disclosure: private.

## Promotion
Not promoted.
