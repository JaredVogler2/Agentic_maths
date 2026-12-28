# How many trees realize the partitions?

**28 December 2026 UTC.** The checker found exactly one tree in each of 1,926 shape and character-count trials, in both 18-leaf examples and in one 22-leaf test of the odd reduction. The counting recursion uses only the partitions. It has no access to the source topology, recovery steps or a parsimony score.

## Edge criterion

A state straddles an edge if it has leaves on both sides. This is equivalent to the edge belonging to its spanning subtree. For each character at most one state may straddle each edge of a convex realization. This condition also suffices on a binary tree. Different states have disjoint leaf sets. If their spans meet at an internal vertex, each uses at least two of the three incident edges, so the spans share an edge. Sufficiency here depends on binarity.

## Count

Anchor at leaf n. Its neighbor roots a binary tree on the other labels. For each nonempty subset A of those labels, test the edge from A to its complement in the **full** leaf set, including n. A failed test for any character gives F(A) = 0. Otherwise set F(A) = 1 for singletons and use

    F(A) = sum F(B) F(A ∖ B),    ∅ ≠ B ⊆ A ∖ {min A}.

Each term attaches two admissible trees to a new root. The child without the least label uniquely selects B. Thus each rooted binary tree is counted once. Restoring n is a bijection, so the top count gives the number of labelled binary realizations. Counts use arbitrary-precision integers. A separate traversal checks the source. If an unresolved phylogenetic tree were convex, one could refine a vertex of degree at least four in multiple ways. Refinement preserves convexity since at most one state per character uses the vertex. This would give several binary realizations.

## Coverage and sensitivity

Subdivide every possible edge to insert a new leaf, starting with the three-leaf star. Every shape arises this way since deleting a leaf and suppressing its neighbor reverses the step. The least sorted recursive tree encoding over all vertex roots removes duplicates. For n = 7 through 14 the numbers of free shapes are 2, 4, 6, 11, 18, 37, 66 and 135. Test one labelling and edge order per shape with every m from 4 through n−3. Check the load multiset and distinctness of the characters. Two such trials use a cherry reduction. In the separate 22-leaf example all leaves occur in cherries, with m = 5, q = 3 and remainder 4. The reduction leaves 16 internal edges, four per retained color.

| Figure 2 system | Full count | Counts after deleting one character at a time in file order |
|---|---:|---|
| Four characters, cap five | 1 | 189, 1197, 729, 243 |
| Five characters, cap four | 1 | 63, 189, 27, 333, 27 |

With no characters the program recovers (2n−5)!! on 3 through 12 leaves. A single quartet gives one tree and two incompatible quartets give zero. These controls check for false uniqueness. The finite tests cannot establish the theorem for all trees or every construction choice.

Run from the problem directory or the extracted supplement with Node.js 24.22.3 and Bash.

```bash
set -eo pipefail
node scripts/clade_count.cjs | diff -u results/clade_count.txt -
```
