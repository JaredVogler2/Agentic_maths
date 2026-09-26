# take2 scouting report — curated open-problem lists

Scout area: curated open-problem lists — erdosproblems.com (finite / computational handle only; AI-lab competition
assessed), AIM problem lists (aimpl.org), FrontierMath Open Problems (Epoch AI), MathOverflow threads on computationally
amenable open problems, Open Problem Garden, follow-ups to R. K. Guy's *Unsolved Problems in Number Theory* (UPINT),
A. Dujella's Diophantine m-tuples / elliptic-curve pages (excluding the rational Diophantine septuple = T2-R02).

Date of this pass: 2026-09-26. Governing program: `Prompt2` (sections 1, 2, 4, 22). Naming: provisional keys only
(`CL-...`); no `T2-Nxx` numbers are assigned here (the pool clerk assigns them, see `take2/README.md`).

Exclusions honoured: Baillie–PSW (T2-R01), rational Diophantine septuple (T2-R02), Earth–Moon (T2-R03), IRDCS covering
problems (T2-R04, T2-R05), Gog–Magog (T2-R06), odd / divisible-by-k IRDCS (T2-N01). Candidates already written by
sibling scouts (`scout_graphs.md`, `scout_numbertheory.md`, `scout_oeis.md`, `scout_geometry-designs-codes.md`,
`scout_arxiv-conjectures.md`) are not repeated; where a lead overlaps, this file says so.

Claim discipline: every "open" below means "no resolution found by the searches recorded in the candidate's status
line on 2026-09-26"; it is never inferred from the absence of exact wording. No novelty is claimed for anything in this
file (all candidates: status label CONJECTURE / open problem as stated by the cited source; any computation done here is
an EXPERIMENTAL_OBSERVATION unless marked VERIFIED_FINITE_RESULT with a reproducible script).

## Environment assumed for cost estimates

4 shared CPUs (at most 1 core per agent), 15 GB RAM; python3 (ortools CP-SAT, pysat, networkx, sympy, gmpy2, numpy),
PARI/GP (`gp`), `cadical`, nauty (`nauty-geng` ...), gcc/g++, cargo. "Cheap" = under 1 CPU-day; "moderate" = 1–30
CPU-days; "heavy" = more than 30 CPU-days.

## Resume note

An earlier run of this task was cut off by a usage limit before it wrote anything to this file (checked 2026-09-26:
file absent, no partial output). This pass starts from scratch.

## Index of candidates

(filled in as candidates are written)

## Candidates

### Landscape note (read first): curated lists are being swept in 2026 — by hobbyists with AI agents, not only by labs

Recorded 2026-09-26. This note changes the prior-art risk of every candidate below and of some repository problems.

- **erdosproblems.com.** The site database (T. Tao et al., `teorth/erdosproblems`, file `data/problems.yaml`,
  https://github.com/teorth/erdosproblems , downloaded 2026-09-26) lists 1221 problems: 590 `open`, 25 `falsifiable`
  (open, a finite counterexample would disprove), 8 `decidable` ("resolved up to a finite check"), 7 `verifiable`
  (a finite example would prove), the rest solved/proved/disproved (about 580). Quanta Magazine, "Why the Legendary Erdős
  Problems Are Falling to AI" (2026-08-03), https://www.quantamagazine.org/why-the-legendary-erdos-problems-are-falling-to-ai-20260803/
  (accessed 2026-09-26, search summary): as of 2026-09-11 the site had 1,220 problems with 586 solved, and "most of the
  new results had come from hobbyists and undergraduates using publicly available LLMs". The AI-contributions wiki
  (https://github.com/teorth/erdosproblems/wiki/AI-contributions-to-Erd%C5%91s-problems) stopped being updated on
  2026-06-30.
- **The finite-check problems on erdosproblems are being computed right now** (all read on the forum pages
  https://www.erdosproblems.com/forum/thread/<n> , accessed 2026-09-26):
  - #743 (Gyárfás tree packing conjecture): the page cites Fishburn 1983 (n <= 9), but a forum comment by user
    pawelkwaczynski (2026-09-08) reports an exhaustive check at n = 12 (about 220 core-hours; n <= 11 agrees with
    [GuMa90]; code at github.com/pawelkwaczynski/erdos743; single implementation at n = 12, by the poster's own
    account). REJECTED for take2: n = 13 is 1301 top trees and far more states; the frontier moved this month.
  - #583 (Erdős–Gallai path decomposition, <= ceil(n/2) paths): exhaustive check "carried to n = 11" in forum comments
    (2026, several users, public deciders). REJECTED: n = 12 means about 1.6 x 10^11 connected graphs.
  - #375 (Grimm's conjecture, also Guy UPINT B32): verified to 10^12 on 2026-08-26 (GitHub
    `thebrockchain/grimm-conjecture-verification`, "a 52.6x extension of the previous published bound" 1.9 x 10^10 of
    Laishram–Shorey 2006), https://github.com/thebrockchain/grimm-conjecture-verification (accessed 2026-09-26, search
    summary). REJECTED: the range is being pushed by others, and a counterexample is not expected.
  - #647: "A Kernel-Checked Exclusion Certificate for Erdős Problem 647", arXiv:2608.17880 (Aug 2026). Taken.
  - #617, #307, #488, #699 each show several users "currently working on" them (reaction panel on the problem page).
  - The 8 `decidable` problems (#19, #475, #506, #551, #556, #580, #742, #848) are all "true for sufficiently large n"
    results with ineffective or astronomically large thresholds (e.g. #475 Graham's rearrangement conjecture: proved
    for all large p by combining Kravitz, Bedert–Kravitz, Costa–Della Fiore, Pham–Sauermann, Bedert–Bucić–Kravitz–
    Montgomery–Müyesser, Müyesser–Pokrovskiy; #742 Murty–Simon via Füredi 1992; #580 via Zhao 2011). None is a
    practical finite computation. Not recommended.
- **FrontierMath: Open Problems (Epoch AI)**, https://epoch.ai/frontiermath/open-problems (accessed 2026-09-26): 49
  problems, "Unsolved (40)"; every problem has a programmatic verifier, which makes the list an explicit AI-lab
  target. Solved in 2026 (per the page): Apéry-style irrationality (human+AI), approval-committee core (human+AI),
  many rational points on a genus-2 curve (AI), **elliptic curves over Q of large rank (human+AI)**, **Hadamard matrix of
  order 668 (AI; marked solved 2026-08-12, a team of three humans and Claude)**, inverse Galois problem for M23
  (human+AI), genus-2 curve with rational torsion point (AI), short superpermutations over 8, 9, 10 (AI), presentation of
  the absolute Galois group of Q_2 (AI). Still listed unsolved: **"A Baillie–PSW Pseudoprime"** (slug `baillie-psw`) —
  this is repository P01 = T2-R01, so T2-R01 now sits on an AI-lab benchmark (flag for the T2-R01 audit). "Book Ramsey
  numbers" (constructions for R(B_{n-1}, B_n) = 4n-1): constructions found for all n <= 56 and many larger n, several
  infinite families found with AI assistance in 2026; the page "stopped updating with incremental results"
  (2026-09-22). "A Ramsey-style problem on hypergraphs": solved (AI, GPT-5.4 Pro) and removed 2026-07-31. "Deciding
  unknotting number one": removed 2026-07-31 (verifier fidelity). "Large integer solutions to a cubic Diophantine
  equation": partially solved (2 of 9 equations by GPT-5.4 Pro, one by the authors; status updated 2026-03-05). Cross-
  note for sibling scouts: `scout_geometry-designs-codes.md` lists "Hadamard matrix of order 668" among unchecked
  leads — it is SOLVED (above).
- **Consequence for take2.** A curated-list problem with a cheap finite check and a visible web page now has a
  half-life of weeks to months. Every candidate below was checked for 2026 activity, and the survivors are either
  (i) very recent entries (2026 lists not yet swept), (ii) problems where the certificate needs a non-obvious method
  (so hobbyist brute force does not work), or (iii) problems whose best angle is a structural reduction plus modest
  computation. None is risk-free.

### Candidate CL-CUBIC5 — the five shortest open cubic Diophantine equations (Grechuk–Ratcliffe 2026, Table 1)

- **Exact statement.** For each of the following equations, decide whether it has an integer solution (x, y, z):
  (E1) y^2 z + y z^2 = x^3 + x^2 + 3x - 1;  (E2) 2x^3 + 3x y^2 + z^3 + z^2 + 1 = 0;
  (E3) y^2 z + y z^2 = 3x^3 + x^2 + x - 1;  (E4) (3x - 1) y^2 + x z^2 = x^3 - 2;  (E5) y^2 z + y z^2 = 6x^3 + x^2 + 1.
  Quote: "the five equations listed in Table 1 are the only cubic equations of length l <= 12 + log2(3) for which
  Problem 1.1 remains open. The reader is invited either to find an integer solution to any of these equations or to
  prove that none exists." (E1) is also the smallest open cubic equation when ordered by size H (H = 35).
- **Source.** B. Grechuk, A. Ratcliffe, "On the shortest open cubic equations", arXiv:2603.29831 (v1 2026-03-31, v2
  2026-05-15, v2 says "grateful to the referee", so it is refereed or in review), Table 1 and Section 4,
  https://arxiv.org/html/2603.29831v2 (accessed 2026-09-26, full text read). Background list: the MathOverflow question
  "What is the smallest unsolved Diophantine equation?" (Zidane, 2018; Grechuk keeps a continuously updated list there,
  reference [3] of the paper) and B. Grechuk, "A systematic approach to Diophantine equations: open problems",
  arXiv:2404.08518 (v4), https://arxiv.org/html/2404.08518v4 (accessed 2026-09-26, search result only).
- **Source date.** 2026-05-15 (v2).
- **Area.** Diophantine equations (cubic surfaces, integral points; Hilbert's tenth problem for cubics).
- **Last confirmed open-status date.** 2026-09-26: the paper (v2, 2026-05-15) lists them as open; a web search on
  2026-09-26 for the exact equation strings and for 2026 updates of the list found nothing newer. The live MathOverflow
  list itself was NOT re-read in this pass (tool budget) — this is the first thing to do before any investment.
- **Strongest known result.** The previous shortest open equation 7x^3 + 2y^3 = 3z^2 + 1 and the equation
  2 + 4x^3 + 3xy^2 + z^3 = 0 were shown to have no integer solutions by cubic reciprocity in Eisenstein integers
  (Theorems 3.1, 4.1 of the paper). Three other short equations ((3)–(5) of the paper, e.g. 6x^2 z + z^2 y + 3y^3 + 1 = 0)
  were resolved in 2024 by finding LARGE integer solutions ("heuristics ... suggested that the number of integer
  solutions with max(|x|,|y|,|z|) <= B should grow like c log B", which motivated searching for large solutions; methods
  in Grechuk's "Cubic Diophantine equations: integer solutions beyond direct search", Amer. Math. Monthly, 2026,
  forthcoming per search result).
- **Known computational range.** Not stated in the paper for Table 1 (it says small-solution searches for such
  equations "returned no results"). This scout's pilot (EXPERIMENTAL_OBSERVATION, 2026-09-26, PARI/GP, one core):
  (E1) has no integer solution with |x| <= 10^6 (199 s). Method, complete for each fixed x: since f(x) != 0 for all
  integers x, s = y + z is a nonzero divisor of f(x), p = yz = f(x)/s, and s^2 - 4p must be a square. Scripts:
  `take2/SCOUTING/curated_pilots/grechuk_cubic5_pilot.gp` (functions) and `..._1e6_run.gp` (the run; the E3, E5, E2, E4
  stages did not finish inside the 400 s cap and are unreported). The same divisor trick works for (E3), (E5)
  (yz(y+z) = f(x)) and for (E2) (x divides -(z^3 + z^2 + 1), then 2x^2 + 3y^2 = N/x); (E4) is a positive-definite binary
  quadratic form problem for each fixed x != 0.
- **Relevant algorithms.** (a) Existence side: the log-B heuristic says solutions, if any, are large, so direct search
  in a box is the wrong tool; use Grechuk's "beyond direct search" approach: fibrations of the cubic surface by curves
  of genus 0 or 1 (fix a linear relation between variables), then find integral points on the fibres (PARI/GP has
  `ellrank` and `ellratpoints` for small-height rational points but no integral-points routine; Sage/Magma have one,
  neither is installed here, so an own implementation or a pip-free workaround is needed); for E1/E3/E5 the
  substitution s = y + z, D = y - z turns yz(y+z) = f(x) into s^3 - s D^2 = 4 f(x). (b) Nonexistence side: local-global obstructions beyond congruences — cubic reciprocity (as in the
  paper), Brauer–Manin obstruction computations for integral points on cubic surfaces (Colliot-Thélène–Wittenberg style),
  or descent. (c) Certificate check: exact integer arithmetic, trivial.
- **Likely certificate type.** One explicit integer triple (existence; verification is a one-line exact check), or a
  written nonexistence proof (reciprocity / Brauer–Manin argument, human-checkable, possibly Lean-formalisable).
- **Estimated computational cost.** Cheap to moderate: fibration searches are CPU-minutes to CPU-days in PARI/GP; the
  divisor searches to |x| <= 10^8 would be about 1 CPU-week per equation in GP (C/FLINT would be 10-50x faster) and are
  probably pointless given the heuristic.
- **Estimated conceptual difficulty.** Medium. Existence needs the right fibration (Grechuk found them for three
  sister equations in 2024); nonexistence needs a genuine obstruction argument (reciprocity worked for two sister
  equations in 2026). Both are within reach of a strong number-theory agent; neither is routine.
- **Obvious attack vectors.** (1) Re-read the live MathOverflow list; drop solved equations. (2) For E1/E3/E5 write
  yz(y+z) = f(x) and search over the genus-1 curves obtained by fixing y (then z^2 y + z y^2 - f(x) = 0 is a curve in
  (x, z) of genus 1 for fixed y) and fixing y = k z (then k(k+1) z^3 = f(x), a Thue-like cubic): enumerate k and use
  `thue()` in PARI/GP. (3) For E2 fix x (then 3x y^2 = -(z^3 + z^2 + 1 + 2x^3), an elliptic curve in (z, y) for each x)
  and search integral points on these curves. (4) Try cubic reciprocity / quadratic reciprocity obstructions
  mechanically for each equation, as the paper did. (5) Adversarial check: every claimed solution is verified by exact
  substitution in two independent tools (gp and python).
- **Publication potential.** Medium-low individually (a short note, or a joint note with Grechuk, who publishes such
  resolutions in refereed venues and credits solvers on MathOverflow); medium if all five are resolved together
  ("the shortest open cubic equations" is a clean headline).
- **Prior-art risk.** Medium-high. The list is public and invites solutions; MathOverflow regulars and the author
  work on it; FrontierMath's "small-diophantine" problem draws AI-lab attention to the same family of equations (the
  FM:OP equations are different ones, z^2 + y^2 z + x^3 + k = 0). Nothing found as of 2026-09-26 resolving Table 1.
- **Qualitative U(P).** MEDIUM. Pro: five crisp targets, exact and instant verification, very recent list (2026-05),
  both directions (solution or obstruction) publishable, PARI/GP is enough. Con: a public invitation with an active
  owner, and no finite search can settle nonexistence. Target type: mixed (existence certificate or theorem).

### Candidate CL-E617-R5 — Erdős–Gyárfás balanced colourings: must every 5-colouring of K_26 have a K_6 missing a colour?

- **Exact statement.** Erdős Problem #617: "Let r >= 3. If the edges of K_{r^2+1} are r-coloured then there exist r+1
  vertices with at least one colour missing on the edges of the induced K_{r+1}." Proved for r = 3 and r = 4 (Erdős–
  Gyárfás 1999; r = 3 already Chung–Liu 1978); false for infinitely many r if r^2 + 1 is replaced by r^2. The first open
  case is r = 5: is there a 5-colouring of E(K_26) in which every K_6 sees all 5 colours ("balanced colouring")? One such
  colouring disproves the conjecture (counterexample); showing none exists proves the r = 5 case.
- **Source.** erdosproblems.com #617, https://www.erdosproblems.com/617 (page last edited 2026-04-01; status
  FALSIFIABLE; accessed 2026-09-26); [ErGy99] and [Er99] as cited there ([ErGy99] is probably P. Erdős, A. Gyárfás,
  "Split and balanced colorings of complete graphs", Discrete Math. 200 (1999) 79–86 — bibliographic details NOT
  re-checked in this pass). Forum comment (accessed 2026-09-26) identifies the equivalent
  "weakened Ramsey number" R^r_{r-1}(K_{r+1}) <= r^2 + 1 (Chung–Liu, Discrete Math. 21 (1978) 117–127; Harborth–Möller,
  Discrete Appl. Math. 95 (1999) 279–284) and the "complementary Ramsey number" (Munemasa–Shinohara, arXiv:1406.2050,
  J. Indones. Math. Soc. 25 (2019)), with equality R^r_{r-1}(K_{r+1}) = r^2 + 1 whenever an affine plane of order r
  exists (so for r = 5 the value is 26 or 27), and states that r = 5 "appears to be open in all of these communities".
- **Source date.** 1997/1999 (problem); page 2026-04-01; comment 2026.
- **Area.** Ramsey theory / edge colourings (generalized Ramsey numbers of Erdős–Gyárfás type).
- **Last confirmed open-status date.** 2026-09-26 (problem page status FALSIFIABLE = open; forum comment). The page lists
  "Proof claims (7)", which this scout did NOT read — they must be read before any work starts.
- **Strongest known result.** r = 3, 4 proved; lower bound R^5_4(K_6) >= 26 from AG(2,5) (colour each edge by the
  parallel class of its line, merging classes) — so r = 5 asks whether the value is exactly 26.
- **Known computational range.** No published computer search found for r = 5.
- **Relevant algorithms.** SAT/CP-SAT: 325 edges x 5 colours (1625 Boolean variables, exactly-one per edge), and for
  every 6-subset S (230,230 of them) and colour c a 15-literal clause "some edge of S has colour c" (1,151,150 clauses).
  Symmetry breaking: colour permutations (S_5) and vertex permutations (S_26) — lex-leader on the first vertex's
  colour-degree sequence; start from structured partial assignments (AG(2,5) colouring on 25 vertices plus one new
  vertex; this sub-case is a small SAT/ILP instance and is the natural first experiment). Local search (min-conflicts on
  the number of (S, c) violations) for the SAT direction; cube-and-conquer + DRAT (cadical) for the UNSAT direction.
- **Likely certificate type.** Counterexample: an explicit 5-colouring of K_26, checkable by enumerating 230,230
  6-sets (under a second in C). Proof of the r = 5 case: a DRAT/LRAT proof with symmetry-breaking justification (heavy).
- **Estimated computational cost.** SAT direction: cheap to try (CPU-hours of local search). UNSAT direction: likely
  heavy — a 5-colour Ramsey-type instance on 26 vertices resembles instances that needed CPU-years; not feasible on
  4 CPUs without a strong structural reduction.
- **Estimated conceptual difficulty.** Low for the search; high for a complete proof.
- **Obvious attack vectors.** (1) Read the 7 proof claims and the forum. (2) Extension problem: can the AG(2,5)
  colouring of K_25 (with each choice of merged classes) be extended by one vertex? If not, prove all balanced colourings
  of K_25 are affine-plane-like (a stability statement), which would reduce r = 5 to a small check. (3) Local search for
  a balanced colouring of K_26. (4) Counterexample-first: if found, minimise and look for a family (r = 7, 8, 9 via
  other planes).
- **Publication potential.** High if a counterexample is found (disproves an Erdős–Gyárfás conjecture; short paper);
  medium for a computer proof of r = 5; low for partial results.
- **Prior-art risk.** High: 7 users list themselves as "currently working on" #617 (reaction panel, 2026-09-26) and 7
  proof claims exist; the problem is formalized (Lean statement exists per page).
- **Qualitative U(P).** LOW-MEDIUM. Crisp SAT formulation and a decisive certificate in one direction, but heavy
  current competition and a probably intractable UNSAT direction. Worth one cheap local-search pilot only if nobody has
  posted one. Target type: counterexample.

### Candidate CL-TAMMES-15 — the Tammes problem for N = 15 (first open case after Musin–Tarasov's N = 13, 14)

- **Exact statement.** Determine the maximum, over all configurations of 15 points on the unit sphere S^2, of the
  minimum angular distance between two of the points, and prove that the best known configuration is optimal
  (equivalently: the largest radius of 15 congruent non-overlapping spherical caps).
- **Source.** Classical problem (Tammes 1930); listed in P. Brass, W. Moser, J. Pach, *Research Problems in Discrete
  Geometry* (Springer 2005, curated list); current status per O. R. Musin, A. S. Tarasov, "The Tammes problem for
  N = 14", arXiv:1410.2536 (Experimental Math. 2015), https://arxiv.org/abs/1410.2536 , and "The strong thirteen spheres
  problem", Discrete Comput. Geom. 48 (2012), https://link.springer.com/article/10.1007/s00454-011-9392-2 (both accessed
  2026-09-26 as search results; the N = 14 abstract says the proof "relies on an enumeration of the irreducible contact
  graphs").
- **Source date.** 2015 (last solved case N = 14).
- **Area.** Discrete geometry (spherical codes / packings).
- **Last confirmed open-status date.** 2026-09-26: web search "Tammes problem N=15 solved computer-assisted proof
  2024 2025 2026" found no solution; the search summary states "only small instances have been solved exactly:
  N = 3…14 and N = 24". Not yet checked: Musin's own 2024–2026 papers, Cohn's tables, and whether AlphaEvolve
  (arXiv:2511.02864, "Mathematical exploration and discovery at scale", Nov 2025, appears in the search results but was
  not read) claims anything beyond lower bounds.
- **Strongest known result.** Exact: N <= 14 and N = 24. N = 15: a best known configuration (min angle about 53.66
  degrees — value quoted from memory of Sloane's tables, NOT re-checked here) with no optimality proof.
- **Known computational range.** Musin–Tarasov's method (enumerate planar "irreducible contact graphs" with plantri,
  kill each with geometric/LP/interval arguments) was run for N = 13, 14 on 2010-era hardware.
- **Relevant algorithms.** Planar graph generation (plantri — NOT installed here; nauty's `planarg` filter exists but
  would be far slower; a plantri build from source is allowed only inside take2/ scratch, as a user-space compile, if
  the rules permit), linear programming with rigorous rounding, interval arithmetic for spherical-polygon constraints,
  branch-and-bound over contact graphs; SDP/LP bounds (Delsarte–Levenshtein; Bachoc–Vallentin) to prune.
- **Likely certificate type.** A computer-assisted optimality proof: a finite list of planar graphs, each with a
  checkable elimination certificate (LP dual / interval bound), plus the explicit optimal configuration (algebraic or
  interval-certified).
- **Estimated computational cost.** Unknown without a pilot; plausibly moderate (CPU-days to CPU-weeks) if the
  N = 14 enumeration grows by 1–2 orders of magnitude. The first task is to reproduce N = 13 (a published cost check).
- **Estimated conceptual difficulty.** High: the elimination lemmas are delicate, and rigorous numerics must be set up
  from scratch.
- **Obvious attack vectors.** (1) Reproduce Musin–Tarasov N = 13, 14 with modern tools (validation). (2) Extend the
  graph constraints (degree <= 5, face-type restrictions) to N = 15 and enumerate. (3) Use SDP bounds with extra
  constraints to kill most graphs cheaply. (4) Independent second implementation for adversarial verification.
- **Publication potential.** High if completed (first new exact Tammes value since 2015; Discrete Comput. Geom. /
  Experimental Math. level).
- **Prior-art risk.** Medium: Musin (and possibly others) may be working on N = 15; AI labs work on the configuration
  side, not on optimality proofs. Area overlap: belongs as much to the geometry scout (`scout_geometry-designs-codes.md`
  does not list it).
- **Qualitative U(P).** MEDIUM. High value and a clean certificate, but high conceptual cost and an unmeasured
  enumeration size; worth a literature check plus an N = 13 reproduction pilot before committing. Target type: theorem
  (computer-assisted classification).

### Candidate CL-TETRA-VERTEX — how many regular tetrahedra can share a vertex (touch at one point)? 20, 21 or 22

- **Exact statement.** Determine the maximum number of non-overlapping congruent regular tetrahedra in R^3 that share
  a common vertex (equivalently: the maximum number of non-overlapping spherical equilateral triangles with side
  pi/3 — the vertex figures — on the unit sphere). AIM phrasing (Lagarias): "How many regular tetrahedra in R^3 can touch
  at a single point?"; for the "touch at a point" version one must also exclude arrangements in which the point lies on
  an edge or face of some tetrahedra (those use far larger solid angle, so the vertex version is expected to decide it).
- **Source.** AimPL, "Computational mathematics in computer assisted proofs", Problem 2.1 [J. Lagarias],
  http://aimpl.org/compproofs/2/ (accessed 2026-09-26); J. C. Lagarias, C. Zong, "Mysteries in packing regular
  tetrahedra", Notices AMS 59 (2012) 1540–1549, https://www.ams.org/notices/201211/rtx121101540p.pdf (not re-read).
- **Source date.** 2012 (Notices); AIM list undated in the fetched text (workshop list, 2020s).
- **Area.** Discrete geometry (packings of spherical polygons; kissing-type problems for convex bodies).
- **Last confirmed open-status date.** 2026-09-26 (search summary: "the maximum number of tetrahedra sharing a vertex is
  either 20, 21, or 22"). Latest related work: F. M. de Oliveira Filho, A. Spomer, F. Vallentin, "Bounding the density
  of spherical polygon packings", arXiv:2604.21451 (2026-04-23), https://arxiv.org/abs/2604.21451 (accessed 2026-09-26,
  abstract only): optimal packings of regular spherical polygons via manifold optimization, maximality "for several
  cases" via a Lovász theta number for Cayley graphs on SO(3) and SOS/SDP. Whether the side-pi/3 triangle case is among
  their solved cases was NOT determined (abstract silent) — must be checked in the full text before any work.
- **Strongest known result.** Lower bound 20 (shrink the 20 face-pyramids of an inscribed icosahedron); upper bound 22
  (solid-angle bound 4 pi / 0.5513 = 22.79).
- **Known computational range.** n/a (continuous problem); the 2026 SDP machinery is the state of the art.
- **Relevant algorithms.** Manifold/nonlinear optimization for configurations of 21 triangles (search for a
  counterexample to "20 is optimal"); interval-arithmetic certification; SDP (theta-number on SO(3), sums of squares)
  for upper bounds; combinatorial case analysis of contact graphs (Musin–Tarasov style).
- **Likely certificate type.** Lower bound 21: explicit configuration with interval-certified non-overlap (cheap to
  verify). Upper bound 21 or 20: SDP dual certificate rounded to exact rationals, or a contact-graph case analysis.
- **Estimated computational cost.** Cheap for configuration search (CPU-hours); moderate for SDP (the SO(3) harmonic
  analysis is the hard part to implement; no SDP solver is listed in the environment except via scipy/cvx-like tools,
  so check `python3 -c "import cvxpy"` first).
- **Estimated conceptual difficulty.** Medium-high.
- **Obvious attack vectors.** (1) Read arXiv:2604.21451 to see if the case is settled. (2) If not: heavy local search for
  21 triangles (penalty on overlap area, random restarts) — a counterexample-first probe. (3) Try to tighten 22 -> 21
  with a simple area + angle-deficit argument around each triangle's vertices (Euler-formula counting as in Fejes Tóth
  style proofs).
- **Publication potential.** Medium-high if 21 is found or if the value is determined (answers a question in the
  Notices article and an AIM list).
- **Prior-art risk.** High-ish: an expert SDP group published directly adjacent work in April 2026.
- **Qualitative U(P).** MEDIUM-LOW. Cheap counterexample probe, but the likely truth (20) needs a proof that the
  2026 experts are better placed to give. Target type: mixed (construction or theorem).

### Candidate CL-UPN6 — a sixth unitary perfect number, or close the 2026 "bounded-box" frontier (Guy UPINT B3)

- **Exact statement.** A unitary perfect number (UPN) satisfies sigma*(n) = 2n, where sigma*(n) = product of
  (p^e + 1) over the prime powers p^e || n. Only 6, 60, 90, 87360 and 146361946186458562560000 are known. Is there a
  sixth? (Subbarao conjectured finitely many.) Finite sub-targets: (a) close the explicit "undecided frontier" of
  Maciejewski's 2026 bounded-box reduction; (b) raise Wall's lower bound "a new UPN has at least nine odd components".
- **Source.** R. K. Guy, *Unsolved Problems in Number Theory*, 3rd ed., problem B3; Subbarao–Warren (1966); C. R. Wall
  (fifth UPN, 1975; nine odd components, 1988); summary at https://en.wikipedia.org/wiki/Unitary_perfect_number and OEIS
  A002827 (accessed 2026-09-26, search summary): Graham: a UPN with squarefree odd part is 6, 60 or 87360, and a further
  UPN must have an odd prime divisor > 2^15; Frei: a UPN with 3 not dividing n has 2^m || n with m >= 144, at least 144
  odd prime factors and n > 10^440. Latest: T. Maciejewski, "Bounded-box reductions in the Subbarao–Warren problem for
  unitary perfect numbers", arXiv:2605.20475 (v1 2026-05-19, v2 2026-05-24), https://arxiv.org/abs/2605.20475 (accessed
  2026-09-26, abstract): eliminates "impostor kernels" for seed classes 1 <= a <= 10000 with a three-filter certificate
  (Zsigmondy-type exponent obstructions, non-3-Higgs witnesses, 2-adic budget overshoot), proves |H_even ∩ [2,40000]|
  <= 201 and |H_even ∩ [2,50000]| <= 272 "with explicit undecided frontier lists", and states "the paper does not prove
  finiteness".
- **Source date.** UPINT 2004; frontier 2026-05-24.
- **Area.** Elementary / multiplicative number theory (perfect-number variants).
- **Last confirmed open-status date.** 2026-09-26 (Maciejewski 2026 explicitly open; no sixth UPN found by search).
- **Strongest known result.** See above (Wall: >= 9 odd components; Frei; Graham; Goto 2007: n < 2^(2^k) with k odd
  prime factors — Goto's bound quoted from memory, not re-checked).
- **Known computational range.** Maciejewski's boxes (a <= 10000; H_even up to 50000); Wall's 1988 case analysis.
- **Relevant algorithms.** Factor-chain tree search as in odd-perfect-number bounds (Ochem–Rao style): choose the
  2-part 2^a, then force primes dividing 2^a + 1, p^e + 1, ... ; exact integer factorisation (PARI `factor`, ECM for
  larger cofactors); 2-adic bookkeeping (the power of 2 in prod(p^e + 1) must equal a + 1).
- **Likely certificate type.** A sixth UPN: the number with its factorisation (instant check). Frontier closure or
  "at least ten odd components": a finite tree of case eliminations with factorisation certificates (re-checkable).
- **Estimated computational cost.** Moderate (CPU-days) for frontier closure; the tree can explode with the number of
  odd components; unknown until a pilot reproduces Wall's nine.
- **Estimated conceptual difficulty.** Medium (the reductions are elementary but fiddly).
- **Obvious attack vectors.** (1) Reproduce Wall's ">= 9 odd components" by an independent tree search (validation).
  (2) Push to >= 10, 11. (3) Attack Maciejewski's frontier lists directly. (4) Exhaustive search for UPNs with 2-part
  2^a, a <= A, and <= k odd components, which would find a sixth UPN if a small one was missed.
- **Publication potential.** Medium-low for bound improvements (JIS / Integers); high only for a sixth UPN (unlikely).
- **Prior-art risk.** Medium: a single 2026 author is active (possibly with automated tools); otherwise a quiet area.
- **Qualitative U(P).** LOW-MEDIUM. Exact, cheap to verify, low competition, but modest value unless lucky.
  Target type: finite-extension (or construction if a sixth exists).

### Candidate CL-FMOP-CUBIC-LARGE — FrontierMath OP "Large integer solutions to a cubic Diophantine equation" (6 of 9 open)

- **Exact statement.** For each of the nine equations z^2 + y^2 z + x^3 - 2 = 0; z^2 + y^2 z + x^3 - x - 1 = 0;
  z^2 + y^2 z + x^3 + x - 1 = 0; z^2 + y^2 z + x^3 + x + 1 = 0; z^2 + y^2 z + x^3 - 3 = 0; z^2 + y^2 z + x^3 + 3 = 0;
  z^2 + y^2 z + x^3 - x - 2 = 0; z^2 + y^2 z + x^3 - x + 2 = 0; z^2 + y^2 z - z + x^3 + 2 = 0, exhibit three integer
  solutions with |x| > 10^50 and pairwise different x (numerical evidence suggests infinitely many solutions).
- **Source.** Epoch AI, FrontierMath: Open Problems, https://epoch.ai/frontiermath/open-problems/small-diophantine
  (accessed 2026-09-26; status updated 2026-03-05). The family matches Grechuk's MathOverflow / "systematic approach"
  lists of equations whose infinitude of solutions is open.
- **Source date.** 2026 (FM:OP launch); status 2026-03-05.
- **Area.** Diophantine equations (integral points on cubic surfaces).
- **Last confirmed open-status date.** 2026-09-26: "Partially solved. GPT-5.4 Pro solved two equations via direct
  substitution; problem authors solved a third. Six equations remain unsolved" (which six: see the page; not recorded
  here).
- **Strongest known result.** Three equations have infinitely many (or at least large) solutions via explicit
  substitutions (polynomial families).
- **Known computational range.** Small solutions exist (they are listed as "numerical evidence"); the task is to go
  beyond 10^50, i.e. to find families or recurrences.
- **Relevant algorithms.** Search for polynomial/recurrent parametric families (fibrations by conics/cubics: fix
  y = polynomial in t, solve the quadratic in z: discriminant y^4 - 4(x^3 + ...) must be a square — a genus-0/1 condition
  along the fibre); descent via units in cubic fields; LLL on small solutions to guess recurrences.
- **Likely certificate type.** Explicit integer triples (instant exact verification).
- **Estimated computational cost.** Cheap (the verifier is trivial; family search is CPU-hours).
- **Estimated conceptual difficulty.** Medium (the easy substitutions have been found; the rest need a real idea).
- **Obvious attack vectors.** As in CL-CUBIC5 (shared toolkit): write z^2 + y^2 z = -(x^3 + ...), multiply by 4:
  (2z + y^2)^2 = y^4 - 4(x^3 + ...), i.e. integral points on the surface W^2 = y^4 - 4x^3 - 4c(x) and look for curves
  of low degree on it (y and x polynomials in t with the right-hand side a square).
- **Publication potential.** Low-medium (benchmark credit; a note if a general method emerges).
- **Prior-art risk.** Very high: the list is an explicit AI-lab benchmark; GPT-5.4 Pro already solved two equations.
- **Qualitative U(P).** LOW-MEDIUM. Cheap to try and fully certified, but the competition is maximal. Only worth it
  as a side-effect of CL-CUBIC5's toolkit. Target type: construction.

