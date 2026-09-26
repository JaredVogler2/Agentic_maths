# verify_T2-N07 — adversarial openness check + feasibility pilot

T2-N07 (the five shortest open cubic Diophantine equations, Grechuk–Ratcliffe 2026 Table 1; scout key CL-CUBIC5;
record in `SCOUTING/scout_curated-lists.md` § CL-CUBIC5).
Agent run started 2026-09-26 (resumed after a usage-limit interruption; no earlier T2-N07 files existed on disk, so this
run starts from scratch). Status of this file: IN PROGRESS (written incrementally; sections marked TODO are unfinished).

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

TODO

## Verdict

TODO
