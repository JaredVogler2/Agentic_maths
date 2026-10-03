# PS-L065 checker specification

Definitions as frozen in `../deep_dive.md` §1 (S1/S3 wording): characters are partitions of X; chi convex on T iff the
minimal subtrees T(A), A in chi, are pairwise vertex-disjoint; C defines T iff C convex on T and T is the only
phylogenetic X-tree (up to isomorphism fixing X) on which C is convex; r-state = at most r states.

## Facts used by the search code (`work/`), each with a self-contained argument

F1 (convex characters are edge-cut characters). If chi is convex on T with k classes then chi = chi_F (leaf sets of
the components of T - F) for some edge set F with |F| = k - 1. [Standard; S2 Sec. 3.3 quotes the equivalent
"displayed by F" definition.] Argument: the k spans are disjoint subtrees; contract each to a point, the resulting tree
has k marked vertices; choose one edge on each of the k-1 edges of a spanning structure separating them.
(Used only to justify that the search space chi_B covers all convex characters; the independent verifier enumerates
chi_F over ALL edge sets |F| <= r-1, pendant edges included, so it does not rely on the WLOG reductions F2, F3.)

F2 (pendant cuts are useless). Merging a singleton class {x} (cut pendant edge) into the adjacent component keeps
convexity on T and only enlarges Q(chi); so a defining set stays defining. Hence WLOG B ⊆ internal edges.

F3 (distinguished edges). chi_B distinguishes an internal edge e only if e is in B; if two edges of B share a vertex
v, neither is distinguished at v (v is a degree-1 vertex of its component's spanning tree). Every internal edge must be
distinguished by some character (S3 Theorem 5(i)). Hence the blocks B_i cover E0(T); in the tight case
m(r-1) = n-3 they partition E0(T) into matchings of size exactly r-1.

F4 (quartet form). For C convex on binary T: C defines T iff T is the unique BINARY phylogenetic X-tree on which C is
convex iff T is the unique binary tree displaying Q(C) = {aa'|bb' : a,a' in A, b,b' in B, A != B in chi in C}.
 * convexity on T' <=> T' displays Q(C): spans of A and B intersect iff some path a-a' meets some path b-b' iff some
   aa'|bb' is not displayed (singleton classes span a leaf, which lies on no other path).
 * non-binary T' with C convex: refine T' to binary T'' (refinement preserves convexity: contracting maps spans onto
   spans, so disjointness in T'' follows from disjointness in T'... precisely, if spans intersect in T'' their images
   intersect in T'). So uniqueness among binary trees + every internal edge distinguished <=> definition; and
   uniqueness among binary trees already forces every internal edge to be distinguished (contracting an
   undistinguished edge e keeps C convex, and the three binary resolutions of the degree-4 vertex then all carry C
   convexly, contradicting uniqueness).

## Decision procedures

P1 (positive certificate, sound): 5-point closure. Starting from Q(C), repeatedly add every quartet on a 5-set Y that
is resolved identically in all 15 binary trees on Y consistent with the known quartets on Y. Each added quartet is
displayed by every binary tree displaying Q(C). If the closure reaches all C(n,4) quartets, T is the unique binary tree
displaying Q(C), so C defines T (F4).

P2 (exact, both directions): SAT. Variables: one resolution per 4-set (exactly one); per 5-set one of the 15 binary
5-leaf trees (necessary for tree-likeness), units for Q(C), and "differs from T on some 4-set". UNSAT => unique
(sound without any tree-likeness theorem). SAT => the model is rebuilt into an explicit tree by leaf insertion and
every quartet is re-checked (`tree_from_quartets`), so the alternative tree is an explicit certificate.

P3 (independent, `verify_independent.py`): enumerates all binary trees with C convex by stepwise leaf insertion with
convexity pruning, convexity and distinguishedness computed from spans; enumerates characters as chi_F over all edge
sets |F| <= r-1 (pendant included) and all m-multisets of characters whose distinguished-edge sets cover E0(T).
Shares no code with `work/`.

Every verifier prints the number of objects checked.
