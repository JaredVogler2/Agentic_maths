# Six states from 19 leaves onward

[Problem and progress](README.md) · [Local construction](SIX.md) · [Quartet reconstruction](SEPARATED.md#3-reconstruct-by-adjoining-one-vertex-at-a-time) · [Sources](SOURCES.md)

**Computer-assisted proof draft · 27 December 2026.** The proposed upper bound covers every size. It depends on a finite computation and a structural induction. The code, reasoning and literature status still need independent expert review.

## Claim and scope

Let T be an unrooted binary tree with n ≥ 19 labelled leaves. Write m(n) = ⌈(n−3)/5⌉. The proposed claim is that m(n) characters with at most six states each suffice to define T. Each character is a partition of the taxa. It is convex on a tree if the minimal connected subtrees spanning its separate states are pairwise vertex-disjoint. A collection defines T if the only phylogenetic tree on those taxa where every character is convex is T, up to an isomorphism fixing the labels. Internal vertices have degree at least three.

The [project source audit](../../publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/STATUS.md) attributes the lower bound n₆ ≥ 19 and Conjecture 7.1 to [Li and Long](https://arxiv.org/abs/2606.06905). With that lower bound, the claim would yield n₆ = 19. The [18-leaf obstruction](LOWER.md) now rederives the lower bound. The [partial split audit](CLOSURE.md) verifies the finite cases by a different argument, and a [shorter proof route](FIVE.md) treats 24–28 by structural cases. Use either the full finite check below or the shorter route followed by sections 2 and 3. Neither establishes priority or the general conjecture.

## 1. Finite cases from 19 through 28

The [generator](scripts/census.cpp) found a certificate for each shape. The [second verifier](scripts/second.cpp) read the generated files, checked the color quota and properness, rejected isomorphic duplicates and found exactly one labelled binary realization for each character set. Its [log](results/verified_window.txt) and the [generator log](results/census.txt) agree with [two independent counts](results/dissymmetry.txt).

| Leaves | Shapes verified | Characters per shape |
|---:|---:|---:|
| 19 | 5,098 | 4 |
| 20 | 11,020 | 4 |
| 21 | 23,846 | 4 |
| 22 | 52,233 | 4 |
| 23 | 114,796 | 4 |
| 24 | 254,371 | 5 |
| 25 | 565,734 | 5 |
| 26 | 1,265,579 | 5 |
| 27 | 2,841,632 | 5 |
| 28 | 6,408,674 | 5 |
| **Total** | **11,542,983** | |

**Coverage.** A branch is a single leaf or an unordered pair of branches. A leaf-weighted centroid is either a unique internal vertex whose three branches each contain strictly fewer than half the leaves, or a unique edge splitting the leaves equally. To see this, move toward a branch containing more than half while one exists. A move cannot reverse. At a stopping vertex, an exact half gives the center edge. Moving away from that vertex or edge strictly decreases the forward leaf count. Unordered triples in the first case and unordered pairs of halves in the second therefore suffice. [Count by cherries](scripts/count_window.py) uses multiset coefficients. The verifier independently strips outer vertex layers to find the ordinary graph center and sorts recursive child encodings there. These canonical codes are distinct at every size. Transporting a certificate by a permutation of labels covers every labelling of a shape.

**Counting cross-check.** [Dissymmetry check](scripts/dissymmetry.py) uses no leaf centroid. Write B for the branch generating function, with x marking leaves. Then B = x + (B² + B(x²))/2. A tree rooted at a vertex contributes xB for a leaf root or (B³ + 3B·B(x²) + 2B(x³))/6 for a degree-three root by averaging over the six branch permutations. Rooting at an edge gives B−x and rooting at a directed edge gives B². The unrooted count is vertex-rooted plus edge-rooted minus directed-edge-rooted. Indeed, in the incidence tree of vertices and edge midpoints, its center is a canonical vertex or midpoint. Each other vertex or midpoint corresponds to its first incidence toward the center. Incidences correspond to edges with a chosen endpoint. This bijection commutes with relabelling.

**Verification.** A line contains a shape and a color string. Dots are leaves. Parentheses group child branches. A vertical bar joins equal halves, attaching the right root as a third child of the left root. Each digit colors the incoming edge of the next nonroot internal vertex in preorder. The coloring is proper and no color occurs more than five times. Deleting each color in turn gives the components of a character. Every internal vertex retains degree at least two, so every component contains taxa. For any edge cut, the two remaining directions at either endpoint both reach taxa of its component. Hence each endpoint lies in its state's span and contracting the edge makes two state spans intersect.

Starting from three leaves, insert the next leaf by subdividing each possible edge. Every labelled binary tree has a unique predecessor on deleting the last leaf and suppressing its parent. A nonconvex restriction cannot extend to a convex tree. On a binary tree two distinct state spans meet exactly when some edge splits both states. Indeed, at a shared internal vertex each span must use at least two of three directions, so they share an edge. Conversely, an edge crossed by both is in both spans.

The [first checker](scripts/insert.cpp) propagates state sets on the two sides of every edge. The second computes them from leaf subsets. For insertion on an edge itself both resulting splits must pass. For every other edge only the side receiving the new taxon changes. The new pendant split is always admissible. Counts stop at two, which distinguishes uniqueness from ambiguity. The source tree is compatible by construction. Any compatible nonbinary tree can be refined to a compatible binary tree because resolving vertices preserves disjointness. It would therefore be a contraction of the source tree, impossible by the endpoint argument. The two implementations share this mathematical criterion, so agreement cannot exclude a shared conceptual error.

## 2. Eight or fewer cherries from 29 leaves onward

A cherry is a pair of leaves with a common neighbor. For n ≥ 29 we have m(n) ≥ 6. With at most eight cherries, at most six internal vertices have no taxon neighbor. [The six-color lemma](SIX.md) colors edges around the connected groups of those vertices, extends to m(n) colors with at most five edges per color, and chooses a consistent representative taxon in every direction. Every internal edge then forces a quartet, a particular split of four representative leaves. The [reconstruction argument](SEPARATED.md#3-reconstruct-by-adjoining-one-vertex-at-a-time) proves that these quartets define the whole tree. [Nine checked templates](results/six.txt) suffice for groups of size three through six. Smaller groups have direct constructions.

## 3. Nine or more cherries from 29 leaves onward

This specializes the [earlier separated-cherry reduction](../../publication_scout/opportunities/PS-L065_phylo-critical-leaf-number/findings/F06_general-cherry-induction-reduction/FINDING.md). We give the lifting step explicitly to specify the distance and convexity assumptions.

**Select five pairs.** In the tree of internal vertices, the cherry parents have degree one. Two such parents cannot be adjacent at these sizes. They are at distance two precisely if they have the same neighbor. A neighbor with three such parents would exhaust the tree and give just six taxa. Thus the pairs of parents at distance two form a matching. Choosing one from each matched pair and including the unmatched parents gives at least ⌈9/2⌉ = 5 mutually separated parents. Keep five of them, at pairwise distance at least three.

**Remove one leaf per pair.** Write the chosen cherries as {aᵢ,bᵢ}. Delete the bᵢ and suppress their old parents. This gives T′ with n−5 leaves. The five aᵢ now have distinct parents vᵢ by the separation condition. Let R contain all other taxa of T′. Each of the two directions at vᵢ away from aᵢ contains a taxon of R. Otherwise that branch would either be a single aⱼ at the same parent, or a rooted binary subtree entirely of selected leaves containing a deepest sibling pair. Both contradict distinctness. In particular each vᵢ belongs to the span of R.

**Lift the characters.** Assume by strong induction that T′ is defined by m(n−5) characters. In each character give bᵢ the state of aᵢ. Add a single character with states R and the five pairs {aᵢ,bᵢ}. The inherited characters remain convex on expanding each leaf into its cherry. The new pair spans are disjoint and the R span stays outside the cherry branches. There are m(n−5)+1 = m(n) characters.

**Force the placements.** In any compatible phylogenetic tree U, restrict to the taxa of T′. Restriction preserves convexity, so the minimal subtree on these taxa, after suppressing degree-two vertices, is T′. Its actual branch points vᵢ lie in the span of R inside U. The path joining aᵢ to bᵢ must avoid this span. Thus bᵢ must be in the component of U−vᵢ toward aᵢ. These five pendant branches are disjoint, since they correspond to distinct pendant edges of the restricted tree. No other retained leaf is in that component, and each other bⱼ is forced into its own branch. Each branch therefore has precisely two leaves and must be a cherry because internal vertices have degree at least three. There are no other added taxa. After deleting these five mates and suppressing their parents we recover T′, so U equals T, including when unresolved competitors are allowed.

## 4. Conclusion and audit

The two structural cases exhaust every n ≥ 29. The induction only calls a smaller tree at n−5 ≥ 24. Section 1 covers all sizes needed to start and the separate sizes 19 through 23. Subject to verification, this gives the proposed upper bound. The main review priorities are the search pruning and completeness, the local path conditions in the six-color proof, and agreement with the exact source definitions and lower bound.

## Reproduce

Run from this problem folder using Python 3.12, GCC 14 and Bash with assertions enabled. Allow several GB of RAM and about 1.2 GB of temporary witness files. Each leaf count can be rerun separately. The [digests](results/census.sha256) refer to the exact generated text. No network access is needed.

```bash
set -eu
d=$(mktemp -d)
export OMP_NUM_THREADS=4
g++ -O3 -std=c++17 scripts/census.cpp -o "$d/census"
g++ -O3 -std=c++20 -fopenmp scripts/second.cpp -o "$d/second"
for n in {19..28}
do
  "$d/census" "$n" > "$d/trees$n.txt" 2>> "$d/census.txt"
  "$d/second" "$n" "$d/trees$n.txt" >> "$d/verified_window.txt"
done
(cd "$d" && sha256sum trees{19..28}.txt) > "$d/census.sha256"
python3 scripts/count_window.py > "$d/count_window.txt"
python3 scripts/six.py > "$d/six.txt"
for f in census.txt verified_window.txt census.sha256 count_window.txt six.txt
do
  diff -u "results/$f" "$d/$f"
done
python3 scripts/dissymmetry.py > "$d/dissymmetry.txt"
diff -u results/dissymmetry.txt "$d/dissymmetry.txt"
```

The final Python check reads the committed logs after the preceding comparisons establish that the new logs agree.
