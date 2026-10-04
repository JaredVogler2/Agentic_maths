# PS-L074 status

Track(s): P, O · Ladder level: 1 · Label: `OPEN_CONFIRMED_AS_OF_20261004` · Status: active (pilot running) · Role:
exploratory · Lead class (brief §5.1): the computation stopped early (pattern 3) + transfer of interval methods (6)
Responsible human: Jared Vogler · Conception record: n/a (track P)

**Frozen statement (quote the source's wording):** S1 (Kuznetsov & Sahinidis, JOGO 2025): "the question of solving
this problem to global optimality has remained elusive for all but the smallest clusters"; S3 (Lecomte, arXiv:2607.09555):
"For N >= 7 no certificate is known." Target: a rigorous certificate that V*_7 = E(pentagonal bipyramid) = -16.505384...
(eps-version and exact version, `deep_dive.md` §1).

**Why an agent can win here (§5):** see `lead.md`.

**Strongest prior art (with inspection level):** S1 full text (N = 5, 6 by BARON; N = 6: 31.7 h); S3 full text (interval
B&B: N = 5 needs 1.5-2.0e6 nodes, N = 6 exhausts memory); S6 full text (Charibde N = 5, 1436 s).

**Attack strategies:** A0 local optimisation, putative values N = 3..8: planned. A1 interval B&B with exact pair-distance
ranges + subset (V*_{N-1}) bounds + gauge fixing, eps-certificate with replayable split tree and an independent exact
checker: planned. Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-04, 01:10Z, before the pilot):**
- K1 (prior art): a certificate of LJ7 global optimality (any rigorous method, any eps <= 1e-6) is found in print,
  preprint or code -> KILL as PRIOR_ART_COLLISION.
- K2 (cost): the pilot's measured node counts N = 5 -> 6 at a fixed eps, extrapolated geometrically, put the N = 7
  eps <= 1e-4 certificate above 2,000 CPU-hours with the best bound implemented here, and no bound improvement found in
  the pilot cuts the N = 6 count by >= 10x -> PARK as INFEASIBLE_WITH_CURRENT_RESOURCES (KILL if also K3).
- K3 (method): the A1 prototype cannot produce an independently checked eps <= 1e-3 certificate for N = 5 within 30
  CPU-minutes (Charibde: 1436 s at eps = 1e-9) -> the coordinate interval B&B route is dead at this budget.

**High-ceiling budget and milestones:** n/a

**High-value signal (brief §9.6):** none yet

**Evidence so far:** `literature/SOURCES.md`, `deep_dive.md` §2.

**Next gate:** pilot (A0, A1) and decision.

**Human-only items:** (pending)

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | Openness gate: S1, S3, S6 read in full; citing works, arXiv, GitHub, Zenodo searched; no LJ7 certificate exists (S3, Jul 2026, says so explicitly) |
