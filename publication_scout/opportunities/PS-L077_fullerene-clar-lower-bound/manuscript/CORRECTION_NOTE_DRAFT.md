# Published fullerene Clar minima contradict the Carr–Wang–Ye lower-bound conjecture: certified counterexamples

**Private working draft — pending direct inspection of the 2014 source paper and independent specialist review.**

## Abstract

Carr, Wang and Ye proved a general lower bound for fullerene Clar numbers and were later quoted as conjecturing the sharper inequality
[
C(G)ge (v-20)/10
]
for every fullerene graph on (v) vertices, with equality characterized by a non-trivial cyclic 5-edge-cut. We point out that published exhaustive Clar tables already contain values incompatible with this conjecture. We independently recompute and certify eight explicit fullerene counterexamples with (44le vle80). In particular, the icosahedral isolated-pentagon fullerene (C_{80}) has Clar number 4, whereas the conjectured lower bound is 6. The Clar minima themselves are not claimed as new; the contribution is the apparently unrecorded connection to the conjecture together with independent exact verification.

## 1. Conjectural statement and scope

Carr, Wang and Ye's 2014 publisher abstract defines the same Clar-number object used here and proves:
- (C(G)=(v-20)/10) for fullerenes with a non-trivial cyclic 5-edge-cut;
- the universal lower bound (C(G)ge(v-380)/61).

The original article body has not yet been directly inspected in this project.

A later peer-reviewed source, Graver–Hartung (2022), attributes to Carr–Wang–Ye the conjecture
[
C(G)ge(v-20)/10
]
for every fullerene (G), with equality if and only if (G) contains a non-trivial cyclic 5-edge-cut. Later 2025 sources continue to describe ((v-20)/10) as the conjectured lower bound.

Accordingly, every novelty statement in this note is conditional on a final direct check of the 2014 body.

## 2. Certified counterexamples

Under the standard fullerene and Clar-number definitions, the repository verifies the following eight strict violations:

| fullerene | Clar number | conjectured bound |
|---|---:|---:|
| 44:38 | 2 | 2.4 |
| 62:1824 | 4 | 4.2 |
| 68:6331 | 4 | 4.8 |
| 72:10482 | 5 | 5.2 |
| 74:13295 | 5 | 5.4 |
| 74:13492 | 5 | 5.4 |
| 78:22010 | 5 | 5.8 |
| 80:31924 (Ih, IPR) | 4 | 6 |

The C80 case is independent of any rounding convention because the conjectured right-hand side is the integer 6.

## 3. What is and is not new

These Clar minima are not presented as newly computed values.

The repository's literature audit found:
- minimum Clar(C44)=2 already printed in a 2017 dissertation;
- the relevant minima through (vle84) printed in Fowler et al. 2026;
- later literature still presenting the Carr–Wang–Ye lower bound as conjectural/open;
- no checked source explicitly observing that the printed minima refute the quoted conjecture.

Thus the proposed contribution is a **correction / literature connection** plus independently reproducible certification of the explicit violating graphs.

## 4. Exact verification

For each of the eight fullerenes, the project stores an explicit graph/spiral identity and Clar witness.

Three exact routes agree:
1. the high-throughput C search engine;
2. a CP-SAT formulation;
3. a definition-level verifier that enumerates pairwise vertex-disjoint hexagon sets and checks perfect matchings of the remaining graph.

For each claimed Clar number (C), the verifier checks:
- a resonant set of size (C) exists;
- no resonant set of size (C+1) exists.

For 44:38, a separate exhaustive check enumerates all 76 triples of pairwise disjoint hexagons and finds none resonant. Published Kekulé-count controls identify the same isomer.

A blind replication described in the red-team report rebuilt all eight graphs from their spirals and recomputed the Clar numbers with independent Edmonds-enumeration and SAT implementations.

## 5. Optional finite context

The repository also exhaustively checked all fullerene isomers for (82le vle112) and found no further violation of the lower-bound inequality in that range.

This is not needed for the correction claim and should remain a secondary section unless independently replicated at the generator/range level.

Likewise, finite counterexamples to the conjectured equality characterization are potentially publishable context but are not required to establish the lower-bound failure.

## 6. Limitations and checks still required

Before external circulation:
1. directly read the Carr–Wang–Ye 2014 article body and confirm there is no omitted range or class restriction;
2. have a fullerene/chemical-graph theorist independently verify the interpretation and at least the decisive C80 certificate;
3. perform a final citation/priority check for any note already observing the contradiction;
4. decide whether the equality-clause and 82–112 sweep should be included or left as supplementary/future work.

The manuscript should not claim that the numerical minima are new and should not claim “first counterexamples” before the priority check is independently completed.

## 7. Provenance

The connection and verification were produced in an AI-assisted research workflow directed by Jared Vogler. AI systems contributed literature synthesis, computation, verification, adversarial checking and drafting. Final authorship and disclosure must follow actual scholarly contribution and venue policy.
