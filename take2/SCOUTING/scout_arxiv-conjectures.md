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

