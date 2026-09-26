# take2 scouting report: OEIS conjectures and integer sequences (recurrences, partitions, permutation patterns, enumerative combinatorics)

Scout: OEIS / integer-sequences scout (take2 cycle, Prompt2 sections 1, 4, 22)
Date: 2026-09-26
Status of this file: COMPLETE for this pass (written incrementally; resumed once after a usage-limit cut-off, 2026-09-26). Index rows are in ranked order.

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
| OEIS-BULGARIAN | Bulgarian solitaire basin sizes: Pham's geometric-growth conjecture | counterexample (theorem if it survives) | MEDIUM-HIGH (test) / MEDIUM (theorem) |
| OEIS-SUPERSEQ | shortest word containing all permutations of [n] as subsequences (A062714), n = 10 | construction + finite-extension | MEDIUM-HIGH (bound + structure) / MEDIUM (exact a(10)) |
| OEIS-COVWORD | shortest covering words for (n-2)-subsets (A317194, A317195) | finite-extension + construction + theorem | MEDIUM |
| OEIS-QUEENDOM | queen domination of the 26 x 26 board (A075458 a(26) in {13, 14}) | existential + finite-extension | MEDIUM-LOW |
| OEIS-SUPERPATTERN | shortest 7-superpattern (A342474 a(7)) | construction (+ finite-extension) | MEDIUM-LOW |
| OEIS-DETSPEC | is 739 the determinant of an 11 x 11 {0,1}-matrix? (A013588 a(11)) | existential / nonexistence | MEDIUM-LOW |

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
  n <= 132 except 3, 11. Among even n <= 24, a(n) = n/2 only for n = 4, 6, 10, 12, 18. For n = 8, 14, 16, 20, 22 and 24,
  a(n) = n/2 + 1 (read off the OEIS terms; for 20, 22, 24 Bird's 2017 thesis supplied the values that the 2019 heuristic
  file had only as upper bounds). So the recent even cases all needed n/2 + 1. The likely answer is a(26) = 14, and settling
  it probably needs the hard nonexistence side.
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
  unoccupied row must be hit by columns/diagonals); (2) seeded local search from the n = 18 (n/2) optimal patterns and from Kamenetsky's 14-queen board;
  (3) prove structural lemmas first (which line-occupancy patterns an n/2-dominating set of an even board admits), then
  run SAT per pattern.
- **Publication potential.** A 13-queen board would settle a(26) and be an OEIS/short-note result. Proving a(26) = 14 with a
  certified proof would be a solid computational paper (SAT-conference / Electron. J. Combin. style), Tier C.
- **Prior-art risk.** MEDIUM-HIGH. Curtis Bright's group (SAT + proof certificates) revised its queen-domination paper in
  July 2026 and is the natural party to push to n >= 20; other 2026 queen-covering papers are appearing. Scooping risk is real.
- **Qualitative U(P).** MEDIUM-LOW. The existence side is cheap to try, and a hit is decisive with a trivial verifier. But the
  failure of earlier heuristics, and the fact that n = 20, 22, 24 all need n/2 + 1, make a 13-queen board unlikely. The
  probable answer (a(26) = 14) needs an expensive certified UNSAT proof, and an expert SAT group is active.
- **Target type.** counterexample-style existential (13-queen board) + finite-extension (exact value).
- **Note.** The earlier run of this scout was working on this candidate when the usage limit hit (it had fetched the OEIS
  entry and Kamenetsky's file). No computation was done for it.

### Candidate OEIS-BULGARIAN — Bulgarian solitaire basin sizes: Pham's geometric-growth conjecture |O_{P^k}| = c_P^{k-1} |O_P| (counterexample-first)

- **Exact statement.** Bulgarian solitaire B maps a partition mu of n to lambda = (the parts mu_i - 1 that are >= 1) together
  with a new part l(mu). Brandt: the recurrent cycles for n = C(m,2) + r correspond to binary necklaces of length m with r
  black beads. For a necklace N, O_N is its orbit (basin): all partitions whose trajectory ends in the cycle labelled N.
  Pham's conjecture (thesis Conjecture 3.1.4): for every primitive necklace P with |P| >= 3 there is an integer c_P
  such that |O_{P^k}| = c_P^{k-1} |O_P| for all k >= 2. Moreover c_P = c_{P'} when P' swaps black and white. Conjecture 3.1.3
  gives the data-based constants c_P = 15 (P = BWWW, BBBW), 10 (BBWW), 17 (WBWBW, BWBWB), 27 (BBWWW, WWBBB),
  44 (BWWWW, WBBBB). This is a universal statement, so one exact orbit size refutes it. Related conjectures in the same
  source: 3.2.5 (the denominator of the limiting depth generating function H_P(x) has degree exactly |P|) and 3.3.3
  (lambda in O_{P^k} have length <= |P| k / 2 + gamma_P). The companion arXiv paper states the conjecture that H_P and
  H_{P*} share a denominator.
- **Source.** Nhung Pham, "Combinatorics of Bulgarian Solitaire", Univ. of Minnesota honors (senior) thesis,
  https://www-users.cse.umn.edu/~reiner/HonorsTheses/NhungPham_thesis.pdf (text read 2026-09-26; no date seen in the text
  read, latest references 2017). N. Pham, "Limiting behavior in growth of Bulgarian Solitaire orbits", arXiv:2208.14496
  (v1 2022-08-30, no journal reference listed), https://arxiv.org/abs/2208.14496 (abstract fetched 2026-09-26).
  A. J. Harris, S. Nguyen, "Bulgarian Solitaire: a new representation for depth generating functions", arXiv:2308.05321
  (2023-08-10), Australas. J. Combin. 93 (2025) 224-, https://arxiv.org/abs/2308.05321 (abstract fetched 2026-09-26). It
  proves "two instances of Pham's conjecture" on shared denominators; it does not address the orbit-size growth conjecture.
  Background: J. Brandt (1982) cycle classification; Eriksson–Jonsson (triangular case); "The Bulgarian solitaire and the
  mathematics around it", arXiv:1503.00885 (survey, not read); "Floridian Solitaire", arXiv:2608.08313 (Aug 2026,
  variant, not read).
- **Source date.** Thesis about 2021-22; arXiv 2022; partial progress 2023/2025.
- **Area.** Integer partitions; finite dynamical systems on partitions; necklaces (enumerative combinatorics).
- **Last confirmed open-status date.** 2026-09-26: one web search found the thesis, Pham (2022) and Harris–Nguyen (2023/2025)
  and nothing that settles 3.1.4. Weak evidence: only one search, and the Reiner-student community may hold unpublished data.
- **Strongest known result.** Rationality of H_P(x) with degree bounds (Pham 2022); exact limit for P = BW (Chebyshev
  T_k(2) orbit sizes for (BW)^k, per search summary); two shared-denominator instances (Harris–Nguyen). Per the thesis,
  the orbit-size data behind 3.1.3 used full enumeration of all partitions of n in Sage. That capped them at small k: no data
  for |P| > 6, or for |P| in {5, 6} with k > 3. So each c_P is fitted from very few values of k.
- **Known computational range.** Thesis data only: roughly k <= 3 for |P| = 5, 6 and small k for |P| = 4. Its remark: for
  (BWWWW)^4 one "need[s] to work with the set of partitions of n = 194, which has approximately 2.45 x 10^12 elements".
- **Relevant algorithms.** Backward preimage search. lambda has one preimage for each distinct part value c of lambda with
  c >= l(lambda) - 1 (that part is taken as the new pile l(mu); the other parts get +1, padded with ones). So a DFS from the
  cycle counts |O_N| in time proportional to |O_N|, not p(n). If 3.1.3 is right the orbits are small: for P = BWWW,
  |O_P| = p(7) = 15 and the prediction is |O_{P^4}| = 15^4 = 50,625 at n = C(16,2) + 4 = 124. For (BWWWW)^4 at n = 194 it is
  44^3 * p(11) = 4.8 x 10^6. So a C or Python program can test k = 4..8 for every primitive P with |P| <= 8 in
  CPU-minutes to CPU-hours. Independent check: full forward enumeration of partitions for the smaller n.
- **Likely certificate type.** Exact orbit sizes. A counterexample is a pair (P, k) whose |O_{P^k}| differs from
  c_P^{k-1}|O_P| (with c_P forced by k = 2), confirmed by two independent implementations. If the data support the
  conjecture, a proof may come from a transfer-matrix / rational-generating-function argument extending Pham's
  rationality theorem.
- **Estimated computational cost.** Very low for the counterexample search (CPU-minutes to CPU-hours), given the backward
  search above (not yet piloted: this pass's compute budget was spent on OEIS-COVWORD).
- **Estimated conceptual difficulty.** Low for testing; medium for a proof of geometric growth with explicit c_P.
- **Obvious attack vectors.** (1) Implement backward orbit counting and tabulate |O_{P^k}| for all primitive P with |P| <= 8,
  k <= 8 (cross-check with forward enumeration for n <= 90); (2) test 3.1.3 constants and the color-swap symmetry; (3) if the
  ratios stabilise, guess a transfer matrix whose Perron root is c_P and prove it; (4) test 3.2.5 and 3.3.3 on the same data.
- **Publication potential.** A counterexample would be a short note (Tier D). A proof of geometric growth with a formula for
  c_P (and so the partition-function decomposition mentioned in the thesis, Remark 3.1.5) would be a solid combinatorics
  paper (Electron. J. Combin. / Australas. J. Combin.), Tier C.
- **Prior-art risk.** LOW-MEDIUM. The topic is niche and the source is a student thesis. But the Reiner REU/honors ecosystem is
  active (Harris–Nguyen 2023; Floridian Solitaire 2026), and someone may already have run the backward computation
  unpublished. Before any claim, check whether Pham's 2022 arXiv paper restates 3.1.4 and read arXiv:2608.08313.
- **Qualitative U(P).** MEDIUM-HIGH for the computational test: very cheap, exact and decisive either way, and a universal
  conjecture fitted on two or three data points is fragile. MEDIUM for the theorem. Main discounts: modest mathematical
  weight, and the credibility of a thesis-level source.
- **Target type.** counterexample (or theorem if it survives).

### Candidate OEIS-SUPERPATTERN — shortest 7-superpattern (A342474 a(7)): explicit short 7-superpatterns and the exact value

- **Exact statement.** A342474(n) = minimum length of a permutation that contains every permutation of length n as a pattern
  (an n-superpattern). Known a(1..6) = 1, 3, 5, 9, 13, 17. Open: a(7). Sub-targets: (a) an explicit 7-superpattern that is
  shorter than the general bounds (length <= 24; see below); (b) the exact a(7), which needs a certified exhaustive lower
  bound.
- **Source.** OEIS A342474 https://oeis.org/A342474 (text fetched 2026-09-26; revision #15, 2021-03-26; keyword `more`).
  M. Engen, V. Vatter, "Containing all permutations", Amer. Math. Monthly 128 (2021) 4-24, arXiv:1810.08252, section 6
  (ar5iv HTML fetched 2026-09-26 via a summariser). The summary says a length-17 6-superpattern is due to Arnar Arnarson
  (private communication) and "computations have shown that no shorter permutation is universal" for length 6. The same
  summary garbled other numbers, so this attribution must be re-read in the paper before being cited. Z. Chroman, M. Kwan,
  M. Singhal, "Lower bounds for superpatterns and universal sequences", JCTA 182 (2021), arXiv:2004.02375 (cited via OEIS).
  T. Scheuerle, OEIS A371822 (2024): a greedy insertion rule maximising pattern density, whose first 13 rows contain
  shortest k-superpatterns for k <= 5; "the next [shortest superpattern] will be expected in row 17".
- **Source date.** 1999 (Arratia), 2009 (Miller), 2018-2021 (Engen–Vatter; Chroman–Kwan–Singhal), 2021 (OEIS entry), 2024
  (Scheuerle).
- **Area.** Permutation patterns / extremal enumerative combinatorics.
- **Last confirmed open-status date.** 2026-09-26: OEIS unchanged since 2021 (no a(7)); two web searches (2026-09-26) returned
  only superpermutation (substring) results and nothing on 7-superpatterns.
- **Strongest known result.** Upper bound ceil((n^2+1)/2) (Engen–Vatter), which is 25 at n = 7; Miller n(n+1)/2 = 28.
  Lower bound (1.000076) n^2/e^2 asymptotically (Chroman–Kwan–Singhal). Elementary: deleting the maximum entry of an
  (n+1)-superpattern leaves an n-superpattern (extend each n-pattern by a new final maximum), so a(7) >= a(6) + 1 = 18.
  The counting bound C(L,7) >= 7! gives only L >= 15.
- **Known computational range.** Exact for n <= 6.
- **Relevant algorithms.** Verifier: enumerate the C(L,7) <= C(25,7) = 480,700 subsequences and collect patterns
  (milliseconds). Search: simulated annealing / tabu on permutations (objective = number of missing 7-patterns); seeds from
  Scheuerle's golden-ratio permutations (A371822, A194832) and the Engen–Vatter construction. Exact lower bound: branch and
  bound over permutations with pattern-containment pruning, or SAT with order variables. Likely infeasible at L around
  20-22 without a new idea (brute force is 20! ~ 2 x 10^18 before symmetry).
- **Likely certificate type.** Upper bound: the permutation (trivial check). Exact value: exhaustive-search log / UNSAT proof.
- **Estimated computational cost.** (a): CPU-minutes to CPU-hours (the first step is just checking which rows of A371822 are
  7-superpatterns). (b): unknown, probably far beyond 4 CPUs.
- **Estimated conceptual difficulty.** Low for (a); high for (b).
- **Obvious attack vectors.** As above; also compare with OEIS-SUPERSEQ (same survey, same "contain all permutations"
  family): one local-search framework can serve both.
- **Publication potential.** Low on its own (an OEIS-level upper bound). Tier D unless a(7) is settled or a better
  explicit family (lower-order term below (n^2+1)/2) emerges.
- **Prior-art risk.** LOW-MEDIUM: the entry has been dormant since 2021. Engen, Vatter, Arnarson or Scheuerle may hold
  unpublished n = 7 data.
- **Qualitative U(P).** MEDIUM-LOW: excellent verifier and certificate, cheap search, but low value unless the exact value or
  a new family follows.
- **Target type.** construction (+ finite-extension for the exact value).

### Candidate OEIS-DETSPEC — smallest positive integer that is not the determinant of an 11 x 11 (0,1)-matrix (A013588 a(11): is 739 a determinant?)

- **Exact statement.** A013588(n) = smallest positive integer that is not the determinant of any n x n {0,1}-matrix. Known
  a(1..10) = 2, 2, 3, 4, 6, 10, 19, 41, 103, 269. OEIS comment (H. Pfoertner, 2020-01-03): "The first term needing
  verification is a(11) >= 739. a(12) = 2173 has been verified by Brent, Orrick, Osborn, and Zimmermann in 2010. Lower
  bounds for the next terms: a(13) >= 6739, a(14) >= 21278, a(15) >= 69259, a(16) >= 230309."
  Target: decide whether 739 is the determinant of an 11 x 11 {0,1}-matrix. Equivalently, whether some 12 x 12 +-1 matrix
  has |det| = 2^11 * 739 = 1,513,472. "Yes" gives a(11) >= 740 and the search moves to the next gap. "No" gives a(11) = 739.
- **Source.** OEIS A013588 https://oeis.org/A013588 (text fetched 2026-09-26; revision #52, 2025-07-10). Values a(7)-a(9) by
  M. Živković, a(10) by W. P. Orrick (per OEIS). R. Shah (2022) gives an exponential lower bound a(n) >= 2^n/(201n) (OEIS
  comment 2025). Related methods: R. P. Brent, W. Orrick, J. Osborn, P. Zimmermann, "Maximal determinants and saturated
  D-optimal designs of orders 19 and 37", arXiv:1112.4160; survey arXiv:2104.06756 (2021). A 2022 paper "Theoretical
  construction and algorithms specifying determinants of +-1 matrices of the spectrum" (Taylor & Francis,
  doi:10.1080/27684830.2022.2088079) returned HTTP 403 and was NOT read; it may already bear on this question.
- **Source date.** 1990s-2006 (spectrum computations), 2010 (a(12)), 2020 (bounds comment).
- **Area.** Determinant spectra of {0,1}/{+-1} matrices; enumerative/extremal matrix combinatorics.
- **Last confirmed open-status date.** 2026-09-26: OEIS revision of July 2025 still lists 10 terms and the 2020 comment. One web
  search (2026-09-26) found no statement that a(11) was determined, but the 2022 T&F paper above was unreadable.
  Status is PROVISIONAL until that paper is read.
- **Strongest known result.** Spectrum complete for n <= 10 ({0,1}) / +-1 order <= 11; a(11) >= 739; a(12) = 2173.
- **Known computational range.** Full spectra to n = 10 (about 2006); partial beyond.
- **Relevant algorithms.** Yes side: hill climbing / simulated annealing over 11 x 11 {0,1}-matrices targeting det = 739,
  plus structured families (bordered circulants, near-Hadamard perturbations, row operations from known matrices with nearby
  determinants). No side: Gram-matrix enumeration as in Brent–Orrick–Osborn–Zimmermann. G = R R^T for 12 x 12 +-1 R must
  have det G = (2^11 * 739)^2, diagonal 12, and entries in a restricted congruence class; enumerate the candidate G and show
  none decompose. It is unclear how far below the maximal determinant (1458 * 2^11) this stays feasible, since 739 is about
  0.51 of the maximum.
- **Likely certificate type.** Yes: one 11 x 11 {0,1}-matrix (exact integer determinant, microseconds). No: an exhaustive
  Gram-matrix case analysis with independently re-run code.
- **Estimated computational cost.** Yes-side search: CPU-minutes to CPU-hours per attempt (the experts presumably tried hard,
  which lowers the prior). No-side: unknown, possibly large.
- **Estimated conceptual difficulty.** Medium (the no side needs the D-optimal-design toolkit).
- **Obvious attack vectors.** (1) Large randomized search for det = 739 with determinant-update formulas (rank-one updates are
  O(n^2) per flip); (2) the same for the listed lower bounds a(13..16), to test how "tight" those gaps are; (3) Gram-matrix
  nonexistence proof for 739 (and for 2173 at n = 12, to reproduce the 2010 result as validation).
- **Publication potential.** a(11) = 739 with a proof would be a small but genuine result (Tier C/D; J. Integer Seq.,
  Linear Algebra Appl. note). Hitting 739 would be OEIS-level.
- **Prior-art risk.** MEDIUM: small expert community (Orrick, Brent, Osborn, Zimmermann, Živković, Shah), and one 2022 paper
  not read. Related maximal-determinant orders (A003432) are also open but were not checked in this pass.
- **Qualitative U(P).** MEDIUM-LOW: cheap exact verifier and a crisp yes/no target, but the yes side has probably been
  searched already and the no side needs specialist machinery.
- **Target type.** existential (yes side) / finite-extension via nonexistence proof (no side).

## Leads checked and NOT recommended (status checks recorded so they are not repeated)

All checked 2026-09-26. "Hammered" means several independent 2025-2026 efforts on the same finite frontier.

| lead | status found (2026-09-26) | reason not recommended |
|---|---|---|
| Transposition diameter A065603, a(16) in {9, 10} (de A. Hausen et al. 2008) | **SOLVED**: L. A. G. Silva, L. A. B. Kowada, N. R. Rocco, M. E. M. T. Walter, "Twisted bracelets for sorting by transpositions: the transposition diameter of S_16", arXiv:2609.17493 (v1 2026-09-15, v2 2026-09-16), https://arxiv.org/abs/2609.17493 — proves TD(16) = 9 ("closing a twenty-five-year gap"); a search summary adds TD(19) = 11 and a new upper bound for n = 1 (mod 3) | PRIOR_ART_FOUND (11 days old); OEIS not yet updated |
| Kobon triangles A006066 (n = 10, 12, ...) | P. Savchuk, arXiv:2507.07951 (2025; SAT + table encoding; maximality for n = 11 per search summary); arXiv:2607.29236 (Jul 2026, enumeration/classification of triangle-maximal pseudoline arrangements); arXiv:2604.22035 (Apr 2026) | hammered by SAT specialists in 2025-2026 |
| Unimodality of independence polynomials of trees (Alavi–Malde–Schwenk–Erdős 1987) | verified for all trees on <= 29 vertices (Zenodo record 19100781, 2026, per search summary); arXiv:2604.18824, arXiv:2603.03025, arXiv:2603.17114 (2026) | hammered; also belongs to the graph scout |
| No-three-in-line (A000769): 2n points on n x n | Flammenkamp's page (updated 2026-09-11): solutions known for all n <= 76; contributors 2025-26 include T. Prellberg, M. Heule (SAT, n = 76) and J. Davies (AI-assisted); a(19) count by M. Riley (OEIS, Feb 2026) | hammered in 2026 |
| Costas arrays of orders 32, 33 (existence; A008404) | still open per Wikipedia / "Open problems in Costas arrays" (arXiv:1102.5727); 2026 activity: census of symmetric Costas arrays, orders 37-42 (arXiv:2608.28690) | enumeration to order 29 took massive compute; restricted-class searches already run by specialists; low chance on 4 CPUs |
| Minimal superpermutations A180632 (n = 6 in [867, 872]; n = 7) | n = 7 upper bound lowered to 5905 by A. Teodorescu on 2026-08-17 (per search summary); lower bound 5884 | active community with large searches; the n = 6 exact value needs huge exhaustive work |
| Pancake numbers A058986 (a(20)); burnt pancakes A078941 | A058986 revised 2026-09-16; A078941 a(13)-a(17) added 2026-08-04 by P. von Brömssen (the -I_n worst-case conjecture is false at n = 15, Cibulka) | active contributor; each new term is a very large search |
| Sorting numbers A036604 (a(23)); sorting networks A003075 (a(13) = 45 conjectured), A067782 | a(16)-a(22) by Stober–Weiß (OEIS edits 2024-2025); a(11), a(12) of A003075 by J. Harder (2019) | CPU-years scale; expert SAT groups |
| Maximum Condorcet domain A369614, a(9) | revised 2026-07-13; a(8) = 224 by Leedham-Green–Markström–Riis (Soc. Choice Welf. 2024) | active group; the n = 9 exhaustive search is far beyond 4 CPUs |
| Octal games: ultimate periodicity of the unsolved 3-digit games | Flammenkamp's table (updated 2026-09-24): most unsolved games computed to 2^26-2^28, 0.106 to 4.65 x 10^11 | maintainer active this week; non-sparse games need O(N^2) work; low chance of periodicity |
| Extremal 2-stamp bases A001212, a(25) | last term a(24) = 212; Challis–Robinson (JIS 2010, 2013 addendum), Kohonen (2014-15, restricted variant); one search found no a(25) | probably CPU-years; not status-checked in depth (PARKED, not rejected) |
| Fertility numbers A317551 (Defant) | "infinitely many non-fertility numbers" is not finitely decidable; the "95 is the second" remark was already superseded by 39 (J. Maiga, 2018) | no finite target |
| Distinct subset sums A276661 | settled to a(10) by P. W. Dyson (Oct 2025); see scout_numbertheory.md | covered by the sibling scout |

Cross-check against AI-benchmark lists: none of the six recommended candidates' A-numbers (A062714, A317194, A317195,
A075458, A342474, A013588) appears in the OEIS-ID lists or the DeepMind formal-conjectures clone that the earlier run
saved in the scratchpad. A keyword grep for "Bulgarian", "superpattern", "queen domination" and "covering word" in those
clones found nothing (checked 2026-09-26). This lowers, but does not remove, the risk of AI-lab attention.

## Summary of this pass (qualitative U(P) ranking)

Six candidates were written. All keys are provisional; no `T2-Nxx` was assigned. Ranking:
1. **OEIS-BULGARIAN** (MEDIUM-HIGH for the test). A universal conjecture fitted on two or three data points, testable in
   CPU-minutes by backward orbit counting, with an exact, independently reproducible outcome. A proof of geometric growth
   would be a real paper.
2. **OEIS-SUPERSEQ** (MEDIUM-HIGH for an n = 10 word of length <= 82 plus structure; MEDIUM for the exact a(10)). The
   certificate is free to verify, but an active 2025 community and the pilot shows plain SA is not enough.
3. **OEIS-COVWORD** (MEDIUM). The entries have been dormant since 2018 and the SAT model already reproduces the known values.
   The pilot found that the OEIS values hold only under a strict definition; the literal Dębski–Lonc definition gives
   shorter words (20 < 21 at n = 6, 27 < 28 at n = 7). New terms need better symmetry breaking.
4. **OEIS-QUEENDOM** (MEDIUM-LOW). A 13-queen board for 26 x 26 would be decisive and trivially verifiable. But even
   n = 20, 22, 24 all need n/2 + 1 (so a(26) = 14 is likely and needs a large UNSAT proof), earlier
   heuristics failed, and Bright's SAT group revised its paper in July 2026.
5. **OEIS-SUPERPATTERN** (MEDIUM-LOW). Cheap upper-bound search for a(7), but little value unless the exact value falls.
6. **OEIS-DETSPEC** (MEDIUM-LOW). Crisp yes/no (is 739 an 11 x 11 {0,1}-determinant?). The yes side was probably searched
   already; the no side needs Gram-matrix machinery; one 2022 paper is unread (HTTP 403).

Main lesson of this pass: most finite OEIS frontiers with visible 2025-2026 activity have been taken or are being
hammered, several by SAT specialists or AI-assisted searchers (TD(16) was settled 11 days ago; no-three-in-line, Kobon,
tree unimodality, superpermutations). Dormant entries (A317194/5 since 2018, A342474 since 2021, A013588's 2020 comment)
and thesis-level conjectures with fragile data (Bulgarian solitaire) are where a 4-CPU, certificate-first programme still
has an edge. Every candidate above still needs a full-text literature check before any claim
(NOVELTY_REQUIRES_EXPERT_REVIEW).

Compute used in this pass: about 15 CPU-minutes (CaDiCaL runs for OEIS-COVWORD), plus about 1.5 CPU-minutes of simulated
annealing for OEIS-SUPERSEQ in the earlier run. That is somewhat over the 10-minute guideline. No background processes
were left running.
