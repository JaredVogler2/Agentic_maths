# An independent count of the seven-state base cases

[Problem](README.md) · [Counting program](scripts/seven_counts.py) · [All counts](results/seven_counts.txt)

**27 December 2026.** The proposed induction uses **7,425,012** shapes. This calculation uses tree dissymmetry and exact integer arithmetic. It needs no centroid, witness file or character assignment.

## What is counted

Delete the labelled leaves of an unrooted binary tree on n taxa. The remaining tree H has n−2 vertices of degree at most three. Conversely, attach 3−deg(v) leaves at each vertex v of H. This gives a bijection on unlabelled shapes. Call a degree-one vertex of H a terminal. Each terminal is a cherry parent in the original tree.

Let t(v) count terminal neighbors of v in H. For c cherries and p pairs of cherry parents sharing a neighbor, define the score

    s = c − p = number of terminals − ∑ᵥ binom(t(v), 2).

At the sizes of interest no vertex has three terminal neighbors, since that would exhaust a four-vertex H. The close pairs therefore form a matching. Selecting one parent per pair and every unpaired parent gives exactly s mutually separated cherry parents, the maximum possible. For n ≥ 28, a score of at least six permits the six-cherry lift from n−6 ≥ 22. At 22–27 leaves the base requires all scores.

## Rooted branches

Cut an edge of H. The endpoint in a chosen half is its root. Count the missing edge when computing the root's degree. Its missing neighbor contributes nothing yet to t at the root. Group branches by size a, partial score u and number k of terminal children at the root. The single-vertex branch has key (1, 1, 0). Larger branches have one or two unordered children. The root is then nonterminal, so no child's boundary score needs correction. For k single-vertex children and child scores uᵢ, the new score is ∑uᵢ − binom(k, 2).

For each choice of unordered child keys, a key representing w distinct shapes and repeated r times contributes binom(w+r−1, r) choices. Multiply over the keys. Shape sizes strictly decrease, making the recurrence well-founded.

## Recovering the unrooted counts

For every score separately compute the following three counts at order n−2.

- **Vertex root V.** Attach one, two or three branches to a new vertex. Sum the child scores and subtract binom(k, 2) for the k single-vertex branches. If there is only one branch, the new vertex is itself terminal. Add one and subtract the number of terminal children at the sole branch root, since each of them forms a new pair with the new vertex.
- **Edge root E.** Join two unordered branches. Sum their scores. If either branch is a singleton, subtract the number of terminal children at the opposite root. Apply the correction in both directions.
- **Directed edge root D.** Use the same correction, with ordered branches. An unordered pair contributes twice unless the two actual rooted shapes coincide. For two copies of a key with w shapes, exactly w unordered pairs are identical-shape pairs.

The answer is V + E − D. To see this, subdivide every edge once. The subdivided tree has one canonical central vertex, either an original vertex or an edge midpoint. Every other vertex corresponds to its first edge toward the center. Those edges are exactly incidences of an original vertex with an original edge, equivalent to directed edges of H. This correspondence respects isomorphisms and preserves s because it only changes the distinguished root. The central vertex accounts for one copy of each unrooted shape.

## Check and scope

Run from this problem directory with Python 3.10 or later and assertions enabled.

```bash
set -eo pipefail
python3 scripts/seven_counts.py | diff -u results/seven_counts.txt -
```

For internal orders 2–12 the program separately grows every subcubic tree by appending a terminal wherever degree permits. Removing any terminal reverses a step. It deduplicates by the least sorted-parentheses encoding over all roots and computes the score directly from adjacency. Every score bin agrees with the recurrence.

At orders 22–33 **in taxa**, the output gives the expected census size for each required class. Matching the number of distinct canonical encodings proves coverage only if each encoding is separately checked for correct order and score. The character witnesses and the structural induction require their own checks.
