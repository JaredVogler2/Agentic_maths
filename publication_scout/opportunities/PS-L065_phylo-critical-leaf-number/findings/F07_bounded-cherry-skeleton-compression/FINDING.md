# F07 — Trees with at most eight cherries reduce to 12 symbolic skeleton topologies

Opportunity: PS-L065 · Date: 2026-10-03 · Label: `PROOF_DRAFT` · Track: P · Novelty: not claimed

## Structural reduction

Let T be a binary phylogenetic tree with n>=4 leaves and c cherries. Delete all taxon leaves. The remaining internal
tree S has vertices of degree 1, 2 or 3. Its degree-1 vertices are exactly the c cherry attachment vertices. Suppress
every degree-2 vertex of S. The result R is a reduced tree whose vertices have degree 1 or 3, with exactly c leaves,
c-2 degree-3 vertices and 2c-3 edges.

Each edge e of R corresponds to a path of positive integer length l_e in S. Conversely, R together with these lengths
reconstructs the unlabelled binary phylogenetic tree shape: expand each edge e into a path of length l_e; attach two
taxon leaves to each degree-1 vertex of R; attach one taxon leaf to every inserted degree-2 path vertex.

Therefore

    n = 2c + sum_e (l_e - 1),    |E(R)| = 2c - 3.

For c<=8 there are only 12 reduced unlabelled topology types in total:

| c | reduced topologies |
|---:|---:|
| 2 | 1 |
| 3 | 1 |
| 4 | 1 |
| 5 | 1 |
| 6 | 2 |
| 7 | 2 |
| 8 | 4 |

So the infinite exceptional family left by F06 (r=6 trees with <=8 cherries) is not an uncontrolled tree family.
It is a union of 12 fixed branch topologies, each carrying at most 13 positive-integer edge-length parameters subject
to one linear sum constraint.

This is a mechanism reduction for the n_6=19 attack, not asserted as a novel theorem; homeomorphic suppression of
degree-2 vertices is standard graph structure.

## Independent computational regression

`work/check_reduced_skeletons.py` independently generated all 4,642 unlabelled binary tree shapes with n=4..18,
without importing PS-L065's search library. For every shape it:

1. stripped taxon leaves;
2. suppressed degree-2 vertices;
3. checked that R has c degree-1 and c-2 degree-3 vertices;
4. checked |E(R)|=2c-3;
5. checked n=2c+sum(l_e-1);
6. counted the reduced topology types for each c.

All checks passed. Output: `work/check_reduced_skeletons.out`.

## Consequence for the next proof attack

For r=6, attack the <=8-cherry case topology-by-topology in the reduced skeleton rather than by n-leaf enumeration.
The target is a symbolic rule that groups interior edges into at-most-five-edge characters satisfying the
Bordewich-Semple inference conditions for every positive length vector. A failure should produce a finite list of
parameter inequalities / exceptional length vectors, which can then be closed by exact finite computation.
