# r=6 induction reduction: from all trees to the <=8-cherry exceptional class

**Status:** proof draft, AI-generated, not expert reviewed.  
**Date:** 2026-10-03.  
**Source route:** Long–Wang arXiv:2508.15533 Sec. 3.3 and 5.4–5.5; Li–Long arXiv:2606.06905 Conjecture 7.1.

## 1. Purpose

The current computational plan treated n=19..23 as base cases but did not yet isolate exactly what must replace
Long–Wang's r=5 “Y-like” argument. This note gives that reduction.

For r=6, once n=19..23 are established, every n>=24 tree with at least nine cherries follows by a five-leaf deletion
induction. Therefore only trees with at most eight cherries need a new direct construction.

## 2. Cherry-packing lemma

Let p(C) denote the common attachment vertex of a cherry C. Say cherries C,D are 3-separated if the path between
p(C),p(D) contains at least three interior edges.

**Lemma.** If T has n>=7 leaves and c cherries, T contains at least ceil(c/2) pairwise 3-separated cherries.

**Proof.** Build H on the cherries, joining C,D when they are not 3-separated. For n>=7, a close pair must have
attachment-vertex distance exactly two: distance one would make the tree the four-leaf double-cherry. If a cherry C had
two close partners D,E, then the unique interior neighbour of p(C) would be adjacent to p(C),p(D),p(E); these exhaust its
degree three, and each of p(C),p(D),p(E) has only its two pendant leaves besides that neighbour. T would then be the
six-leaf three-cherry tree, contradicting n>=7. Thus Delta(H)<=1, so H is a matching. Taking all isolated vertices and
one endpoint of each matching edge gives an independent set of size at least ceil(c/2). QED.

**Corollary.** c>=2k-1 implies k pairwise 3-separated cherries. Setting k=r-1 gives the threshold c>=2r-3.

This exactly recovers the numerical r=5 observation used by Long–Wang: c>=7 implies four separated cherries.

## 3. Generic r-state induction lemma

Let d=r-1. Suppose T has d pairwise 3-separated cherries `{a_i,b_i}`, i=1,...,d. Delete b_i for every i and suppress
the resulting degree-two cherry attachment vertices; call the restriction T'.

Assume T' has a defining collection C' of at most-r-state characters of size
`ceil((n-d-3)/d)`.

Choose a T'-representable set F of interior edges of T as in Long–Wang Definition 3. Lift C' to C'_F. By their Lemma 3,
C'_F infers the splits induced by F.

Let f_i be the cherry-stem edge lost when b_i is deleted, and define chi* by
[
pi(chi^*)={{a_1,b_1},ldots,{a_d,b_d},R},
]
where R is the set of all other leaves. This has d+1=r states and is displayed by `{f_1,...,f_d}`.

For any i != j, 3-separation supplies an interior represented edge between f_i and f_j. For every represented edge,
both sides contain a surviving leaf of T', giving Long–Wang Lemma 2's second path condition. Hence chi* together with
the represented split characters infers each f_i split. Since C'_F already infers those represented split characters,
inference transitivity yields all f_i splits from C'_F union {chi*}.

Every interior edge of T is either represented in F or one of the d removed cherry stems. Therefore the combined
collection infers every nontrivial split of T and defines T by Long–Wang Theorem 5 (Buneman split criterion).

Finally:
[
|C'_F|+1
=leftlceilrac{n-(r-1)-3}{r-1}ightceil+1
=leftlceilrac{n-3}{r-1}ightceil.
]

### Proof obligations before promotion

The argument above should not be promoted beyond `PROOF_DRAFT` until a referee checks:

1. the exact mapping from T' internal edges to the representable set F;
2. the two hypotheses of Long–Wang/Bordewich–Semple Lemma 2 after simultaneous deletion of r−1 cherry leaves;
3. inference transitivity in the authors' formal definition;
4. the state-count convention (this project follows Li–Long's “at most r” convention);
5. independent referee verification that the general-r abstraction follows from Bordewich–Semple Lemmas 3.2/5.2 with no hidden hypothesis.

## 4. Specialization to r=6

Here d=5. The base residue window is n=19,...,23 because deleting five leaves preserves n modulo 5 and
`ceil((n-3)/5)` increases by exactly one.

The cherry-packing corollary says:

> Every binary phylogenetic tree with n>=7 and at least nine cherries contains five pairwise 3-separated cherries.

Therefore, after the five finite base cases are certified, all trees with at least nine cherries are handled
inductively. The only unresolved infinite structural family consists of trees with at most eight cherries.

Current base state:
- n=19: 5,098/5,098 shapes have certificates.
- n=20: 11,020/11,020.
- n=21: 23,846/23,846 (F05; status integration recovered in this run).
- n=22: pending exhaustive pass.
- n=23: pending exhaustive pass; 600 sampled/adversarial shapes previously positive.

## 5. Next attack

Do **not** spend successive runs merely increasing the finite table. Use one compute lane for n=22/23 while the theory
lane attacks the <=8-cherry class.

A plausible structural parameterization is the internal skeleton after deleting taxon leaves. Cherry attachments are
leaves of that skeleton. The exceptional skeleton has at most eight such leaves but arbitrarily long degree-2 chains.
That suggests reducing the direct-construction problem to a finite family of branch topologies plus symbolic path
lengths, rather than enumerating all n-leaf trees. The next proof run should formalize that compression and test whether
Long–Wang Lemma 1/2 can pack five cut edges per added character uniformly on each topology.


## 6. Prior-art audit and skeleton compression (same run)

The full Bordewich-Semple 2015 paper was subsequently read. Its Lemma 3.2 is already general in r, Lemma 5.2 supplies
the restriction-lifting step, and the proof of Theorem 1.2 is the r=4 instance of the same separated-cherry induction.
Long-Wang 2025 is the r=5 instance. Therefore this note does not claim the generic induction architecture as novel.

The useful r=6 reduction can be sharpened further. Strip all taxon leaves from T to obtain the internal skeleton S.
If T has c cherries, S has c degree-1 vertices; all other degrees are 2 or 3. Suppress degree-2 vertices. The reduced
skeleton R has c degree-1 vertices, c-2 degree-3 vertices, and 2c-3 edges. Assign to each edge e of R the positive
integer length l_e of the corresponding path in S. Then

    n = 2c + sum_e (l_e - 1).

Conversely, R and the length vector reconstruct the unlabelled tree shape. For c<=8 there are only **12** reduced
unlabelled topologies: 1,1,1,1,2,2,4 for c=2,...,8. See F07 and `work/check_reduced_skeletons.py`.

Thus the remaining infinite r=6 problem after F06 is 12 fixed branch topologies with at most 13 integer path-length
parameters, rather than arbitrary n-leaf tree topology.
