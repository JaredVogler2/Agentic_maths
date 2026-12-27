# Fullerene Clar numbers

[All problems](../README.md) · [Progress log](#progress-log) · [Sources](SOURCES.md) · [Parent project PS-L077](../../publication_scout/opportunities/PS-L077_fullerene-clar-lower-bound/README.md)

**Chemical graph theory** · Research draft and internal checks · 27 December 2026

## Research question

Does the proposed lower bound on disjoint resonant hexagons hold beyond the known small exceptions? Identifying an exact range would clarify which carbon-cage structures the bound describes.

**Current result.** All specified modified leapfrogs meet the target. A weighted pairing computes the exact bipartization cost for a fixed matching.

## Next test

Seek a matching with enough alternating faces after the weighted pairing loss on arbitrary fullerenes. Compare the pairing rule with classical planar cut algorithms. Independent generator checks at 128 and 130 and a test at 132 remain pending.

## Progress log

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
