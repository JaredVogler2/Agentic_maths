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


### Candidate OEIS-COVWORD — shortest cyclic / linear covering words for (n-2)-subsets of an n-set (A317194, A317195): next terms and a general formula

- **Exact statement.** Fix k = n - 2. A cyclic (resp. linear) word w over [n] *covers* a k-subset S if some window of k
  cyclically (resp. linearly) consecutive letters of w has letter set exactly S (so the window letters are distinct).
  A317194(n) = minimum cyclic length, A317195(n) = minimum linear length. Known: A317194(3..7) = 3, 8, 13, 21, 28;
  A317195(3..8) = 3, 8, 13, 20, 29, 38 (keyword `more`; entries last edited 2018-08-01). Open finite targets:
  (a) A317194(8) and A317195(9) (and beyond); (b) a closed formula or tight bounds for c_{n,n-2} for all n (Stevens et al.
  2002 settled only the packing analogue for k = n - 2, per the search summary below); (c) resolve the definitional split
  found in the pilot below (strict vs loose windows), which changes the values already at n = 6.
- **Source.** OEIS A317194 https://oeis.org/A317194 and A317195 https://oeis.org/A317195 (N. J. A. Sloane, 2018; text
  fetched via oeis.org fmt=text 2026-09-26), both citing B. Stevens, P. Buskell, P. Ecimovic, C. Ivanescu, A. M. Malik,
  A. Savu, T. S. Vassilev, H. Verrall, B. Yang, Z. Zhao, "Solution of an outstanding conjecture: the non-existence of
  universal cycles with k = n - 2", Discrete Math. 258 (2002) 193-204 (paper not read; a search summary on 2026-09-26 says
  it proves non-existence of Ucycles for k = n - 2, cyclic packing number p_{n,n-2} = n and linear packing number 3n - 6).
  Asymptotic context: M. Dębski, Z. Lonc, "Universal cycle packings and coverings for k-subsets of an n-set", Graphs Combin.
  32 (2016), DOI 10.1007/s00373-016-1727-6 (open access; PDF text read 2026-09-26). It defines an (n,k)-Ucycle covering as a
  cyclic sequence in which "every k-subset of [n] appears ... at least once as a subsequence of consecutive terms", proves
  c_{n,k} = C(n,k) + O(n^{floor(k/2)}) for fixed k, and poses Problems 1-2 (only asymptotic questions; no small-value table).
- **Source date.** 2002 (values presumably computed then); OEIS entries 2018.
- **Area.** Combinatorics on words / universal cycles / covering designs (enumerative-extremal).
- **Last confirmed open-status date.** 2026-09-26: OEIS still lists only the 5 + 6 terms above with keyword `more`; one web
  search (2026-09-26) for covering Ucycles with k = n - 2 found only Stevens et al. (2002) and Dębski–Lonc (2016), neither of
  which gives more small values in the parts read. Searching was light (one query), so this is weak evidence.
- **Strongest known result.** The five cyclic and six linear values above; the non-existence of Ucycles for k = n - 2 gives
  A317194(n) > C(n,2); asymptotically c_{n,k} = C(n,k) + O(n^{floor(k/2)}) for fixed k (not informative when k = n - 2).
- **Known computational range.** Cyclic n <= 7, linear n <= 8 (2002-era computation, presumably).
- **Relevant algorithms.** Direct SAT encoding (letter variables per position, window-covers-subset indicators, one clause per
  subset), symmetry breaking by rotation plus relabelling (window 0 reads 1..k), cube-and-conquer for the UNSAT side,
  local search / tabu for upper bounds, and constructive families from the n <= 8 optima.
- **Likely certificate type.** Upper bound: the word (checked in microseconds by listing its windows). Lower bound: DRAT/LRAT
  UNSAT proof of the next shorter length, checked with drat-trim / cake_lpr.
- **Estimated computational cost.** n = 8 cyclic: plain CaDiCaL found no word at L = 36 or 37 within 40 s each (pilot
  below), so it needs better symmetry breaking or local search. That is probably CPU-hours, not CPU-years. UNSAT proofs for
  n = 8 may take CPU-days, and n >= 9 is harder.
- **Estimated conceptual difficulty.** Low for new terms; medium for a general formula / construction family with matching
  lower bound.
- **Obvious attack vectors.** (1) SAT with stronger symmetry breaking plus incremental length search; (2) lift the n = 7 optimal
  words to n = 8 by inserting the new letters; (3) a counting lower bound (each window change swaps one letter, so the
  non-covering "wasted" windows needed to route between pair-complements can be bounded from below); (4) do both definitions.
- **Publication potential.** Low-to-moderate: new OEIS terms alone are Tier D. A formula for c_{n,n-2} (and the linear
  analogue) with matching constructions and lower bounds would be a short paper (Discrete Math. Lett., Australas. J. Combin.,
  Integers). Clarifying the strict/loose definitions and giving both tables is a useful erratum-style note.
- **Prior-art risk.** LOW-MEDIUM. The entries have been dormant since 2018 and the topic is niche. But the 2002 paper may
  already contain more values or bounds than OEIS lists (it was not read). A universal-cycle specialist (Hurlbert, Jackson,
  Stevens, Sawada's debruijnsequence.org) may hold unpublished data. Read Stevens et al. (2002) before any claim.
- **Qualitative U(P).** MEDIUM for (a)+(c): cheap exact verifier, explicit certificates, small SAT instances, dormant area.
  The ceiling is low (small result), which caps the value. MEDIUM-LOW for (b) unless the n <= 9 data suggest a clean
  pattern.
- **Target type.** finite-extension + construction (upper bounds) + theorem (formula).
- **Pilot (EXPERIMENTAL_OBSERVATION, 2026-09-26, about 15 CPU-min total, CaDiCaL 1 thread; scratchpad code `covword/cw.py`,
  independent window checker `covword/check.py`; not committed).**
  * Strict model (every window of k consecutive letters must have k distinct letters, i.e. the word is a sequence of
    k-subsets): it reproduces OEIS exactly where decided. Cyclic n = 5: 12 UNSAT / 13 SAT; n = 6: 20 UNSAT / 21 SAT;
    n = 7: 27 UNSAT (100 s) / 28 SAT. Linear n = 6: 19 UNSAT / 20 SAT; n = 7: 29 SAT, 28 undecided in 150 s. n = 8
    cyclic: L = 36 and L = 37 both undecided in 40 s each.
  * Loose model (windows with a repeated letter allowed but cover nothing; this is the literal Dębski–Lonc definition):
    **shorter words exist.** Cyclic n = 6, k = 4, length 20: `12345626431562321645`. Cyclic n = 7, k = 5, length 27:
    `123451376241527134652734756`. The independent checker confirms both cover all C(n,n-2) subsets. So the values
    A317194(6) = 21 and A317194(7) = 28 are correct only under the strict definition, which the OEIS entry does not state.
    Whether 20 and 27 are optimal in the loose model is undecided (cyclic n = 6 loose at L = 19 not run; linear n = 6 loose at
    L = 19 undecided in 100 s). This is an observation about definitions, not a claimed error, until Stevens et al.'s
    definition is read.

### Candidate OEIS-QUEENDOM — queen domination number of the 26 x 26 board: can 13 queens dominate? (A075458 a(26) in {13, 14})

- **Exact statement.** gamma(Q_n) = minimum number of queens that occupy or attack every square of the n x n board.
  A075458 lists a(1..25) = 1,1,1,2,3,3,4,5,5,5,5,6,7,8,9,9,9,9,10,11,11,12,12,13,13. For n = 26 the lower bound
  ceil(n/2) = 13 holds (Finozhenok–Weakley 2007; true for all n except 3 and 11), and a dominating set of 14 queens is known
  (Kamenetsky's file). So a(26) in {13, 14}. Existential form: **is there a set of 13 queens dominating the 26 x 26 board?**
  One board settles a(26) = 13. "No" needs an exhaustive (UNSAT) proof. Further open even n (28, 30, ...) have the same
  form, with a(n) in {n/2, n/2 + 1} proved for n <= 132 except 3, 11 (Östergård–Weakley 2001, as stated in OEIS).
- **Source.** OEIS A075458 https://oeis.org/A075458 (text fetched 2026-09-26; revision #108, 2026-01-25; terms still end
  at a(25)); D. Kamenetsky, best known boards for n <= 26, https://oeis.org/A075458/a075458.txt (2019; lists "a(26)<=14");
  P. R. J. Östergård, W. D. Weakley, "Values of domination numbers of the queen's graph", Electron. J. Combin. 8 (2001) R29;
  W. H. Bird, "Computational methods for domination problems", PhD thesis, U. Victoria (2017), Table 5.1 (source of
  a(20)-a(24); not read); J. Lauri, Disc. Math. Lett. 16 (2025) 94-99 (cited in OEIS; not read).
  Current activity: T. Rostami, C. Bright, "Queen domination by SAT solving", arXiv:2508.11945 (v1 2025-08-16,
  v2 2026-07-29), https://arxiv.org/abs/2508.11945 (abstract and v2 HTML fetched 2026-09-26). It is a proof-producing
  SAT + cube-and-conquer framework that enumerates all minimum dominating sets up to isomorphism for n <= 19, corrects the
  previous n = 16 enumeration and "resolve[s] the previously open case n = 19" (of the enumeration). n = 19 took about
  171,575 s to enumerate plus 252,706 s to verify the proof (86.5 GB); n >= 26 is not discussed.
  Also seen, not read: "An explicit 82-queen covering of the 163 x 163 board and its asymptotic implication",
  arXiv:2608.22468 (Aug 2026), and arXiv:2604.03793 (3D queen domination, 2026).
- **Source date.** 1926 (Sainte-Laguë); 2001 (Östergård–Weakley ranges); 2017 (Bird); 2019 (Kamenetsky); 2025-2026 (SAT).
- **Area.** Chessboard domination / graph domination; enumerative combinatorics (OEIS).
- **Last confirmed open-status date.** 2026-09-26: OEIS (Jan 2026 revision) has no a(26); Rostami–Bright v2 (Jul 2026)
  stops at n = 19; one web search (2026-09-26) found no paper giving gamma(Q_26).
- **Strongest known result.** Exact values n <= 25; 13 <= gamma(Q_26) <= 14; ceil(n/2) <= gamma(Q_n) <= ceil(n/2) + 1 for
  n <= 132 except 3, 11. Known n/2 solutions exist for even n = 4, 6, 10, 12, 18, 20, 22, 24. n = 8, 14, 16 need n/2 + 1.
- **Known computational range.** Exact to n = 25; full enumeration of optimal sets to n = 19 (2025-26, proof-producing).
- **Relevant algorithms.** SAT with row/column/diagonal auxiliary variables (Rostami–Bright encoding); ILP; symmetry breaking by
  the dihedral group; structural lemmas for size-n/2 dominating sets on even boards (Weakley-type "occupied lines" counting
  restricts which rows, columns and diagonals can be empty); local search (Kamenetsky's Java program is on OEIS).
- **Likely certificate type.** If 13 suffice: the 13 positions (checked in microseconds). If not: an UNSAT proof (DRAT/LRAT),
  which is likely very large.
- **Estimated computational cost.** The existence search is cheap per attempt (SAT/local search on 676 cells), but earlier
  heuristics (Kamenetsky 2019; presumably Bird 2017) did not find 13, so success is uncertain. An UNSAT proof at n = 26 is
  likely far beyond the n = 19 enumeration (days of CPU plus 86 GB of proof), and probably infeasible on 4 CPUs unless
  structural lemmas cut the space dramatically.
- **Estimated conceptual difficulty.** Low for the existence search; medium-high for a structural reduction that would make
  the UNSAT side feasible.
- **Obvious attack vectors.** (1) CP-SAT/CaDiCaL on "13 queens dominate 26 x 26" with dihedral symmetry breaking plus
  cardinality constraints on empty lines (an n/2 set must leave few rows/columns uncovered, and every square in an
  unoccupied row must be hit by columns/diagonals); (2) seeded local search from the n = 20, 22, 24 optimal patterns;
  (3) prove structural lemmas first (which line-occupancy patterns an n/2-dominating set of an even board admits), then
  run SAT per pattern.
- **Publication potential.** A 13-queen board would settle a(26) and be an OEIS/short-note result. Proving a(26) = 14 with a
  certified proof would be a solid computational paper (SAT-conference / Electron. J. Combin. style), Tier C.
- **Prior-art risk.** MEDIUM-HIGH. Curtis Bright's group (SAT + proof certificates) revised its queen-domination paper in
  July 2026 and is the natural party to push to n >= 20; other 2026 queen-covering papers are appearing. Scooping risk is real.
- **Qualitative U(P).** MEDIUM-LOW. The existence side is cheap to try, and a hit is decisive with a trivial verifier. But the
  failure of earlier heuristics makes existence doubtful, the UNSAT side is expensive, and an expert SAT group is active.
- **Target type.** counterexample-style existential (13-queen board) + finite-extension (exact value).
- **Note.** The earlier run of this scout was working on this candidate when the usage limit hit (it had fetched the OEIS
  entry and Kamenetsky's file). No computation was done for it.
