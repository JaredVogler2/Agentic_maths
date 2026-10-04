# PS-L082 lead record

Copied from `publication_scout/raw_leads.json` (lead_id PS-L082, scout TCPE-12) on 2026-10-04.

* **title:** PGLib-OPF v23.07: a certified global-optimality table for the small/medium AC-OPF instances (rigorous lower-bound certificates + interval-verified AC feasibility), resolving inconsistent gap reports such as case14_ieee_sad
* **field:** Energy systems (transmission power grids)
* **subfield:** AC optimal power flow; global optimization; convex relaxations (SOC/QC/SDP); certified numerics
* **tier:** C
* **tracks:** ['P', 'O']
* **question:** For every PGLib-OPF v23.07 instance up to a few hundred buses in all three operating modes (typ/api/sad), what is the certified global optimum (relative gap <= 1e-4, or exact enclosure), with (a) a lower bound whose validity is checked in exact/interval arithmetic (rounded SDP/SOC dual certificate or B&B tree) and (b) an incumbent whose AC feasibility is verified by interval Newton? Which published gap figures are inconsistent (e.g., a 2025 QC-B&B paper reports a residual 3.89% gap on case14_ieee_sad while other cases close)?
* **strongest_known_result:** Many small PGLib cases are believed globally solved (Gopinath et al. 2020; spatial B&B 2025-2026), but certificates are floating-point solver outputs with tolerances, scattered across papers and library versions; no single verified table for v23.07 was found.
* **why_maybe_unresolved:** Researchers report gaps from solver logs; rigorous (directed-rounding) verification of SDP/SOC bounds and of AC feasibility is rarely done, and library versions change instance data.
* **agent_advantage:** Pattern 4 + 6 + 9: the agent can re-solve the small/medium cases with open tools (Ipopt for incumbents, QC/SOC + OBBT + spatial branching in a JuMP/Pyomo pipeline), then post-process each bound into a rigorous certificate (rational rounding of dual multipliers with a verified residual correction, as in Jansson-style verified SDP bounds) and verify incumbents with interval Newton. This is engineering-heavy and verification-cheap, and produces an open certified table (track O).
* **minimal_publishable_improvement:** A versioned, independently verifiable optimality table for PGLib v23.07 up to N buses, flagging and explaining disagreements in published gaps; a short letter or data paper.
* **public_data_or_benchmarks:** PGLib-OPF (Creative Commons Attribution 4.0 per repository LICENSE - to confirm), PowerModels.jl (BSD-3).
* **verification_route:** Interval Newton/Krawczyk on the AC power-flow equations at the incumbent (feasibility with all limits), rigorous dual-bound evaluation in directed rounding (python-flint arb), cross-check with a second solver stack.
* **compute_scale:** Medium (<= 300-bus cases are minutes-hours; larger ones out of scope).
* **literature_saturation:** High (LANL, Lasserre/Magron, Molzahn, Narimani, Charitopoulos groups).
* **competition_2024_2026:** Active (2025 QC-B&B paper; June 2026 robust AC-OPF global optimization) - checked 2026-10-02.
* **safety_screen:** PASS
* **reasons_to_reject_quickly:** Crowded field with strong groups; certifying only small cases may be judged incremental; the case14_ieee_sad 3.89% figure might simply be a time-limit artifact.
* **scout_promise:** 2

Scout sources (as recorded by the scout, inspection levels theirs): 
* PGLib-OPF BASELINE.md (v23.07 with PowerModels 0.19.9 / Ipopt): AC objective plus QC and SOC gaps per case; largest typical gaps include case8387_pegase (QC 54.6%), case6495_rte (15.1%), case30_ieee (18.8%); congested up to 38.8% (case3970_goc). No global-optimality status column. (https://github.com/power-grid-lib/pglib-opf/blob/master/BASELINE.md; full page (WebFetch summary); checked 2026-10-02)
* M. Iranpour, M. R. Narimani, 'Scalable global optimization for AC-OPF via quadratic convex relaxation and branch-and-bound', arXiv:2505.18435v1 (24 May 2025): residual gaps e.g. case14_ieee_api 0.02%, case30_ieee 0.01%, case14_ieee_sad 3.89%; notes curse of dimensionality. (https://arxiv.org/abs/2505.18435; HTML full text (WebFetch summary); checked 2026-10-02)
* S. Gopinath, H. L. Hijazi, T. Weisser, H. Nagarajan, M. Yetkin, K. Sundar, R. W. Bent, 'Proving global optimality of ACOPF solutions', arXiv:1910.03716 v3 (Feb 2020): closes the gap on 'a number of open instances' in PGLib/NESTA (earlier versions of the library). (https://arxiv.org/abs/1910.03716; abstract; checked 2026-10-02)
* J. Wang, V. Magron, J. B. Lasserre, 'Certifying global optimality of AC-OPF solutions via sparse polynomial optimization' (CS-TSSOS), arXiv:2109.10005: 1% certification on PGLib instances up to 6515 buses (floating-point SDP). (https://arxiv.org/abs/2109.10005; search snippet; checked 2026-10-02)
* Y. Yin, V. M. Charitopoulos, 'Global optimization of robust AC OPF' (LAPSE:2026.0277, June 2026): <0.01% certified gaps on standard PGLib cases for the robust variant. (https://psecommunity.org/LAPSE:2026.0277; abstract; checked 2026-10-02)

## Comparative advantage (§5), assessed 2026-10-04
The credible lever is §5 levers 3 and 6: published global-optimality claims for PGLib AC-OPF are floating-point solver
outputs with tolerances, and an agent can cheaply post-process them into exact certificates (rational Lagrangian
bounds checked by exact LDL^T, Krawczyk enclosures of AC power-flow solutions in arb). The pilot shows this works in
seconds for 5- and 14-bus instances. But the advantage is weak where it matters: the hard part, closing the residual
SDP gap (case14_ieee__sad 0.092%, case5_pjm 5.2%) with certified bound tightening or branching, is exactly what LANL
(Gopinath et al. 2020) and Oustry (2022) already did in floating point, and certified SDP lower bounds were already
introduced by Oustry et al. (PSCC 2022). What remains for an agent is a versioned, rigorously certified data table
(track O) rather than a research result; the case14_ieee__sad "inconsistency" is a weak-B&B residual (F02), not an
error to correct.
