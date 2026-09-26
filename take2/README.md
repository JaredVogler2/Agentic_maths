# take2 — second research cycle (Prompt2 program)

This folder holds all work of the second research cycle, run under `Prompt2` (repository root) starting 2026-09-26.
Nothing outside `take2/` is modified by this cycle, so the first cycle's work (`research/`, `results/`, `src/`,
`got-p03/`, `gpt-p06/`, ...) stays exactly as it was.

## Naming rules (read this first)

The repository already uses the names **P01–P12** (see `README.md` and `prompts/`). To avoid any confusion, take2
never uses a bare `Pxx` name for its own problems. Every problem in take2 has exactly one take2 ID:

| ID form | meaning | example |
|---|---|---|
| `T2-Rxx` | a problem that **already exists in the repository** as `Pxx`. The two digits are the same as the repository number, so `T2-R05` is the take2 work on repository `P05`. | `T2-R05` = repository P05 (IRDCS with minimum modulus >= 3) |
| `T2-Nxx` | a **new** problem found by take2's scouting. It has no repository `P` number. `T2-N05` has nothing to do with `P05` or `T2-R05`. | `T2-N01` = first new target (see table below) |

Rules for agents:
1. When you write about a problem, use its take2 ID, and add the short name the first time, e.g. "T2-N03 (no-three-in-line)".
2. Never write `P05` alone inside take2 when you mean a take2 folder. Write `repository P05` or `T2-R05`.
3. A `T2-Nxx` number is assigned once and never reused, even if the problem is parked or retired.
4. Each problem has one folder, `take2/<ID>_<short-slug>/`, with a `README.md` stating the frozen problem statement,
   status, labels and file index.
5. Claim labels follow Prompt2 §12 and §13 (`EXPERIMENTAL_OBSERVATION`, `VERIFIED_FINITE_RESULT`, `CONJECTURE`,
   `PROOF_DRAFT`, `PRIOR_ART_FOUND`, `POTENTIALLY_NOVEL`, ...).

## Table of contents

### Program-level files
| path | contents |
|---|---|
| `00_PROGRAM/` | dashboard, ranked portfolio, triage queues (ACTIVE / SCOUTING / PARKED), publication ledger, session log |
| `SCOUTING/` | raw scouting reports and the candidate pool from which `T2-Nxx` IDs are assigned |

### Problems that already exist in the repository (`T2-Rxx`)
| take2 ID | repository name | problem (one line) | queue (take2) | take2 folder |
|---|---|---|---|---|
| T2-R01 | P01 | Baillie–PSW pseudoprime: a composite passing the standard BPSW test | PARKED (audit 2026-09-26; also a public FrontierMath target) | `T2-R01_bpsw-pseudoprime/` |
| T2-R02 | P02 | rational Diophantine septuple: 7 nonzero rationals with every pairwise product + 1 a square (stopped by the user 2026-09-26) | PARKED (audit 2026-09-26; one publishable nucleus: the order-4 / 19-21 note) | `T2-R02_rational-diophantine-septuple/` |
| T2-R03 | P03 (+ `got-p03/`) | Earth–Moon: is some biplanar graph 10-chromatic? Sub-goal: every biplanar graph on 19 vertices is 9-colourable | PARKED (audit 2026-09-26) | `T2-R03_earth-moon-biplanar/` |
| T2-R04 | P04 | IRDCS in which every class is hit at least 3 times (MathOverflow Q1) | PARKED; publishable parts may become Part II of the T2-R05 paper (human decision) | `T2-R04_irdcs-three-hits/` |
| T2-R05 | P05 | IRDCS of every length n >= 17 with minimum modulus >= 3 (MathOverflow Q2); strengthened in take2 to every modulus >= 4 (S11) | ACTIVE_PUBLICATION_WORKFLOW | `T2-R05_irdcs-min-modulus-3/` |
| T2-R06 | P06 (+ `gpt-p06/`, `experiments/p06_k3_gpt/`) | explicit Gog–Magog trapezoid bijection, k >= 3 | OWNED_BY_OTHER_SESSION (branch `claude/optimistic-babbage-asvdof` is active; read-only audit done) | `T2-R06_gog-magog-bijection/` |
| T2-R07 … T2-R12 | P07–P12 | discovery engines (OEIS miner, graph-invariant engine, extremal factory, Diophantine miner, frontier scout, problem generator), not single problems; take2's scouting does their job | RETIRE (never started; take2 `SCOUTING/` does their job) | `T2-R07-R12_discovery-engines/` |

### New problems found by take2 (`T2-Nxx`)
Assigned 2026-09-26 in rank order (Prompt2 §2 U(P)); details and reasons in `SCOUTING/CANDIDATE_POOL.md`. This table is the authoritative list. A folder is created only when a problem is promoted to ACTIVE.

| take2 ID | problem (one line) | queue | take2 folder |
|---|---|---|---|
| T2-N01 | IRDCS with only odd moduli for every sufficiently large length (Emanuel 2012 asks about lengths > 101), and via 2-adic lane lifting every modulus divisible by 2^k / by k for all large lengths (Myerson–Poon–Simpson 2009 Open Problem (3)). Grew out of T2-R05, but a different open question | ACTIVE (odd IRDCS at new lengths 102..106; every modulus divisible by 4 at 35 lengths 314..349) | `T2-N01_irdcs-odd-and-divisible-moduli/` |
| T2-N02 | Bulgarian solitaire basin sizes: Pham's geometric-growth conjecture /O_{P^k}/ = c_P^{k-1}/O_P/ | ACTIVE (colour-swap clause of Pham Conj. 3.1.4 refuted; growth law confirmed for |P| <= 8) | `T2-N02_bulgarian-solitaire-basins/` |
| T2-N03 | Order of the smallest planar hypohamiltonian graph (23 <= h <= 34) | PARKED (verified 2026-09-26: lower-bound extension needs ~700–2,300 CPU-h; no structural shortcut) | — (record: `SCOUTING/scout_graphs.md` § G-PLANAR-HYPOHAM) |
| T2-N04 | Smallest open (n,r)-arc cells: (44,5)- and (90,9)-arcs in PG(2,11), (39,4)-arcs in PG(2,13) | PARKED (verified 2026-09-26: needs a research-grade structural exhaustive method) | — (record: `SCOUTING/scout_geometry-designs-codes.md` § GD-ARCS-PG2) |
| T2-N05 | Smallest snark of girth at least 7 (44 <= s7 <= 298) | SCOUTING (verified 2026-09-26: cheap routes fail; one bounded gadget-search step remains) | — (record: `SCOUTING/scout_graphs.md` § G-SNARK-G7) |
| T2-N06 | Shortest word containing every permutation of [n] as a subsequence (A062714): a(10) and constructions below Radomirovic | PARKED (verified 2026-09-26: competition medium-high; background annealing lottery running) | — (record: `SCOUTING/scout_oeis.md` § OEIS-SUPERSEQ) |
| T2-N07 | The five shortest open cubic Diophantine equations (Grechuk–Ratcliffe 2026, Table 1) | PARKED (verified 2026-09-26: open but heavily worked by the author and AI-assisted solvers) | — (record: `SCOUTING/scout_curated-lists.md` § CL-CUBIC5) |
| T2-N08 | Shortest cyclic/linear covering words for (n-2)-subsets of an n-set (A317194, A317195) | SCOUTING | — (record: `SCOUTING/scout_oeis.md` § OEIS-COVWORD) |
| T2-N09 | Rank-unimodality of principal downsets and intervals in the permutation pattern poset | SCOUTING | — (record: `SCOUTING/scout_arxiv-conjectures.md` § AX-PERM-RANKUNI) |
| T2-N10 | Non-Hamiltonian and hypohamiltonian graphs of girth 8 | SCOUTING | — (record: `SCOUTING/scout_graphs.md` § G-NONHAM-G8) |
| T2-N11 | Uniquely Hamiltonian graphs with degree sets {4,5}, {4,6}; planar minimum-degree-3 case (Bondy-Jackson) | SCOUTING | — (record: `SCOUTING/scout_graphs.md` § G-UNIQHAM) |
| T2-N12 | Fici-Saarela: every binary word of length n contains at least floor(n/4) distinct abelian squares | SCOUTING | — (record: `SCOUTING/scout_arxiv-conjectures.md` § AX-ABSQ-FS) |
| T2-N13 | Polyomino of order 6, or of odd order > 1 | SCOUTING | — (record: `SCOUTING/scout_geometry-designs-codes.md` § GD-POLYOMINO-ORDER) |
| T2-N14 | Extremal distinct covering systems with fixed least modulus (M(6)>=168?, L_min(8), HKLT Problems 1-3; sub-target: squarefree least modulus 3) | PARKED | — (record: `SCOUTING/scout_numbertheory.md` § NT-COVER-LADDER) |
| T2-N15 | Tammes problem for N = 15 | PARKED | — (record: `SCOUTING/scout_curated-lists.md` § CL-TAMMES-15) |
| T2-N16 | Shortest 7-superpattern (A342474 a(7)) | PARKED | — (record: `SCOUTING/scout_oeis.md` § OEIS-SUPERPATTERN) |
| T2-N17 | Is 739 the determinant of an 11x11 {0,1}-matrix? (A013588 a(11)) | PARKED | — (record: `SCOUTING/scout_oeis.md` § OEIS-DETSPEC) |
| T2-N18 | Shortest permutation not sortable by three stacks in series (Vatter Question 5.4; Murphy Conjecture 265) | PARKED | — (record: `SCOUTING/scout_arxiv-conjectures.md` § AX-3STACK) |
| T2-N19 | Bollobas-Nikiforov conjecture lambda1^2+lambda2^2 <= 2(1-1/omega)m, and the 2026 K4-free special case (Conjecture 1.8) | PARKED | — (record: `SCOUTING/scout_arxiv-conjectures.md` § AX-BN) |
| T2-N20 | Integer complexity: verify //2^a 3^b// = 2a+3b beyond a <= 48 | PARKED | — (record: `SCOUTING/scout_numbertheory.md` § NT-INTCPLX-2A3B) |
| T2-N21 | First x with rho*(x) > pi(x) (least k with H(k) < p_k; second Hardy-Littlewood incompatibility) | PARKED | — (record: `SCOUTING/scout_numbertheory.md` § NT-HL2-CROSSOVER) |
| T2-N22 | Lehmer's problem: extend the 2008 exhaustive Mahler-measure ranges (degrees 46/56/58) | PARKED | — (record: `SCOUTING/scout_numbertheory.md` § NT-LEHMER-DEG) |
| T2-N23 | Positive odd spoof perfect (Descartes-type) factorizations with seven bases | PARKED | — (record: `SCOUTING/scout_numbertheory.md` § NT-SPOOF-7) |
| T2-N24 | A sixth unitary perfect number, or close the 2026 bounded-box frontier (Guy UPINT B3) | PARKED | — (record: `SCOUTING/scout_curated-lists.md` § CL-UPN6) |
| T2-N25 | D-optimal design of order 198 (SDS with v = 99) | PARKED | — (record: `SCOUTING/scout_geometry-designs-codes.md` § GD-DOPT-198) |
| T2-N26 | Perfect Steiner triple system of order 27 (or 31, 37, 39, 43, ...) | PARKED | — (record: `SCOUTING/scout_geometry-designs-codes.md` § GD-PERFECT-STS) |
| T2-N27 | Eight points in general position with pairwise integral distances (Erdos) | PARKED | — (record: `SCOUTING/scout_geometry-designs-codes.md` § GD-INTEGRAL-8GP) |
| T2-N28 | Smallest k-chromatic graphs of girth >= g: cells n_7(4), n_5(5), n_4(6) | PARKED | — (record: `SCOUTING/scout_graphs.md` § G-CHI-GIRTH) |
| T2-N29 | Perfect 1-factorisation of K_64 (smallest open case of Kotzig's conjecture) | PARKED | — (record: `SCOUTING/scout_graphs.md` § G-P1F-K64) |
| T2-N30 | Tetrahedron kissing number: how many regular tetrahedra can share a vertex (20, 21 or 22)? | PARKED | — (record: `SCOUTING/scout_curated-lists.md` § CL-TETRA-VERTEX) |
| T2-N31 | A Soltes graph other than C11; Basic-Knor-Skrekovski Conjectures 1-3 (Soltes graphs are regular / vertex-transitive / Cayley) | PARKED | — (record: `SCOUTING/scout_arxiv-conjectures.md` § AX-SOLTES) |
| T2-N32 | Existence of a permutation snark of order 6 (mod 8) | PARKED | — (record: `SCOUTING/scout_graphs.md` § G-PERMSNARK-6MOD8) |
| T2-N33 | Queen domination number of the 26x26 board (A075458 a(26) in {13,14}) | PARKED | — (record: `SCOUTING/scout_oeis.md` § OEIS-QUEENDOM) |
| T2-N34 | Exact r_3(N) beyond N = 211 (is r_3(212) = 43?) | PARKED | — (record: `SCOUTING/scout_numbertheory.md` § NT-R3-212) |
| T2-N35 | Primary pseudoperfect numbers / Znam's problem after Wang's 2026 nine-factor example | PARKED | — (record: `SCOUTING/scout_numbertheory.md` § NT-PPN-ZNAM) |
| T2-N36 | Next small covering numbers after C(12,6,4) = 41 (C(13,7,5), C(14,8,6), C(15,9,7), C(16,10,8)) | PARKED | — (record: `SCOUTING/scout_geometry-designs-codes.md` § GD-COVER-NEXT) |
| T2-N37 | Does Exoo's graph G127 arrow (3,3)^e? (edge Folkman number F_e(3,3;4)) | PARKED | — (record: `SCOUTING/scout_graphs.md` § G-FOLKMAN-G127) |
| T2-N38 | Erdős #617, r = 5: is there a balanced 5-colouring of K_26 (every K_6 sees all 5 colours)? | REJECTED | — (record: `SCOUTING/scout_curated-lists.md` § CL-E617-R5) |
| T2-N39 | FrontierMath OP: large integer solutions to the cubic equations z^2+y^2z+x^3+c(x) = 0 (6 of 9 open) | REJECTED | — (record: `SCOUTING/scout_curated-lists.md` § CL-FMOP-CUBIC-LARGE) |
| T2-N40 | Extremal conjectures for two new Sombor-type indices: HSO(G) <= HSO(S_n), and Turan graphs maximise ASO over k-partite graphs | REJECTED | — (record: `SCOUTING/scout_arxiv-conjectures.md` § AX-SOMBOR-VARIANTS) |
