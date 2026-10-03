# PS-L056 deep dive (updated 2026-10-03)

## 1. Frozen statement
Every biplanar graph (thickness <= 2) on 19 vertices is 9-colourable, i.e. N10 >= 20 where N10 is the minimum order of
a 10-chromatic biplanar graph (`research/P03_STATUS.md`, SG-B). A solution is a complete, checkable proof; partial
results are closures of the finite leaves of the reduction in `research/P03_SMALL_ORDER_NOTES.md` §3, each labelled
conditional on the unproved/unrefereed links of the chain.

**Today's sub-question (leaf 11).** Let G be a 10-critical biplanar graph on 19 vertices, I an independent triple,
and Q = K6 ∨ C5 a 9-critical subgraph of G − I. Show that no such G exists.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes (earlier runs) | Ringel 1959 / Sulanke K6 ∨ C5 (secondary sources), SAT 2023 Kirchweger–Scheucher–Szeider (full text, 2026-09-24) | bounds 9..12; n <= 13 by SMS |
| strongest current work | yes | EpsilonPhoenix repo (front page, 2026-10-03; full text 2026-09-24); Szeider arXiv:2609.28102 (abstract, 2026-10-03) | n <= 18 claimed (unrefereed); α <= 2 all orders |
| papers citing the strongest work | partial | Szeider v1 is 10 days old; no citing work found by search | – |
| exact numbers searched | yes | "19 vertices" biplanar 10-chromatic (2026-10-03) | nothing |
| equivalent formulations | yes | Earth–Moon, thickness two, biplanar chromatic number | – |
| recent preprints | yes | arXiv abstract page of 2609.28102 (only v1); web search | no 19-vertex claim |
| theses | no | – | not searched today (low prior given the 10-day-old α <= 2 paper) |
| code / data repositories | yes | EpsilonPhoenix GitHub (2026-10-03) | still <= 18 |
| author pages / errata | no | – | – |
| negative results | yes | none found | – |
| source posing the question verbatim | yes | Szeider abstract: "a biplanar graph on 19 vertices with independence number 2 would have chromatic number at least 10. Gethner and Sulanke asked in 2009 whether such a graph exists." | the printed question is the α = 2 case; the all-α order-19 question is this programme's |
| competition / AI-assisted preprints | yes | Epoch AI FrontierMath open-problem page (2026-10-03): lists only 9 <= χ <= 12 | none at order 19 |
| "assume solved" | partial | Szeider abstract and EpsilonPhoenix front page re-read | neither covers all graphs on 19 vertices |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` (details: `literature/novelty_refresh_20261003.md`).

## 3. Feasibility pilot and today's attack (A4)
`work/A4_leaf11_exact/`. Counting from δ >= 9 and e <= 102 gives e(G[W ∪ I]) >= 20, i.e. G[W ∪ I] is K8 minus the
I-triangle minus a set M of at most 5 pairs: 68,406 labelled possibilities, 299 orbits under S5 × S3. Per orbit, one
static SAT instance over the 88 cross edges with exact non-9-colourability (5 rigid colourings of K6 ∨ C5 × all
colourings of G[W]; I-vertices handled through "blocked from every available class" literals), δ >= 9, e <= 102 and
K9-freeness. Pilot: case 0 took 132 s with only K6-column symmetry breaking and 23 s with twin-row lex added.
Full run: all 299 UNSAT in 3,914 CPU-s (shards in `work/A4_leaf11_exact/`).

## 4. Scores
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | no 19-vertex claim found 2026-10-03; n <= 18 is the published-online frontier |
| Significance | 3 | answers a natural extension of Gethner–Sulanke's printed α = 2 question; a modest increment of N10 |
| Agent comparative advantage | 4 | both leaves closed by exact exhaustive SAT after hand reductions |
| Verification strength | 4 | finite part: two code bases + DRAT; reduction chain still has `PROOF_DRAFT` links |
| Compute feasibility | 5 | leaf 11: ~65 CPU-min |
| Data accessibility | 5 | synthetic |
| Time to first falsifiable result | 5 | hours |
| Path to minimum publishable unit | 3 | requires the full chain (n <= 18 and t = 12/15 audits) for a paper |
| Prior-art saturation risk | 3 | active area (two 2026 preprints/repos in September) |
| Venue fit | 3 | short note / SAT-style venue after audit |
| Reproducibility | 4 | one command per step, hashes recorded |
| Human-expert dependency | 2 | needs expert audit of the hand-proved reduction chain and of the n <= 18 claim |

Lead class: finite structured enumeration. Gates for track P: advantage 4 >= 3, verification 4 >= 3: pass.

## 5. Decision
Gates: safety, data ethics, IP: no issues (pure graph colouring). High-ceiling test: significance 3, so not shortlisted.

**Decision: GO** (continue to the assembly/audit stage). Both finite leaves of the order-19 reduction now have no
counterexample (F01, F02, conditional). What remains is not search but audit: the t = 12/15 hand proofs, the n <= 18
input, the α <= 2 input, and an independent referee of leaf 11. Kill criteria: a published or claimed proof of
N10 >= 20 by others (then F01/F02 become independent checks), or an irreparable error in the reduction chain.
