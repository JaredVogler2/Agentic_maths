# P06 status (claimed)

**Claimed by:** the session on branch `claude/optimistic-babbage-asvdof`, 2026-09-26 at about 01:35 UTC. The user
asked for this session to work on P06 until it is solved or computationally out of reach.
This session has finished P04 (`results/P04/REPORT.md`) and is wrapping up P02 (`research/P02_STATUS.md`).
**Do not duplicate.** On 2026-09-26 no other branch touches P06. P03 is on `claude/practical-noether-655iz3` and P05
on `claude/optimistic-euler-em45dv`.

**Target:** an explicit, uniform bijection between (n,k) Gog trapezoids and (n,k) Magog trapezoids, with an inverse.
The two families are known to be equinumerous: Mills–Robbins–Rumsey conjectured it and Zeilberger proved it. The
(n,2) case is already solved (Bettinelli 2015; Biane–Cheballah), so the realistic target is k ≥ 3, and the general
problem (k = n, i.e. ASMs vs TSSCPPs) is the headline. The frozen statement will be in
`research/P06_FROZEN_STATEMENT.md`.

**Openness:** the offline dossier (`research/P06_GOG_MAGOG/README.md`) calls it a longstanding open bijective-proof
challenge. A web-enabled current-status check is part of phase 1.

## Plan
1. **Foundation:**
   * freeze the definitions from the primary sources, and check prior art;
   * build two independent exact generators and counters (Python, and C or Rust) for Gog/Magog trapezoids and
     triangles, checked against the published count tables;
   * write a bijection-certificate verifier.
2. **Reproduce the known results:** Bettinelli's (n,2) bijection, Biane–Cheballah's constructions and the
   Schützenberger involution, each verified exhaustively for small n.
3. **Feature algebra:** statistics on both families, looking for joint equidistributions that constrain an (n,3) map.
4. **Bijection synthesis,** with several independent approaches:
   * extend the k = 2 structure diagonal by diagonal;
   * a constraint/SAT search for statistic-preserving maps of low description length;
   * rule learning inside the refined statistic classes;
   * routes through intermediate objects.
5. **Falsification** on unseen n, with an explicit inverse required; then proof extraction.
