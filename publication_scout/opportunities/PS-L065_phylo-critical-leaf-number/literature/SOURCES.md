# PS-L065 sources

Full texts were read from local downloads kept outside the repository (scratchpad); SHA-256 hashes of the downloaded
files are in `HASHES.txt`. Only short quotes are stored here.

| # | citation | id / URL | peer reviewed | inspection level | accessed |
|---|---|---|---|---|---|
| S1 | P. Li, Y. Long, "An Explicit O(r log r) Threshold for Attaining the Semple--Steel Bound with r-State Characters", arXiv:2606.06905v1 [math.CO], submitted 5 Jun 2026 | https://arxiv.org/abs/2606.06905 | no (preprint, "Submitted to the editors June 5, 2026") | full text (PDF, 11 pp.) | 2026-10-03 |
| S2 | Y. Long, T. Wang, "Defining a phylogenetic tree with the minimum number of small-state characters", arXiv:2508.15533v1 [q-bio.PE], 21 Aug 2025 | https://arxiv.org/abs/2508.15533 | no (preprint) | full text (arXiv HTML); figures not inspected | 2026-10-03 |
| S3 | K. T. Huber, S. Linz, V. Moulton, C. Semple, "Phylogenetic trees defined by at most three characters", Electron. J. Combin. 31(4) (2024) P4.42, doi:10.37236/12560; arXiv:2311.09340 | https://arxiv.org/abs/2311.09340 | yes | full text (arXiv PDF), definitions + Theorems 1, 4, 5 read; proofs skimmed | 2026-10-03 |
| S4 | M. Bordewich, C. Semple, "Defining a phylogenetic tree with the minimum number of r-state characters", SIAM J. Discrete Math. 29(2) (2015) 835-853, doi:10.1137/130924469 | https://www.math.canterbury.ac.nz/~c.semple/papers/BS15a.pdf | yes | **full text read 2026-10-03 in this run**, esp. Lemmas 3.2, 5.2 and proof of Theorem 1.2 | 2026-10-03 |
| S5 | C. Semple, M. Steel, "Tree reconstruction from multi-state characters", Adv. Appl. Math. 28 (2002) 169-184 | doi:10.1006/aama.2001.0778 | yes | citation only (via S1, S3); UNVERIFIED_FROM_MEMORY beyond the citation | 2026-10-03 |
| S6 | K. T. Huber, V. Moulton, M. Steel, "Four characters suffice to convexly define a phylogenetic tree", SIAM J. Discrete Math. 18 (2005) 835-843 | doi:10.1137/S0895480102416696 | yes | citation + search snippet | 2026-10-03 |
| S7 | Semantic Scholar citation lists | API: citations of arXiv:2508.15533 (1 record: S1), of arXiv:2606.06905 (0 records), of doi:10.1137/130924469 (S1, S2, S3, arXiv:1503.00831) | n/a | metadata | 2026-10-03 |

## Key quotes

S1, abstract: "We study the corresponding threshold n_r, the least N for which equality holds for every n >= N. [...]
We prove the near-linear estimate 3r+1 <= n_r <= ceil(64(r-1)log2(r+1)) + 3 (r >= 4). [...] state the natural
conjecture that this lower bound is the exact threshold for all r >= 4."

S1, Conjecture 7.1: "For every r >= 4, n_r = 3r + 1. Moreover, whenever n >= 3r + 1, there is an explicit construction
of ceil((n-3)/(r-1)) r-state characters defining any prescribed binary phylogenetic tree with n leaves."

S1, Sec. 1 definitions: "A collection of characters defines a tree when the tree is the unique phylogenetic tree on
which all characters in the collection are convex." "An r-state character is a character using at most r states."
"d_r(n) = max_{T:|X|=n} min{|C| : C is a collection of r-state characters defining T}" and
"n_r = min{N : d_r(n) = ceil((n-3)/(r-1)) for every n >= N}".

S2, abstract: "the minimal leaf thresholds n_r remain largely unknown". S2, Sec. 6: "traditional induction faces
efficiency bottlenecks for r >= 6, mainly due to the exponential complexity of base case verification".
S2 Theorem 7: n >= 16 => ceil((n-3)/4) 5-state characters suffice; n = 15 counterexample (internal snowflake).
S2 Sec. 3.1 uses "If the number of states |chi(X)| = r, then chi is called an r-state character" (exactly r), i.e. S1 and
S2 use different conventions (at most r vs exactly r); this folder follows S1 (the newest source, which poses the
conjecture).

S3, Sec. 2: "We say that a character chi on X is convex on a phylogenetic X-tree T if T(A) and T(B) are vertex disjoint
for every distinct A, B in chi [...] A set C of characters on X defines T if C is convex on T and any phylogenetic
X-tree T' that shares this property with T is isomorphic to T [...] Note that if C defines T, then T is necessarily
binary." S3 Theorem 1: "Let T be a binary phylogenetic tree. Then T is defined by a set of at most three characters if
and only if T has no internal subtree isomorphic to the snowflake."


### S4 claim-specific audit added by randomized run 20:21 UTC

The full 2015 Bordewich-Semple paper was retrieved from the University of Canterbury author page and read specifically
against F06. It already contains:

- **Lemma 3.2:** for a character displayed by r-1 cut edges, a suitable set E' of already-inferred split edges can be
  used to infer all r-1 cut-edge splits. This is the general-r inference engine used by F06.
- **Lemma 5.2:** a defining collection on a restriction can be lifted through a representable edge set so that the
  corresponding splits of the larger tree are inferred.
- **Theorem 1.2 proof (r=4):** when the tree is not caterpillar-like, choose three pairwise 3-interior-edge-separated
  cherries, delete one leaf from each, lift a defining collection on n-3 leaves, add one 4-state character whose first
  three cells are the restored cherry pairs, then invoke Lemma 3.2.
- The same paper handles the low-separated-cherry r=4 class by a separate caterpillar-like construction.

Thus the *method* underlying F06 is firmly prior art at r=4, and Long-Wang 2025 extends the same pattern to r=5.
The repository does **not** treat the general-r abstraction as a standalone novelty claim. Its research value here is
the sharpened r=6 reduction: >=9 cherries are dispatched by the standard induction architecture, concentrating the
open work in the <=8-cherry class.
