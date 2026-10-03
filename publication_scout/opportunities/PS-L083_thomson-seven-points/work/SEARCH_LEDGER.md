# PS-L083 search ledger

| date | attack | region / parameters | outcome | files |
|---|---|---|---|---|
| 2026-10-03 | literature + competition | arXiv API (id lookups, title/abstract searches), Semantic Scholar citations of 2301.05090, web search (3 queries, 1 extended), Wikipedia, GitHub READMEs | PRIOR_ART_COLLISION: public Lean proof of the N = 7 Coulomb case (S4, 2026-09-27/28) | `../literature/SOURCES.md` |
| 2026-10-03 | V: verifier | closed forms N = 4..7; Hessian mod SO(3) for tetrahedron, TBP, octahedron, PBP; Riesz s scan for PBP; negative controls | 41/41 checks pass; float cross-check 2/2 | `../verification/` |
| 2026-10-03 | A1 B&B cost probe | N = 4 exact (delta 1e-8..1e-2), N = 5 exact (stopped), Knuth estimates N = 4..7 | N = 4 closes at ~1e6 boxes; N = 7 >= ~2e13 boxes with this bound; no signal | `A1_branch_and_bound/` |
| 2026-10-03 | A2 local box | interval jets on [-r, r]^11 around PBP | r = 1.22e-5 certified, boundary gap 7.3e-14 | `A2_local_convexity/` |

Dead approaches: brute interval B&B with first-order Taylor + crude Hessian norm bounds in spherical coordinates
(cost grows like (M/lambda)^(d/2); the PBP's soft mode lambda = 0.0092 makes N = 7 far worse than N = 5). Not tried:
three-point SDP certificates (the method of S3/S4/S6), Schwartz's symmetrisation tricks, Taylor models.
