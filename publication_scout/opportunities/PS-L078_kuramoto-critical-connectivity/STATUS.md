# PS-L078 status

Track(s): P · Ladder level: 2 · Label: `PARTIAL_PRIOR_ART` · Status: parked · Role: none (high-ceiling probe) · Lead
class (brief §5.1): extremal construction with cheap certificate (counterexample-search type)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (not used; track P)

**Frozen statement (quote the source's wording):** Lepsveridze-Zhang, arXiv:2608.20010v1, p. 1: "µ(G) :=
(min_{v∈V} deg v + 1)/|V|. Then, the critical connectivity is defined by µc := inf{µ ∈ [0, 1] : every finite graph G
with µ(G) ≥ µ is globally synchronizing}" where "G is globally synchronizing if these [fully synchronized states]
are its only local minima" of E_G(θ) = ½ Σ_{u,v} w_uv (1 − cos(θ_u − θ_v)); "before the present work the best
rigorous bounds were 11/16 ≤ µc ≤ 3/4", and Theorem 1 gives µc ≤ 3/4 − η. Target: certify a graph with µ above the
best known lower bound. Full discussion of normalisations in `deep_dive.md` §1.

**Why an agent can win here (§5):** cheap exact certificates (template equilibrium + Hessian LDL^T in ball
arithmetic) and a convex inner problem (for fixed phases and masses, maximising µ over block densities is an
LP + LMI). But another agent-driven project (S7) already exploits the same structure and is ahead.

**Strongest prior art (with inspection level):** published: Canale 2022 (11/16, full text), Lepsveridze-Zhang 2026
(3/4 − η, full text intro). Unrefereed: GitHub ssiddhantsood/kuramoto-11-16-witness (S7; README/spec level),
claims certified finite witnesses up to µ ≈ 0.691553760567.

**Attack strategies:** A0 circulant ILP: prior art (Yoneda et al. 2021), not run. A1 template SDP + Nelder-Mead
outer search over phases/masses: run 2026-10-03, no signal (F03). Explored regions: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03, for any revival):** (1) S7 or anyone posts a template/graph above the
value we are chasing, or a preprint covering the template-SDP method; (2) a revived search with a gradient-based
outer loop (SDP dual sensitivities) over m ≤ 12 classes finds no template with certified margin ≥ 1e−6 at
µ0 = 0.692 within 4 CPU-hours; (3) the search cannot rediscover S7's 0.69155 basin from random starts (calibration).

**High-ceiling budget and milestones:** probe only; no campaign.

**High-value signal (brief §9.6):** none.

**Evidence so far:** `verification/` (two definition-level verifiers, 19 controlled cases pass), F01-F03.

**Next gate:** parked. Revive only if (a) a better outer optimizer first passes calibration (re-finds a margin
≥ 1e−5 at µ0 = 0.69 from random starts), and (b) S7 has not moved past the new target.

**Human-only items:** none required. Optional (owner's choice, §3.4): whether contacting S7's author or the
Lepsveridze-Zhang authors is ever wanted — not done.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | novelty gate written (deep_dive.md §2): published bound still 11/16; residual question "µc > 0.6916?" open as of 20261003; S7 found |
| 2026-10-03 | 1 → 2 | baseline reproduced: Canale's family certified for k = 4..68, Canale template → 11/16 degenerate at the limit, S7 template certified (F02) |

## Red-team review (2026-10-03)
`red_team/REDTEAM_2026-10-03.md`: F01, F02 and F03 survive at their labels; nothing was downgraded. Ladder level 2
and label `PARTIAL_PRIOR_ART` are unchanged. One correction was made, to F02's remark on Canale's "first k" (odd k).

Competition update: the S7 author created `kuramoto-block-limit` and `kuramoto-step-graphon-persistence` on
2026-10-03 (S13, S14), which cover the block optimisation and blow-up method. Revival kill criterion (1) is partly
triggered. Recommendation: stay parked, leaning toward kill; reconsider only if S13/S14 go quiet without settling
the six-block optimum.

Red-team agreement is correlated evidence (same model family).
