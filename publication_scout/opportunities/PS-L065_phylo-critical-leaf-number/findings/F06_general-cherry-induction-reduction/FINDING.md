# F06 — General cherry-packing and (r−1)-leaf induction reduction

Opportunity: PS-L065 · Date: 2026-10-03 · Label: `PROOF_DRAFT` · Track: P · Novelty: **UNVERIFIED**

## Result

A direct generalization of the Long–Wang r=5 induction isolates the genuine remaining difficulty for r=6.

### Lemma A — cherry packing

Let T be a binary phylogenetic tree with at least seven leaves and c cherries. Call two cherries *close* when their
attachment vertices are joined by fewer than three interior edges. The graph whose vertices are the cherries and whose
edges are close pairs is a matching. Consequently T contains at least `ceil(c/2)` cherries that are pairwise separated
by at least three interior edges.

In particular, if c >= 2r−3, T contains r−1 such cherries.

### Lemma B — generic induction step

Fix r >= 3 and use Li–Long's convention that an r-state character uses **at most** r states. Let d=r−1. Suppose T has n
leaves and contains d cherries pairwise separated by at least three interior edges. If every binary phylogenetic tree
with n−d leaves attains the Semple–Steel lower bound, then T also attains it.

Delete one leaf from each selected cherry and suppress the resulting degree-two vertices, obtaining T'. Lift a
minimum defining collection for T' using a T'-representable edge set (Long–Wang Lemma 3 / Bordewich–Semple). Add one
character whose first d states are the d restored cherry pairs and whose last state is the remaining leaves. Long–Wang
Lemma 2 infers the d deleted cherry-stem splits because the chosen cherries are pairwise separated by at least three
interior edges; the lifted collection already infers all represented splits. Hence the combined collection infers every
nontrivial split and defines T by the split criterion.

The character count is exact:
[
leftlceilrac{n-d-3}{d}ightceil+1
=leftlceilrac{n-3}{d}ightceil.
]

### r = 6 consequence

For r=6, any tree with at least **nine cherries** has five pairwise three-interior-edge-separated cherries and therefore
reduces from n to n−5. Thus a proof of n_6=19 can be decomposed into:

1. the finite residue-class base window n=19,20,21,22,23; and
2. a construction for the exceptional infinite class having **at most eight cherries**.

The repository already has exhaustive positive certificates for n=19,20,21. Therefore n=22 and n=23 plus the
at-most-eight-cherry structural class are now the precise remaining mathematical bottlenecks for this induction route.

## Proof of Lemma A

Represent each cherry by its degree-three attachment vertex. Such a vertex has two pendant leaf edges and exactly one
interior neighbour.

For a tree with more than six leaves, two distinct cherry attachment vertices cannot be adjacent: if they were, their
two pendant pairs plus their mutual interior edge would exhaust both degree-three vertices and the whole tree would have
four leaves.

If two cherries are separated by exactly two interior edges, their attachment vertices have a common interior
neighbour v. A fixed cherry cannot have two different close partners: if its interior neighbour v were also adjacent to
two other cherry attachment vertices, all three edges incident with v would terminate at cherry vertices, so the whole
tree would have exactly six leaves. Hence every cherry has at most one close partner. The close-pair graph is therefore
a matching.

Choosing one endpoint from each matching edge together with every isolated vertex gives an independent set of size at
least ceil(c/2), i.e. that many pairwise three-interior-edge-separated cherries.

## Verification performed in this run

A separate small enumerator (not using PS-L065's `phylo.py`) generated every unlabelled binary tree shape for
n=7,...,18 and checked the close-pair graph. Across the complete census through n=18:

- maximum close-pair degree was 1 for every shape;
- the lower bound alpha >= ceil(c/2) held for every shape;
- at n=18, six shapes have nine cherries, and all six contain five pairwise separated cherries.

See `work/check_cherry_packing.py` and `work/check_cherry_packing.out`.

## Prior-art status

Same-day targeted searches for the formula `2r-3 cherries`, its spacing formulation, and a general r-state induction
did not locate this general statement. That is **not** a sufficient novelty audit. Long–Wang (arXiv:2508.15533,
Sec. 5.4–5.5) explicitly prove the r=5 instance: at least seven cherries force four suitably separated cherries, then
delete four leaves and add one 5-state character. Bordewich–Semple (2015) supplies the lemmas used by their induction.
The generalized statement must therefore remain `PROOF_DRAFT` until the 2015 full text and forward citations are
checked specifically for this reduction.
