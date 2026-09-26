# verify_T2-N07 — adversarial openness check + feasibility pilot

T2-N07 (the five shortest open cubic Diophantine equations, Grechuk–Ratcliffe 2026 Table 1; scout key CL-CUBIC5;
record in `SCOUTING/scout_curated-lists.md` § CL-CUBIC5).
Agent run started 2026-09-26 (resumed after a usage-limit interruption; no earlier T2-N07 files existed on disk, so this
run starts from scratch). Status of this file: COMPLETE (2026-09-26).

Claim labels follow Prompt2 §12/§13. Pilot code and data: `SCOUTING/pilots/T2-N07/`.

Equations as recorded by the scout (to be re-checked against the source in Part 1):
(E1) y^2 z + y z^2 = x^3 + x^2 + 3x - 1;  (E2) 2x^3 + 3x y^2 + z^3 + z^2 + 1 = 0;
(E3) y^2 z + y z^2 = 3x^3 + x^2 + x - 1;  (E4) (3x - 1) y^2 + x z^2 = x^3 - 2;  (E5) y^2 z + y z^2 = 6x^3 + x^2 + 1.

## Part 1 — hostile literature check (all sources accessed 2026-09-26)

### 1.1 Primary source re-read (arXiv:2603.29831, TeX source of v2)
* https://arxiv.org/abs/2603.29831 — B. Grechuk, A. Ratcliffe, "On the shortest open cubic equations". Versions:
  v1 31 Mar 2026, **v2 15 May 2026 (still the latest on 2026-09-26)**; arXiv comment field: **"Accepted to
  International Journal of Number Theory"** (so it is accepted, not merely "in review" as the scout guessed).
* TeX source (`https://arxiv.org/src/2603.29831v2`, file `shortest_final.tex`, read in full around Section 4):
  Table 1 (`tab:cubshortest`) is exactly the scout's five equations
  E1 `y^2z+yz^2=x^3+x^2+3x-1`, E2 `2x^3+3xy^2+z^3+z^2+1=0`, E3 `y^2z+yz^2=3x^3+x^2+x-1`,
  E4 `(3x-1)y^2+xz^2=x^3-2`, E5 `y^2z+yz^2=6x^3+x^2+1`, all of length l = 12 + log2(3) ~ 13.6. **Scout transcription
  confirmed character by character.** Problem 1.1 = existence of an integer solution (any sign, zero allowed).
  How the list was made (Section 4): a program generated all cubic equations of this length; equations with
  "elementary" obstructions (Grechuk's 2024 Springer book) and equations with a found solution were removed; six
  remained, one (2+4x^3+3xy^2+z^3=0) was killed by cubic reciprocity (Theorem 4.1). The paper gives **no search
  range** for Table 1. Nothing in the paper says any of the five is expected to be solvable or unsolvable.
  Related heuristic (paper, Section 1, for the previous record-holders (3)–(5)): number of solutions with
  max|x|,|y|,|z| <= B "should grow like c log B", which is why large solutions were found there (methods in
  Grechuk, "Cubic Diophantine equations: integer solutions beyond direct search", Amer. Math. Monthly, to appear).

### 1.2 The continuously updated list: arXiv:2404.08518 (Grechuk, "A systematic approach to Diophantine equations:
open problems") — **9 versions; the scout only saw a v4 search snippet**
* https://arxiv.org/abs/2404.08518 — v1 12 Apr 2024 ... v4 23 Jan 2026, v5 8 Mar 2026, v6 1 Apr 2026, v7 22 May 2026,
  v8 13 Jul 2026, **v9 30 Aug 2026 (latest on 2026-09-26)**. TeX sources of v6–v9 downloaded (`/src/2404.08518vN`).
* **v9 still lists all five Table-1 equations as open**, in its table `tab:cubshortest` ("The shortest cubic equations
  for which Problem [main] is open"), each marked red (= new, not in the 2024 book). Its "smallest open cubic
  equation" (ordered by size H) is still E1 (H = 35). So: **OPEN as of the author's own list dated 2026-08-30.**
* **Competition evidence (strong).** The changelog sections of v5–v9 record, between March and August 2026:
  - v5 (Mar 2026): three finiteness problems "solved by ChatGPT 5.4 Pro";
  - v6 (Apr 2026): "With the help of ChatGPT 5.4, Eugene Go found an integer solution" to the then-smallest open
    3-variable equation (x = -1398651019, y = 153, z = 52307072551909) and to the then-smallest open cubic equation
    2+2x+x^3-y^2-xy^2+xz^2 = 0 ((-252123662, 432516060, 351431075)); "ChatGPT 5.4 also found solutions" to two more
    cubic equations (sizes ~10^8–10^9). The shortest open cubic 7x^3+2y^3=3z^2+1 was killed by the paper above;
  - v8 (Jul 2026): about ten items resolved with "ChatGPT 5.6 Sol Ultra" (parametric families, no-solution proofs);
  - v9 (Aug 2026): Jamal Agbanwa and Eugene Go, each "with the help of ChatGPT 5.6 Sol Ultra", resolved four more
    equations (polynomial and Pell-type families).
  - v9 introduction adds: "The claims that the equations listed below are the smallest or shortest open equations in
    their respective categories were **independently cross-checked using ChatGPT**. Under the author's guidance,
    ChatGPT produced explicit solutions to the corresponding problems for every other equation up to the stated size
    or length bound."
  Reading: this exact list is the working queue of the author plus at least two AI-assisted solvers using frontier
  models; every easier neighbour of the five equations has fallen to that pipeline, and the five survived it at least
  until 2026-08-30. This raises both the competition risk and the difficulty estimate relative to the scout record.

### 1.3 MathOverflow 400714 ("Can you solve the listed smallest open Diophantine equations?")
* StackExchange API, question body + 3 answers + 29 comments (fetched 2026-09-26): last edit 2026-03-24, last activity
  2026-03-24, newest answer 2024-02-02, newest comment 2024-10-16. Body: "The current smallest open cubic equation is
  y^2z+z^2y = x^3+x^2+3x-1 of size H=35" (= E1) and points to arXiv:2404.08518 as the current list. No solution posted.

### 1.4 Dedicated 2026 MathOverflow questions (found by SE-API search; the scout did not record them)
* **E4: MO 508919**, "Integer solution to (3x-1)y^2 + x z^2 = x^3-2", asked by Grechuk 2026-03-09, score 14, **0
  answers**, last activity 2026-03-15 (+ comments to 2026-04-13), https://mathoverflow.net/questions/508919 .
  - Search range: "no solutions for y up to 500 millions (updated: 3 billions)"; comment 2026-03-14: "Now checked for
    |y| up to three billions (3*10^9), still no solutions. I will stop search here". Method: y in the right residue
    class, all divisors x of y^2-2, k = (y^2-2)/x, test x^2-3kx+k-6 = square.
  - Local facts in comments: x even (F. Petrov), x = 2 mod 16 and x = 1 mod 3, so x = 34 mod 48 (Grechuk); for primes
    p with (2/p) = -1, p does not divide x (Aurel). C. Wuthrich: the surface has rational points, e.g. (4/3,1/3,1/6),
    "which presumably makes Brauer-Manin obstruction stuff harder". Grechuk: no ready-made Magma code for the integral
    Brauer–Manin check.
  - Heuristics (W. Sawin, Aurel): y, z = O(x); per-x probability ~ 1/x (class-number heuristic) with log-power
    corrections, so the expected number of solutions with x <= X is c log X or (log X)^(-c)-ish: "the solutions will
    exist but be very large" or none — undecided.
  - T. Browning's route to huge solutions: 3y^2 = x^2-kx+6, 3z^2 = (3k+1)x-(k+18), k = 7 (mod 24); solve the Pell
    equation (2x-k)^2 - 12y^2 = k^2-24 for each k and test the second condition along the Pell orbit (not reported as run).
  - **A claimed non-existence proof** by Agbanwa Jamal (2026-04-13) was rejected the same day by Grechuk ("You proof is
    wrong ... Lemma 5"). So E4 is being attacked by AI-assisted solvers.
* **E1: MO 509449**, "Is y^2z+z^2y = x^3+x^2+3x-1 solvable in integers?", asked by Grechuk 2026-03-24, score 12,
  **0 answers**, 2 comments, https://mathoverflow.net/questions/509449 .
  - **Search range: "My two-years-old notes claim that I checked it up to |x| <= 450,000,000 and found no
    solutions."** (The scout's own pilot reached only |x| <= 10^6, i.e. 450x less.)
  - W. Sawin (2026-03-26): "This is a smooth cubic surface with a smooth curve at infinity, thus very geometrically
    similar to the x^3+y^3+z^3 = n examples. If I calculated right, the arithmetic Picard rank is 1. So it seems likely
    to be a case with logarithmically many solutions, maybe with a small constant." I.e. E1 is expected to be solvable
    but of sums-of-three-cubes difficulty (smallest solution possibly astronomically large).
* E2, E3, E5: no dedicated MO question found (SE-API excerpt searches for the equation strings, and Grechuk's full
  2024–2026 question list, user 89064, checked 2026-09-26). Their search ranges are unpublished.
* Other 2026 activity on sibling lists by the same author (not Table 1): MO 514753 (2026-08-29) on the open cubic
  2x^3+2y^3+2z^3 = xyz+1; MO 514531, 514297, 513113 (Aug/Jul 2026).

### 1.5 Citations, GitHub, other venues
* Semantic Scholar citations (API, 2026-09-26): arXiv:2603.29831 is cited only by arXiv:2404.08518 and arXiv:2607.06627
  (Grechuk & Agbanwa, "On the polynomial values represented by binary quadratic forms", v1 2026-07-07, v2 2026-09-15,
  source read around the citation): it cites 2603.29831 as **"International Journal of Number Theory, pages 1–11, 2026"**
  (published) and only as "solved for all cubic equations of length l < 12+log2 3"; it does not treat Table 1. It
  states its main results were formalised in Lean "using Aristotle".
* GitHub: JAgbanwa/PolynomialDiophantineEquations (https://github.com/JAgbanwa/PolynomialDiophantineEquations, 501
  commits) — Agbanwa's AI-assisted work queue on Grechuk's lists (folders per equation, tools named "GPT-5.5 Sol",
  "Fable 5"; a Lean-checked non-existence proof for y^3+y^2+xy = x^4+1). **No folder for any Table-1 equation** in the
  visible tree (top level, `NewOpenProblems/Folder 1`); the repository shows the list is actively machine-mined.
* Web searches (exact equation strings; "shortest open cubic" 2026; Grechuk + ChatGPT 2026): only the paper, the
  arXiv lists and generic pages. OpenAI's page "Ten advances in mathematics and theoretical computer science"
  (https://openai.com/index/ten-advances-in-mathematics/) appeared in results but returned HTTP 403 (not read — gap).
* The Monthly paper (Grechuk, "Cubic Diophantine equations: integer solutions beyond direct search", to appear) is
  not on arXiv (search 2026-09-26); its method is summarised in MO 479817 and MO 466803: Pell reduction for quadratic
  fibres, generators of elliptic curves, Shatrov-type ascent recursions, and divisibility chains (the chain
  y^2-2 = 0 mod x, 3x^3-2 = 0 mod y, ... that found the 44-digit solution of y^2+7xyz+3x^3-2 = 0 from a seed Y = 30761).

### 1.6 Part 1 verdict
* **Still open: OPEN_CONFIRMED (as of 2026-08-30)** for all five: the author's own dated list (arXiv:2404.08518v9,
  2026-08-30) and the accepted/published paper list them as open; MO 508919 and MO 509449 have no answers
  (checked 2026-09-26). Nothing newer than 2026-08-30 was found that resolves any of them. A private resolution after
  that date cannot be excluded (see competition).
* **Scout record corrections:** (i) the search ranges were already far beyond the scout's pilot: E1 |x| <= 4.5*10^8
  (author, ~2024), E4 |y| <= 3*10^9 (author, 2026-03); (ii) the paper is accepted/published (IJNT 2026), not "in
  review"; (iii) the continuously updated list is at v9 (2026-08-30), not v4; (iv) the competition is heavier than
  "medium-high": the author cross-checks his lists with ChatGPT, and at least two AI-assisted solvers (E. Go,
  J. Agbanwa, with ChatGPT 5.4/5.6 "Sol Ultra") resolved ~20 neighbouring equations of these lists in Mar–Aug 2026;
  Agbanwa already posted a (wrong) non-existence proof for E4.
* **Competition risk: HIGH.** Five famous-by-construction targets ("the shortest open cubic equations") on a list that
  frontier-model users mine systematically; any easy route (small-seed Pell families, simple congruence or reciprocity
  arguments, divisor searches) has very probably been tried by them already.


## Part 2 — feasibility pilot

All code and outputs are in `SCOUTING/pilots/T2-N07/` (run from that directory; one core; PARI/GP 2.15.4 with
`default(nbthreads,1)`; python3 + sympy). Wall/CPU times are single-core.

### 2.0 Pre-check: has any Table-1 equation been solved since the paper? — No (see Part 1: arXiv:2404.08518v9 of
2026-08-30 lists all five as open; MO 508919/509449 unanswered on 2026-09-26).

### 2.1 Local analysis (`local_analysis.py` -> `local_analysis.out`, < 1 s)
Residues x mod m admitting a solution (y,z) mod m, for m in {2..128, 3..243, 5, 25, 7, 49, 11, 13, ..., 43}.
**No local obstruction for any equation** (as the paper's elimination of "elementary" obstructions implies).
Necessary congruences found (EXPERIMENTAL_OBSERVATION, exhaustive finite check mod m, trivially re-checkable):
* E1: x odd; x = 5, 7 (mod 9); x = 0, 3, 4 (mod 7). Density of admissible x: 1/2 * 2/9 * 3/7 = 1/21.
* E3: x odd; x = 2, 3 (mod 9); x != 1, 6 (mod 7). Density 1/2 * 2/9 * 5/7 = 5/63.
* E5: x odd; x = 5, 7 (mod 9); x = 0, 1, 4, 5 (mod 7). Density 4/63.
* E2: x odd; x != 2 (mod 3); x != 0 (mod 5, 7, 19, 41) (these primes p force p not dividing x).
* E4: x mod 16 in {2, 5, 6, 13}; x = 1 (mod 3); x = 1, 3, 4 (mod 5); x != 0 (mod p) for p = 5, 11, 13, 19, 29, 37,
  41, 43 and x != 4 (mod 11). This reproduces Grechuk's published "modulo 16 analysis returns only two even values
  for x, 2 and 6" and "x = 1 mod 3" (MO 508919) — **validation of the local code on a known case**. The published
  sharper x = 34 (mod 48) additionally uses quadratic reciprocity over all prime factors of x (Petrov, Grechuk), which
  a fixed-modulus check cannot see.

### 2.2 Direct searches: code, validation, scaling
`cubic5_lib.gp` (functions), `validate.gp` -> `validate.out`, `validate_py.py` -> `validate_py.out`,
`search_run.gp` + `search_run_1e6.gp` -> `search_results.txt`.
* Methods (each complete for its slice): E1/E3/E5 x-first — s = y+z runs over all +-divisors of f(x), then
  (y-z)^2 = s^2 - 4f(x)/s must be a square (the scout's method, plus the local filter of 2.1, which skips 92–95% of x);
  E2 z-first — x | z^3+z^2+1 with sign(x) = sign(N) and 2|x|^3 <= |N|, then 3y^2 = N/x - 2x^2; E4 y-first (Grechuk's
  method) — x | y^2-2, k = (y^2-2)/x, then z^2 = x^2 - 3kx + k - 6 (derived here from y^2 = kx+2; general constant a:
  y^2 = kx - a, z^2 = x^2 - 3kx + 3a + k).
* **Validation (all passed, `validate_py.out`: ALL OK):**
  - V1: yzsearch on the modified equations yz(y+z) = x^3+x^2+3x+c0, c0 = 0..3, |x| <= 300 (45, 17, 8, 51 unordered
    solutions): identical sets from an independent python enumeration (y over divisors of f(x), z from the quadratic);
    V1b: filtered = unfiltered search on c0 = 1..3, |x| <= 3000 (20, 14, 130 solutions), so the local filter loses nothing.
  - V2: e2search on 2x^3+3xy^2+z^3+z^2+a0 = 0, a0 in {-1,0,2,3}, |z| <= 300: identical to python brute force over x.
  - V3: e4ysearch on (3x-1)y^2+xz^2 = x^3+a, a in {3,-3,5,-5}: identical to a per-x python brute force (|x| <= 2000).
  - V4 (known published case): the previous smallest open cubic (x+1)y^2 - xz^2 = x^3+2x+2 has the 2026 solution
    (-252123662, 432516060, 351431075) (Go + ChatGPT): exact residual 0, and the per-x binary-form solver
    `qfbsolve(Qfb(x+1,0,-x), x^3+2x+2, 3)` at x = -252123662 returns [-432516060, 351431075] (plus a second orbit) in
    < 1 ms — the fixed-x quadratic-form step reproduces a known solution.
  - V5: exact residual 0 for three other published large solutions (Ezhov's for 1+3x^3+xy^2+6yz^2 = 0, Grechuk's
    44-digit one for y^2+7xyz+3x^3-2 = 0, Go's for 1-x+x^3+x^2y^2+z+z^2 = 0).
* **Results (EXPERIMENTAL_OBSERVATION; no solution in any range):**

| equation | slice searched | #slices tested after filter | time (s) | scaling per 10x |
|---|---|---|---|---|
| E1 | abs(x) <= 10^4 / 10^5 / 10^6 | 952 / 9 524 / 95 238 | 0.04 / 0.59 / 12.6 | x14, x21 |
| E3 | abs(x) <= 10^4 / 10^5 / 10^6 | 1 587 / 15 873 / 158 730 | 0.06 / 0.90 / 22.7 | x15, x25 |
| E5 | abs(x) <= 10^4 / 10^5 / 10^6 | 1 270 / 12 698 / 126 984 | 0.05 / 0.82 / 19.5 | x16, x24 |
| E2 | abs(z) <= 10^4 / 10^5 / 3*10^5 | all z | 0.20 / 6.0 / 33.3 | x31 |
| E4 | 0 <= y <= 10^4 / 10^5 / 10^6 | all y | 0.09 / 1.3 / 19.4 | x15 |

  E1 to 10^6 reproduces the scout's null result (199 s unfiltered there, 12.6 s here). E2 (|z| <= 3*10^5), E3 and E5
  (|x| <= 10^6) are new but small ranges; the author's unpublished ranges for E2/E3/E5 are unknown and probably larger
  (his E1 range is 4.5*10^8, his E4 range |y| <= 3*10^9).
* **Extrapolation (GP, one core, per-10x factor ~20–25 because f(x) grows like x^3 and must be factored):** E1/E3/E5
  to 10^7 ~ 5–10 min each, to 10^8 ~ 2–4 h each, to 4.5*10^8 (the author's E1 range) ~ 15–30 h. E4 to the author's
  3*10^9 ~ 10^2 CPU-hours. So with GP-style factoring searches we cannot even reach the published ranges inside a
  normal budget; a Booker-type sieve in C (loop over s = y+z and the roots of f mod s, no factoring; cost ~ B log B for
  the box max(|x|,|y|,|z|) <= B) is the only way to go further, and would still need CPU-days per decade of B.

### 2.3 Fibration pilot: genus-1 fibres, integral points via ellrank (`fibration.gp`)
* **Fibres used.** E1/E3/E5: fixing z = c gives c y^2 + c^2 y = f(x), i.e. Y^2 = 4c f(x) + c^4 with Y = 2cy + c^2;
  fixing y + z = s gives W^2 = s^4 - 4s f(x) with W = s(y-z) — **the same curve with c = -s**, so one family
  E_c : Y^2 = 4c f(x) + c^4 (c != 0) carries both fibrations, with two integrality filters (z = c: 2c | Y - c^2;
  y+z = -c: c | Y and Y/c = c mod 2). Weierstrass model V^2 = U^3 + 4c c2 U^2 + 16c^2 c3 c1 U + 16c^2 c3^2 (4c c0 + c^4),
  U = 4c c3 x, V = 4c c3 Y. E2: fixing x = c gives v^2 = u^3 - 3c u^2 - 27c^3(1+2c^3), u = -3cz, v = 9c^2 y (only c
  allowed by 2.1: odd, c != 2 mod 3, 5 and 7 not dividing c). E4 has no genus-1 coordinate slices (fixing x, y or z
  gives finitely many points: definite form / x | y^2-2 / 3x-1 | 9z^2+53); its genus-1 fibration is Browning's
  k-family (Pell conic + square condition), not run (see 2.5).
* **Method per curve:** `ellrank` (2-descent; alarm 40 s), `ellsaturation` at primes <= 50, `ellratpoints` to naive
  height 10^4, then all n1 G1 + ... + nr Gr + T with |ni| <= 40/15/6/3/2 for rank 1/2/3/4/5 and T torsion; keep the
  integral points, map them back, verify exactly. Heuristic (not a proof of completeness of the integral points).
* **Validation (known cases):** on the modified equations yz(y+z) = x^3+x^2+3x+c0 (c0 = 1, 3), fibres |c| <= 6, the
  fibration recovered **every** direct-search solution (|x| <= 10^4) lying in those fibres (14/14 and 18/18); on
  2x^3+3xy^2+z^3+z^2+2 = 0 it recovered all 3 direct-search solutions in the non-singular fibres x = c, |c| <= 15
  (the fibre x = -1 is singular (genus 0, infinitely many solutions) and is reported as such)
  (`fib_validate.txt`, `fib_validate_direct.txt`, `fib_validate_compare.py` -> `fib_validate_compare.out`: OK).
* **Results (`fib_results_C30.txt`, `fib_results.txt`, summary `fib_summary.out`; 26 s + 86 s):**

| equation | fibres | curves | rank >= 1 proven | generators found | admissible integral points | largest coordinate | solutions |
|---|---|---|---|---|---|---|---|
| E1 | z = c and y+z = -c, 1 <= abs(c) <= 100 | 200 | 119 | 60 | 16 | abs(x) = 32 | none |
| E3 | same | 200 | 111 | 57 | 36 | abs(x) = 7 | none |
| E5 | same | 200 | 111 | 57 | 69 | abs(x) = 32 | none |
| E2 | x = c, abs(c) <= 600, admissible c | 275 | 161 | 27 | 16 | abs(z) = 0 | none |

  (The "admissible integral points" all map to non-solutions or to tiny x; they are integral points of E_c that fail
  the divisibility filters.) About half of the positive-rank fibres have generators too large for `ellrank`'s
  search; for the rank-1 ones, Heegner points were tried next (2.4).

### 2.4 Heegner points for rank-1 fibres whose generator was not found (`make_heegner_list.py`, `heegner.gp`)
300 fibres have rank proven = 1 by `ellrank` (lower = upper bound) but no point found (E1 59, E3 54, E5 54, E2 133).
`ellheegner` with a 15 s alarm per curve was run under a 300 s hard timeout: **all 19 curves reached timed out**
(`heegner_results.txt`), so this route needs minutes to hours per curve (large conductors) — not affordable here.
Cost ~300 CPU-s. Outcome: none. These fibres remain unexplored; they are the only place where the fibration method
could still produce a huge solution cheaply (an integral point equal to a small multiple of a large-height generator).

### 2.5 Heuristic expected number of solutions, calibrated on sibling equations (`heur_density.py`, `heur_validate.*`)
Heath-Brown-type heuristic (as used for x^3+y^3+z^3 = k): N(B) ~ S * c_inf * log B ordered solutions in the box
max(|x|,|y|,|z|) <= B, with S = prod_p sigma_p (p-adic densities; p = 2, 3, 5, 7 computed mod p^k up to 2^7, 3^5,
5^3, 7^3 where they stabilise; other p < 1500 from point counts mod p) and c_inf the Leray density of the cubic cone
per unit of log B, which here has the closed form c_inf = K / (3 c3^(1/3)), K = int_0^{2pi} |cos t sin t (cos t + sin t)|^(-2/3) dt
= 31.80 for yz(y+z) = f(x) (derived here from the homogeneity of the cone; c3 = leading coefficient of f), and the
analogous integral for E2 (solve the cone for z).
* **Calibration on the same family (known answers):** yz(y+z) = x^3+x^2+3x+c0 for the 8 irreducible cases
  c0 in {1, 2, 5, 7, -3, -7, 9, -9}: actual vs predicted ordered solutions (complete x-first search) =
  **374 vs 393.8 at B = 10^4 (ratio 0.95)**, 270 vs 295.4 at B = 10^3 (0.91), increment 10^3 -> 10^4: 104 vs 98.4
  (the log B slope is right). Per-equation ratios at B = 10^4 range from 0.39 to 1.42. (c0 = 3 and -5 give reducible f,
  S diverges, heuristic not applicable; excluded.)
* **Prediction for the targets (`heur_density_P1500.out`):**

| eq | S (p < 1500) | c_inf | rate per unit log B | predicted in the range searched | actually found |
|---|---|---|---|---|---|
| E1 | 0.0756 | 10.60 | 0.80 | 11.1 at B = 10^6 (verified here); 16.0 at B = 4.5*10^8 (author's claim) | 0 |
| E3 | 0.0477 | 7.35 | 0.35 | 4.8 at B = 10^6 | 0 |
| E5 | 0.0356 | 5.83 | 0.21 | 2.9 at B = 10^6 | 0 |
| E2 | 0.1245 | 2.50 | 0.31 (y and -y counted) | 3.9 at B = 3*10^5 | 0 |

* **Reading (CONJECTURE-level, heuristic; not a proof):** E1 is anomalous. Its predicted density is the highest of
  the five, and the calibrated heuristic expects about 11 ordered (about 5.5 unordered) solutions in the box already
  searched here and about 16 in the author's range, but there are none. Poisson P(0) is about 0.4% at B = 10^6 and
  about 0.03% at 4.5*10^8 with the calibrated rate, and about 11% / 4% with the most pessimistic sibling ratio (0.39).
  The equation was selected *because* it had no small solutions, which inflates the chance of a pure fluctuation.
  Even so, the data point to **a hidden obstruction for E1** (an integral Brauer–Manin obstruction, probably 3-torsion,
  as the paper's Theorems 3.1/4.1 were). So E1 does not look like the "log-many huge solutions" case suggested on
  MO 509449. For E3, E5 and E2 the deficit is not significant (P(0) about 9%, 24%, 14%).
  Side facts (`disc_check.out`, GP): f1 = x^3+x^2+3x-1 has disc -2^4*11 and its cubic field has discriminant -44
  (class number h(-44) = 3); E3: disc -2^4*19 (field -76, h = 3); E5: disc -2^4*61 (field -244, h = 6);
  E2's z^3+z^2+1: disc -31 (h(-31) = 3). So the primes dividing f(x) are governed by forms of these discriminants.
  This is the natural input for a cubic-character obstruction argument. It is not pursued here.

### 2.6 E4 note (no genus-1 slice; Browning's Pell region)
Coordinate slices of E4 are finite (x fixed: definite binary form; y fixed: x | y^2-2; z fixed: 3x-1 | 9z^2+53). The
k-fibration 3y^2 = x^2-kx+6, 3z^2 = (3k+1)x-(k+18) (MO 508919, T. Browning) reaches x beyond the author's range
along Pell orbits (unit 2+sqrt 3). Using the equidistribution of representations on the ellipse and the MO heuristic
of about c/x per x (c <= ~0.05 given no solution below ~5*10^9), the expected yield of all k <= K beyond x > 5*10^9 is
about (4c/pi) sqrt(K/5*10^9): about 0.003 for K = 10^7. **Not run: poor information gain per CPU**
(Prompt2 §19).

### 2.7 CPU used and scaling summary
Total about 9.5 CPU-min on one core: direct searches 118 s, fibrations 116 s, Heegner 300 s (timed out), heuristics
28 s, validation about 10 s. No background process left. Extrapolations: GP direct search about x20–25 per decade
(E1/E3/E5 10^8 ~ 2–4 h each; E4 to the author's 3*10^9 ~ 10^2 h). A Booker-style C sieve (s = y+z, roots of f mod s)
costs about B log B per box; from the measured GP rates, B = 10^10 would take about 1–3 CPU-days per equation (an
estimate, not measured). The heuristic gain per decade of B is only 0.35 * ln 10 ~ 0.8 ordered solutions (E3) or less.


## Exact commands (run inside `SCOUTING/pilots/T2-N07/`; each under `timeout`)
```
python3 local_analysis.py > local_analysis.out
gp -q -s 512000000 validate.gp > validate.out ; python3 validate_py.py > validate_py.out
SIZES="[10^4,10^5]" gp -q -s 512000000 search_run.gp ; gp -q -s 512000000 search_run_1e6.gp     # -> search_results.txt
FIBSTAGE=validate gp -q -s 1024000000 fibration.gp ; gp -q -s 512000000 fib_validate_direct.gp ; python3 fib_validate_compare.py
FIBSTAGE=run FIBC=30 FIBC2=150 gp -q -s 1024000000 fibration.gp      # output renamed fib_results_C30.txt
FIBSTAGE=run FIBC=100 FIBC2=600 gp -q -s 1024000000 fibration.gp     # -> fib_results.txt
python3 fib_summary.py fib_results_C30.txt fib_results.txt > fib_summary.out
python3 make_heegner_list.py ; timeout 300 gp -q -s 1024000000 heegner.gp        # -> heegner_results.txt
python3 heur_density.py 1500 > heur_density_P1500.out
gp -q -s 512000000 heur_validate.gp ; python3 heur_validate.py > heur_validate.out
```

## Verdict

* **Openness: OPEN_CONFIRMED as of 2026-08-30.** Sources: the author's continuously updated list, arXiv:2404.08518v9
  (2026-08-30), still lists all five; the source paper is accepted (IJNT 2026); the dedicated MO questions for E4
  (508919) and E1 (509449) have no answers (2026-09-26). No later resolution found. A private resolution in the last
  4 weeks cannot be excluded.
* **Scout record corrections:** the published ranges are far beyond the scout's (E1 |x| <= 4.5*10^8, E4
  |y| <= 3*10^9, both by the author), and the competition is heavier than recorded (author + ChatGPT cross-checks;
  two AI-assisted solvers cleared about 20 neighbouring equations in Mar–Aug 2026; a failed AI-assisted
  non-existence proof for E4 was posted on MO in April 2026).
* **Pilot results (all EXPERIMENTAL_OBSERVATION, validated code):** no integer solution with |x| <= 10^6 (E1, E3, E5),
  |z| <= 3*10^5 (E2), |y| <= 10^6 (E4); none in the genus-1 fibres z = c or y+z = -c, |c| <= 100 (E1/E3/E5) and x = c,
  |c| <= 600 (E2), within the integral points reachable from ellrank generators; no local obstruction; Heegner
  generators out of reach (15 s timeouts). No solution and no obstruction argument were found. **Nothing here is a
  result.**
* **New information worth keeping:** the calibrated density heuristic (2.5) says E1 has a large expected density
  (0.80 ordered solutions per unit log B) but no solution at all in the searched range. That is evidence (not proof)
  that E1 is **unsolvable because of a hidden obstruction**, not a sums-of-three-cubes case with huge solutions. If
  so, any future attack on E1 should be a non-existence proof (cubic characters / integral Brauer–Manin via the
  discriminant -44 cubic field), not a search. For E3, E5 and E2 the evidence does not distinguish the two cases.
* **Feasibility: MARGINAL.** The existence side by computation is dominated by the author's own ranges, has a small
  expected yield per CPU-day, and competes with frontier-model users working the same list. The non-existence side
  needs a real idea (research-level, similar to the IJNT paper's theorems) that the author, with ChatGPT, is best
  placed to find.
* **Recommended queue: PARKED.** Re-open only for (a) one focused session on an E1 obstruction guided by 2.5, or
  (b) if someone supplies a fast Booker-type sieve and a CPU-week, for E3/E5 (whose ranges are unpublished).

