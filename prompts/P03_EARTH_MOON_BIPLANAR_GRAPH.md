# P03 — Earth–Moon / Biplanar Graph Construction

> **Superseded 2026-10-02.** Autonomous and scheduled runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md`. This file is
> kept for history and as a methods reference; where it conflicts with that brief, the brief wins. Do not use its output
> paths, labels, allocation or resume files.

## Mission
Improve the **constructive lower-bound side** of the Earth–Moon problem by finding a biplanar graph with chromatic number exceeding the best currently documented constructive bound, or materially reduce the size of a graph attaining the current record.

Do not rely on remembered numerical bounds. The literature contains differing formulations. Freeze the exact definition and current record during the openness gate.

## Formal model
Represent G=(V,E) together with an explicit partition E=E1 union E2 such that (V,E1) and (V,E2) are planar. The certificate must include the edge partition and enough information for independent planarity checks.

Chromatic lower bounds require proof that G is not k-colorable. Produce a SAT/CP-SAT unsatisfiability certificate or independently reproducible exact coloring computation, not heuristic coloring.

## Search strategies
A. Generate unions of two maximal planar graphs on a common vertex set.
B. Jointly optimize two planar layers for high chromatic obstruction.
C. Start from high-chromatic graphs and solve edge-partition-into-two-planar-subgraphs.
D. SAT/SMT encoding: graph edges + layer assignment + forbidden k-coloring constraints.
E. CP-SAT/Benders loop: master proposes layered graph; adversary finds k-coloring; add cuts.
F. Evolutionary graph search where mutations preserve layer planarity.
G. Mine critical subgraphs from large candidates to minimize vertex/edge count.
H. Exploit graph products, Hajós/Ore-style operations, or known critical-graph constructions while maintaining biplanarity.

## Verification
1. independently check both layers with exact planarity algorithms;
2. verify graph simplicity;
3. independently compute chromatic number/lower bound using two exact methods;
4. export graph in graph6 + edge-list + layer certificate.

## Secondary publishable outputs
Even without improving chromatic bound, seek smallest known realization at a fixed chromatic number, new structural restrictions, exhaustive small-n bounds, or algorithms for biplanar decomposition.

Seed source: FrontierMath Open Problems entry "The Earth–Moon Problem"; re-fetch the exact current target before computation.
