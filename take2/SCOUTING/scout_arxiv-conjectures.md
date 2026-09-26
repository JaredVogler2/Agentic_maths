# take2 scouting report: recent arXiv conjectures on finite objects (counterexample factory)

Scout: arXiv-conjectures scout (take2 cycle, Prompt2 sections 1, 4, 22)
Date: 2026-09-26
Status of this file: IN PROGRESS (written incrementally; a section is final once it appears here)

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
(filled in at the end; see the per-candidate sections below)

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

