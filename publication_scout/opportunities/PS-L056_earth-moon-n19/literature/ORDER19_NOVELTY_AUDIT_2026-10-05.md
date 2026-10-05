# PS-L056 — fresh novelty and competition audit

**Audit date:** 2026-10-05 UTC  
**Headline claim audited:** Every finite simple biplanar graph on 19 vertices is 9-colourable; equivalently the minimum order (N_{10}) of a 10-chromatic biplanar graph satisfies (N_{10}ge 20).

## Verdict

**APPARENTLY NEW; SPECIALIST BIBLIOGRAPHIC CONFIRMATION REQUIRED.**

No source located in the fresh audit states or implies the all-graphs order-19 theorem. The closest current results split exactly along the interfaces used in the proof:

1. **Kirchweger–Scheucher–Szeider, SAT 2023**, *SAT-Based Generation of Planar Graphs*, establishes the older small-order computational frontier and records the Earth–Moon setup, including non-biplanarity of (K_9). Full text was inspected through the authors' PDF.
2. **EpsilonPhoenix/earth_moon_small_order**, public repository, current audited commit
   `47c8a9b928835365ae28e082f37263451a734805` (2026-09-19), states and supplies a computer-assisted proof that every biplanar graph on at most 18 vertices is 9-colourable. The repository contains a human proof, exact finite checks, a second exact-SMT route for its 90 finite exclusions, a manifest, and a compiled Lean development. Its Lean theorem is explicitly **conditional** on `GraphReductionInputs`, `FiniteCaseInputs`, and an abstract planarity predicate; the external theorem is therefore cited as a computer-assisted mathematical argument, not as a fully formal theorem.
3. **Stefan Szeider, arXiv:2609.28102 (2026-09-23)**, *Biplanar graphs with independence number two are 9-colorable*, proves the stronger all-orders theorem for (alphale2). The supplementary Zenodo record 22913639 v1 contains Lean 4.30 / Mathlib 4.30 development, 3275 SAT instances, LRAT proofs for the two enumeration formulas, a streaming LRAT checker, and a clean-room replication. The final formal theorems retain three classical planar facts as hypotheses.
4. **Arjun Trivedi, Zenodo 22074335 (2026-08-05)** proves that the natural (C_5) clique-blow-up family cannot yield a 10-chromatic biplanar graph.
5. **Digvijay Patil, 2026 Earth–Moon certified corpus** reports a then-current order ladder and certified exclusions of named (chi=10) candidates, but does not claim that every 19-vertex biplanar graph is 9-colourable.

## Searches run

Fresh searches were made for the substantive equivalents

- `"biplanar graph 19 vertices 9-colorable"`;
- `"N10 >= 20" biplanar Earth Moon graph`;
- `"10-chromatic biplanar" "19 vertices"`;
- `"Earth-Moon problem" biplanar graph 2026`;

with recency concentrated on the previous 14–30 days. GitHub repository search was also checked for Earth–Moon/biplanar projects. The current public repositories found were the known EpsilonPhoenix small-order package, driverag22's algorithms repository and other candidate-search repositories; no all-order-19 proof was found.

## Statement fidelity

Szeider's paper answers the **(alphale2)** 19-vertex question posed by Gethner and Sulanke and proves an all-orders (alphale2) theorem. PS-L056 does **not** present the all-19-vertex result as that historical question. The headline is a natural next small-order frontier: combine the now-closed (alphale2) branch with a complete (alphage3) order-19 exclusion.

## Priority / competition risk

High. Several independent 2026 repositories and preprints are active on the Earth–Moon problem. The novelty label is therefore date-stamped and must be refreshed immediately before any public preprint or submission.

## What the paper may claim

Safe wording:

> We give a proposed computer-assisted proof, pending independent expert review and specialist bibliographic confirmation, that every biplanar graph on 19 vertices is 9-colourable.

Do **not** say that the Earth–Moon problem itself is solved, that (chi_2=9), or that the theorem is formally verified end to end.

## Human bibliographic gate

Before submission an expert should search MathSciNet/zbMATH and recent arXiv/GitHub records for equivalent order statements, especially work citing SAT 2023, Szeider 2026 and the 2026 certified-corpus projects.
