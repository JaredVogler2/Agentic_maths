# verify_T2-N06 — adversarial openness check + feasibility pilot

T2-N06 (shortest word containing every permutation of [n] as a subsequence, OEIS A062714; scout key OEIS-SUPERSEQ;
record in `SCOUTING/scout_oeis.md` § OEIS-SUPERSEQ).
Agent run started 2026-09-26 (resumed after a usage-limit interruption; no earlier T2-N06 files existed on disk, so this
run starts from scratch). Status of this file: IN PROGRESS (written incrementally; sections marked TODO are unfinished).

Claim labels follow Prompt2 §12/§13. Pilot code and data: `SCOUTING/pilots/T2-N06/`.

Definition used: a(n) = minimum length L of a word w in {1..n}^L such that every permutation of {1..n} occurs in w as a
(not necessarily contiguous) subsequence. Scout claims to test: a(1..9) = 1, 3, 7, 12, 19, 28, 39, 52, 66 known;
best published general upper bound ceil(n^2 - 7n/3 + 19/3) (Radomirovic 2012) = 83 at n = 10; no a(10) and no n = 10
word of length <= 82 known.

## Part 1 — hostile literature check (all sources accessed 2026-09-26)

### 1.1 OEIS primary entries (fetched with curl, `fmt=text`, and the revision-history page)
* **A062714** https://oeis.org/A062714 — entry revision **#135 (May 30 2026)**. DATA `1,3,7,12,19,28,39,52,66`, keyword
  `nonn,nice,more`. Comments: "For n >= 7, a(n) <= ceiling(n^2 - (7/3)*n + 19/3) as proved by Radomirovic (2012)"; Tan
  (2022) family comment; Schoenfield's n = 16 word of length 227 < (16-1)^2 + 3. EXTENSIONS: "a(8) (using A136094) from
  _Pontus von Brömssen_, Aug 18 2025"; "a(9) computed by _Vitaliy Garnashevich_, Oct 10 2025". FORMULA: Hillier's
  conjecture a(n) = A337300(n) "false for n=8, provided that a(8)=52 is correct".
* **A062714 history** https://oeis.org/history?seq=A062714 — revisions #126 (Oct 14 2025, a(9) = 66 added) ... #131
  (Feb 1 2026, Löffler-Raichel 2026 link added) ... #135 (May 30 2026, global link-format edit). **No a(10), no n = 10
  bound, and no pending draft** in the history as of 2026-09-26.
* **A136094** https://oeis.org/A136094 (revision #35, Oct 14 2025): the lexicographically smallest optimal word for each
  n = 1..9 (these are the n = 8 and n = 9 optima used in Part 2). "a(7) added by Garnashevich, Mar 31 2017; a(8) added
  by Garnashevich, Jun 24 2020; a(9) added by Garnashevich, Oct 10 2025". Comment: "It is unclear how a(n) is defined for
  n >= 10" (digit-concatenation issue), so OEIS has no slot that would hold an n = 10 word.
* **A351468** (Newey's words, length n^2 - 2n + 4) comment: "Radomirovic constructs shorter for all n >= 10".
  Search-engine summary of Engen-Vatter (Amer. Math. Monthly 2021, not readable: tandfonline HTTP 403) says
  Zălinescu lowered n^2 - 2n + 4 by 1 for n >= 10, i.e. also 83 at n = 10.

### 1.2 Published upper bounds at n = 10 (recomputed here)
* Radomirović: ceil(n^2 - 7n/3 + 19/3) at n = 10 is exactly 100 - 70/3 + 19/3 = **83** (no rounding slack; at n = 9 the
  formula gives 66.33 -> 67 while a(9) = 66).
* Tan (2022) family ceil(n^2 - (5s-3)n/(2s-1) + (2s^2+9s-7)/(2s-1)): s = 2 -> 83, s = 3 -> ceil(83.6) = 84, s = 4 ->
  ceil(84.43) = 85 at n = 10, and it only applies to infinitely many special n. So no published family beats 83 at n = 10.
* Tan, arXiv:2201.06306 v2 (4 Jan 2025) abstract: "yields the shortest known supersequences over larger sets" (full text
  PDF is a Ghostscript file whose text could not be extracted here; no small-n table could be checked — gap).
* Tan, arXiv:2501.11386 v1 (20 Jan 2025) abstract: proves the minimum for n = 8 is 52; "does not mention n = 9 or 10".

### 1.3 Hostile searches for a solution, an extended range, or heavy attack
* arXiv full-text search (https://arxiv.org/search/?query=supersequence, newest first, 31 hits; and "supersequence
  permutations", 6 hits): the newest papers on this exact problem are Tan's two (2022/2025). 2026 hits are applications
  (Löffler-Raichel arXiv:2601.19453, 27 Jan 2026; arXiv:2502.03633 revised 30 Jan 2026) or unrelated (deletion codes, DNA
  synthesis, regex matching). No 2023-2026 arXiv paper reports a(10) or an n = 10 word shorter than 83.
  (The arXiv API returned HTTP 406 from this sandbox; the HTML search was used instead.)
* "Plaxton-Tan 2025, Improvement on the Lower Bound of Supersequence over Finite Set": only seen in search-engine
  summaries (asymptotic lower bound); not found on arXiv; not read. Irrelevant for n = 10 constructions.
* Epoch AI FrontierMath Open Problems (https://epoch.ai/frontiermath/open-problems, 17 problems): the **contiguous**
  superpermutation problem ("Short Superpermutations over 8, 9, and 10", A180632) is marked **Solved (AI)** on
  26-27 Jul 2026 (words from a Codex/GPT-5.6-Sol session). The subsequence problem A062714 is **not** on the list. Signal:
  neighbouring permutation-word records are being actively hit by AI labs in 2026.
* GitHub (MCP code search "A062714"): only OEIS mirrors / program collections (joeis, loda-programs, sequencelib,
  OEIS-Spider) and an AI curation catalogue (weiyangzen/awesome_theorems) that lists only Hillier's conjecture (marked
  resolved). Repository search "supersequence permutations subsequence": 0 hits. No public n = 10 word found.
* Garnashevich's method (a(7), a(8), a(9), 2017-2025) is not published anywhere I could find (web search).
  A Rutgers Experimental-Math course file (Zeilberger EM22, https://sites.math.rutgers.edu/~zeilberg/EM22/YuxuanYangSasa.txt)
  implements Radomirović's construction in Maple and notes a typo in the main theorem (sigma_i index range); it was used
  in Part 2 to build the Radomirović words.
* arXiv:2605.19338 (flagged by the scout) is "STAR-PólyaMath: Multi-Agent Reasoning under Persistent Meta-Strategic
  Supervision" (May 2026), a general framework paper; nothing indicates it treats this problem (not read in full).
* MathOverflow / general web searches ("shortest sequence containing every permutation as a subsequence", "n = 10",
  "82", "83"): only the classical sources above.

### 1.4 Part 1 conclusion
* The scout's statement is accurate: known a(1..9) = 1, 3, 7, 12, 19, 28, 39, 52, 66; best published n = 10 bound 83
  (Radomirović 2012; also Zălinescu per a secondary summary); no a(10) in OEIS as of revision #135 (2026-05-30) and no
  pending edit on 2026-09-26.
* Nothing found says the n = 10 target is solved. But the community is small and active (von Brömssen Aug 2025,
  Garnashevich Oct 2025 with an unpublished exact method, Tan 2025), and AI labs solved the neighbouring superpermutation
  problem in July 2026. An unpublished n = 10 word of length <= 82 (or even a(10)) in someone's hands is plausible.
* Openness label: **LIKELY_OPEN** (dated current source = OEIS entry state on 2026-09-26; absence of evidence only).
  Competition risk: MEDIUM-HIGH.

## Part 2 — feasibility pilot

All code/data in `SCOUTING/pilots/T2-N06/` (compiled with `gcc -O2`; single thread; every solver call under `timeout`).

### 2.1 Checkers (built and validated)
* `ssq_check.c` — exact subset DP: g(empty) = 0, g(S) = max_{x in S} (next(g(S\x), x) + 1); w is universal iff
  g([n]) <= |w|. Also counts uncovered permutations exactly by a (subset, end-position) DP.
* `ssq_brute.c` — **independent** second check: enumerates all n! permutations (next_permutation) and scans the word
  greedily for each; shares no code or method with the DP.
* `dpcheck.py` — third implementation (pure Python DP) for cross-checks.
* Validation (`verify_a136094.log`): the OEIS A136094 optimal words for n = 1..9 (lengths 1, 3, 7, 12, 19, 28, 39, 52,
  66 = A062714) are universal under all three checkers. Negative controls (`negative_controls.log`): every one of the
  39 / 52 / 66 single-letter deletions of the n = 7 / 8 / 9 words is non-universal (consistent with a(7..9)); on 9
  randomly corrupted words the DP uncovered-count equals the brute-force missing-count exactly.
* Timing: brute force over 10! permutations for an 83-letter word: 0.39 s; the DP test is ~10^4 operations.

### 2.2 Radomirović words reproduced (`radomirovic.py`, `radomirovic_words.txt`, `radomirovic_check.log`)
* Line-by-line port of Yang's Maple implementation (Zeilberger EM22 file, see 1.3). Lengths for m = 7..13:
  39, 52, 67, **83**, 102, 123, 145 = ceil(m^2 - 7m/3 + 19/3) exactly; all universal (DP). The n = 10 word
  `912345678a9123456789a12345679812345a69781234596a78123495678123a9456781239a456781239` (a = 10, length 83) is also
  universal under the brute-force check (`radomirovic10_brute.log`) and the Python DP.

### 2.3 Exact values by SAT (`sat_encode.py`, `sat_decode.py`, `run_sat.sh`, log `sat_small.log`)
Encoding: letter variables X[q][c]; R[S][p] ("every ordering of S embeds in w[1..p]") and T[S][x][p] auxiliaries,
only the needed implication direction; first-occurrence symmetry breaking; pruning R[S][p] = false for p < a(|S|) and
asserting R[S][L - a(n-|S|)] (valid because the complement's orderings must all fit after the worst ordering of S; this
uses the published a(k), k < n, so UNSAT answers are conditional on those values). CaDiCaL, 60 s limit per call:

| n | L | vars | clauses | result | wall |
|---|---|---|---|---|---|
| 4 | 12 | 422 | 883 | SAT (verified) | 0.006 s |
| 4 | 11 | 367 | 769 | UNSAT | 0.005 s |
| 5 | 19 | 1,379 | 2,941 | SAT (verified) | 0.10 s |
| 5 | 18 | 1,258 | 2,676 | UNSAT | 0.12 s |
| 6 | 28 | 4,360 | 9,453 | SAT (verified) | 1.5 s |
| 6 | 27 | 4,093 | 8,844 | UNSAT | 56 s |
| 7 | 39 | 13,255 | 29,254 | TIMEOUT | > 60 s |

So a(4) = 12, a(5) = 19, a(6) = 28 are reproduced exactly (the n = 6 lower bound conditional only on the classical
a(1..5)). Plain SAT blows up by more than 40x per step in n: finding even a known-length n = 7 word takes more than 60 s,
so a direct SAT attack on n = 10, L = 82 is hopeless on this hardware.

### 2.4 Local search (simulated annealing), validation on known cases
Three generations of the annealer (all single-thread C, moves = point change / remove+insert shift / swap):
* `ssq_sa.c` — objective H = sum over subsets S of max(0, g(S) - (L - a(n-|S|))) (structural hinge, 0 iff universal).
  **Fails** already at n = 7: from a random word it stalls at H = 1 (g([7]) = 40 at L = 39) for 30 s / 25M evaluations.
* `ssq_sa2.c` — objective U = exact number of uncovered permutations ((subset, end-position) DP), 3.7-10K evals/s.
  n = 7, L = 39 (optimal) from a random word: found in 0.5-0.6 s; n = 8, L = 52 (optimal): found in 2.5-3.4 s
  (`sa_n8.log`); n = 9, L = 66 (optimal) from random: best U = 2 uncovered permutations after 60 s / 220K evals
  (`sa_n9.log`). (The scout's earlier pilot, 58 uncovered at L = 66, was badly tuned; the pure-U objective works.)
* `ssq_sa3.c` — same objective, but an incremental **time-forward counting DP**: state M[S][c] = number of (greedily
  matched ordering of S, next wanted letter c) pairs; reading letter c moves M[S][c] to M[S+c][d] for all d outside
  S+c; U = n! - (fully matched). Prefix states are checkpointed every 6 positions, so a move at position i only
  recomputes from there. Validated: U agrees with `ssq_check` on 12 random words, n = 5..10 (exact match).
  Speed at n = 9: 32K evals/s (9x `ssq_sa2`). n = 9, L = 66 from random: best U = 2 after 40 s / 1.29M evals
  (`sa3_n9.log`) — still not the optimum.

TODO (n = 10 runs)

## Verdict

TODO
