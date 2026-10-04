# PS-L079 lead record (copied from raw_leads.json, scout id TCPE-09)

**Title:** Distribution-network reconfiguration (DNR) benchmarks (33/69/84/119/136/417/880-bus): certified global optima under the exact AC branch-flow model and an audit of literature-reported 'optimal' loss values

**Field:** Energy systems (power distribution) / Mixed-integer nonconvex OPF; network reconfiguration for loss minimization; reproducibility · **Tier:** C · **Tracks:** P, O, I

**Question:** For the standard radial distribution test systems used in DNR papers, what is the globally optimal switch configuration and loss value under the exact (nonconvex) AC branch-flow equations with the usual voltage limits, certified by a rigorous lower bound (MISOCP relaxation + exactness check or spatial B&B) and an interval-verified AC power-flow solution? How many published 'optimal' values are reproducible, and which are inconsistent (e.g., the 119-bus case where a 2022 MILP found a configuration 1.86% better than the prior literature)?

**Strongest known result (scout):** MISOCP (Jabr-style) and MILP models claim global optimality for 33-136 bus systems under relaxed/linearized physics (UNVERIFIED_FROM_MEMORY: 33-bus optimal loss about 139.55 kW). Exact-AC certified optima and a systematic reproduction across the many published loss values were not found.

**Why maybe unresolved:** The DNR literature is dominated by metaheuristics and by 'globally optimal' claims relative to approximations; few papers check SOC exactness or the exact AC power flow, and data-set variants (base values, load data) diverge.

## Comparative advantage (agent_advantage)

Pattern 4 (unreproduced/fragile computational claims) + pattern 9 (clear metric). The agent can build canonical data files, solve each instance with an MISOCP (open solvers: SCIP/HiGHS + OA, or Pajarito-like) and verify SOC exactness post hoc, then certify the AC feasibility of the incumbent with interval Newton and the lower bound with exact LP/SOCP duals. A reproducibility table over dozens of published claims is tedium, not insight.

**Minimal publishable improvement:** A public, versioned benchmark suite (data + certified optimal configurations + bounds) for the classic DNR systems including 417/880-bus, plus an audit showing which published results are infeasible or suboptimal; possibly new best configurations for large systems.

**Public data:** Classic test systems (Baran-Wu 33-bus, 69-bus, Taiwan 84-bus, 119-bus, 136-bus, 417/880-bus) circulated in papers and MATPOWER/pandapower case files (pandapower BSD; MATPOWER BSD). Exact provenance must be pinned for each.

**Verification route:** Independent power-flow solver (backward-forward sweep in rational/interval arithmetic) for each reported configuration; radiality check by spanning-tree test; lower bounds via exact dual certificates; second solver cross-check.

**Compute scale:** Low-medium (33-136 bus seconds-minutes; 880-bus hours).

**Literature saturation:** High for heuristics; low for certified exact-AC optima and audits.

**Competition 2024-2026:** Steady stream of MILP/MISOCP DNR papers (2022-2025 found); none located that certifies exact-AC optima for 417/880-bus or audits literature claims (checked 2026-10-02).

**Reasons to reject quickly:** Audits of engineering benchmarks may be seen as low novelty; data-variant ambiguity can make 'inconsistency' claims contestable; the 2022 MILP work may already have solved most cases near-optimally.

**Safety:** PASS · **IP notes:** Utilities' operational software is proprietary; a certified-benchmark release is open science. Track-I angle weak (reconfiguration methods are heavily patented - prior-art check needed if any method claim is made). · **Scout promise:** 3

## Sources (as recorded by the scout)

- L. A. Gallego, J. M. Lopez-Lezama, O. Gomez Carmona, 'A mixed-integer linear programming model for simultaneous optimal reconfiguration and optimal placement of capacitor banks in distribution networks', IEEE Access 10 (2022), doi:10.1109/ACCESS.2022.3175189. Abstract: most DNR approaches are metaheuristics without global guarantees; tests on seven benchmark networks from 33 to 417 buses; 'a novel solution was found for the 119-bus test system which is 1.86% better than that previously reported'. Note: 'global optimality' is with respect to a linearized MILP model, not the exact AC model. (https://doi.org/10.1109/ACCESS.2022.3175189; inspection: abstract (DOAJ API); checked 2026-10-02)
- L. A. Gallego Pareja et al., 'Optimal integration of distribution network reconfiguration and conductor selection in power distribution systems via MILP', Energies 16 (2023) 6998, doi:10.3390/en16196998 (CC BY): again 'globally optimal' relative to an MILP approximation on 33-, 69-, 85-bus systems. (https://doi.org/10.3390/en16196998; inspection: abstract (DOAJ API); checked 2026-10-02)
- Web search 2026-10-02 found 880- and 1760-node results reported only from heuristic/graph-based methods; no certified exact-AC optimum located for 417/880-bus systems (OPENNESS_UNCONFIRMED). (https://repositorio.inesctec.pt/items/4ba43848-c5d4-4537-936b-1f26976f5f5e/full; inspection: search snippet; checked 2026-10-02)
