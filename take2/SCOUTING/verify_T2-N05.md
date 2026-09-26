# verify_T2-N05 — adversarial openness check + feasibility pilot

T2-N05 (smallest snark of girth at least 7; scout key G-SNARK-G7; record in `SCOUTING/scout_graphs.md` § G-SNARK-G7).
Agent run started 2026-09-26 (resumed after a usage-limit interruption; no earlier T2-N05 files existed on disk, so this
run starts from scratch). Status of this file: COMPLETE (2026-09-26); written incrementally.

Claim labels follow Prompt2 §12/§13. Pilot code and data: `SCOUTING/pilots/T2-N05/`.

Definition used (Brinkmann-Goedgebeur convention, as in the scout record): a *snark* is a cyclically 4-edge-connected
cubic graph of girth >= 5 with chromatic index 4. s7 = minimum order of a snark of girth >= 7.
Scout claim to test: 44 <= s7 <= 298 (lower bound: exhaustive generation to 42 vertices; upper bound: Kochol-type
construction with 298 vertices).

## Part 1 — hostile literature check (all sources accessed 2026-09-26)

### 1.1 Primary source for both bounds (re-read)
* G. Brinkmann, J. Goedgebeur, "Generation of cubic graphs and snarks with large girth", J. Graph Theory 86 (2017)
  255-272, arXiv:1512.05944 (ar5iv HTML https://ar5iv.labs.arxiv.org/html/1512.05944, fetched with curl and grepped).
  Verbatim: "Jaeger and Swart conjectured that all snarks have girth at most 6 [18]. Kochol disproved this conjecture by
  giving a method for constructing snarks with arbitrarily large girth [19]. However the smallest snark with girth 7 is
  currently still unknown. The smallest snark with girth 7 obtained by Kochol's method has 298 vertices, but there is no
  reason to assume that this is the smallest snark with girth 7. Using the new generators, we show that there are no
  snarks with girth at least 7 up to 42 vertices." [19] = M. Kochol, "Snarks without small cycles", JCTB 67 (1996) 34-47.
  **Source defect / gap:** the number 298 is stated without a construction or a pointer to where it is computed; the
  298-vertex graph itself is not given in the paper. (Coincidence to avoid confusing later readers: the same paper's
  Observation 23 says "There are at least 298 strong snarks with 38 vertices" — unrelated to the girth-7 bound.)

### 1.2 Newest dated source on the lower bound: Brinkmann-Van Overberghe 2026 (read in full)
* G. Brinkmann, S. Van Overberghe, "Algorithms for the Generation of Snarks", arXiv:2603.17789v1 [math.CO],
  18 Mar 2026 (https://arxiv.org/html/2603.17789, fetched with curl, HTML stripped, grepped); journal version
  Ann. Combin. (2026), https://link.springer.com/article/10.1007/s00026-026-00858-2 (landing page only).
  Table 1 ("Numbers of snarks") has columns "proper snarks with girth 6" and "proper snarks with girth 7". Girth-6
  column: 28:1, 30:1, 32:0, 34:0, 36:1, 38:39, **40:276** (40 is new in 2026). Girth-7 column: 0 for every order listed,
  last row **42: 0**. Text: "The test for the existence of snarks with girth 7 on 42 vertices took slightly more than
  5 CPU years" (new algorithm; the 2017 paper needed ~12 CPU years). **No girth-7 search at 44 vertices is reported**,
  and the paper does not mention any upper bound for girth 7 (the string "298" occurs only as the count of strong proper
  snarks on 38 vertices, Table 3). So the lower bound s7 >= 44 is current as of 2026-03-18, and the scout's range
  statement is accurate.
* This paper is the scout's "2026 Ann. Combin. paper unread" item: now read; it does not kill the candidate.

### 1.3 Where does 298 come from? (source-trace, partial)
* Kochol, "Snarks without small cycles", JCTB 67 (1996) 34-47, doi:10.1006/jctb.1996.0032. Crossref and the Elsevier
  API report it as open-archive, but both ScienceDirect and the API refused the full text from this sandbox (HTTP 403 /
  metadata only). **Full text not read.** Kochol's CSGT 2005 slides "Applications of Superposition in Graph Theory",
  http://www.dcs.fmph.uniba.sk/csgt2005/grafy05_mkochol.pdf (downloaded, text extracted) state "Theorem (K. 1996): For any
  c >= 7, there exists an infinite family of cyclically 5-edge-connected snarks of girth c" and show the construction
  only symbolically; no order is given. So the only written source for "298" that I found is the one sentence in
  Brinkmann-Goedgebeur (1.1); the 298-vertex graph was not located anywhere (not in House of Graphs searches, not in
  the slides). Label for the bound itself: PRIOR_ART_FOUND (stated by experts), provenance of the exact number
  UNVERIFIED.
* Karabas-Macajova-Nedela-Skoviera, "Girth, oddness, and colouring defect of snarks", arXiv:2106.12205 (v2 16 Mar 2022;
  HTML fetched and read around Theorem 5.1-5.3): gives a *self-contained* Kochol-type superposition proving "for every
  g >= 5 there exist infinitely many cyclically 5-connected snarks whose girth equals g"; no order is stated. Their
  construction with the smallest possible girth-7 ingredient (the McGee graph, 24 vertices) has 86 + 20*21 = 506
  vertices (my count; reproduced in Part 2), i.e. worse than 298. Nobody in the papers I read claims to have minimised
  the order of girth-7 snarks.

### 1.4 Hostile searches for a solution / improvement / heavy attack (2026-09-26)
Searches run (WebSearch unless stated): "snark girth 7 smallest order new construction"; "Brinkmann Van Overberghe
Algorithms for the Generation of Snarks girth"; "\"girth 7\" snark \"298 vertices\""; "Kochol snarks without small cycles
superposition girth construction number of vertices"; "snarks \"girth seven\" OR \"girth at least seven\" ... 2024 OR 2025
OR 2026"; "mathoverflow smallest snark girth 7"; "\"snarks\" \"girth 7\" house of graphs OR smallest known OR upper
bound"; "github snark \"girth 7\" cubic graph non-3-edge-colourable search"; "houseofgraphs snark girth 7";
"\"girth 7\" snarks Kochol superposition smallest example". arXiv full-text listing searches (arxiv.org/search, newest
first) for "snark girth" (18 hits, newest 2603.17789), "snarks superposition" (3 hits, 2023, normal colourings), "girth 7
snark" (2 hits: 1512.05944 and the 2017 platypus paper). Full texts grepped for "girth 7 / at least 7 / seven / 298 /
smallest snark": 2308.13639, 2106.12205, 1310.1042, 1301.6926, 2008.04775, 2406.16618, 1712.05158, 2407.09101,
2502.15078 — no girth-7 snark order other than the 1512.05944 sentence.
Semantic Scholar citation lists (API, 2026-09-26): 21 papers citing Brinkmann-Goedgebeur 2017 and 100 citing Kochol 1996
(titles 2021-2026 inspected): nothing about minimising girth-7 snarks; the 2024-2026 Kochol citers are about total /
normal colourings of superposition snarks, colouring defect, strictly critical snarks.
* Heavy-attack check: the only automated-search group touching snarks is Janota-Kirchweger-Peitl-Szeider, "Breaking
  Symmetries in Quantified Graph Search" (arXiv:2502.15078, 20 Feb 2025; HTML read): snarks of girth 5 are a QBF/SMS
  benchmark, solved only to n = 20 in 4 CPU-hours. Far from 44. No AI-lab, distributed-computing or OEIS-style activity
  on girth-7 snarks was found.
* Mazak-Rajnik-Skoviera, "Strictly critical snarks with girth or cyclic connectivity equal to 6" (arXiv:2406.16618,
  Discrete Math. 349 (2026)): girth-6 / cyclically-6-connected constructions of order >= 306-342; nothing on girth 7.

### 1.5 Definition check (possible misstatement trap)
The scout statement uses the Brinkmann-Goedgebeur definition (cyclically 4-edge-connected, girth >= 5, chromatic index
4), which is also the definition under which the 42-vertex exhaustive result holds. This matters: **without** cyclic
4-edge-connectivity the question is easy. Replacing each vertex of a decycling set {v0,v2,v4} of the Petersen graph by a
3-pole "McGee graph minus a vertex" gives a bridgeless, non-3-edge-colourable cubic graph of girth >= 7 on 7 + 3*23 = 76
vertices (parity lemma: every 3-pole transmits a rainbow triple, so contracting it gives a colouring of Petersen), but it
has cycle-separating 3-edge cuts. Any claimed "small girth-7 snark" must therefore be checked for cyclic
4-edge-connectivity (done in Part 2). (The 76-vertex graph was built and checked in Part 2.1: girth 7, not 3-edge-colourable, cyclic connectivity 3.)

### 1.6 Part 1 conclusion
No evidence that s7 has been determined or that any girth-7 snark with fewer than 298 vertices has been published; the
lower bound is unchanged (>= 44; re-confirmed by a second, independent program in the March 2026 preprint, which again
stops at 42). No sign of heavy attack. Caveats: (i) Kochol 1996 full text not read, so a smaller example hidden in it
cannot be excluded (it would contradict the 2017 sentence, so this is unlikely); (ii) the upper bound 298 has no
explicit certificate anywhere I could find; (iii) no dated 2023-2026 source restates "298" (the 2026 paper is silent on
the upper bound). Openness label: **LIKELY_OPEN** (newest dated confirmation of the lower-bound frontier: 2026-03-18;
newest dated statement of the upper bound: 2015/2017).


## Part 2 — feasibility pilot

All code and data: `SCOUTING/pilots/T2-N05/`. Machine: shared 4-CPU box, single thread used throughout.

### 2.1 Checker (built and validated)
* `snarkcheck.c` (gcc -O2): simple/cubic/connected, girth (BFS from every vertex), bridges, **exact cyclic
  4-edge-connectivity** (enumerates every edge pair, finds all bridges of G-{e1,e2}, so every 2- and 3-edge cut is seen;
  a 3-cut is trivial iff its three edges share a vertex), optional exact cyclic 5-edge-connectivity (all 4-cuts via edge
  triples; only for m <= ~300).
* `snarklib.py`: constructions (Petersen, McGee = LCF [12,7,-7]^8, Coxeter, flower snarks J_k), independent pure-Python
  girth, 3-edge-colouring SAT (one-hot, CaDiCaL 1.9.5 via pysat; colour of the 3 edges at vertex 0 fixed), and an
  **independent second encoding**: nowhere-zero Z2xZ2-flow SAT (2 bits per edge, XOR-chain Kirchhoff constraints, Glucose
  4), valid also for multigraphs with vertices of any degree. Every SAT colouring returned is re-verified directly.
* Validation (`validate.py`, output `validate_output.txt`; all 7 cases agree with the literature, both encodings agree):

| graph | n | girth | cyc4 | cyc5 | 3-edge-col. (CaDiCaL / flow-Glucose) |
|---|---|---|---|---|---|
| Petersen | 10 | 5 | yes | yes | no / no |
| flower J5 | 20 | 5 | yes | yes | no / no |
| flower J7 (the unique 28-vertex girth-6 snark per BVO 2026 Table 1) | 28 | 6 | yes | yes | no / no |
| flower J9 | 36 | 6 | yes | yes | no / no |
| McGee (3,7)-cage | 24 | 7 | yes | yes | yes / yes |
| Coxeter graph | 28 | 7 | yes | yes | yes / yes |
| Petersen, decycling set {0,2,8} inflated by (McGee - vertex) | 76 | 7 | **no** | - | no / no |

  The last row confirms §1.5 computationally: a non-3-edge-colourable cubic graph of girth 7 on 76 vertices exists
  trivially, but it has cycle-separating 3-cuts, so it is not a snark. (J7 is indeed the 28-vertex girth-6 snark
  counted in BVO Table 1: known result, used only as a test case.)

### 2.2 Reproduction of a known girth-7 construction (KMNS superposition), 506 vertices
* `kmns.py` / `run_kmns.py` implement the construction of Karabas-Macajova-Nedela-Skoviera (arXiv:2106.12205, proof of
  Thm 5.1, odd-girth variant Thm 5.3) with parameters found by search: decycling independent triple {0,2,8} in P1/P3,
  edge pair {01, 38} in P2, base 6-cycle (0,1,2,3,8,5) of Petersen (outer 0-4, spokes i~i+5, inner 5+i~5+(i+2 mod 5)).
  It is written as a **quotient Q** (106 vertices: 86 of degree 3 and 20 "slots" of degree 5) plus an expansion that
  replaces every slot by a cubic 5-pole (here: McGee minus a 2-path, 21 vertices).
* Results (`python3 run_kmns.py`, total ~6 s): Q has **no** nowhere-zero Z2xZ2-flow (Glucose 0.07 s, CaDiCaL 0.08 s);
  the expansion `kmns_mcgee_506.edges` has n = 506, m = 759, simple, cubic, **girth 7** (C and Python agree),
  **cyclically 4-edge-connected** (all 506 3-edge cuts trivial; 2.3 s), **not 3-edge-colourable** (CaDiCaL UNSAT, 2.5 s).
  So the pipeline handles 500-vertex girth-7 UNSAT instances in seconds. Certificate logic for non-colourability is
  two-fold: (i) SAT UNSAT (DRAT check: see 2.4), (ii) the contraction lemma — contracting each 5-pole maps a
  NZ Z2^2-flow of G to one of Q, and Q has none (a 106-vertex SAT instance under a different encoding).
  Label: VERIFIED_FINITE_RESULT for this instance; KNOWN_RESULT as mathematics (it is the published construction; 506 > 298).
* **Shrinking attempt** (`shrink.py 0 40 240`): because *every* expansion of Q is uncolourable, I tried to replace
  McGee 5-poles by 3-vertex tree 5-poles (all 15 attachment patterns, 40 random slot orders, greedy). Result: **not a
  single slot** can take a tree without creating a cycle of length <= 6 (histogram {0 trees: 40/40}). The 5-slots of this
  Q sit on 5-cycles in several pairs of directions, so each needs a pole with transit >= 2 for all pairs, and a girth-7
  5-pole with that property needs >= ~15-21 vertices (a cubic 5-pole with n vertices has cyclomatic number (n-3)/2; n <= 13
  cannot have girth 7). Conclusion: the KMNS scheme is intrinsically ~86 + 20*21; to beat 298 one needs a quotient with
  far fewer slots.

### 2.3 DRAT certificate for the 506-vertex instance (independent check of the SAT answer)
Commands (scratch copies of the CNF/proof; the CNF is also stored as `pilots/T2-N05/kmns506.cnf`, regenerable from
`kmns_mcgee_506.edges` with `snarklib.colour_cnf`):
`cadical -q --no-binary kmns506.cnf kmns506.drat` (CaDiCaL 1.7.3 binary, not the pysat build) -> `s UNSATISFIABLE`,
1.8 s wall, proof 7.0 MB; `drat-trim kmns506.cnf kmns506.drat -t 100` (drat-trim built from
https://raw.githubusercontent.com/marijnheule/drat-trim/master/drat-trim.c, 2026-09-26) -> **`s VERIFIED`**, 1.2 s.
The CNF fixes the colours of the three edges at vertex 0 (0,1,2), which is sound because colour permutations act
transitively on those assignments. Together with the contraction certificate of 2.2 the non-colourability of this graph
is checked three ways (CaDiCaL/pysat, CaDiCaL-binary+drat-trim, NZ-flow SAT on the quotient + lemma).

### 2.4 Can cheap gluings of Petersen pieces replace the expensive superedges? (`explore_glue.py`, outputs `glue_k34.out`, `glue_k5.out`)
Idea: if Q = (P1 + P2) / {a_i ~ b_sigma(i)} (two Petersen copies merged at k vertex pairs, optionally minus edges inside
the merge sets) had no NZ Z2^2-flow and the merge vertices hit every cycle of length <= 6, then expanding the k merged
vertices by girth-7 poles would give snarks of order about 20 - 2k + 22k (80-130 vertices). Exact test: Q has a NZ
Z2^2-flow iff some boundary pattern (beta_1..beta_k) in (Z2^2)^k is realisable by nowhere-zero Z2^2-functions in both
pieces; pattern sets were computed exactly by SAT (Glucose, assumptions) for every transversal merge set.
Result (VERIFIED_FINITE_RESULT, a few seconds): k = 3: 20 transversal pieces, each realises all 15 nonzero patterns;
k = 4 (all deletion subsets inside S): 425 pieces, pattern-set sizes {42, 55, 61, 63} of 63; k = 5 (<= 1 deletion):
1020 pieces, sizes {250, 253, 255} of 255. Since every set has more than half of all patterns, **every such 2-piece
gluing has a nowhere-zero 4-flow** — the cheap route is closed, which explains why Kochol/KMNS need a 3-piece gadget
(with deleted edges) inside every superedge.

### 2.5 Random cyclic lifts (`lifts.py 1 95`, output `lifts_summary.json`, 31 s)
Z_m-voltage lifts (voltages random, spanning tree voltage 0) of Petersen (m = 5..29, n = 50..290), J5 (m = 3..14,
n = 60..280) and J7 (m = 2..10, n = 56..280), filtered to girth >= 7 (exact BFS test): **996 girth-7 lifts tested,
0 not 3-edge-colourable** (Petersen 540, J5 274, J7 182; J7-lifts with m = 2 never reached girth 7 in 106,829 samples).
EXPERIMENTAL_OBSERVATION: blind structured-random search (lifts) is not a viable route, as expected.

### 2.6 How small can a girth-7 5-pole be? (`poles_girth7_existence.out`, nauty geng + countg, < 1 min)
A connected cubic 5-pole on n vertices has (3n-5)/2 inner edges. geng (connected, max degree 3, girth >= 5) followed by
countg --g finds **no graph of girth >= 7** for (n, e) = (13,17), (15,20), (17,23), (19,26) (largest run: 1,416,922
graphs, girth 5 or 6 only). So a connected girth-7 5-pole has n = 3 (a path, useless on 5-cycles, see 2.2) or
n >= 21 (attained by McGee minus a 2-path). (The first rows of that file used wrong edge counts and are marked as such.)
VERIFIED_FINITE_RESULT, LIKELY_KNOWN (it follows from tabulated extremal numbers for girth 7). Consequence: in any
slot-based (Kochol/KMNS-type) construction every non-tree 5-slot costs >= 21 vertices, so beating 298 needs a design
with at most ~10-13 such slots in total. The KMNS base alone (4 base slots + 6 other vertices) already costs 90; as a rough
estimate, even a hypothetical superedge with only 2 slots and ~16 other vertices would give 4(16 + 42) + 90 = 322 > 298
in the KMNS frame (EXPERIMENTAL_OBSERVATION-level estimate, not a proof).

### 2.7 Scaling and extrapolation
| step | n | time |
|---|---|---|
| girth + exact cyc4 (C) | 506 | 2.3 s (O(m^2 (n+m)); cyc5 check only for m <= ~300) |
| 3-edge-colouring SAT, UNSAT | 76 / 506 | 0.009 s / 2.5 s |
| DRAT proof + drat-trim | 506 | 1.8 s + 1.2 s |
| NZ-flow SAT on quotient Q | 106 | 0.07 s |
| colourable random girth-7 lifts | 50-290 | ms each |

Verification is not the bottleneck at any size below 298 (seconds per candidate, DRAT-certified). The bottleneck is
**design**: every cheap family tried is colourable or cyclically 3-connected, and slot-based superposition costs ~21
vertices per slot. **Smallest girth->=7 snark produced by this pilot: 506 vertices** (`kmns_mcgee_506.edges`; girth 7,
cyclically 4-edge-connected, UNSAT with verified DRAT proof) — a reproduction of a known method, larger than 298, so
not a result. No girth-7 snark below 298 was found (no positive certificate to double-check).

## Verdict

* Openness: **LIKELY_OPEN** (1.6). The 2026 generation paper confirms the lower bound 44 again and is silent on the
  upper bound; no improvement of 298 or heavy attack found; provenance of the exact number 298 not traceable beyond one
  sentence of Brinkmann-Goedgebeur (Kochol 1996 full text unreadable from here).
* Feasibility: **MARGINAL**. Tooling is cheap, validated and certifying; but the pilot shows that (a) random/cyclic-lift
  search is hopeless, (b) two-piece Petersen gluings cannot carry the parity obstruction, (c) the published
  superposition has 20 slots of >= 21 vertices and cannot be shrunk by tree slots. Going below 298 needs a new gadget
  (a proper superedge or a no-4-flow quotient with very few slots), i.e. a conceptual step, not compute.
* Fastest route to a result (bounded, ~1-2 CPU-hours + reading): (1) get Kochol 1996 (library/author copy) to see how
  298 is reached and which part is slack; (2) run the boundary-pattern calculus of 2.4 over 3-piece gadgets (Petersen,
  J5, Blanusa pieces, with edge deletions) to find proper dipoles / no-NZ4F quotients with <= 3 slots, then optimise the
  base (Z-junctions, 4-slots via McGee-minus-edge) and check girth/cyc4/SAT with the existing pipeline; (3) parity-ring
  (Goldberg/flower-type) designs with girth-7 blocks. Stop if (2) shows no 3-slot gadget exists.
* Recommended queue: **SCOUTING** (not ACTIVE): keep the pipeline; promote only if step (2) finds a gadget.

Files: `pilots/T2-N05/` — `snarkcheck.c` (+binary), `snarklib.py`, `validate.py` + `validate_output.txt`, `kmns.py`,
`run_kmns.py`, `kmns_Q.json` (quotient: edge list + slot list), `kmns_mcgee_506.edges`, `kmns506.cnf`, `shrink.py`,
`shrink_helpers.py`, `kmns_shrunk_best.edges` (= the 506 graph again; no slot could be shrunk), `kmns_shrunk_best_choice.json`,
`explore_glue.py`, `glue_k34.out`, `glue_k5.out`, `glue_k4.out` (interrupted first run, superseded by glue_k34.out),
`lifts.py`, `lifts_summary.json`, `poles_girth7_existence.out`, `README.md`.
Status of this file: COMPLETE (2026-09-26). Total compute used: about 4 CPU-minutes, single-threaded.

