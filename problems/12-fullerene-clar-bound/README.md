# Fullerene Clar numbers

[All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Parent project PS-L077](../../publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/README.md)

**Chemical graph theory** · Research draft and internal checks · 28 December 2026

## Research question

Does the proposed lower bound on disjoint resonant hexagons hold beyond the known small exceptions? Identifying an exact range would clarify which carbon-cage structures the bound describes.

**Current result.** The [new reduction](DESCENT.md) shows that a **smallest additional exception** to ⌈(v−20)/10⌉ beyond the eight recorded graphs would have to admit no nonidentity Goldberg–Coxeter representation, or be a (2,0) child of such a parent. The two chiral families cannot give a first new exception. This leaves open larger failures arising from smaller unrecorded ones.

The [Goldberg–Coxeter proof draft](OBLIQUE.md) gives C ≥ ⌈v/10⌉ for every transformation of any fullerene with area factor at least 19, and also factors 3, 9, 12 and 16. The only nonidentity parameter pairs outside this result, up to reflection, are (2,0), (2,1) and (3,1). The target also holds for all specified modified leapfrogs. Two disjoint face covers give an equivalent formulation for arbitrary fullerenes. The general bound beyond the known exceptions remains open.

## Next test

For a (2,0) parent of order N with no further representation, seek a spanning collection of cycles and isolated edges with q ≤ N/5 + 4, or make up a shortfall with old hexagons. For the chiral families, try to prove the sufficient parent-cover bounds or compensate with the residual gain. Check all three constructions against prior work. For arbitrary fullerenes, seek two disjoint face covers of combined size at most ⌊2v/5 + 4⌋. Independent generator checks at 128 and 130 and a general census at 132 remain pending.

## Progress log

### 2026-12-28 UTC · Three family proofs and a reduction for the first new exception

The [combined argument](DESCENT.md) uses three parallel investigations. Here N is the parent order and c is the number of disjoint resonant hexagons in a single parent cover.

| Family | New result | What remains |
|---|---|---|
| [(2,0)](FREQUENCY2.md) | Exact maximum (N−min q)/2 for midpoint hexagons. Sufficiently long extensions of any compatible pair of caps meet the stronger target in all three families. | Bound q for arbitrary parents and account for old hexagons. |
| [(2,1)](CHIRAL21.md) | At least N/2 + 4c, plus at least half the residual pair count rounded up. The stronger target follows if c ≥ N/20. | Guarantee enough resonant hexagons or residual pairs for every parent. |
| [(3,1)](CHIRAL31.md) | At least N + 7c plus the full residual pair count. The stronger target follows if c ≥ 3N/70. | Control the simultaneous choice of the cover and matching. |

A fresh build reproduced [all 5,900,939 parent counts through 114](results/frequency2_parents.txt) using the same generator and search. A [separate audit](scripts/family_audit.py) checked all 96 pentagon and hexagon edge masks, all eight exception rows and [672 lattice triangles](results/family_audit.txt) across the (3,1) seams. The [(2,1) distance check](results/chiral21_metric.txt) verified 600 triangles. The graph constructions and tube tests also replayed. The descent argument uses no large census. The [source screen](SOURCES.md) leaves priority open.

### 2026-12-28 UTC · A bound for general Goldberg–Coxeter parameters

The [new proof](OBLIQUE.md) gives at least ⌈v/10⌉ disjoint resonant hexagons on the (a,b) transformation of every parent when Q = a²+ab+b² ≥ 19, including **every a > b ≥ 2**. For example, (3,2) gives at least 2N on 19N vertices. Three lattice residues extend the parent coloring. Interior counts settle the large parameters, [32 local templates](results/oblique.txt) settle the remaining primitive cases outside the two smallest chiral pairs, and composition handles common divisors. As Q grows the [Clar ratio tends to 1/6](OBLIQUE.md#6-a-uniform-asymptotic-consequence) uniformly over all parents, with error at most √7/(2√Q). An independent [count of 1,007,951 lattice sites](results/density.txt) checked the new boundary estimates on 1,006 factors. A separate argument gives a perfect matching avoiding all opposite pairs when gcd(a,b) = 1 and Q ≥ 13.

A [second implementation](scripts/check_oblique.py) built [108 children](results/check_oblique.txt) on three stored parents. It checked the selected faces and residual pairings, plus matching inheritance and the spoke adjustment. The checks share the templates. The three small excluded pairs, the general conjecture, external review and [priority](SOURCES.md) remain open.

### 2026-12-28 UTC · A matching count for three constructions

For a matching of an N-vertex parent, let o count hexagons with two opposite edges in the matching. Put D = N/2 − 6 − o. The [run argument](RUNS.md) gives D midpoint hexagons for straight frequency two, at least N/2 + ⌈D/2⌉ hexagons for (2,1) and at least N + D for (3,1). A parent Clar cover of size c also ensures a choice with D ≥ 3c−6. [All three constructions meet the target](RUNS.md#three-more-constructions-after-any-large-chiral-grid) when the parent comes from any (k,1) construction with k ≥ 4. [A corner coloring](RUNS.md) gives the same conclusion after a (3,1) step and guarantees o = 0 on the (3,1), (6,1) and (9,1) outputs themselves.

The [search](scripts/no_opposites.cpp) found a matching with o = 0 on [all 1,456,598 generated parents through order 100](results/no_opposites.txt), sufficient for both chiral children at every tested order and for straight frequency two from parent order 40. A [separate child check](results/check_runs.txt) through parent order 54 also tested 1,756 matchings with o > 0. The general existence of matchings with o = 0 and the priority of these results remain open here.

### 2026-12-28 · Chiral triangular grids

For every parent fullerene on N vertices, the [(k,1) construction](CHIRAL.md) gives C ≥ v/10 at v = (k²+k+1)N for every k ≥ 4. For k = 5 and 6 the resulting guarantees are 4N and 5N. The [local checker](scripts/chiral.py) exhausts the bounded cases of the proof and [tests through k = 64](results/chiral.txt).

For k = 2 and 3 the same work gives a sufficient condition on a parent perfect matching. One 28-vertex parent misses that condition for all 75 matchings. A separate enumeration on that parent recovered the same histogram of matching scores. Both children still meet the target. The [child checker](scripts/chiral_graphs.py) confirmed explicit covers for [both parameters on 1,829 generated parents](results/chiral_graphs.txt) through N = 54, reaching child order 702 in these families. The universal claim for these two parameters and priority remain open here.

### 2026-12-28 · Two face covers and triangular refinements

A [hand construction](RINGS.md) now proves the frequency-two result for a family of capped tubes and gives an exact four for the dodecahedral refinement. The [checker](scripts/rings.py) verified all child vertices and edges used by the covers in [100 cases](results/rings.txt) through 4,040 vertices.

For any fullerene, the [two-cover identity](FACE_COVERS.md) expresses the Clar number as the total number of faces minus the smallest combined size of two disjoint sets of faces that each meet every vertex. The same argument gives a sufficient bound using one cover and the pentagon path cost. We have no general estimate meeting the requested threshold.

For every parent fullerene, [subdividing each dual triangle into k² equal triangles](REFINEMENTS.md) and dualizing gives C ≥ v/10 for all k ≥ 3. The proof includes explicit templates at k = 5 and 11. The [local checks](results/refinement_tiles.txt) verify both choices at five and test the other templates and formulas for frequencies outside multiples of three through 64.

At [frequency two](REFINE_TWO.md) a parity argument bounds the number of selected midpoint hexagons. It gives the upper bound four for the icosahedral C₈₀, attained by the construction. The [parent search](results/refine_two.txt) also found and checked covers meeting the target for all 131,198 generated parent records from 24 through 80 vertices. The child orders span 96–320 within this family. The general census still ends at 130. These are internal checks and priority remains unverified.

### 2026-12-27 · Pentagon paths and a proof for the whole flip family

The [family proof](ALL_FLIPS.md) removes the 90-vertex restriction under the original flip hypotheses. It also gives two infinite sequences of examples at orders 58 + 30r and 56 + 30r for positive integers r. A [construction check](results/cap_contractions.csv) followed the certificates through 30 maps.

For a given perfect matching, the [pairing proof](PENTAGON_PATHS.md) proposes a way to compute the minimum number of alternating hexagons to discard so the rest can be split into two conflict-free classes. The larger class gives a Clar cover. In [576 tests](results/pentagon_paths.csv) direct search for an odd cycle transversal agreed with the weighted path cost. Choosing a good enough matching remains open in general. The earlier census of 23,643,972 covers through order 130 is unchanged.

See the [updated literature search](SOURCES.md) and [evidence record](../records/README.md). These are internal results awaiting external review.

### 2026-12-27 · More covers and a stronger bound from planar independent sets

The [extended census](WIDE.md) verified 6,694,873 additional covers across two new orders. The originals ran with separate search and verification code. The packaged replay files were reconstructed from the commands and outputs after the workspace disconnected and need a fresh rerun. The [matching argument](FRIES.md) gives C ≥ ⌈3F/8⌉ in terms of the Fries number and reaches the numerical target from 90 vertices for the specified modified leapfrogs. All [189 flip choices](results/independent_sets.csv) passed a separate check. Whether related work already implies these results remains under review.

### 2026-12-27 · Separate verifier, two generators and a structural result

All **16,949,099** generated records at even orders 82–126 passed a [standalone witness checker](COVERS.md). This adds 11,179,359 records at orders 116–126. The [log](results/covers.txt) gives the graph count and graph and certificate digests at every order. A check on the second C₁₁₄ stream also passed and four corrupted inputs were rejected.

We compared [two complete C₁₁₄ enumerations](CENSUS114.md). Their 1,008,444 distinct maps agreed byte for byte after canonicalization. This addresses the single-generator concern at that order. Other orders depend on buckygen, and shared omissions have not been excluded.

A [new proof draft](FLIPS.md) constructs a lower bound for leapfrogs modified by selected diagonal flips between distinct pentagons. It implies the target throughout that family at **180 vertices and above**. A [separate implementation](scripts/flip.py) checked [18 examples](results/flip.txt). The class does not cover arbitrary fullerenes. The general question beyond the known small exceptions, the original statement's qualifications and novelty remain open.

### 2026-12-27 — Independent Clar search through 114 vertices

**Every one of the 1,008,444 generated C₁₁₄ isomers admits ten disjoint resonant hexagons.** This extends the [repository sweep](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/STATUS.md) by one even order. A fresh search also reproduced the threshold result on all 4,761,296 records at even orders 82 through 112. Together these are 5,769,740 positive checks for C ≥ ⌈(v−20)/10⌉.

The [new C++ search](scripts/clar_sweep.cpp) reads cyclic adjacency lists, walks directed edges to reconstruct faces and checks the expected face counts. It covers each vertex exactly once using either a facial hexagon or a matching edge. A low-degree uncovered vertex is selected first. The search tries all remaining hexagons through it and all available incident edges. Once the threshold is met, any extra hexagon can be replaced by three alternating edges. Short deterministic restarts accelerate difficult cases, followed if needed by unrestricted search.

A separate check inside the solver validates the disjoint faces, residual matching and full vertex coverage for each witness before discarding it. [Results by order](results/clar_sweep.txt) include the maximum number of search calls for one isomer. The search implementation is independent of the earlier blossom-based code. Both depend on the same generator, and completeness relies on that generator. Each total matched the [buckygen guide](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/work/buckygen/buckygen-1.1/buckygen-guide.txt#L376-L392). No maximum Clar numbers, universal proof or priority claim follow from these checks.

To reproduce, run the [driver](scripts/clar_sweep.sh) from this problem folder under Bash with GNU tools, curl, GCC and G++ (tested with 14.2.0). It verifies and compiles the pinned source files. A local source directory can be supplied as the first argument.

```bash
set -eo pipefail
bash scripts/clar_sweep.sh | diff -u results/clar_sweep.txt -
```

The next independent check would regenerate C₁₁₄ with a second enumerator. C₁₁₆ is the next untested even order in this sweep.

#### Separate check of the eight smaller exceptions

A [Python enumerator](scripts/clar_polynomial.py) rebuilt faces from the archived rotation systems and counted all ways to cover the vertices by hexagons and edges. Each tuple in the [output](results/clar_polynomial.txt) counts covers by number of hexagons, starting at zero, distinguishing different residual perfect matchings. The final nonzero degree agreed with all eight archived Clar numbers. C₈₀ (80:31924) has 43,200 covers with four hexagons and none with five or more. This checks the graphs, not the exact wording or priority of the original conjecture.

```bash
python3 scripts/clar_polynomial.py ../../publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/work/results/counterexample_certificates.json
```

### 2026-12-27 · Initial review

[PS-L077](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/STATUS.md) reports eight counterexamples to the quoted bound C ≥ (v−20)/10. For icosahedral C₈₀ the reported value is 4 versus 6 required. Earlier tables already contain conflicting minima. [Statement audit](https://github.com/JaredVogler2/Agentic_maths/blob/9887b614dba0f40113fe9388e6f397be1b55b91a/publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/literature/CWY_STATEMENT_RECHECK_2026-10-05.md) · [Original article](https://doi.org/10.1016/j.disopt.2014.05.002). The original conjecture's exact qualifications still need checking. The similarly titled [Clar chains counterexample](https://scispace.com/papers/clar-chains-and-a-counterexample-nyqzzx9bow?utm_source=chatgpt&utm_medium=tool) concerns a different question.
