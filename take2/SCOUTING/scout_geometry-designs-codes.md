# take2 scouting report: discrete & finite geometry / combinatorial designs / coding theory / tilings & packings

Scout: geometry-designs-codes scout (take2 cycle, Prompt2 sections 1, 4, 22)
Date: 2026-09-26
Status of this file: IN PROGRESS (written incrementally; a status line at the end says when the pass is complete)

Provisional keys only (e.g. `GD-xxx`). No `T2-Nxx` IDs are assigned here; those are assigned later in
`SCOUTING/CANDIDATE_POOL.md`. No bare repository `Pxx` names are used for take2 problems.

Excluded by instruction: Baillie-PSW (T2-R01), rational Diophantine septuple (T2-R02), Earth-Moon (T2-R03),
the IRDCS covering problems (T2-R04, T2-R05), Gog-Magog (T2-R06), and T2-N01 (odd / divisible-by-k IRDCS).
Also not duplicated: candidates already in `scout_graphs.md`, `scout_numbertheory.md`, `scout_oeis.md`
(the number-theory scout explicitly handed the lead "maximum Sidon set in F_2^t, t >= 11" to a coding/design scout;
it is assessed below).

Claim labels follow Prompt2 sections 12-13. Everything in this file is a literature/status assessment, not a
mathematical claim. "Open as of <date>" means only: no resolution was found by the searches listed; it never
means that novelty of any future result is established (Prompt2 section 12: never infer novelty from not finding
exact wording).

## Environment assumed for cost estimates
4 shared CPUs (scouting budget: 1 core), 15 GB RAM; python3 + ortools/pysat/networkx/numpy; cadical; nauty; gcc; PARI/GP.

## Index of candidates
(filled in as candidates are completed; see the summary ranking at the end)

## Candidates

(appended below, one section per candidate)

### Candidate GD-ARCS-PG2 — smallest open (n,r)-arc cells in PG(2,11) and PG(2,13): do (44,5)-, (90,9)-arcs in PG(2,11) or (39,4)-arcs in PG(2,13) exist?

- **Exact statement.** An (n,r)-arc in PG(2,q) is a set of n points meeting every line in at most r points (and some
  line in exactly r); m_r(2,q) is the largest such n. Equivalently, projective [n,3,n-r]_q codes. Open cells with the
  smallest q (Ball's table, below): m_5(2,11) in {43,44,45}; m_9(2,11) in {89,90}; m_10(2,11) in {100,101,102}
  (complements: double blocking sets of size 31..33); m_4(2,13) in {38,39,40}; m_5(2,13) in {49..53};
  m_6(2,13) in {64,65,66}; m_10(2,13) in {118,119}; m_11(2,13) in {132,133}; m_12(2,13) in {145,146,147}.
  Concrete decision questions: (Q1) does a (44,5)-arc exist in PG(2,11)? If not, m_5(2,11) = 43 (deleting a point of a
  (45,5)-arc leaves a (44,5)-arc, because m_4(2,11) = 32 < 44). (Q2) does a (90,9)-arc exist in PG(2,11)? (Q3) does a
  (39,4)-arc exist in PG(2,13)?
- **Source.** S. Ball, "Table of bounds on three dimensional linear codes or (n,r) arcs in PG(2,q)",
  http://web.mat.upc.edu/simeon.michael.ball/codebounds.html (page dated 12 November 2019; downloaded and parsed
  2026-09-26; the q = 11 column reads r=5: "43 ... 45", r=9: "89 ... 90", r=10: "100 ... 102"; q = 13: r=4 "38 ... 40").
  Background: S. Ball, J.W.P. Hirschfeld, "Bounds on (n,r)-arcs and their application to linear codes", Finite Fields
  Appl. 11 (2005). Rigidity result: M. Braun, "Update: Some new results on lower bounds on (n,r)-arcs in PG(2,q) for
  q <= 31", arXiv:2106.05908 (v1 10 Jun 2021; https://arxiv.org/abs/2106.05908, accessed 2026-09-26), verbatim:
  "we show by systematically excluding possible automorphisms that putative (44,5)-arcs, (90,9)-arcs in PG(2,11), and
  (39,4)-arcs in PG(2,13) -- in case of their existence -- are rigid, i.e. they all would only admit the trivial
  automorphism group of order 1. In addition, putative (50,5)-arcs, (65,6)-arcs, (119,10)-arcs, (133,11)-arcs, and
  (146,12)-arcs in PG(2,13) would be rigid or would admit a unique automorphism group (up to conjugation) of order 2."
  Earlier: M. Braun, "New lower bounds on the size of (n,r)-arcs in PG(2,q)", arXiv:1808.02702 (J. Combin. Des. 2019);
  G. Cook (2012, per Ball's table amendment: no (34,4)- or (33,4)-arcs in PG(2,11)); Daskalov et al., "New (k;r)-arcs in
  the projective plane of order thirteen", J. Geom. (2004), https://link.springer.com/article/10.1007/s00022-004-1779-2
  (search snippet mentions a section on nonexistence of (40;4)-arcs in PG(2,13); NOT READ, and Ball's 2019 table still
  lists 38..40, so this must be reconciled before any claim).
- **Source date.** Table 2019 (last amendment Nov 2019); Braun 2021.
- **Area.** Finite geometry / coding theory (projective 3-dimensional codes, multiple blocking sets).
- **Last confirmed open-status date.** 2026-09-26. Method: Ball's live table (2019), Braun 2021 abstract, searches for
  the exact parameters "(44,5)-arcs", "(90,9)-arcs", "(39,4)-arcs" and for 2023-2026 (n,r)-arc papers by
  Kurz/Bouyukliev/Daskalov (nothing resolving these cells found; arXiv:2302.10162 (Korchmaros-Nagy-Szonyi 2023) is
  about completeness, not these cells; arXiv:2409.02099 is about Hjelmslev planes). The 2025 survey "Arcs, Caps and
  Generalisations in a Finite Projective Space", Mathematics 13(9) 1489 (https://www.mdpi.com/2227-7390/13/9/1489)
  returned HTTP 403 -- NOT READ; it must be checked before investing. Status: open as far as found.
- **Strongest known result.** Lower bounds by explicit arcs (Gulliver 2010 (78,8) in PG(2,11); Daskalov 2017 examples
  for all PG(2,13) lower bounds; Braun 2018-2021 via prescribed automorphisms + ILP). Upper bounds 45 / 90 / 40 from
  general theory (e.g. m_r(2,q) <= (r-1)q + 1 for odd q). Braun 2021: any (44,5)-, (90,9)-arc in PG(2,11) or (39,4)-arc
  in PG(2,13) has trivial automorphism group.
- **Known computational range.** Every search with a nontrivial prescribed automorphism group is exhausted for the
  three Q-cells (Braun 2021). No published exhaustive (automorphism-free) classification for these cells was found.
  The analogous smaller cell m_4(2,11) = 32 was settled by a computer classification (Cook 2012).
- **Relevant algorithms.** SAT/pseudo-Boolean (133 or 183 Boolean point variables, one at-most-r cardinality
  constraint per line, total-size constraint), with symmetry breaking under PGL(3,q) (|PGL(3,11)| = 212,427,600);
  canonical augmentation / orderly generation over partial arcs with nauty; the standard counting equations for the
  line-intersection spectrum (t_i) plus "sub-structure" case splits (fix a line meeting the arc in r points and
  enumerate the configuration on the pencils through it); ILP (CP-SAT) with lexicographic symmetry breaking;
  independent check by a second method (e.g. exact-cover style search on the dual).
- **Likely certificate type.** Existence: an explicit point set (list of 44/90/39 homogeneous coordinates); check =
  count points on each of the q^2+q+1 lines (trivial). Nonexistence: DRAT/LRAT proof for a SAT encoding with verified
  symmetry-breaking preprocessing, or a reproducible exhaustive classification with two independent implementations.
- **Estimated computational cost.** Existence side: heuristic/local search is minutes to hours per run, but Braun's
  rigidity result removes the cheap symmetric route. Nonexistence side: unknown; must be piloted (the plain SAT instance
  with 133 variables is small, but PGL symmetry makes naive CDCL slow; with a fixed r-secant and fixed frame the case
  split could be tractable in CPU-hours to CPU-days). A 10-minute pilot is the first step.
- **Estimated conceptual difficulty.** Low-medium (the questions are purely finite; main difficulty is making the
  exhaustive search efficient and trustworthy).
- **Obvious attack vectors.** (1) Q1 via the case split on a fixed 5-secant, with the counting equations restricting the
  intersection spectrum; (2) SAT + symmetry-breaking predicates + cube-and-conquer; (3) for existence, simulated
  annealing / tabu over point sets minimising excess over the line cap, seeded from the known 43-arcs; (4) the
  double-blocking-set formulation for m_10(2,11) (a 31- or 32-point double blocking set in PG(2,11)).
- **Publication potential.** Moderate. Settling m_5(2,11) = 43 (or finding a rigid 44-arc) closes a cell open since at
  least the 2005 Ball-Hirschfeld survey; a short paper (Des. Codes Cryptogr., J. Geom., Discrete Math., Adv. Math.
  Commun.), stronger if several cells (Q1-Q3) are closed together with verified certificates. It also fixes an entry of
  the "longest [n,3,d]_11 code" problem.
- **Prior-art risk.** Moderate. Specialists (Braun, Kurz, Daskalov, Bouyukliev, Marcugini-Pambianco) are active; the
  table owner has not updated since 2019 (so results after 2019 may exist only in papers); the unread 2025 survey and
  the Daskalov (40;4) remark must be checked. No sign of AI-lab or distributed-computing activity.
- **Qualitative U(P).** MEDIUM-HIGH. Finite, exact, small instance size, cheap existence check, decisive nonexistence
  certificate possible (DRAT); Braun's rigidity result both raises the value of an exhaustive search and hints that
  existence is unlikely. Risk: nonexistence search may be harder than it looks; modest mathematical value per cell.
  Target type: classification (nonexistence) with a construction fallback.


### Candidate GD-POLYOMINO-ORDER — is there a polyomino of order 6, or of odd order > 1 (5, 7, ...)?

- **Exact statement.** The *order* of a polyomino P (Klarner 1969) is the least number of congruent copies of P
  (rotations and reflections allowed) that tile some rectangle. Known: no polyomino has order 3 (Stewart-Wormstein 1992);
  orders 1, 2, 4, 4s (all s, Golomb 1989) and sporadic even orders such as 10, 18, 24, 28 (and many more by Reid) exist.
  Open: (Q1) is there a polyomino of order 6 (the smallest even order with no known example)? (Q2) is there a polyomino
  whose order is odd and > 1 (the first candidates are 5 and 7)? Finite sub-goal: settle Q1/Q2 for all k-ominoes with
  k <= K for K as large as possible (a finite exhaustive search), and publish the first complete order table up to K.
- **Source.** G. Barequet, S.W. Golomb, D.A. Klarner, "Polyominoes", Chapter 14 of Handbook of Discrete and
  Computational Geometry, 3rd ed. (CRC 2017), http://www.csun.edu/~ctoth/Handbook/chap14.pdf (downloaded and
  text-extracted 2026-09-26), verbatim: "No polyomino whose order is an odd number greater than 1 has ever been found,
  but the possibility that such polyominoes exist (with orders greater than 3) has never been ruled out. The smallest
  even order for which no example is known is 6. [...] Michael Reid's order-6 "heptabolo" (a figure made of seven
  congruent isosceles right triangles). Is there any polyomino of order 6?" Also: I. Stewart, A. Wormstein, "Polyominoes
  of order 3 do not exist", JCTA 61 (1992) 130-136; M. Reid, "Tiling rectangles and half strips with congruent
  polyominoes", JCTA 80 (1997); J. Yang (2014): rectangular tileability for *sets* of polyominoes is undecidable (single
  polyomino: open, Handbook Problem 14.7.1).
- **Source date.** 2017 (Handbook 3rd ed.); problem dates to Klarner 1969 / Golomb.
- **Area.** Tilings / polyominoes (recreational but academically established: JCTA papers).
- **Last confirmed open-status date.** 2026-09-26. Method: 3 web searches (order 6 / odd order / 2023-2026 discoveries);
  polyominoes.org/rectifiable (D. Grekov, last updated 26 Sep 2022; lists orders 1, 2, 4, 10, 12, 18, 28, 76, 92, 180
  for its catalogued shapes, no order 6 or odd order); Puzzle Zapper blog polyomino tag (no order-6/odd-order post);
  tilingsearch.mit.edu (B. Wichmann's tiling database; no statement found). Reid's own "rectifiable polyominoes" pages
  (old URL www.math.ucf.edu/~reid/Polyomino/ now redirects away) and www.recmath.com PolyPages (HTTP 503) were NOT
  accessible; the exact range of Reid's past exhaustive searches is therefore unknown and must be obtained (e.g. via the
  Wayback Machine) before investing. No resolution found.
- **Strongest known result.** Order 3 impossible (general proof). Order 6 realised by a polyabolo (Reid) but by no
  polyomino. Odd polyominoes (tiling some rectangle with an odd number of copies) exist (Klarner; Reid's L-shaped
  families), but their *minimal* count is always even so far.
- **Known computational range.** Unknown to this scout (see above). Free k-omino counts: 35 (k=6), 63,600 (k=12),
  901,971 (k=14), 13,079,255 (k=16), ~1.9e8 (k=18), so exhaustive screening to k ~ 16 is cheap and to k ~ 18-20 is
  feasible with pruning on one core over days.
- **Relevant algorithms.** Redelmeier/Jensen polyomino generation; for each P and each rectangle a x b with ab = 5k, 6k,
  7k (a, b bounded by P's bounding box), exact-cover search (Knuth's DLX / Algorithm X, or SAT with cadical); fast
  filters (corner and boundary-fit tests, colouring/parity arguments, "P must fit into a corner" tests); certify that
  the order is not 1, 2 or 4 by the same solver.
- **Likely certificate type.** Existence: an explicit rectangle tiling by 6 (or 5, 7) copies, plus exhaustive
  certificates that 1, 2 and 4 copies tile no rectangle (small exact-cover UNSAT runs, each independently re-checkable).
  Negative result: complete, reproducible screening of all k-ominoes, k <= K, with two independent implementations.
- **Estimated computational cost.** Pilot needed; per (P, rectangle) instance the exact cover with <= 7 pieces is
  microseconds to milliseconds, so the cost is dominated by the number of polyominoes: CPU-hours for k <= 16, CPU-days
  for k <= 18-19 on one core.
- **Estimated conceptual difficulty.** Low for the finite screening; high for a general impossibility proof (as for
  order 3). The existence of an order-6 polyomino is plausible (the 6-copy analogue exists for polyaboloes) but it may
  require k beyond reach.
- **Obvious attack vectors.** (1) Exhaustive screening by size with a certified exact-cover solver; (2) structured
  search: polyominoes built from Reid's heptabolo idea (dissect the order-6 polyabolo pattern into squares at a finer
  scale), or "3 x 2 arrangements" of an order-2 pair that cannot pair up themselves; (3) SAT search where the shape of P
  is itself a variable (P inside a w x h box, 6 placements forming an a x b rectangle, plus constraints forbidding order
  1/2/4 checked lazily via CEGAR).
- **Publication potential.** An order-6 polyomino (or any odd order) would be a notable short note (Handbook-listed open
  question since 1969; e.g. Amer. Math. Monthly, Math. Magazine, Electron. J. Combin.). A negative exhaustive result to a
  large K plus a complete order census is publishable only as a modest computational note / OEIS contribution.
- **Prior-art risk.** Low-moderate: recreational-mathematics community (Reid, Clarke, Grekov, Kamenetsky) has searched
  specific families for decades; results may sit on personal web pages rather than in papers. No AI-lab activity found.
- **Qualitative U(P).** MEDIUM. Very cheap exact verification and a clean existential target; the main uncertainty is
  whether an example exists within computational reach. Target type: construction (with finite-extension fallback).

## Rejected / deprioritized leads (running list, appended as checked)

| lead | current status found (2026-09-26) | reason rejected |
|---|---|---|
| No-three-in-line: 2n-point solutions beyond the last computed n (suggested in the brief) | Flammenkamp's page https://wwwhomes.uni-bielefeld.de/achim/no3in/readme.html (last modified 2026-09-11, accessed 2026-09-26): 2025-2026 news entries by T. Prellberg (n = 43..50, 57, 58, 59-64, 74), M. Riley (all 32,577 solutions for n = 19; n = 47 in class dia2; Feb 2026), M. Heule (up to n = 72 Mar-Jun 2026; n = 71, 73, 76 Jul-Aug 2026), J. Davies, A. Kudriashov. Solutions now known for every n from 8 to 76; smallest n with no known solution is 77. (The old table.txt on the same site still says "last update: 31. Januar 1997" and lists only up to 52 -- stale, do not cite.) Related 2026 variants: arXiv:2605.09215 (checkerboard grid), arXiv:2606.02843 (extensible no-(k(n)+1)-in-line); GitHub repo spicylemonade/no-three-in-line-47 | live multi-group race including a leading SAT expert (Heule), frontier moved by ~24 in 12 months; any n = 77 result is likely to be scooped within weeks; prior-art risk extreme |
| Costas arrays of orders 32 and 33 (existence; suggested in the brief) | still open (no Costas array of order 32 or 33 known; Wikipedia "Costas array" and OEIS A008404, accessed 2026-09-26). Full exhaustive enumeration published through order 29 (Drakakis-Iorio-Rickard-Walsh 2011; orders 30-31 not re-checked in this pass). Symmetric sub-case: B. Dumitru, C. Budala, "An Exhaustive Census of Main-Diagonal Symmetric Costas Arrays of Orders 37-42", arXiv:2608.28690 (26 Aug 2026; https://arxiv.org/abs/2608.28690, accessed 2026-09-26) cites a published census through order 36, so the symmetric classes at 32/33 are already exhausted; 2011 survey: Drakakis et al., "Open problems in Costas arrays", arXiv:1102.5727 | the remaining (asymmetric) search space at n = 32 is many orders of magnitude beyond the order-29 enumeration, which itself took large multi-machine compute; active 2026 group; no 4-CPU angle identified |
