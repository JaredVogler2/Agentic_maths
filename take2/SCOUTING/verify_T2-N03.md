# verify_T2-N03 — adversarial openness check + feasibility pilot

T2-N03 (smallest planar hypohamiltonian graph; scout key G-PLANAR-HYPOHAM; record in `SCOUTING/scout_graphs.md`).
Agent run started 2026-09-26. Status of this file: COMPLETE (written incrementally; finished 2026-09-26). Total pilot CPU ~12 min, 1 core.

Claim labels follow Prompt2 §12/§13. Pilot code and data: `SCOUTING/pilots/T2-N03/`.

## Part 1 — hostile literature check

### 1.1 The scout record misstates the "M4f structure theorem" (PRIOR_ART_FOUND, source misread) — checked 2026-09-26

The scout record says Jooyandeh et al. "show the smallest planar hypohamiltonian graph lies in a family M4f", and the
proposed lower-bound attack (enumerate M4f from plantri seeds for n = 23, 24) depends on that. The sources say the
**opposite**:

* Jooyandeh, McKay, Östergård, Pettersson, Zamfirescu, "Planar hypohamiltonian graphs on 40 vertices", J. Graph Theory
  84 (2017) 121–133, arXiv:1302.2698, https://arxiv.org/abs/1302.2698 (PDF downloaded and text-grepped 2026-09-26),
  Section 3: M4_f(n) = the "4-face deflatable" graphs (duals of plane graphs of minimum degree >= 5, then f 2-path
  inflations). Quote: "We have generated H4_f(n) exhaustively for 20 <= n <= 39 and all possible f but no graph was
  found, which means that for all n < 40 we have H4_f(n) = ∅." **Theorem 3.1: "There is no planar 4-face deflatable
  hypohamiltonian graph of order less than 40."**
* Goedgebeur, Zamfirescu, "Improved bounds for hypohamiltonian graphs", Ars Math. Contemp. 13 (2017) 235–257,
  arXiv:1602.07171, https://arxiv.org/abs/1602.07171 (PDF text-grepped 2026-09-26), p. 16: "a result from [23] which
  restricts the family of polyhedra in which the smallest planar hypohamiltonian graph must reside", stated as
  **Theorem 3.1: "Let G be the smallest planar hypohamiltonian graph. Then G ∉ M4_f."**

So M4f is an *excluded* subfamily. Enumerating M4f cannot prove any lower bound on h for general planar
hypohamiltonian graphs; and the M4f search itself was already exhausted for all n <= 39 in 2013 (so it is not even a
new sub-result). The Euler-formula remark in the scout record (the f = 0 base family at 23 faces would be 5-regular
planar graphs on 14 vertices, which do not exist) concerns this excluded family and gives no leverage either.
The lower bound 23 (Goedgebeur–Zamfirescu Thm 3.2) was proved with the *generic* hypohamiltonian generator plus a
planarity test (their Table 7: n = 20: 13,517 s; n = 21: 109,294 s; n = 22: cluster, time not given), not with M4f.

**Consequence:** the scout's attack vector (1) is void. Any lower-bound extension to n = 23 needs a generic method
(Goedgebeur–Zamfirescu-type generator or something new), not the M4f reduction.

### 1.2 Current status of the bounds (checked 2026-09-26)

* Upper bound 34: C.-C. Tsai, "Small planar hypohamiltonian graphs", J. Graph Theory (2025), doi:10.1002/jgt.23205
  (https://onlinelibrary.wiley.com/doi/abs/10.1002/jgt.23205, accessed 2026-09-26), arXiv:2403.18384v2 (2024-04-08;
  PDF text-grepped 2026-09-26). Two graphs on 34 vertices, House of Graphs IDs 51071 and 51073. Quotes: "All of our
  graphs in this paper are constructed by hand. ... We did not exhaustively try all possible ways for constructing
  small planar hypohamiltonian graphs." "Whether there exists planar hypohamiltonian graphs on 35, 36, and 39 vertices
  remains an open question." Non-Hamiltonicity is proved by Grinberg's theorem plus a local argument (five 4-faces and
  18 5-faces).
* Lower bound 23: Goedgebeur–Zamfirescu 2017, Thm 3.2 (generic generator + planarity test, exhaustive to n = 22).
  Girth >= 4: at least 27 (Thm 3.3; their Table 8 lists planar girth->=4 runs to n = 24 on one CPU and larger ones on a
  cluster).
* Web searches (2026-09-26): "smallest planar hypohamiltonian graph lower bound 2025"; "planar hypohamiltonian graphs 33
  vertices OR fewer than 34 vertices"; "arXiv 2025 2026 hypohamiltonian planar graph order smallest Goedgebeur Renders
  Zamfirescu"; "K2-hypohamiltonian planar graphs generation ..."; "hypohamiltonian graph reinforcement learning OR
  AlphaEvolve OR FunSearch ..."; "github genhypohamiltonian ...". Every hit that states the bounds says 23 <= h <= 34
  (Tsai 2025; MathWorld "Planar Hypohamiltonian Graph", https://mathworld.wolfram.com/PlanarHypohamiltonianGraph.html:
  "It is not known if 34 is the smallest possible ... with 23 being the best currently known lower bound", undated page,
  seen in search snippet 2026-09-26). No 2025–2026 paper improving either bound was found.
* Jan Goedgebeur's publication list (https://people.cs.kuleuven.be/~jan.goedgebeur/publications.html, fetched
  2026-09-26): newest related items are K2-hypohamiltonian generation (Discrete Math. 347 (2024) 113981,
  arXiv:2311.10593) and "K2-Hamiltonian Graphs: II" (JGT 105 (2024), arXiv:2311.05262); nothing on planar
  hypohamiltonian lower bounds after 2017.
* J. Jooken, "Computer-assisted graph theory: a survey", arXiv:2508.20825 (2025; PDF grepped 2026-09-26): lists the
  (almost) hypohamiltonian generators [Aldred–McKay–Wormald 1997; Goedgebeur–Zamfirescu 2017] and no newer result.
* The generator used for the 2017 bound is public: GenHypohamiltonian 1.2.1, https://caagt.ugent.be/hypoham/
  (page "Last update: September 20, 2018", fetched 2026-09-26), with a `planar` option and `mod r m` splitting. So the
  lower-bound route needs no new software — only CPU time — which makes it cheap for the original group or anyone with
  a cluster to push to n = 23 at any time (competition risk for the lower-bound sub-goal).
* AI-lab / distributed activity: none found. The one AI paper surfaced by the AI-oriented query (X. Chen, T. Cheng,
  "GAE: Graph-Augmented Evolution ...", arXiv:2607.10127, July 2026) was downloaded and grepped: it contains no
  occurrence of "hypohamilton", "Hamiltonian" or "planar". No OEIS sequence for planar hypohamiltonian counts was found
  (not exhaustively checked).

**Openness verdict (Part 1): LIKELY_OPEN.** Both sub-goals ("is h > 23?", "is h < 34?") are stated open by the newest
dated source found (Tsai, JGT 2025; arXiv v2 2024-04-08). No source dated 2025-09 or later confirming openness was
found, so this is not OPEN_CONFIRMED; nothing indicating a solution was found either.

Not checked (budget): whether h_3 <= 240 (girth exactly 3) has been improved since 2017 — Tsai's graphs have girth 4
and do not affect h_3; a House of Graphs-wide search for planar hypohamiltonian graphs below 34 vertices.

## Part 2 — feasibility pilot

All code/data: `SCOUTING/pilots/T2-N03/`. CPU: shared 4-core container, 1 core used, every run under `nice -n 10`
with a hard timeout via `run_timed.py` (records child CPU time).

### 2.1 Independent exact verification of the known small planar hypohamiltonian graphs (VERIFIED_FINITE_RESULT; KNOWN_RESULT)

Graphs: House of Graphs API `https://houseofgraphs.org/api/graphs/<id>` (fetched 2026-09-26, stored as
`data/hog_<id>.json`): 51071, 51073 (Tsai, 34 vertices), 17030, 17052 (Jooyandeh et al., 40), 1431 (Araya–Wiener, 42);
controls: Petersen graph (hypohamiltonian, non-planar), dodecahedron (Hamiltonian).
Two independent methods, run by `python3 verify_certificates.py` (CPU 3.8 s total):

* method A: `hypo_check.c` (own C code; exhaustive DFS with the Jooyandeh et al. pruning rule; prints an explicit
  Hamiltonian cycle of every G − v, each re-checked edge-by-edge in Python) — output in `certificates/<name>.hypo_check.txt`;
* method B: OR-tools CP-SAT `AddCircuit`, 1 worker: G must be INFEASIBLE, every G − v FEASIBLE (cycles re-checked);
* structure via networkx: planarity, vertex connectivity, own BFS girth, face sizes of the (unique) embedding.

| graph | n | m | planar | κ | girth | degrees | faces | A: hypoham. | B: hypoham. |
|---|---|---|---|---|---|---|---|---|---|
| HoG 51071 (Tsai) | 34 | 55 | yes | 3 | 4 | 3^26 4^8 | 4^5 5^18 | yes | yes |
| HoG 51073 (Tsai) | 34 | 55 | yes | 3 | 4 | 3^26 4^8 | 4^5 5^18 | yes | yes |
| HoG 17030 (JMÖPZ) | 40 | 65 | yes | 3 | 4 | 3^30 4^10 | 4^5 5^22 | yes | yes |
| HoG 17052 (JMÖPZ) | 40 | 65 | yes | 3 | 4 | 3^31 4^8 5^1 | 4^5 5^22 | yes | yes |
| HoG 1431 (Araya–Wiener) | 42 | 67 | yes | 3 | 4 | 3^34 4^8 | 4^1 5^26 | yes | yes |
| Petersen (control) | 10 | 15 | no | 3 | 5 | 3^10 | – | yes | yes |
| dodecahedron (control) | 20 | 30 | yes | 3 | 5 | 3^20 | 5^12 | no (Hamiltonian) | no |

Consequences: (i) the checker pipeline is validated on positive and negative controls; (ii) Tsai's 34-vertex graphs have
girth exactly 4, so **27 <= h_4 <= 34** (resolves the scout's "TO BE CHECKED"; a direct reading of public data, label
KNOWN_RESULT / LIKELY_KNOWN, not a new result); (iii) *every* known small planar hypohamiltonian graph checked here has
girth 4 and only 4- and 5-faces (EXPERIMENTAL_OBSERVATION on 5 graphs).

### 2.2 Reproduction of the generic lower-bound method (VERIFIED_FINITE_RESULT; KNOWN_RESULT)

(a) The authors' generator. GenHypohamiltonian 1.2.1 (https://caagt.ugent.be/hypoham/gen_hypohamiltonian-1.2.1.zip,
downloaded 2026-09-26) built against nauty 2.8.8 (source https://users.cecs.anu.edu.au/~bdm/nauty/nauty2_8_8.tar.gz):
`gcc -DWORDSIZE=32 -DMAXN=WORDSIZE -mpopcnt -O3 gen_hypohamiltonian.c planarity.c nautyW1.a -o gen_hypohamiltonian`.
Command pattern: `python3 run_timed.py <timeout> out err ./gen_hypohamiltonian <n> [g4] [planar]`. Logs:
`genhypo_runs/*.err`.

| run | n | hypoham. found | published count | CPU here (s) | published time (s), Xeon E5-2690 2.9 GHz |
|---|---|---|---|---|---|
| general | 10/11/12/13/14/15/16 | 1/0/0/1/0/1/4 | 1/0/0/1/0/1/4 (GZ Tables 2–3) | 0.00/0.00/0.01/0.02/0.08/0.90/17.06 | n=16: 9 |
| planar | 14/15/16/17/18 | 0/0/0/0/0 | 0 (GZ Table 7) | 0.13/0.78/4.41/21.59/146.84 | 16: 4; 17: 35; 18: 235 |
| planar, girth >= 4 | 16/17/18/19 | 0/0/0/0 | 0 (GZ Table 8) | 0.30/1.14/4.44/22.47 | 2/11/35/231 |

Intermediate-graph counts reported by the program (planar): 2,416 / 11,247 / 56,081 / 313,095 / 1,884,082 non-isomorphic
graphs at the last level for n = 14..18; "Max num edges added" 9/11/14 for n = 16/17/18 equals GZ Table 7.

(b) An independent route for tiny orders. plantri 5.5 (built from
https://users.cecs.anu.edu.au/~bdm/plantri/plantri55.tar.gz) + own checker:
`plantri -pg <n> | ./hypo_check -f` (all 3-connected planar graphs). Logs: `plantri_runs/`.

| n | polyhedra (= OEIS A000944) | non-Hamiltonian (= OEIS A007033) | hypohamiltonian | CPU (s) |
|---|---|---|---|---|
| 8 | 257 | 0 | 0 | 0.01 |
| 9 | 2,606 | 0 | 0 | 0.01 |
| 10 | 32,300 | 0 | 0 | 0.07 |
| 11 | 440,564 | 74 | 0 | 0.97 |
| 12 | 6,384,634 | 1,600 | 0 | 14.84 |

The non-Hamiltonian counts 74 and 1,600 agree with OEIS A007033 "Number of non-Hamiltonian polyhedra with n nodes"
(https://oeis.org/A007033, queried 2026-09-26: 0,...,0,74,1600,43984,1032208,...), which independently validates the
Hamiltonicity routine on ~6.8 million graphs. This route is hopeless beyond n ~ 14 (polyhedra grow ~16x per order).

### 2.3 Cost of extending the lower bound (n = 23 would give h >= 24; n = 24 would give h >= 25)

* **Via the M4f "structural reduction": impossible, cost undefined.** M4f is an excluded family (§1.1); enumerating it
  proves nothing about h. (It was exhausted for n <= 39 in 2013 anyway.)
* **Via all polyhedra (plantri):** n = 12 costs 15 s; ~16x per order => ~10^14 s at n = 23. INFEASIBLE.
* **Via GenHypohamiltonian `planar` (the method of the 2017 proof).** Measured here: growth x6.0, x5.7, x4.9, x6.8 per
  order for n = 14..18; this machine+version is 0.62x the published time at n = 17 and n = 18. Projection (scaling the
  published Table 7 by 0.62): n = 19: ~770 s, n = 20: ~8,400 s, n = 21: ~68,000 s (~19 CPU-h). Published growth for
  n = 18->19->20->21 is x5.3, x10.9, x8.1 (geometric mean 7.75); assuming x6 to x11 per further order:
  n = 22: 4x10^5 – 7.5x10^5 s (110–210 CPU-h; this is the already-known case);
  **n = 23: 2.4x10^6 – 8.2x10^6 s = 680–2,300 CPU-h** (4 dedicated cores: 1–3.5 weeks; the 1 core allowed here: 1–3 months);
  **n = 24: 1.5x10^7 – 9x10^7 s = 4,000–25,000 CPU-h** (INFEASIBLE here).
  These are EXTRAPOLATIONS from n <= 18 (not measured at n >= 19 for girth >= 3).
* **Girth-4 variant h_4 (27 <= h_4 <= 34):** measured n = 16..19 (girth >= 4, planar): 0.30, 1.14, 4.44, 22.47 s
  (this version is ~0.1x the published times). Published factors n = 19->22 are x7.1, x5.8, x5.6; projecting from
  ~5,200 s at n = 22 with x5.7 per order: n = 27 (needed for h_4 >= 28) ~3x10^6 s ~ 870 CPU-h. INFEASIBLE here.

### 2.4 Constructive-side pilot: local search around all known small examples (EXPERIMENTAL_OBSERVATION)

`python3 local_search.py` (CPU 105 s; output `local_search/summary.txt`, `local_search/hits.g6`). Seeds: the 25
planar hypohamiltonian graphs of orders 34–42 fetched from House of Graphs (IDs 1431, 17030, 17052, 17080, 17089,
17093, 51018, 51071, 51073, 51074, 51092–51102, 51150–51153; IDs 51052 and 51067 were rejected by the
planar/min-degree >= 3 seed filter and not used). Operations: contract 1 edge (n-1); contract 2 edges (seeds with
n <= 34; n-2); delete a vertex and join two former neighbours (n-1); new vertex in a face joined to 3 or 4 boundary
vertices (n+1); subdivide a face edge and join to another vertex of the face (n+1); "rung" = subdivide two edges of a
face and join (n+2). Planarity and min degree >= 3 enforced; deduplicated with `nauty-labelg`.
Result: 32,654 candidates, **13,756 non-isomorphic, 482 non-Hamiltonian, 0 hypohamiltonian** (orders 32..44,
including Tsai's open orders 35, 36, 39 and the target orders 32, 33). So hypohamiltonicity is destroyed by every
one-step local move tried: the known graphs are isolated under these moves, and a constructive search needs larger,
structured moves (Tsai's "H-equivalence" replaces a 4-vertex attachment of the 30-vertex core H4 = HoG 51085) or a
genuinely new generator.

### 2.5 Exhaustive search of Tsai's own template below 34 vertices (EXPERIMENTAL_OBSERVATION + trivial lemma)

H4 = HoG 51085 (Tsai's core, `data/hog_51085.json`): n = 30, m = 46, degrees 2^4 3^20 4^6, faces 4^5 5^12 12^1;
suppressing the four degree-2 vertices gives a 3-connected graph (26 vertices, 42 edges), so the embedding of H4 is
unique. The four degree-2 vertices 0, 1, 2, 3 lie at every third position of the 12-face
[0,16,17,1,18,19,2,21,20,3,22,23]. Tsai's non-Hamiltonicity proof (Grinberg mod 3) works verbatim for any filling of
this 12-face in which every new face has size ≡ 2 (mod 3) ("template fillings").

*Lemma (PROOF_DRAFT, elementary).* If k new vertices and E new edges fill the 12-face connectedly so that every new
face has size ≡ 2 (mod 3), then k ≡ 1 (mod 3). Proof: the filling has E − k + 1 faces with total size 12 + 2E; reducing
mod 3 gives 12 + 2E ≡ 2(E − k + 1), i.e. 2k ≡ 2. Hence the template can only give orders 31, 34, 37, 40, ... —
never 32, 33, 35, 36 (nor 38, 39).

*Computation.* `python3 tsai_template_search.py 4` enumerates all template fillings with k <= 4 by recursive face
splitting, with exact pruning only (a face of size < 5 can never be repaired, so chord parts and vertex gaps must be
>= 5 / >= 3), deduplicates with `nauty-labelg`, filters with `hypo_check -f` (CPU 47 s; 1,654,740 recursion nodes;
output `tsai_template/summary.txt`, `tsai_template/hits.g6`). A first version without the pruning timed out at 300 s
(recorded, no output).

| k | order | fillings | non-isomorphic | hypohamiltonian |
|---|---|---|---|---|
| 0 | 30 | 0 | 0 | 0 |
| 1 | 31 | 15 | 1 (H4 + a vertex joined to 0,1,2,3) | 0 (non-Hamiltonian, but some G − v is non-Hamiltonian) |
| 2 | 32 | 0 | 0 | 0 |
| 3 | 33 | 0 | 0 | 0 |
| 4 | 34 | 128 | 2 | **2 = exactly Tsai's HoG 51071 and 51073** (validation) |

So Tsai's template cannot beat 34. This is a small, class-restricted observation (NO_PRIOR_ART_FOUND, low value,
not a publishable result by itself); it tells us a sub-34 example must come from outside this template.

## Verdict

* **Openness: LIKELY_OPEN.** 23 <= h <= 34 per Tsai (JGT 2025; arXiv v2 2024-04-08) and every other source seen;
  no improvement found in 2024–2026 searches; no source dated after 2025 restates it (so not OPEN_CONFIRMED).
* **The scout record's key lever is wrong.** Theorem 3.1 of Goedgebeur–Zamfirescu (from Jooyandeh et al.) says the
  smallest planar hypohamiltonian graph is **not** in M4f (the 4-face-deflatable family); M4f was exhausted for
  n <= 39 in 2013. So there is no cheap structural route to n = 23, 24.
* **Lower bound, generic route:** public code (GenHypohamiltonian 1.2.1) reproduced exactly here; extrapolated cost
  **n = 23: ~680–2,300 CPU-h; n = 24: ~4,000–25,000 CPU-h** (from measured n <= 18 plus the published growth). This is
  INFEASIBLE within this program's 1-core budget. It is also a low-barrier result for anyone with a cluster (it only
  needs the public program), so the payoff is Tier C at best, with moderate scoop risk and modest value.
* **Upper bound (h < 34), constructive:** no systematic computer search exists in the literature (Tsai: "constructed by
  hand"; Jooyandeh et al.: exhaustive only inside M4f). Two cheap pilots found nothing: 13,756 one-step neighbours of
  25 known graphs (0 hypohamiltonian), and Tsai's template is provably unable to go below 34. A serious attempt needs a
  new generator, e.g. girth-4 planar graphs with only 4- and 5-faces, whose duals are planar graphs with degrees in
  {4,5}. plantri's degree plugins only work for triangulations; that cost was NOT measured.
* **Feasibility: MARGINAL. Recommended queue: PARKED.** Revisit only if (a) a dedicated multi-core allocation of about
  1–3 weeks is available (then n = 23 with the public generator, and an independent re-implementation for the
  second check), or (b) someone designs a structured generator for {4,5}-faced planar graphs (the constructive side,
  where one example on <= 33 vertices would be a Tier-D result).

## File index (`SCOUTING/pilots/T2-N03/`)

| file | content |
|---|---|
| `run_timed.py` | timeout + CPU-time wrapper used for every run |
| `hypo_check.c`, `hypo_check` | own exact checker (graph6 in; `-f` filter, `-c` certificates); build `gcc -O2 -o hypo_check hypo_check.c` |
| `verify_certificates.py` | two-method verification (C DFS + CP-SAT AddCircuit; networkx structure) |
| `certificates/` | `summary.json` + per-graph Hamiltonian cycles of all G − v (`*.hypo_check.txt`) |
| `data/hog_*.json` | House of Graphs records (adjacency lists, embeddings), fetched 2026-09-26 |
| `genhypo_runs/` | stderr logs of GenHypohamiltonian 1.2.1 runs (general n <= 16; planar n <= 18; planar g4 n <= 19) plus general outputs n <= 16 (multicode) |
| `plantri_runs/` | logs of `plantri -pg n \| ./hypo_check -f`, n = 8..12 |
| `local_search.py`, `local_search/` | one-step local search around 25 known graphs (summary, empty hits file) |
| `tsai_template_search.py`, `tsai_template/` | exhaustive Tsai-template fillings k <= 4 (summary, hits = the two known 34s) |

External tools were built in the scratchpad (not in the repository): nauty 2.8.8, plantri 5.5, GenHypohamiltonian
1.2.1; source URLs are given above.

