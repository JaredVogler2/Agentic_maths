# PS-L082 status

Track(s): P, O · Ladder level: 2 · Label: `REPRODUCED_BASELINE` · Status: parked · Role: none · Lead class
(brief §5.1): rank 2 (open benchmark instances with a certificate route) / rank 1 exact re-check of published claims
Responsible human: Jared Vogler · Conception record: n/a (no track I)

**Frozen statement (quote the source's wording):** lead PS-L082 (raw_leads.json): "For every PGLib-OPF v23.07 instance
up to a few hundred buses in all three operating modes (typ/api/sad), what is the certified global optimum (relative
gap <= 1e-4, or exact enclosure), with (a) a lower bound whose validity is checked in exact/interval arithmetic ... and
(b) an incumbent whose AC feasibility is verified by interval Newton? Which published gap figures are inconsistent
(e.g., a 2025 QC-B&B paper reports a residual 3.89% gap on case14_ieee_sad while other cases close)?"
Ambiguity: "certified global optimum" needs a fixed model convention (PowerModels ACP as in BASELINE.md); the question
is self-posed by the scout, not posed verbatim in a paper.

**Why an agent can win here (§5):** levers 3/6 (floating-point certificates -> exact/interval post-processing) and 4
(re-check of printed gap tables). Weakened: the strongest groups already close these cases (F01).

**Strongest prior art (with inspection level):** Oustry OJMO 2022 Table 2 (full text); Oustry et al. PSCC 2022
certified SDP bounds (full text); Gopinath et al. arXiv:1910.03716 Table II (full text); Iranpour-Narimani
arXiv:2505.18435v1 (full text).

**Attack strategies:** A1 exact-rational Lagrangian certificate of the Shor SDP + Krawczyk-verified incumbent: done for
5 instances (case30_ieee run see LOG). A2 rigorous OBBT / spatial branching with certified node bounds: not started.

**Kill criteria (pre-registered 2026-10-04):**
* K1 (by 2026-10-31, if unparked): a certified (exact-arithmetic) bound-tightening/branching run must close
  case14_ieee__sad to <= 0.01% relative gap within 1 CPU-hour; else KILL for track P.
* K2 (by 2026-10-31): if a read of Oustry's PhD thesis or the dualACOPFsolver/SDP-MILP4OPF logs shows certified
  (rational) LBs for v21.07/v23.07 API and SAD instances, KILL (PRIOR_ART_COLLISION).
* K3 (by 2026-11-15): if a certified table up to 118 buses would contain no entry that disagrees with a published
  figure by more than the stated tolerances, the track-P paper case is dead; only a track-O data release remains.

**High-ceiling budget and milestones:** n/a.

**High-value signal (brief §9.6):** none.

**Evidence so far:** `findings/F01..F03`, `work/A1_pilot_case14/*.log`, `negative_controls.log`; red team
`red_team/RED_TEAM_2026-10-04.md`: F01-F03 SURVIVE. F03 was re-derived independently on all 5 instances (SCS + interval-Cholesky
Lagrangian LB, mpmath.iv Krawczyk UB, negative controls rejected). The ladder stays 2 because level 3 was never recorded
(no level skipping). Correlated-evidence caveat: same model family; a PowerModels run is still missing.

**Next gate:** owner decision whether a track-O certified table is wanted; otherwise stays parked (K1-K3 above).

**Human-only items:** read Oustry PhD thesis (owner task, 10 min); confirm the OJMO Table 2 row in the publisher PDF.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | openness checked (dated): combined certified LB+UB table for v23.07 not found, but closure and certified SDP LBs exist (F01) - partial prior art |
| 2026-10-04 | 1 → 2 | baseline reproduced with certificates: 5 instances match published AC objectives and SDP gaps (F03) |
