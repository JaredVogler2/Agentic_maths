# verify_T2-N03 — adversarial openness check + feasibility pilot

T2-N03 (smallest planar hypohamiltonian graph; scout key G-PLANAR-HYPOHAM; record in `SCOUTING/scout_graphs.md`).
Agent run started 2026-09-26. Status of this file: IN PROGRESS (written incrementally; sections marked TODO are unfinished).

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

TODO (remaining Part 1 items, if budget allows: House of Graphs listings for planar hypohamiltonian graphs < 34)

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

TODO (2.2 reproduction of the generic lower-bound method; 2.3 cost extrapolation; 2.4 constructive-side pilot)

## Verdict

TODO
