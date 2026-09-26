# take2 scouting report: discrete & finite geometry / combinatorial designs / coding theory / tilings & packings

Scout: geometry-designs-codes scout (take2 cycle, Prompt2 sections 1, 4, 22)
Date: 2026-09-26
Status of this file: COMPLETE for this scouting pass (2026-09-26); written incrementally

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
| provisional key | section title | target type | U(P) |
|---|---|---|---|
| GD-ARCS-PG2 | (44,5)-/(90,9)-arcs in PG(2,11), (39,4)-arcs in PG(2,13): smallest open (n,r)-arc cells | classification (+construction) | MEDIUM-HIGH |
| GD-POLYOMINO-ORDER | polyomino of order 6, or of odd order > 1 | construction (+finite-extension) | MEDIUM |
| GD-PERFECT-STS | perfect Steiner triple system of order 27 (31, 37, ...) | construction | MEDIUM-LOW |
| GD-DOPT-198 | D-optimal design of order 198 (SDS in a group of order 99) | construction | MEDIUM-LOW |
| GD-INTEGRAL-8GP | 8 points in general position with integral distances (Erdos) | construction | MEDIUM-LOW |
| GD-COVER-NEXT | next small covering numbers after C(12,6,4) = 41 | classification | LOW-MEDIUM |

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

### Candidate GD-PERFECT-STS — does a perfect Steiner triple system of order 27 (or 31, 37, 39, 43, 45, ...) exist?

- **Exact statement.** For an STS(v) and two points a, b, the *cycle graph* G(a,b) on the other v-2 points joins x, y
  when {a,x,y} or {b,x,y} is a triple; it is a union of even cycles. The STS is *perfect* if every G(a,b) is a single
  (v-3)-cycle (plus the isolated third point of the triple through a, b). Question: for which admissible v
  (v = 1, 3 mod 6) does a perfect STS(v) exist? Smallest open case (to be confirmed, see status): v = 27; next 31, 37,
  39, 43, 45, 49, ... Existence at one order is settled by one explicit system.
- **Source.** M.J. Grannell, T.S. Griggs, J.P. Murphy, "Some new perfect Steiner triple systems", J. Combin. Des. 7
  (1999) 327-330 (perfect STS(v) for v = 79, 139, 367, 811, 1531, 25771, 50923, 61339, 69991; earlier known 7, 9, 25,
  33); P. Kaski, "Nonexistence of perfect Steiner triple systems of orders 19 and 21", Bayreuther Math. Schr. 74 (2005)
  130-135 (bibliographic data from search snippets, paper not read); a 14th example of order 135859 by Grannell-Griggs
  (cited via A.D. Forbes, M.J. Grannell, T.S. Griggs, "On 6-sparse Steiner triple systems", JCTA 114 (2007); snippet).
  Recent restatement (search snippet, 2026-09-26): "Perfect Steiner triple systems ... only 14 of these are known";
  "No perfect Steiner triple systems of order less than or equal to 21 exist, and only sporadic examples of larger orders
  are known" (Properties of Steiner triple systems of order 21, arXiv:2401.13356, 2024 / oro.open.ac.uk/98860).
  Orders 13 and 15 are excluded by the complete classifications of STS(13) and STS(15).
- **Source date.** 1999 / 2005 / 2007; restated 2024.
- **Area.** Combinatorial designs (Steiner triple systems; related to atomic / pan-Hamiltonian Latin squares and to
  perfect 1-factorisations -- the graph scout's G-P1F-K64 is a sibling problem).
- **Last confirmed open-status date.** 2026-09-26, WITH A CAVEAT. Method: 6 web searches (perfect STS known orders,
  order 27/31/37, 2020-2026 constructions, Kaski 2005 title search); no report of a perfect STS of any new order after
  135859 and no nonexistence result beyond v = 21 found. The claim that v = 27 is the smallest open order is this
  scout's inference from the known list (7, 9, 25, 33, ...) and the nonexistence results (13, 15, 19, 21); it must be
  checked against the Handbook of Combinatorial Designs (2nd ed., 2007, triple systems chapter) and Grannell-Griggs
  surveys before any work. Several sources (OU repository PDFs) were blocked by a Cloudflare challenge.
- **Strongest known result.** 14 perfect STS known (orders above). Nonexistence for v = 13, 15, 19, 21. The 1999
  constructions are cyclic-type systems over prime orders, so small primes (31, 37, 43, 61, 67, 73) were presumably
  excluded within that family only (NOT verified).
- **Known computational range.** Complete nonexistence to v = 21 (Kaski 2005). All transitive STS(27) have been
  enumerated ("Transitive Steiner and Kirkman triple systems of order 27", ResearchGate 232070338; not read), so a
  perfect STS(27) with a point-transitive group is presumably excluded or would be known -- to be checked.
- **Relevant algorithms.** Hill-climbing STS generation (Stinson) with a perfection objective (number of short cycles
  in all cycle graphs); exact cover / SAT with prescribed automorphism groups (Kramer-Mesner style orbit matrices) and
  lazy (CEGAR) cuts forbidding short cycles (a 4-cycle in G(a,b) is a Pasch configuration, so perfect systems are
  anti-Pasch, anti-mitre, ...); for nonexistence, Kaski-style orderly generation from a fixed Hamiltonian cycle graph.
- **Likely certificate type.** An explicit list of v(v-1)/6 triples (117 for v = 27); verification = check the STS
  axioms and compute all C(v,2) cycle graphs (trivial). Nonexistence: exhaustive search log with two implementations.
- **Estimated computational cost.** Existence searches with prescribed groups of order 3..13 (orbit counts small):
  CPU-minutes to CPU-hours per group; unconstrained stochastic search: unknown success rate (perfect systems are
  extremely rare). Nonexistence at v = 27: probably infeasible on 4 CPUs (the STS(27) space is astronomically larger
  than STS(21), which alone has about 1.5e16 isomorphism classes, Heinlein-Ostergard 2023).
- **Estimated conceptual difficulty.** Low for existence attempts; high for any nonexistence proof.
- **Obvious attack vectors.** (1) Enumerate STS(27) and STS(31)/STS(37) with prescribed automorphisms of small order
  (Z_3, Z_5, Z_7, Z_13 with fixed points, Frobenius groups) and test perfection; (2) simulated annealing on the
  "total short-cycle count" objective using Pasch/cycle switches; (3) look for systems derived from atomic Latin
  squares of order 27 (Wanless et al.) that happen to be totally symmetric.
- **Publication potential.** Moderate: a perfect STS(27) (or any new small order) would be the first new order in about
  20 years and a clean note (J. Combin. Des., Australas. J. Combin.); a family would be stronger.
- **Prior-art risk.** Moderate: Grannell-Griggs-Forbes and Kaski-Ostergard groups have the tools; negative searches may
  exist unpublished. No AI-lab or distributed activity found.
- **Qualitative U(P).** MEDIUM-LOW. Trivial verification and one-certificate resolution, but success probability is
  unclear (the existing searches likely covered the symmetric cases) and the open-status claim for v = 27 needs a
  Handbook-level confirmation. Target type: construction.

### Candidate GD-DOPT-198 — a D-optimal design of order 198 (two-circulant / SDS with v = 99)

- **Exact statement.** For n = 2v = 2 mod 4, Ehlich's bound det M <= (2n-2)(n-2)^(n/2-1) for n x n (+-1)-matrices is
  attained iff there are two v x v (+-1)-matrices A, B with AA^T + BB^T = (2v-2)I + 2J and AB^T = BA^T (a
  "D-optimal design", DO-design); a necessary condition is that 2v - 1 (equivalently 4v - 2 = a^2 + b^2) is a sum of
  two squares. The standard construction uses circulant A, B, i.e. supplementary difference sets (SDS) (v; r, s; lambda)
  in Z_v. Question: does a D-optimal design of order 198 (v = 99) exist? For v = 99: 4v - 2 = 394 = 13^2 + 15^2 is the
  only odd decomposition, forcing row sums 13, 15, i.e. an SDS (99; 43, 42; 36) (or complements) if the design is of
  two-circulant type (this reduction is the scout's own arithmetic; to be re-derived).
- **Source.** D.Z. Djokovic, I.S. Kotsireas, "D-optimal matrices of orders 118, 138, 150, 154 and 174", in Algebraic
  Design Theory and Hadamard Matrices, Springer PROMS 133 (2015), arXiv:1408.6116 (https://arxiv.org/pdf/1408.6116,
  accessed 2026-09-26 via search snippet): "DO-designs of order 2v < 200, with v odd, exist for all feasible orders
  except for v = 99"; "The smallest undecided order for DO-designs is now 198." Earlier: Djokovic-Kotsireas, "New
  results on D-optimal matrices", arXiv:1103.3626 (2011); D.Z. Djokovic, "Some new D-optimal designs", Australas. J.
  Combin. 15 (1997); M. Gysin, "New D-optimal designs via cyclotomy and generalised cyclotomy", AJC 15 (1997).
- **Source date.** 2014 (arXiv) / 2015 (book).
- **Area.** Combinatorial matrix theory / difference families (design theory), statistical design of experiments.
- **Last confirmed open-status date.** 2026-09-26. Method: 2 web searches (open orders of D-optimal designs 2023-2026;
  "order 198" / "v = 99"); nothing after 2015 addresses v = 99 in the results. Not checked: Orrick's maximal-determinant
  pages, Djokovic's later papers (he published on SDS until ~2020), Bright/Kotsireas SAT+CAS papers. Status: open as far
  as found.
- **Strongest known result.** All feasible odd v < 99 realised by two-circulant designs (Djokovic-Kotsireas 2014/15 closed
  v = 59, 69, 75, 77, 87); v = 99 is the smallest undecided order.
- **Known computational range.** Djokovic-Kotsireas used compression of complementary sequences (compress Z_99 onto
  Z_33, Z_11, Z_9) with power-spectral-density filtering; the failure at v = 99 is undocumented in detail (no
  "exhaustive under compression" claim was found).
- **Relevant algorithms.** Compression + PSD test (Djokovic-Kotsireas), SAT+CAS (Bright-Kotsireas-Ganesh style: SAT
  solver with a programmatic PSD/autocorrelation checker), cyclotomic-orbit ansatz (unions of orbits of a multiplier
  subgroup of Z_99^*), SDS search in the non-cyclic group Z_3 x Z_33 (group-developed matrices also work) --
  potentially an under-explored angle.
- **Likely certificate type.** Two subsets of Z_99 (or of Z_3 x Z_33); verification = periodic autocorrelation sums
  (O(v^2), exact integers) and the resulting 198 x 198 determinant identity.
- **Estimated computational cost.** Unknown; the multiplier-orbit ansatz with small subgroups of Z_99^* reduces the
  search to tens to hundreds of orbits (CPU-minutes per ansatz); the full compressed search is plausibly CPU-days
  (to be piloted).
- **Estimated conceptual difficulty.** Low-medium (pure search engineering) unless no design with symmetry exists.
- **Obvious attack vectors.** (1) SDS with a multiplier (x -> tx) invariance for each small-order subgroup of Z_99^*;
  (2) compression to Z_33 and Z_9 with PSD filtering, then lifting via SAT; (3) the non-cyclic group Z_3 x Z_33.
- **Publication potential.** Moderate-low: a single new order is a short note (Australas. J. Combin., J. Combin. Des.,
  Spec. Matrices); value is higher if combined with the next open orders above 200.
- **Prior-art risk.** Moderate: a small, expert community (Djokovic, Kotsireas, Bright, Koukouvinos); a 2016-2026 result
  may exist that the searches missed. No distributed or AI-lab activity found.
- **Qualitative U(P).** MEDIUM-LOW. Clean existential target with a trivial certificate, but specialists with the same
  tools stopped here, so success needs a new structural ansatz. Target type: construction.

### Candidate GD-INTEGRAL-8GP — eight points in general position with all pairwise distances integral (Erdos)

- **Exact statement.** Does there exist a set of 8 points in the Euclidean plane, no three on a line and no four on a
  circle, with all 28 pairwise distances integers? (Equivalently: is a(8) of OEIS A096873 defined?) More generally,
  is there such a set for every n (Erdos)? Existence for n = 8 is settled by one explicit configuration.
- **Source.** OEIS A096873 "Minimum diameter of an integral set of n points in the plane, no 3 on a line, no 4 on a
  circle": data 1, 1, 1, 8, 73, 174, 22270 (n = 1..7), comment "As of 2011, it is not known if this sequence is finite or
  even if a(8) exists" (https://oeis.org/A096873, fetched 2026-09-26); T. Kreisel, S. Kurz, "There are integral
  heptagons, no three points on a line, no four on a circle", Discrete Comput. Geom. 39 (2008) 786-790, arXiv:0804.1303
  (answered Erdos's question for 7 points; a(7) = 22270); J. Solymosi, F. de Zeeuw, "On a question of Erdos and Ulam",
  DCG 43 (2010) 393-401. Recent related work: N.N. Avdeev, E.A. Lushina, "On the characteristic and diameter of planar
  integral point sets", Australas. J. Combin. 93(3) (2025) 461-477 (https://ajc.maths.uq.edu.au/pdf/93/ajc_v93_p461.pdf,
  downloaded and text-searched 2026-09-26: improves diameter lower bounds for sets with no collinear triples; no
  8-point general-position example is reported).
- **Source date.** 2008 (heptagons); open-status restated in OEIS (2011 comment, page current 2026).
- **Area.** Discrete geometry / integral point sets (Diophantine flavour).
- **Last confirmed open-status date.** 2026-09-26. Method: web search (8-point general-position integral sets,
  2024-2026), OEIS A096873 entry, text search of the 2025 AJC paper. No 8-point example found. NOT checked: the
  erdosproblems.com entry for this question (if listed there, it may be under active 2025-2026 AI-assisted attention,
  which would raise the scoop risk) and Kurz's later papers on integral point sets.
- **Strongest known result.** 7-point sets exist (minimum diameter 22270, Kreisel-Kurz 2008); nothing for 8.
- **Known computational range.** Kreisel-Kurz searched by *characteristic* (every non-collinear integral point set has
  coordinates (a, b*sqrt(q)) with rational a, b and a common squarefree q); the diameter range exhausted for 8 points is
  not known to this scout and must be read from the 2008 paper before any work.
- **Relevant algorithms.** Fix a characteristic q; enumerate Heron-type triangles / integer-distance points on the
  lattice Q x Q*sqrt(q) up to diameter D; build a compatibility graph (edge = integral distance) and search 8-cliques
  with incremental no-3-collinear / no-4-concyclic checks (exact integer determinants); prune by the Avdeev-Lushina /
  Solymosi diameter lower bounds; parallel over q.
- **Likely certificate type.** Eight points with exact coordinates in Q x Q*sqrt(q); verification = 28 exact
  integrality checks, C(8,3) collinearity determinants, C(8,4) concyclicity determinants (all exact integer arithmetic).
- **Estimated computational cost.** Unknown; must be piloted by first reproducing a(7) = 22270. If an 8-set needs
  diameter 10^6 or more, a systematic search is CPU-weeks or worse; structured sub-searches (single characteristic,
  symmetric configurations) are CPU-hours.
- **Estimated conceptual difficulty.** Medium: the search is well-defined, but 8-sets may not exist (Bombieri-Lang-type
  heuristics suggest bounded size), in which case no finite certificate settles the question.
- **Obvious attack vectors.** (1) Reproduce the heptagon search, then extend by characteristic with modern clique
  search; (2) extend each known 7-set (and near-misses with one concyclic quadruple) by a single point: one extra point
  must lie at integral distances from 7 given points, a small Diophantine system; (3) symmetric configurations (a
  reflection axis halves the unknowns).
- **Publication potential.** High if an 8-set is found (Erdos question; the 7-point answer appeared in DCG); a negative
  search to a large diameter is only a modest note.
- **Prior-art risk.** Moderate: Kurz-type searches may have been extended unpublished; Erdos-problem visibility attracts
  2025-2026 AI-lab and enthusiast attention (not verified for this problem).
- **Qualitative U(P).** MEDIUM-LOW. Exact, cheap verification and very high value if found, but low and unquantified
  success probability and possibly no example at all. Target type: construction (finite-extension fallback: a(8) > D).

### Candidate GD-COVER-NEXT — the next small covering numbers after C(12,6,4) = 41 (e.g. C(13,7,5), C(14,8,6))

- **Exact statement.** The covering number C(v,k,t) is the minimum number of k-subsets (blocks) of a v-set such that
  every t-subset lies in some block. Target: determine exact values of the smallest covering numbers still open in the
  La Jolla Covering Repository, starting with the cells whose lower bounds were just raised by the C(12,6,4) result:
  C(13,7,5), C(14,8,6), C(15,9,7), C(16,10,8) (and the equivalent Turan numbers). By the Schonheim recursion
  C(v,k,t) >= ceil(v/k * C(v-1,k-1,t-1)), C(12,6,4) = 41 gives C(13,7,5) >= 77, C(14,8,6) >= 135, C(15,9,7) >= 225,
  C(16,10,8) >= 360 (scout's own arithmetic; the paper's stated bounds must be read). Upper bounds: from the La Jolla
  repository (NOT obtained in this pass, see status).
- **Source.** "The covering number C(12,6,4) is 41", arXiv:2607.23766 (submitted 26 Jul 2026; abstract page
  https://arxiv.org/abs/2607.23766 accessed 2026-09-26 lists the author as Charlie Krug; a search-engine summary
  attributes an announcement to "D. Bertram" on 24 July 2026 -- unreconciled): "no 4-(12,6,1) covering with 40 blocks
  exists", via "an exhaustive case analysis over the orbits of a group of order 3840, carried out by satisfiability
  solving", "81 formulas in the primary proof" with "unsatisfiability certificates checked by drat-trim and by the
  formally verified checker cake_lpr"; the result "propagates to improved lower bounds for C(13,7,5), C(14,8,6),
  C(15,9,7) and C(16,10,8)" and gives "the Turan number T(12,8,6) is 41". Repository: D. Gordon, La Jolla Covering
  Repository (https://www.dmgordon.org/cover/ returned HTTP 404 on 2026-09-26; the repository may have moved).
- **Source date.** July 2026.
- **Area.** Combinatorial designs (covering designs / Turan systems).
- **Last confirmed open-status date.** 2026-09-26 for the four cells named above (open per the July 2026 abstract, which
  reports only improved lower bounds). No other 2026 exact-value results were searched individually.
- **Strongest known result.** C(12,6,4) = 41 (2026); lower bounds for the four successor cells from it; upper bounds from
  La Jolla constructions (to be looked up).
- **Known computational range.** Small cells (v <= 12) with k <= 6 largely settled; the 2026 proof needed 81 SAT
  instances over orbits of a group of order 3840.
- **Relevant algorithms.** SAT/ILP with orbit-based symmetry breaking (as in the 2026 paper), DRAT/LPR certificates
  (drat-trim, cake_lpr); for upper bounds, simulated annealing / tabu and prescribed-automorphism ILP.
- **Likely certificate type.** Upper bound: explicit block list (trivial check). Lower bound (exact value):
  UNSAT certificates checked by a verified checker, plus a proof of the symmetry reduction.
- **Estimated computational cost.** Upper-bound improvements: CPU-hours of local search per cell (La Jolla bounds are
  already heavily optimised, so gains are unlikely). Exact lower bounds: CPU-days to CPU-weeks per cell by analogy with
  C(12,6,4) (to be piloted).
- **Estimated conceptual difficulty.** Low-medium (engineering of symmetry-reduced SAT encodings).
- **Obvious attack vectors.** Reuse the 2026 orbit-splitting method on the next cells; derived-design arguments
  (a covering with b blocks has a point of degree >= ceil(bk/v), whose derived structure is a smaller covering).
- **Publication potential.** Moderate per closed cell (arXiv note + J. Combin. Des. / Des. Codes Cryptogr.); the 2026
  paper shows such notes are publishable.
- **Prior-art risk.** HIGH: the 2026 author(s) have a working pipeline and an obvious next target list; parallel work
  is likely. Contact/coordination or a clearly different cell would be needed.
- **Qualitative U(P).** LOW-MEDIUM. Excellent verification story, but a fresh live competitor on exactly these cells.
  Target type: classification (exact value).

## Rejected / deprioritized leads (running list, appended as checked)

| lead | current status found (2026-09-26) | reason rejected |
|---|---|---|
| No-three-in-line: 2n-point solutions beyond the last computed n (suggested in the brief) | Flammenkamp's page https://wwwhomes.uni-bielefeld.de/achim/no3in/readme.html (last modified 2026-09-11, accessed 2026-09-26): 2025-2026 news entries by T. Prellberg (n = 43..50, 57, 58, 59-64, 74), M. Riley (all 32,577 solutions for n = 19; n = 47 in class dia2; Feb 2026), M. Heule (up to n = 72 Mar-Jun 2026; n = 71, 73, 76 Jul-Aug 2026), J. Davies, A. Kudriashov. Solutions now known for every n from 8 to 76; smallest n with no known solution is 77. (The old table.txt on the same site still says "last update: 31. Januar 1997" and lists only up to 52 -- stale, do not cite.) Related 2026 variants: arXiv:2605.09215 (checkerboard grid), arXiv:2606.02843 (extensible no-(k(n)+1)-in-line); GitHub repo spicylemonade/no-three-in-line-47 | live multi-group race including a leading SAT expert (Heule), frontier moved by ~24 in 12 months; any n = 77 result is likely to be scooped within weeks; prior-art risk extreme |
| Costas arrays of orders 32 and 33 (existence; suggested in the brief) | still open (no Costas array of order 32 or 33 known; Wikipedia "Costas array" and OEIS A008404, accessed 2026-09-26). Full exhaustive enumeration published through order 29 (Drakakis-Iorio-Rickard-Walsh 2011; orders 30-31 not re-checked in this pass). Symmetric sub-case: B. Dumitru, C. Budala, "An Exhaustive Census of Main-Diagonal Symmetric Costas Arrays of Orders 37-42", arXiv:2608.28690 (26 Aug 2026; https://arxiv.org/abs/2608.28690, accessed 2026-09-26) cites a published census through order 36, so the symmetric classes at 32/33 are already exhausted; 2011 survey: Drakakis et al., "Open problems in Costas arrays", arXiv:1102.5727 | the remaining (asymmetric) search space at n = 32 is many orders of magnitude beyond the order-29 enumeration, which itself took large multi-machine compute; active 2026 group; no 4-CPU angle identified |
| Heesch number >= 7; polyform with isohedral number exactly 7 | both open: C.S. Kaplan, "The Path to Aperiodic Monotiles", arXiv:2509.12216 (2 Sep 2025; https://arxiv.org/html/2509.12216, accessed 2026-09-26): finite Heesch numbers known only "from zero up to a rather paltry six" (B. Basic, 2021); J. Myers found polyforms with every isohedral number up to ten "excluding seven", "a hole begging to be filled". Kaplan, "Heesch numbers of unmarked polyforms", arXiv:2105.09438 (exhaustive to 19-ominoes, 17-hexes, 24-iamonds); Kaplan, "Detecting isohedral polyforms with a SAT solver", EPTCS 403 (2024), arXiv:2406.16407. Myers' page https://www.polyomino.org.uk/mathematics/polyform-tiling/ (last updated 17 July 2026, accessed 2026-09-26): isohedral classification done through 25-ominoes, 22-hexes, 30-iamonds, 25-kites | exhaustive ranges are enormous (Myers: "trillions of polyominoes") and still being extended in 2026 by the specialist; a 4-CPU machine cannot extend them. Only a structural design idea (a gadget forcing exactly 7 orbits) could work; no such angle identified. Kept as a remark, not a candidate |
| Maximum Sidon set in F_2^t for t >= 11 (= longest binary linear code with t check bits and d = 5; lead handed over by the number-theory scout) | open; I. Czerwinski, A. Pott, "On large Sidon sets", arXiv:2411.12911 (v1 19 Nov 2024, revised 1 Jan 2026; https://arxiv.org/abs/2411.12911, accessed 2026-09-26): new large Sidon sets each give "a binary linear code with t check bits, minimum distance 5, and a length not known so far" | active specialist group producing records in 2024-2026; lower-bound progress needs new algebraic constructions, upper bounds need classification of codes with 11 check bits under GL(11,2) (far beyond a 4-CPU budget); overlaps codetables.de competition. Not taken |
| Minimum Kochen-Specker vector system in dimension 3 (24 <= min <= 31) | open but live: lower bound 24 by Li-Bright-Ganesh (arXiv:2306.13319, 2023) and independently Kirchweger-Peitl-Szeider (SAT modulo symmetries, arXiv:2306.10427); 2026 follow-ups "The Algebraic Landscape of Kochen-Specker Sets in Dimension Three", arXiv:2603.16988 (Mar 2026) and "SAT + NAUTY: Orderly Generation of Small Kochen-Specker Sets Containing the Smallest State-independent Contextuality Set", arXiv:2604.19947 (Apr 2026) (search results, accessed 2026-09-26) | two specialist SAT groups with large compute actively pushing the bound in 2026; extremely high scoop risk; no 4-CPU angle |
| Hadamard matrix of order 668; Steiner system S(2,6,51); three MOLS of order 10; football-pool number K_3(6,1) (71 <= K <= 73) | NOT re-checked in this pass (tool budget) | deprioritised on structural grounds: famous, heavily attacked, and the known partial searches used far more than 4 CPUs (e.g. the K_3(6,1) >= 71 bound used a large computational grid, Linderoth-Margot-Thain 2009); no specific under-explored angle identified. Re-check before any future consideration |
| Covering-design upper-bound records (single La Jolla cells) | La Jolla pages not reachable (404) on 2026-09-26 | individual upper-bound improvements have little publication value; exact values are covered by GD-COVER-NEXT |


## Summary ranking (qualitative U(P)) and recommendation

1. **GD-ARCS-PG2 (MEDIUM-HIGH).** Smallest instances (133 / 183 points), decisive certificates in both directions,
   Braun 2021 already exhausted all symmetric cases, table static since 2019. First step: 10-CPU-minute SAT pilot on
   Q1 ((44,5)-arc in PG(2,11)) with a fixed 5-secant and projective frame, and read the 2025 Mathematics survey and the
   2004 Daskalov (40;4) remark to confirm status.
2. **GD-POLYOMINO-ORDER (MEDIUM).** Clean existential target, cheap exact-cover verification, exhaustive screening by
   size is embarrassingly parallel. First step: obtain Reid's past search ranges (Wayback Machine), then screen k <= 12.
3. **GD-PERFECT-STS, GD-DOPT-198, GD-INTEGRAL-8GP (MEDIUM-LOW).** One-certificate existence questions with trivial
   verification, but specialists stopped here with comparable tools; worth only a bounded structured search each.
4. **GD-COVER-NEXT (LOW-MEDIUM).** Ideal verification pipeline but a live 2026 competitor on the same cells.

The two suggested leads with the best textbook profile (no-three-in-line beyond the last computed n; Costas arrays of
orders 32/33) turned out to be a live 2026 race and out of computational reach respectively (see the rejected table).
Similarly live: minimum Kochen-Specker sets in dimension 3 (two SAT groups, 2026 papers).

Status of this file: COMPLETE for this scouting pass (2026-09-26). About 78 tool calls; no computations beyond text
extraction were run; no background processes left running. All open-status statements mean only "no resolution found
by the listed searches on 2026-09-26".
