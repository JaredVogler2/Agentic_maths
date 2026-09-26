# take2 scouting report: OEIS conjectures and integer sequences (recurrences, partitions, permutation patterns, enumerative combinatorics)

Scout: OEIS / integer-sequences scout (take2 cycle, Prompt2 sections 1, 4, 22)
Date: 2026-09-26
Status of this file: IN PROGRESS (written incrementally; sections are appended as soon as each candidate is checked)

Provisional keys only (prefix `OEIS-`). No `T2-Nxx` IDs are assigned here; those are assigned later in
`SCOUTING/CANDIDATE_POOL.md`. No bare repository `Pxx` names are used for take2 problems.

Excluded by instruction (repository problems): Baillie-PSW (T2-R01), rational Diophantine septuple (T2-R02),
Earth-Moon (T2-R03), the two IRDCS covering problems (T2-R04, T2-R05), Gog-Magog (T2-R06).
Also avoided: candidates already covered by the sibling scouts `scout_numbertheory.md` and `scout_graphs.md`.

Claim labels follow Prompt2 sections 12-13. Everything in this file is a literature/status assessment, not a
mathematical claim. "Open as of <date>" means only: no resolution was found by the searches listed; it never
means novelty is established (NOVELTY_REQUIRES_EXPERT_REVIEW applies to every candidate before any claim).
Any numbers produced by quick pilots in this pass are labelled EXPERIMENTAL_OBSERVATION.

## Environment assumed for cost estimates
4 shared CPUs, 15 GB RAM; python3 + ortools/pysat/networkx/sympy/gmpy2; cadical; nauty; gcc/g++; cargo; PARI/GP (gp CLI).
No cypari2.

## Index of candidates
| provisional key | section title | target type | U(P) |
|---|---|---|---|
| (filled in as candidates are appended) | | | |

## Candidates

(appended below, one section per candidate)

### Candidate OEIS-SUPERSEQ — shortest word containing every permutation of [n] as a subsequence (A062714): a(10) and constructions below Radomirović

- **Exact statement.** a(n) = minimum length L of a word w in {1..n}^L such that every permutation of {1..n} occurs in w
  as a (not necessarily contiguous) subsequence. Known: a(1..9) = 1, 3, 7, 12, 19, 28, 39, 52, 66.
  Open sub-targets (each finite):
  (a) upper bound: exhibit a word of length <= 82 for n = 10 (best published bound is Radomirović's
      ceil(n^2 - 7n/3 + 19/3) = 83 at n = 10; the old Karp/Kleitman–Kwiatkowski value n^2 - 2n + 4 = 84);
  (b) exact value a(10) (needs an exhaustive lower-bound search);
  (c) structure: the n = 9 optimum (66) already beats Radomirović's bound (67) by one; does the optimal n = 9 structure
      generalise to a new explicit family with a better lower-order term?
- **Source.** OEIS A062714, https://oeis.org/A062714 (text fetched 2026-09-26): a(5)-a(7) Newey 1973; "a(8) (using A136094)
  from Pontus von Brömssen, Aug 18 2025"; "a(9) computed by Vitaliy Garnashevich, Oct 10 2025"; Hillier's conjectured
  formula a(n) = A337300(n) marked false at n = 8. S. Radomirović, "A construction of short sequences containing all
  permutations of a set as subsequences", Electron. J. Combin. 19(4) (2012) #P31,
  https://www.combinatorics.org/ojs/index.php/eljc/article/view/v19i4p31 (cited via OEIS, accessed 2026-09-26).
  O. Tan, "Skip letters for short supersequence of all permutations", arXiv:2201.06306 (2022) (cited via OEIS).
  O. Tan, "Conjecture on supersequence lower bound related to Connell sequence", arXiv:2501.11386 (20 Jan 2025),
  https://arxiv.org/abs/2501.11386 (abstract fetched 2026-09-26: proves the minimum for n = 8 is 52 and disproves the
  "partial sums of the geometric Connell sequence" lower-bound conjecture). M. Engen, V. Vatter, "Containing all
  permutations", Amer. Math. Monthly 128 (2021) 4-24, arXiv:1810.08252 (abstract fetched 2026-09-26; section 4 covers this
  problem). Search-engine summary (2026-09-26, not read in full) attributes a 2025 lower bound n^2 - C n^{55/32} to
  Plaxton–Tan. Löffler–Raichel, arXiv:2502.03633 (2025) and arXiv:2601.19453 (2026) cite the problem for CS applications.
- **Source date.** 1972-73 (Karp via Knuth; Newey); 2012 (Radomirović); 2022-2025 (Tan); 2025 (a(8), a(9) in OEIS).
- **Area.** Enumerative / extremal combinatorics on words; permutation patterns.
- **Last confirmed open-status date.** 2026-09-26: OEIS A062714 lists terms only through a(9) (no a(10), no n = 10 bound
  better than Radomirović's); web searches for "a(10)" / 2025-2026 work found nothing newer. Not in DeepMind Formal
  Conjectures and not among the 492 OEIS Open benchmark conjectures (repositories cloned and grepped 2026-09-26).
- **Strongest known result.** Exact values n <= 9; general upper bound ceil(n^2 - 7n/3 + 19/3) (Radomirović 2012) and
  Tan's (2022) family ceil(n^2 - (5s-3)n/(2s-1) + (2s^2+9s-7)/(2s-1)) for infinitely many n; lower bound n^2 - o(n^2)
  (Kleitman–Kwiatkowski; 2025 improvement reported for Plaxton–Tan).
- **Known computational range.** n <= 9 exact (n = 8: Tan 2025 and von Brömssen 2025; n = 9: Garnashevich 2025, method not
  published in OEIS).
- **Relevant algorithms.** Exact containment test by a subset DP: with next(p, x) = first position > p holding x,
  g(empty) = 0 and g(S) = max over x in S of next(g(S \ {x}), x); w contains all permutations iff g([n]) <= |w|
  (next is monotone, so the worst ordering decomposes). This costs about 2^n * n steps (about 10^4 for n = 10). Counting
  uncovered permutations uses a DP over (subset, end position). Local search / simulated annealing / beam search over
  words; SAT/CP encodings of the DP; exhaustive branch-and-bound over prefixes with dominance on the g-vector for the
  exact value.
- **Likely certificate type.** Upper bound: the word itself (verification takes milliseconds). Exact value: an exhaustive
  search log, or a SAT/UNSAT proof (DRAT) for "no word of length 81 or 82".
- **Estimated computational cost.** (a): CPU-minutes to CPU-hours of local search (pilot below). (b): unknown; a(9) was
  done in 2025 by one contributor, so a(10) may be days to weeks with a good dominance-pruned search, and may be infeasible
  on 4 CPUs.
- **Estimated conceptual difficulty.** Low for (a); medium for (b) (search design); medium-high for (c).
- **Obvious attack vectors.** (1) SA/tabu with the exact DP objective for n = 10 at L = 82 and 81; (2) seeded search from
  Radomirović/Tan words and from "lifting" an optimal n = 9 word; (3) exact search with prefix-state dominance (states =
  vectors g(S)); (4) study the set of all optimal n = 8 and n = 9 words for a pattern.
- **Publication potential.** A new upper bound a(10) <= 82 on its own is only an OEIS-level note. The exact a(10), plus a
  new infinite construction family, would be a solid short paper (Electron. J. Combin. / Discrete Math. level), Tier C + D.
- **Prior-art risk.** MEDIUM-HIGH. The problem is small-community but ACTIVE: von Brömssen and Garnashevich extended
  OEIS in Aug/Oct 2025, and Tan published in 2022 and 2025. One of them may already hold unpublished n = 10 bounds. A
  2026 search result listed a multi-agent LLM paper (arXiv:2605.19338, not read) near this query, so AI-lab attention
  is possible but unconfirmed.
- **Qualitative U(P).** MEDIUM-HIGH for sub-target (a)+(c): verification is essentially free and the certificate is
  explicit. The objective function is cheap and exact, so modern local search can plausibly beat a 2012 construction at
  n = 10. MEDIUM for (b). Main discount: an active 2025 community.
- **Target type.** construction (upper bound) + finite-extension (exact value).
- **Pilot (EXPERIMENTAL_OBSERVATION, 2026-09-26, about 1.5 CPU-min).** Plain simulated annealing from a uniformly random
  word (C, exact uncovered-count DP over subset x position, point and swap moves, about 4,000 evaluations/s) ran 45 s per
  run. It reached best = 58 uncovered permutations for n = 9 at L = 66, and 12 uncovered at L = 67. It found neither the
  known optimum (66) nor Radomirović's length (67). So sub-target (a) is not a "free" local-search win: it needs
  structured seeding (Radomirović/Tan words, n = 9 optima), insert/delete moves, or an exact prefix-state search.
  n = 10 was not attempted. Pilot code: scratchpad only (not committed).

