# A second proof of the finite cases by partial splits

[Progress log](README.md#progress-log) · [Checker](scripts/closure.cpp) · [Output](results/closure.txt) · [Lower bound](LOWER.md)

**27 December 2026.** Both earlier uniqueness checkers searched by leaf insertion and shared a test for convexity on binary trees. This verification uses only separation of two disjoint connected subtrees and compatibility of two edges. It takes the same generated witnesses as input. Both arguments use the same definition of a character.

## The implication used by the checker

A partial split A | B consists of two nonempty disjoint sets of taxa. It asserts that some edge separates all of A from all of B. In any compatible tree, the spans of two states of a single character are disjoint. There is a separating edge on the path joining their spans, so every such state pair supplies a partial split.

Take two partial splits A | B and C | D. Fix any witnessing edge for each in a hypothetical compatible tree. Orient their full sides to include the indicated sets. **If A meets C, B meets C and B meets D, then all of D must be on the B side of the first edge.** Otherwise all four intersections of the two full splits are nonempty. That is impossible because after deleting one edge the other is entirely in one of the two components. If they are the same edge the conclusion about four intersections still holds. We may replace B by B ∪ D, retaining the same witness. All orientations of this implication are valid. This proof also works for unresolved competitors.

Start each internal edge's partial split with the two states abutting it after cutting all edges of its color. Repeatedly apply the implication until no set changes. Compare the resulting two sides to the full descendant set and its complement in the input tree. The checker accepts only if both sides agree exactly at **every** internal edge. The known source tree satisfies all characters by the matching construction. Every competitor would now display all n−3 internal splits of that tree. This is the maximum possible. Rooting at a fixed taxon makes the sides away from that taxon into a nested family of clusters, whose immediate inclusions reconstruct the tree uniquely.

Adjacent state pairs sufficed on 11,542,982 of the 11,542,983 shapes. For row 37,841 of the 23-leaf file, closure using only these pairs stopped early. Adding all pairs from each character forced all 20 target splits. Neither the tree nor the coloring changed. A stalled propagation is inconclusive.

## Checking coverage independently

The parser validates a unique canonical encoding by sorting children by leaf count and then text. It requires the strict centroid or equal-half edge described in [the original argument](ARGUMENT.md). At a centered edge, its two halves must also be sorted. Equal codes are rejected. The automorphism group order is the product of factorials for groups of identical children, also counting a possible central swap. This follows recursively since any automorphism preserves the center, permutes identical branches and acts independently inside each one.

Each unlabelled tree contributes n! divided by that order to the count of distinct labelled trees. The checker sums these counts and requires equality to (2n−5)!! at every size. The latter count follows by adjoining label k on one of 2k−5 edges of a tree with k−1 taxa, starting at the unique three-taxon tree. Distinct canonical shapes represent disjoint orbits, so equality proves coverage. All counts through 28 fit in unsigned 128-bit integers. Even 6,408,674 times 28! is below 2¹²⁸.

## Reproduce

Use the witness files from [the generator instructions](ARGUMENT.md#reproduce) with the same temporary directory variable. All ten file digests matched the earlier run. The closure verifier has no dependency on either insertion implementation.

```bash
set -eu
(cd "$d" && sha256sum trees{19..28}.txt) > "$d/hashes"
diff -u results/census.sha256 "$d/hashes"
g++ -O3 -std=c++17 scripts/closure.cpp -o "$d/closure"
for n in {19..28}
do
  "$d/closure" "$n" "$d/trees$n.txt"
done > "$d/closure.txt"
diff -u results/closure.txt "$d/closure.txt"
python3 scripts/snowflake.py > "$d/snowflake.txt"
diff -u results/snowflake.txt "$d/snowflake.txt"
```

## Review of the structural part

For the [six-color construction](SIX.md) we checked two possible failure points. A marked edge has at most one nonbare endpoint. An unmarked edge has two, each with at most one other incident internal edge. When recoloring is necessary, the underfull forbidden color meets at most seven already colored unmarked edges because at least one incidence is spent on the edge being filled. The eight candidate edges therefore suffice. The direction chosen at a nonbare vertex is made after recoloring, so a changed unmarked color does not invalidate an earlier choice. Consistency of the directed choices is essential to the quartet reconstruction.

For the [lifting argument](ARGUMENT.md#3-nine-or-more-cherries-from-29-leaves-onward), the retained leaves must have distinct parents. Each such parent lies on an R-to-R path. Thus the forced attachment of its mate survives even in an unresolved competitor. Since the five pendant branches are disjoint, there is no room for additional leaves in any of them. No flaw was found in these steps. This is an internal audit and the proof draft still needs external review.
