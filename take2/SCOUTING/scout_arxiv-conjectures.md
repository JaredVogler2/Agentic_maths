# take2 scouting report: recent arXiv conjectures on finite objects (counterexample factory)

Scout: arXiv-conjectures scout (take2 cycle, Prompt2 sections 1, 4, 22)
Date: 2026-09-26
Status of this file: COMPLETE for this scouting pass (2026-09-26); written incrementally

Scope: explicit conjectures stated in 2023-2026 arXiv papers about finite objects where a counterexample is cheap to
verify: spectral graph theory (extremal graphs for adjacency / Laplacian / distance spectra, energy), topological and
chemical indices, graph-invariant inequalities (Graffiti / TxGraffiti / AutoGraphiX style), combinatorics on words,
permutation patterns, posets/lattices.

Provisional keys only (e.g. `AX-xxx`). No `T2-Nxx` IDs are assigned here; those are assigned later in
`SCOUTING/CANDIDATE_POOL.md`. No bare repository `Pxx` names are used for take2 problems.

Excluded by instruction: Baillie-PSW (T2-R01), rational Diophantine septuple (T2-R02), Earth-Moon (T2-R03), the IRDCS
covering problems (T2-R04, T2-R05), Gog-Magog (T2-R06), and T2-N01 (odd / divisible-by-k IRDCS). Also avoided:
candidates already in the sibling scouting files (scout_graphs.md, scout_oeis.md, scout_numbertheory.md,
scout_geometry-designs-codes.md).

Claim labels follow Prompt2 sections 12-13. Statements about open status are labelled with the date and method of
confirmation. "Open as of <date>" means only that no resolution was found by the searches listed; it never means
novelty is established. Quick computational checks recorded here are EXPERIMENTAL_OBSERVATION /
VERIFIED_FINITE_RESULT-candidates only (single implementation, floating point unless stated); nothing here is a
submission-ready claim.

## Environment assumed for cost estimates
4 shared CPUs (1 core used by this scout), 15 GB RAM; python3 + numpy/scipy/networkx/ortools/pysat; nauty
(nauty-geng etc.); cadical; gcc/g++; PARI/GP. Graph counts for reference: all graphs on 9 / 10 / 11 vertices =
274,668 / 12,005,168 / 1,018,997,864; connected: 261,080 / 11,716,571 / 1,006,700,565.

Scratch scripts for the quick checks: scratchpad directory `arxconj/` (not part of the repository).

## Index of candidates
(final index at the end of the file, section "Index of candidates (final)")

## Candidates

(appended below, one section per candidate)

### Landscape note (read first): this area is already being mined by other counterexample factories (2025-2026)

Recorded 2026-09-26. This changes the prior-art risk of every candidate below.

- **demonstrandum-research/artifacts** (GitHub, campaign 2026-06-11/12),
  https://github.com/demonstrandum-research/artifacts/blob/main/RESULTS.md (accessed 2026-09-26, via WebFetch summary;
  not independently re-verified). Lists 13 items killed/settled from recent arXiv papers, among them: TxGraffiti
  Conjecture 9 of arXiv:2406.19231 (Z(G) <= gamma(G)+2 for connected cubic diamond-free graphs) refuted by a 14-vertex
  graph (two K_{3,3} with one edge subdivided each, subdivision vertices joined by a bridge; gamma = 4, Z = 7);
  Graffiti 143 and 154 (Fajtlowicz 2004); Koch-Narayan Conjecture 1 (arXiv:2511.01719, n = 13); Pandey parity conjecture
  (arXiv:2601.03293); three solubilizer conjectures (arXiv:2412.16177); Sun Conjecture 4.6 (arXiv:2108.07723);
  Borsuk-type Conjecture 3 (arXiv:2508.20009); IRIS Conjecture 6.1 (Davila et al., ICML 2025); Elizalde-Luo {1132,3312}
  enumeration conjecture (arXiv:2412.00336) proved in Lean.
- **M. Fischer, "A counterexample to the zero forcing versus independence conjecture for cubic and subcubic graphs",
  arXiv:2607.23664 (26 Jul 2026)**, https://arxiv.org/abs/2607.23664 (accessed 2026-09-26, PDF text read). Refutes
  TxGraffiti's 2017 conjecture Z(G) <= alpha(G)+1 (G != K4 connected, Delta <= 3; Conjecture 2 of the survey
  arXiv:2507.17780) with a 24-vertex subcubic graph (alpha = 9, Z = 11) and a 36-vertex cubic graph (alpha = 15,
  Z = 17). The note states "The counterexamples were found with the assistance of Claude Opus 5 (Anthropic)" and that
  "the minimum order of a counterexample, and a repaired conjecture for bridgeless cubic graphs are treated in a companion
  paper". (Scout check: the cubic example's gadget D contains a diamond {a,b,p,q}, so it is not itself a counterexample
  to Conjecture 9 above; Conjecture 9 is refuted independently by the demonstrandum graph.)
- **the-omega-institute/trureturing** (GitHub), a third factory: numbered conjectures from 2025-2026 arXiv papers are
  "pre-registered" as issues (tier 1 = explicitly numbered conjectures in 2026 arXiv papers) and then refuted/confirmed;
  e.g. issue #8589 (opened 2026-09-18, closed) refutes Conjecture 4 of arXiv:2604.23188 at n = 4 with w = abab;
  #9420 (Kauffman-Mukherjee-Vojtechovsky rack problems), #8670 (crown-poset order-polytope log-concavity),
  #8550 (Fernando-Kousik permutation criterion, arXiv:2606.01037), #8621 (Goebel-Misra Conjecture 5.3).
  https://github.com/the-omega-institute/trureturing/issues/8589 (accessed 2026-09-26 via WebFetch + GitHub issue
  search). Their issues are the first place to de-duplicate any take2 candidate from this area.
- **Search-based refutation papers**: Roucairol-Cazenave arXiv:2207.03343 (2022); Vito-Stefanus AMCS arXiv:2306.07956
  (2023, refuted six open conjectures incl. 2021 chemical-graph-theory ones and AutoGraphiX 2006 ones); Taieb et al.
  arXiv:2409.18626 (2024, refuted Graffiti 197); a 2025 Springer chapter on Monte Carlo refutation of max-Laplacian
  conjectures; "AutoGraphForge" arXiv:2609.03478 (Sept 2026, conjecture generation + counterexample search + Lean);
  PHOEG arXiv:2603.27242 (2026). Google DeepMind's Lean "formal-conjectures" collection and the TxGraffiti survey's Lean
  appendix make Graffiti/TxGraffiti/WOWII conjectures an obvious AI target.
- **Consequence for take2.** (1) Graffiti / TxGraffiti / AutoGraphiX conjectures are HAMMERED (deprioritized unless a
  specific angle exists). (2) Recent (2025-2026) conjectures in ordinary research papers (chemical indices, spectral
  extremal problems, words, permutations, posets) are the remaining niche, but the half-life of an easy counterexample
  is now months, not years. (3) Before any claim, check the demonstrandum repository, arXiv listings for "counterexample
  to", and the formal-conjectures repository. (4) Speed matters: a candidate is worth little unless a quick exhaustive
  check can be run immediately; the quick checks below were run for that reason.

### Candidate AX-SOMBOR-VARIANTS — extremal conjectures for two 2025-2026 Sombor-type indices (HSO star conjecture; ASO Turan conjecture)

- **Exact statements.**
  (a) Hyperbolic Sombor index HSO(G) = sum over edges v_iv_j of sqrt(d_i^2 + d_j^2) / min{d_i, d_j}.
  K.C. Das, S. Ahmad, "On Hyperbolic Sombor index of graphs", arXiv:2510.23460, verbatim: "Remark 4. The other part of
  Theorem 4 of [4], HSO(G) <= HSO(Sn) is still open." and "Conjecture 1. For any connected graph G, HSO(G) <= HSO(Sn)."
  (S_n = star; HSO(S_n) = (n-1) sqrt((n-1)^2+1).) Same paper also poses "Problem 1. Determine the maximal graphs with
  respect to the Hyperbolic Sombor index when the graph order n and the number of pendent vertices p are fixed." and
  "Problem 2. ... when the graph order n and the chromatic number k are fixed."
  (b) Augmented Sombor index ASO(G) = sum over edges of sqrt( (d_i^2 + d_j^2) / (d_i + d_j - 2) ) (graphs with no P2
  component). C. Xu, K.C. Das, J. Bera, "Structural Properties and Applications of the Augmented Sombor Index",
  arXiv:2606.26509, verbatim: "We conjecture that Tn(k) attains the maximum ASO value among all k-partite graphs of order
  n. If this conjecture holds, then the conclusion of Theorem 2.8 follows as a special case." followed by
  "Conjecture 4.1. For any k-partite graph Omega of order n, ASO(Omega) <= [explicit value of ASO(T_n(k))]"
  (formula garbled in text extraction; the scout compared against ASO(T_n(k)) computed directly from the graph).
- **Scout warning (reading error caught).** The PDF text extraction loses the extent of the square root. The first
  scout run read ASO as sqrt(d_i^2+d_j^2)/(d_i+d_j-2) and "found" violations at n = 4, 5 (P4, P5 beating K_{2,2},
  K_{3,2}); these were ARTEFACTS of the wrong reading. The correct reading (root over the whole fraction) was fixed by
  matching the paper's own value ASO(P_n) = 2 sqrt5 + 2(n-3) (Prop. 2.7); HSO's reading was fixed by matching
  HSO(P_n) = 2 sqrt5 + (n-3) sqrt2. Lesson for the factory: always calibrate the index definition against a value
  printed in the source before trusting any "counterexample".
- **Source / date.** arXiv:2510.23460 (Oct 2025; HSO introduced by Barman et al., MATCH Commun. Math. Comput. Chem. 95
  (2026) 63-94); arXiv:2606.26509 (Jun 2026; ASO introduced in Das-Ali arXiv:2512.00618, Dec 2025). Both accessed
  2026-09-26 (PDF text read with mutool).
- **Area.** Chemical graph theory / degree-based topological indices.
- **Last confirmed open-status date.** 2026-09-26. Method: text of both papers; search for Sombor-index open problems
  (found Das-Bera "Resolving open problems on the Euler Sombor index" arXiv:2507.17246, unrelated indices); demonstrandum
  list (not present). No resolution found. Weak check only (2 searches).
- **Strongest known result.** (a) Das-Ahmad correct the Barman et al. paper; the lower bound HSO(G) >= sqrt2 n with
  equality iff C_n (their Theorem) is proved; the upper bound is open. (b) Theorem 2.8 of arXiv:2606.26509 proves the
  k = 2 case (K_{ceil(n/2), floor(n/2)} maximal among bipartite graphs).
- **Known computational range / quick check (this scout).** EXPERIMENTAL_OBSERVATION (single C implementation,
  double precision, `arxconj/degidx2.c`, input `nauty-geng -q n`, all graphs, chromatic number by backtracking;
  ~2.6 CPU-min for n = 10): for every n <= 10: (a) max HSO over connected graphs on n vertices = HSO(S_n) (no graph
  exceeds it by > 1e-9); (b) for every k = 2..n, max ASO over all graphs with chromatic number <= k and no P2 component
  (connected or not) = ASO(T_n(k)) (no violation). Both conjectures therefore have no counterexample on <= 10 vertices.
- **Relevant algorithms.** geng streaming + C evaluation (n = 11: ~1e9 graphs, ~4-6 CPU-hours at the measured rate;
  n = 12 infeasible exhaustively); for (a) a proof attempt is more sensible: charge each edge to its lower-degree end.
- **Likely certificate type.** Counterexample: one graph (graph6) + exact evaluation (algebraic numbers; compare with
  interval arithmetic or squared-form exact test). Proof: short analytic argument.
- **Estimated computational cost.** n = 11 exhaustive: ~5 CPU-hours; local search on n = 12-30: minutes.
- **Estimated conceptual difficulty.** Low. (a) looks provable by an edge-charging/majorisation argument; (b) for k >= 3
  is a Turan-type problem for a non-monotone edge weight, plausibly provable by symmetrisation for n >= n0.
- **Obvious attack vectors.** Prove (a); for (b) try Zykov symmetrisation; hill-climb for counterexamples at n = 11-20.
- **Publication potential.** Low (Tier D/E): these indices have little mathematical weight; a proof would be a short
  note in MATCH / Discrete Math. Lett.-type venues. A counterexample would be a one-paragraph comment.
- **Prior-art risk.** Moderate: the Das group publishes follow-ups quickly (three papers on these indices within a year).
- **Qualitative U(P).** LOW. Survived n <= 10, so a small counterexample is unlikely; value low. Kept as a calibrated
  data point for the factory pipeline (definition-calibration lesson) rather than as a target. Target type: theorem
  (or counterexample if it fails at larger n).

### Candidate AX-ABSQ-FS — Fici-Saarela: every binary word of length n has >= floor(n/4) distinct abelian-square factors

- **Exact statement.** Verbatim from S.Z. Fazekas, A. Mammoliti, R. Mercas, J. Simpson, "Binary words containing few
  abelian squares", arXiv:2604.23188 (25 Apr 2026): "Conjecture 1. Any binary word of length n contains at least
  floor(n/4) abelian squares." (due to Fici and Saarela; abelian squares are counted as distinct factors) and the
  strengthening "Conjecture 4. A binary word of length n contains at least floor(n/4) abelian squares and if it
  contains exactly floor(n/4) abelian squares then all the abelian squares are trivial." (trivial = a^{2i} or b^{2i}).
  Also "Conjecture 13" (a bound in terms of the letter-count encodings e(|w|_a), e(|w|_b) for "non-boundary" words).
- **Source.** arXiv:2604.23188, https://arxiv.org/abs/2604.23188 (accessed 2026-09-26, PDF text read). Original:
  G. Fici, A. Saarela, "On the minimum number of abelian squares in a word" (Combinatorics and Algorithmics of Strings,
  Dagstuhl 2014); survey context: G. Fici, S. Puzynina, "Abelian combinatorics on words: a survey", Computer Science
  Review 47 (2023) 100532; arXiv:1802.04481 "Solved and unsolved problems about abelian squares".
- **Source date.** Conjecture ~2014; strengthened form April 2026.
- **Area.** Combinatorics on words.
- **Last confirmed open-status date.** 2026-09-26 for Conjecture 1. Method: the April 2026 paper states it open and
  proves special cases (words with <= 3 occurrences of one letter); web search (no proof found); GitHub issue search in
  the-omega-institute/trureturing (only #8589, see below). Conjecture 4 as literally stated is FALSE at n = 4
  (w = abab: exactly 1 = floor(4/4) abelian square, non-trivial) — already pre-registered by the-omega-institute issue
  #8589 (2026-09-18). PRIOR_ART_FOUND for that boundary slip; it is a triviality, not a result.
- **Strongest known result.** Fici-Saarela: true for words whose abelian squares are all trivial; 2026 paper: exact
  minimum M(x, n) for words with x in {0,1,2,3} letters a (and complements); tables for n = 18.
- **Known computational range.** No explicit exhaustive range found in the 2026 paper (only tables / "n <= 10 can easily
  be checked"). Scout quick check (EXPERIMENTAL_OBSERVATION, single C implementation `arxconj/absq.c`, depth-first search
  over binary words with first letter a (complement symmetry), maintaining the set of distinct abelian-square factors,
  pruning when the count exceeds floor(N/4); count is monotone under extension so the pruning is exact; total 2.7 s):
  for every N <= 64 the minimum number of distinct abelian squares over all binary words of length N is exactly
  floor(N/4) (so Conjecture 1 holds for N <= 64), and the only word of length <= 64 violating the equality clause of
  Conjecture 4 is abab / baba at N = 4. The number of minimising words (first letter a) has period-4 structure: exactly
  1 minimiser for every N = 3 (mod 4) checked (e.g. N = 19, 23, ..., 63), 46-49 minimisers at N = 60, 64. The search
  tree has only 4.0e6 nodes at N = 64 (growth ~x1.85 per 4 letters), so N ~ 100-110 is minutes and N ~ 128 is hours.
- **Relevant algorithms.** Pruned DFS (above); with 128-bit or array words it extends directly. For a proof: a
  finite-state / transfer argument (show that words whose abelian-square count stays within c of n/4 have a rigid
  block structure, a^i b^j patterns, then verify the structure by a bounded computation), or an inductive argument as
  the 2026 authors suggest ("as soon as a word contains one non-trivial abelian square it must contain sufficiently many
  others").
- **Likely certificate type.** Counterexample: one binary word (trivially checked in O(n^2)). Finite extension: the DFS
  log (reproducible). Proof: human proof, possibly with a computer-verified finite case analysis.
- **Estimated computational cost.** Negligible for N <= 100; a computer-assisted proof would need a structural lemma
  first (conceptual, not compute).
- **Estimated conceptual difficulty.** Medium: open since ~2014 with partial results only; the exact period-4 structure
  of the minimisers (unique minimiser at N = 3 mod 4) is an encouraging sign for an inductive/structural proof.
- **Obvious attack vectors.** (1) Characterise all near-minimal words (count <= floor(N/4) + c for c = 0, 1, 2) from the
  DFS output, conjecture their form, prove the form; (2) "defect automaton": prefixes with small surplus seem to form a
  thin language; if it is regular, a finite certificate may prove the bound for all n; (3) extend to inequivalent
  abelian squares (the 2026 paper's variation).
- **Publication potential.** A full proof of the Fici-Saarela conjecture: solid combinatorics-on-words paper (Tier B/C;
  venues: Theoretical Computer Science, DLT/WORDS proceedings, EJC). The finite verification alone: Tier E (a remark).
- **Prior-art risk.** Moderate: the 2026 author group is actively working on it; factories touched only the n = 4 slip.
- **Qualitative U(P).** MEDIUM-LOW. Counterexample very unlikely (holds to N = 64 with rigid structure), so this is a
  theorem target, not a factory target; the computation gives a cheap, strong structural hint. Target type: theorem.

### Candidate AX-PERM-RANKUNI — rank-unimodality of principal downsets (and intervals) in the permutation pattern poset

- **Exact statement.** Verbatim from V. Vatter, "An Assortment of Problems in Permutation Patterns: Unimodality,
  Equivalence, Derangements, and Sorting", arXiv:2602.16355 (27 Feb 2026): "Given a permutation pi of length n, let a_k
  denote the number of permutations of length k contained in pi. Is the sequence a_0, a_1, ..., a_n necessarily
  unimodal?" "Conjecture 2.1. Every principal downset in the permutation pattern poset is rank-unimodal."
  "Conjecture 2.2 (McNamara and Steingrimsson [68, Conjecture 9.4]). Every interval in the permutation pattern poset is
  rank-unimodal." and the layered special case "Conjecture 2.6. The principal downset of every composition is
  rank-unimodal in the subword order."
- **Source.** arXiv:2602.16355, https://arxiv.org/abs/2602.16355 (accessed 2026-09-26, PDF text read); original
  Conjecture 9.4 of P. McNamara, E. Steingrimsson, "On the topology of the permutation pattern poset", JCTA 134 (2015).
- **Source date.** 2015 (intervals); promoted with the principal-downset form in Feb 2026.
- **Area.** Permutation patterns / posets.
- **Last confirmed open-status date.** 2026-09-26. Method: the Feb 2026 collection states it open; GitHub issue search in
  the-omega-institute/trureturing (no issue on it); no 2026 resolution found in searches. (Only one targeted search; a
  second check is needed before investing.)
- **Strongest known result.** Pouzet-Rosenberg: the rank sequence of any principal downset of a finite relational
  structure is weakly increasing up to at least the middle rank (so a counterexample must dip in the upper half).
  Corollary 2.5 (via Sagan): layered permutations whose composition has monotone parts are rank-unimodal.
  Albert-Vatter: Conjecture 2.6 verified for all compositions of length (size) <= 34. Analogues fail elsewhere: Stanton
  (1987) found the non-unimodal principal downset of the partition (8,8,4,4) in Young's lattice (and hence for induced
  subgraphs of K8+K8+K4+K4), so the conjecture is "genuinely uncertain" (Vatter).
- **Known computational range.** Not stated for general permutations. Scout quick check (EXPERIMENTAL_OBSERVATION,
  `arxconj/rankuni.c`, all subsets, patterns hashed; 8 s): every permutation of length <= 9 (all 409,113 of them) has a
  unimodal rank sequence; 2,000 random permutations of length 13 and 200 of length 15 are unimodal with wide margins
  (e.g. 1 1 2 6 24 101 313 670 1000 1076 861 513 222 66 12 1). Random search is hopeless; structure is needed.
- **Relevant algorithms.** Rank sequences by downward BFS (delete one entry) with hashing, or subset enumeration for
  n <= 26; structured families: sums/skew sums and inflations whose rank polynomials approximately multiply (a product
  of two unimodal but non-log-concave polynomials can be non-unimodal, e.g. (1 + x + 3x^2)^2 — Vatter's footnote), grid
  classes, and permutations modelled on Stanton's (8,8,4,4) mechanism; simulated annealing / PatternBoost-style search
  on n = 18-26 with objective = size of the largest dip after the peak.
- **Likely certificate type.** One permutation (or interval [sigma, pi]) plus its rank sequence; verification = exact
  enumeration of its downset (seconds to minutes for n <= 24; independent re-implementation easy).
- **Estimated computational cost.** Each evaluation at n ~ 20-24: 0.1-10 s; a structured search campaign: CPU-days.
  Exhaustive n = 10, 11: 3.6e6 / 4e7 permutations, ~2 / ~40 CPU-min (reduce by the 8 symmetries).
- **Estimated conceptual difficulty.** High for a proof (the partition analogue is false, so no general principle);
  moderate for a counterexample IF the product mechanism can be realised inside permutation containment.
- **Obvious attack vectors.** (1) Find sum/inflation constructions where the downset of pi = sigma (+) tau factorises
  (unique decomposition of every contained pattern) so the rank polynomial is ~ f_sigma * f_tau, then choose sigma, tau
  with non-log-concave tails; (2) intervals [sigma, pi] (Conjecture 2.2) have far more freedom than principal downsets
  (bottom element sigma can cut away the protected lower half) — a counterexample to 2.2 is the more plausible first
  target; (3) compositions beyond size 34 under the subword order (layered case), where the scout's DFS-style counting is
  cheap.
- **Publication potential.** A counterexample to the McNamara-Steingrimsson conjecture (or to Conjecture 2.1): a solid
  short paper (Tier C; e.g. Electronic J. Combin., Discrete Math., Enumer. Combin. Appl.), with extra value if a
  general construction explains it. A proof for layered permutations (Conjecture 2.6) is also publishable.
- **Prior-art risk.** Moderate: the permutation-patterns community (Albert, Vatter, Steingrimsson) is computationally
  strong and the problem was just advertised (Feb 2026), so others may be searching now. Not yet in the factories' lists.
- **Qualitative U(P).** MEDIUM. Universal conjecture, cheap exact certificate, real mathematical interest, analogue known
  false; but small cases give no signal and the search needs a construction idea. Target type: counterexample (or
  theorem for the layered case).

### Candidate AX-BN — Bollobas-Nikiforov: lambda_1^2 + lambda_2^2 <= 2(1 - 1/omega) m (and the 2026 K4-free special case)

- **Exact statement.** Verbatim from P. Giacomelli, "The Bollobas-Nikiforov Conjecture for Complete Multipartite Graphs
  and Dense K4-Free Graphs", arXiv:2603.26379 (Mar 2026): "Conjecture 1.1 (Bollobas-Nikiforov [1]). For any graph
  G != K_n with m edges and clique number omega(G) >= 2, lambda_1^2(G) + lambda_2^2(G) <= 2(1 - 1/omega(G)) m." and the
  new special case "Conjecture 1.8 (K4-free graphs with large independence number). Let G be a K4-free graph on n
  vertices and m edges with independence number alpha(G) >= n/3 and G != K3. Then lambda_1^2(G) + lambda_2^2(G) <= 4m/3."
  (lambda_i = adjacency eigenvalues.) Also listed as Conjecture 4.2 in the survey arXiv:2512.19395 (Dec 2025).
- **Source.** B. Bollobas, V. Nikiforov, "Cliques and the spectral radius", J. Combin. Theory Ser. B 97 (2007) 859-865;
  arXiv:2603.26379 (accessed 2026-09-26, PDF text read); survey Yu-Zhang-Zhai arXiv:2512.19395 (accessed 2026-09-26).
- **Source date.** 2007 (conjecture); 2026 (Conjecture 1.8).
- **Area.** Spectral graph theory (spectral Turan).
- **Last confirmed open-status date.** 2026-09-26. Method: web search "Bollobas-Nikiforov conjecture 2026" (latest items:
  arXiv:2603.26379 partial results, arXiv:2501.07137 a.a.s. result, arXiv:2407.19341 few-triangles case; no proof or
  counterexample found); the Dec 2025 survey lists it as open for r >= 3.
- **Strongest known result.** omega = 2 (triangle-free) proved by Lin-Ning-Wu (2021); regular graphs (Zhang, cited in
  arXiv:2603.26379); complete multipartite graphs (Giacomelli 2026, equality iff all parts equal); graphs with few
  triangles; asymptotically almost surely for G(n,p); dense K4-free graphs for large n (stability).
- **Known computational range.** No verification range found in the sources read. Scout quick check
  (EXPERIMENTAL_OBSERVATION; C, cyclic Jacobi eigenvalues in double precision, exact clique number by bitset branch and
  bound, all graphs from nauty-geng; `arxconj/bn.c`; ~2.2 CPU-min): no graph on n <= 10 vertices (12,005,168 graphs at
  n = 10) violates Conjecture 1.1 (hence none violates Conjecture 1.8). Ratio (lambda_1^2 + lambda_2^2) / (2(1-1/omega)m)
  equals 1 for 329 graphs at n = 10 (Turan-type graphs and disjoint unions of two equal regular complete multipartite
  graphs, plus isolated vertices); best non-equality ratio 0.99706 (n = 10, K_{4,3,3}), 0.99470 (n = 9), 0.99427
  (n = 7, 8). Floating-point tolerance 1e-9; a violation would need exact confirmation.
- **Relevant algorithms.** geng for n = 11 (~1e9 graphs; ~3-4 CPU-hours at the measured rate, easily parallel);
  local search / cross-entropy / PatternBoost-style search on n = 12-60 maximising the ratio with omega fixed; exact
  verification by the integer characteristic polynomial (Sturm / interval isolation of the two largest roots).
- **Likely certificate type.** One graph (graph6) + exact eigenvalue bounds + exact omega.
- **Estimated computational cost.** n = 11 exhaustive: hours; heuristic campaigns: CPU-days.
- **Estimated conceptual difficulty.** Proof: very high (open 19 years). Counterexample: unknown; small cases leave a
  1-3% gap between non-extremal graphs and the bound, and the equality set (Turan graphs and unions of two equal ones)
  suggests where to perturb.
- **Obvious attack vectors.** (1) Perturb the equality configurations (2 x T(n,r) plus a sparse cross-structure keeping
  omega = r; unbalanced multipartite blow-ups with a second dense community) and optimise; (2) complete the n = 11
  exhaustive run (cheap, parallel) as a documented range; (3) restrict to Conjecture 1.8 (K4-free, alpha >= n/3), where
  the 2026 author identifies the exact obstruction to the Hoffman-bound approach.
- **Publication potential.** Counterexample: high (Tier A/B, a 2007 conjecture of Bollobas and Nikiforov). Finite range
  n <= 11: Tier E (remark). Proof of Conjecture 1.8: Tier C.
- **Prior-art risk.** Moderate-high: many groups; spectral-extremal conjectures were cleared at an unusual rate in 2026
  (Brouwer's conjecture proved by Kothari-Tudose; square-energy conjecture proved arXiv:2607.18031), often with AI help.
- **Qualitative U(P).** LOW-MEDIUM. Very valuable if false, but the small-case evidence is clean and the conjecture is
  probably true; a cheap local-search campaign is the right-sized bet. Target type: counterexample (low probability).

### Candidate AX-3STACK — shortest permutation not sortable by three stacks in series (Question 5.4; Murphy's Conjecture 265)

- **Exact statement.** Verbatim from V. Vatter, arXiv:2602.16355 (v2, 25 Feb 2026): "We do not even know the length of
  the shortest basis element for the class of 3-stack-sortable permutations, although Atkinson's bound shows that all
  permutations of length 7 * 2 - 1 = 13 can be sorted, so this shortest basis element must have length at least 14.
  Elder and Vatter [41] report that Elder and Waton wagered a beer on the problem, with Elder guessing 15 and Waton
  guessing 22" ... "Question 5.4 (Waton; see Elder and Vatter [41]). What is the length of the shortest permutation that
  cannot be sorted by three stacks in series?" ... "Murphy [69, Conjecture 265] guesses more generally that t stacks in
  series can sort all permutations of length up to (t+1)!, which would give 25 as the length of the shortest permutation
  unsortable by three stacks in series." ... "Tarjan [91] reports that he constructed a permutation of length 41 that
  cannot be sorted by three stacks in series, although he doesn't present it."
- **Source / date.** arXiv:2602.16355 (v1 18 Feb 2026, v2 25 Feb 2026; accessed 2026-09-26, text of v2 read);
  Elder-Vatter problem list (Permutation Patterns 2005, arXiv:math/0505504); Murphy's thesis (2002).
- **Area.** Permutation patterns / sorting with stacks.
- **Last confirmed open-status date.** 2026-09-26, with an UNRESOLVED STATUS CONFLICT: the GitHub repository
  https://github.com/nehalahmedshaikh/three-stacks (accessed 2026-09-26 via WebFetch summary) claims (a) a length-22
  permutation 6-14-2-10-4-18-7-12-3-20-15-9-5-19-13-22-8-17-11-21-16-1 that three stacks in series cannot sort, with a
  SAT/DRAT certificate checked by drat-trim, and (b) that it is "Superseded by Pantone-Vatter (2026)", who "proved that
  every permutation of length at most 16 is sortable" and gave the unsortable length-21 permutation
  6-3-12-8-17-5-2-11-7-19-14-10-4-18-13-21-16-9-20-15-1, so the answer lies in [17, 21], citing "Vatter, arXiv:2602.16355v2
  (24 Aug 2026)" and a MathFest 2026 talk. Scout check: arXiv lists only v1 (18 Feb) and v2 (25 Feb 2026), and the v2
  text still says "at least 14" with Question 5.4 open; so the [17, 21] claim is NOT confirmable from arXiv (it may come
  from the talk or a newer manuscript). Treat both claims as UNVERIFIED until checked.
- **Strongest known result (confirmed).** 14 <= L (Atkinson) and an unpublished length-41 construction (Tarjan);
  Murphy's recursive construction gives length |beta|^2 - |beta| + 1 from a t-stack-unsortable beta. Unconfirmed:
  17 <= L <= 21.
- **Known computational range.** Confirmed: all permutations of length <= 13 sortable (by Atkinson's bound).
  Scout quick check (EXPERIMENTAL_OBSERVATION; `arxconj/st3.c`: exact DFS over configurations with provably safe forced
  moves for the next output value, S3 kept decreasing, 128-bit-hash memo, cap 6e7 states): random permutations of
  length 13, 13, 16 are sorted within 31 / 1,254 / 114,268 states, while BOTH claimed certificates (lengths 21 and 22)
  exhaust the 6e7-state cap without a sorting sequence (about 35 s each). Inconclusive, but consistent with the claims
  (a sortable permutation is usually sorted quickly).
- **Relevant algorithms.** SAT encoding of "a sorting schedule exists" (UNSAT + DRAT = unsortability certificate);
  configuration search with dominance pruning; for candidates, deletions/insertions around the length-21 and length-22
  witnesses and structured families (Murphy's construction, inflations of 2-stack basis elements such as 2435761).
- **Likely certificate type.** One permutation; unsortability by UNSAT proof (DRAT) plus an independent exhaustive
  configuration search. Sortability (for lower bounds) by explicit schedules.
- **Estimated computational cost.** Verifying one length-21 certificate: minutes to hours by SAT; a search for length
  17-20 witnesses: CPU-days; proving L >= 18 exhaustively (all length-17 permutations, 3.6e14): infeasible without
  strong symmetry/closure arguments.
- **Estimated conceptual difficulty.** Low-medium for the existential side (a shorter witness); high for optimality.
- **Obvious attack vectors.** (1) Independently verify the two claimed witnesses (SAT + DRAT and a second decider) —
  if the length-21 witness holds, Murphy's Conjecture 265 (t = 3) is refuted by it (prior art belongs to the claimants);
  (2) test all one- and two-point deletions of the witnesses (lengths 19-20) and local search on "search-tree size";
  (3) contact/track Pantone-Vatter publication before investing.
- **Publication potential.** An unsortable permutation of length <= 20 (if the [17,21] claim is right) settles part of a
  question from a 2026 problem collection: short paper (Tier C/D). Determining L exactly: Tier B, but hard.
- **Prior-art risk.** HIGH: experts (Pantone, Vatter) and at least one AI-assisted repository active in 2026.
- **Qualitative U(P).** MEDIUM-LOW. Beautiful finite problem with cheap-ish certificates, but crowded and with an
  unclear current state; worth one verification pass, not a campaign, unless the [17,21] claim proves false.
  Target type: construction (existential witness).

### Candidate AX-SOLTES — Soltes graphs other than C11; Basic-Knor-Skrekovski Conjectures 1-3 (regular / vertex-transitive / Cayley)

- **Exact statement.** A vertex v is a Soltes vertex if W(G - v) = W(G) (W = Wiener index); a Soltes graph has all
  vertices Soltes. Verbatim from N. Basic, M. Knor, R. Skrekovski, "On regular graphs with Soltes vertices",
  arXiv:2303.11996 (v2, 4 Jun 2024): "In 1991, Soltes posed the problem of identifying all connected graphs G with the
  property that all vertices of G are Soltes vertices. The only such graph known to this day is C11." and
  "Conjecture 1. If G is a Soltes graph, then G is regular." "Conjecture 2. If G is a Soltes graph, then G is vertex
  transitive." "Conjecture 3. If G is a Soltes graph, then G is a Cayley graph." Related relaxation: A.A. Dobrynin,
  K.V. Vorob'ev, arXiv:2311.15144 (Nov 2023): "Problem 1. Find graphs G for which 2/3 <= R0(G) < 1" (R0 = proportion
  of Soltes vertices).
- **Source / date.** Soltes 1991; arXiv:2303.11996 (2023/2024) and arXiv:2311.15144 (2023), both accessed 2026-09-26
  (PDF text read); Akhmejanova et al. arXiv:2012.08786 (graphs with more than half Soltes vertices).
- **Area.** Metric graph theory / Wiener index (chemical graph theory).
- **Last confirmed open-status date.** 2026-09-26. Method: web search (latest hits 2023-2024 papers; nothing newer on
  the full problem); GitHub issue search in the-omega-institute/trureturing (no Soltes issue). Weak check (2 searches).
- **Strongest known result.** Only C11 known. Infinite families of cubic 2-connected graphs with >= 2r Soltes vertices;
  1/3-Soltes graphs from truncations of cubic vertex-transitive graphs; graphs with Soltes proportion > 1/2.
- **Known computational range.** Basic-Knor-Skrekovski: "a computer search on publicly available collections of
  vertex-transitive graphs did not reveal any 1-Soltes graph"; their Table 1: no cubic graph with a Soltes vertex up to
  order 12 (cubic, quartic up to 17, quintic up to 14 tabulated for Soltes-vertex counts); "This leads us to believe
  that no 1-Soltes gra[ph ...]" (sentence continues beyond the extracted text). No exhaustive search of non-regular or
  2-orbit graphs was found. No scout computation was run (budget).
- **Relevant algorithms.** For a graph with k vertex orbits the Soltes condition is k integer equations
  W(G - v_i) = W(G); 2-orbit families (bicirculants, generalized Petersen and I-graphs, bi-Cayley graphs, truncations,
  voltage lifts) reduce each test to 3 APSP computations (milliseconds for n <= 200). Exhaustive all-graph search:
  n = 11 is ~1e9 graphs (hours in C with bitset BFS).
- **Likely certificate type.** One graph; verification = n+1 all-pairs BFS (trivial, independent re-implementation easy).
- **Estimated computational cost.** 2-orbit sweeps up to n ~ 100: CPU-hours; exhaustive n = 11: ~CPU-hours.
- **Estimated conceptual difficulty.** Low for the search; the question is whether any second example exists (the
  authors lean towards "no"; a random 2-orbit graph satisfies both equations with probability ~ n^-4, so millions of
  structured candidates are needed).
- **Obvious attack vectors.** (1) Sweep sparse 2-orbit graphs (degree 2-4, long girth, "cycle-like" diameters, as C11
  suggests); a hit refutes Conjecture 2 and possibly 1/3; (2) exhaustive n = 11 over all graphs (would also catch
  non-regular examples); (3) Cayley graphs of non-abelian groups beyond the censuses (orders 48-200) with degree 3-4.
- **Publication potential.** A second Soltes graph: good short paper (Tier C; a 35-year-old question). A counterexample
  to Conjecture 2 or 3 only exists together with a new Soltes graph. Negative search results: Tier E.
- **Prior-art risk.** Moderate: the Knor-Skrekovski group searches actively; not in the AI factories' lists found.
- **Qualitative U(P).** LOW-MEDIUM. Clean existential target with trivial verification, but the natural search spaces
  have been swept and existence is doubted by the experts. Target type: construction (existential).

## Leads checked and NOT recommended (resolved or hammered; recorded so they are not re-checked)

All accessed 2026-09-26.
- TxGraffiti Z(G) <= alpha(G) + 1 (connected, Delta <= 3, G != K4): REFUTED, Fischer arXiv:2607.23664 (Jul 2026). PRIOR_ART_FOUND.
- TxGraffiti Conjecture 9 of arXiv:2406.19231 (Z <= gamma + 2, cubic diamond-free): REFUTED (demonstrandum-research,
  June 2026, n = 14). The claw-free version Z <= gamma + 2 was proved in arXiv:2406.19231 itself.
- Positive/negative square-energy conjecture (Elphick-Farber-Goldberg-Wocjan 2016, min(s+, s-) >= n - 1): PROVED,
  Liu-Tang-Zhang arXiv:2607.18031 (Jul 2026, Lean-verified), plus follow-ups arXiv:2608.17329, 2608.18492, 2609.04069,
  2609.06778, 2608.24861 (several acknowledge AI assistance). Area hammered.
- Brouwer's Laplacian conjecture: PROVED (Kothari-Tudose 2026); Lew's two refinements proved (arXiv:2607.08452); equality
  cases arXiv:2607.03388, 2607.17293; matching refinements arXiv:2607.07118, 2609.12673. Area hammered.
- E(G) >= alpha(G) (energy vs independence number, AutoGraphiX Conjecture 543): proved 2026 (per arXiv:2608.04367 intro);
  extremal graphs arXiv:2608.04367; rank-average-degree bound arXiv:2608.22139 (Aug 2026).
- Chow polynomials of Cohen-Macaulay posets real-rooted: REFUTED May 2026 (per search summary; distributive lattice
  counterexample, rank 17, ~50 elements); matroid special cases proved (arXiv:2501.07364, 2509.17852, 2508.15538).
  The general matroid case was not pursued here (needs matroid databases / Sage, not installed).
- Yu-Zhang-Zhang conjecture (fixed-size spectral extremal graphs for W_{2k+1}, k = 2, odd size): DISPROVED,
  Gao-Geng-Li arXiv:2609.28556 (Sep 2026). Other edge-spectral-Turan conjectures in the survey arXiv:2512.19395 are
  "for m sufficiently large" statements (no small counterexample possible).
- Lin-Zhou distance-spectral conjecture (minimisers with m edges): SOLVED, arXiv:2604.26385 (Apr 2026).
- Kahn's ideal conjecture for posets: proved (weighted strengthening) in arXiv:2608.12678 (Aug 2026); its remaining
  questions (chain-gap, gap-entropy) are asymptotic, not finite.
- Rubey's lattice conjecture: PROVED, arXiv:2507.18852 (2025).
- Fazekas-Mammoliti-Mercas-Simpson Conjecture 4 at n = 4: refuted by the-omega-institute issue #8589 (see AX-ABSQ-FS).
- Graffiti / TxGraffiti / AutoGraphiX conjecture lists in general: HAMMERED (see landscape note).

## Index of candidates (final)

| provisional key | one-line problem | quick check run here | U(P) |
|---|---|---|---|
| AX-PERM-RANKUNI | rank-unimodality of principal downsets / intervals in the permutation pattern poset (Vatter 2026; McNamara-Steingrimsson) | all perms n <= 9 unimodal; random n = 13, 15 unimodal | MEDIUM |
| AX-3STACK | shortest permutation unsortable by 3 stacks in series (Vatter Q5.4; Murphy Conj. 265) | claimed length-21/22 witnesses not sorted within 6e7 states (inconclusive) | MEDIUM-LOW |
| AX-ABSQ-FS | Fici-Saarela: >= floor(n/4) distinct abelian squares in binary words | holds for all n <= 64 (DFS); only n = 4 slip in Conj. 4 | MEDIUM-LOW |
| AX-BN | Bollobas-Nikiforov lambda1^2 + lambda2^2 <= 2(1 - 1/omega)m (+ 2026 K4-free Conj. 1.8) | no violation on all graphs n <= 10 | LOW-MEDIUM |
| AX-SOLTES | a Soltes graph other than C11; Conjectures 1-3 (regular / VT / Cayley) | none (budget) | LOW-MEDIUM |
| AX-SOMBOR-VARIANTS | HSO star conjecture; ASO Turan conjecture (2025-2026 chemical indices) | both hold for all graphs n <= 10 | LOW |

## Summary and recommendation (this pass)

1. The "recent arXiv conjecture -> cheap counterexample" niche is already being harvested by at least three
   AI-assisted operations (demonstrandum-research, the-omega-institute/trureturing, individual authors using frontier
   models, e.g. arXiv:2607.23664), and spectral-graph-theory conjectures were cleared at an extraordinary rate in
   Jul-Sep 2026. A generic take2 "factory" over this niche would mostly rediscover their results. Any take2 claim here
   must first be de-duplicated against those repositories and against arXiv listings of the last 4-8 weeks.
2. None of the six candidates produced a counterexample in the quick checks (total ~9 CPU-min, single core). The
   quick checks do give cheap, reproducible baselines (n <= 10 graphs; words to length 64; permutations to length 9).
3. Best bets for take2: AX-PERM-RANKUNI (interval version first; needs a construction idea, not brute force) and a
   single verification pass on AX-3STACK (verify or refute the unconfirmed [17, 21] / length-22 claims with SAT + DRAT
   and an independent decider). AX-ABSQ-FS is a theorem target with a strong structural signal (unique minimiser for
   n = 3 mod 4 up to 63), suitable if a human wants a combinatorics-on-words proof project.
4. Methodological lessons: (a) calibrate every index/definition against a numerical value printed in the source before
   believing a violation (see AX-SOMBOR-VARIANTS: a misread square root produced false "counterexamples"); (b) small-n
   boundary slips (e.g. Conjecture 4 at n = 4) are now claimed within days by factories and have negligible value.

Status of this file: COMPLETE for this scouting pass (2026-09-26). All candidate sections above are final for this pass.
