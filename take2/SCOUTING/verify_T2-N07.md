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

TODO (more checks follow)

## Part 2 — feasibility pilot

TODO

## Verdict

TODO
