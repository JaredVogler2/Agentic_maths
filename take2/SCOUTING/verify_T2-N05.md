# verify_T2-N05 — adversarial openness check + feasibility pilot

T2-N05 (smallest snark of girth at least 7; scout key G-SNARK-G7; record in `SCOUTING/scout_graphs.md` § G-SNARK-G7).
Agent run started 2026-09-26 (resumed after a usage-limit interruption; no earlier T2-N05 files existed on disk, so this
run starts from scratch). Status of this file: IN PROGRESS (written incrementally; sections marked TODO are unfinished).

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
4-edge-connectivity (done in Part 2). (The 76-vertex graph was not built; the argument is two lines and standard.)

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

TODO (2.3 onwards)

## Verdict

TODO
