# P03 Research Dossier — Earth–Moon / biplanar chromatic number
Status checked 2026-09-23: UNSOLVED; best general bounds remain 9 <= chi_2 <= 12.

## Exact FrontierMath target
Construct a graph G whose edge set partitions E=E1 union E2 with each layer planar and chromatic number at least 10. This improves Sulanke's lower bound 9. Ringel's upper bound is 12.

The classic 9-chromatic construction is K6 + C5 (join), with thickness two.

## Important finite-search knowledge
SAT-based planar-graph generation work proved all biplanar graphs on n<=13 vertices are 9-colorable. Therefore do not search for a 10-chromatic witness at <=13 vertices.

A literature candidate C5[4,4,4,4,3], a 19-vertex 10-chromatic graph with 99 edges, was computationally shown NOT biplanar.

Necessary conditions for a simple biplanar n-vertex graph include e <= 6n-12 (sum of two planar edge bounds) and clique number <=8 because K9 is not biplanar.

## Search direction
Jointly synthesize two planar layers while an adversarial coloring solver attempts 9-coloring. Encode planarity using Kuratowski-subdivision cuts or a trusted SAT planarity encoding; use lazy constraints rather than enumerating embeddings when possible. Conversely start with known 10-critical graphs satisfying density/clique constraints and solve thickness<=2.

Every candidate needs explicit E1/E2 plus independent planarity checks and a proof/certificate of non-9-colorability. A heuristic coloring failure proves nothing.

## Sources
- FrontierMath/Epoch problem page: https://epoch.ai/frontiermath/open-problems/earth-moon
- Kirchweger et al., "SAT-Based Generation of Planar Graphs", SAT 2023 / later manuscript: https://page.math.tu-berlin.de/~scheuch/publ/SAT2023-smsplanar.pdf
- Current computational attack repository/note surfaced in 2026: https://github.com/Volkopat/earth-moon-chi10
