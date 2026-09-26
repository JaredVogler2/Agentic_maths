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

