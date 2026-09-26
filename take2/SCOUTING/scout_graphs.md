# take2 scouting report: graph theory / extremal / Ramsey / colouring / cages / snarks / Zarankiewicz

Scout: graph-theory scout (take2 cycle, Prompt2 sections 1, 4, 22)
Date: 2026-09-26
Status of this file: COMPLETE for this scouting pass (2026-09-26); written incrementally

Provisional keys only (e.g. `G-xxx`). No `T2-Nxx` IDs are assigned here; those are assigned later in
`SCOUTING/CANDIDATE_POOL.md`. No bare repository `Pxx` names are used for take2 problems.

Excluded by instruction (repository problems): Baillie-PSW (T2-R01), rational Diophantine septuple (T2-R02),
Earth-Moon (T2-R03), the two IRDCS covering problems (T2-R04, T2-R05), Gog-Magog (T2-R06).

Claim labels follow Prompt2 sections 12-13. Everything in this file is a literature/status assessment, not a
mathematical claim; statements about open status are labelled with the date and method of confirmation.
"Open as of <date>" means only: no resolution was found by the searches listed; it never means novelty is established.

## Environment assumed for cost estimates
4 shared CPUs, 15 GB RAM; python3 + ortools/pysat/networkx; cadical; nauty (geng/shortg/labelg); gcc; PARI/GP.

## Index of candidates
| provisional key | section title | U(P) |
|---|---|---|
| G-SNARK-G7 | smallest snark of girth >= 7 | MEDIUM |
| G-PERMSNARK-6MOD8 | permutation snark of order 6 (mod 8) | MEDIUM-LOW |
| G-PLANAR-HYPOHAM | smallest planar hypohamiltonian graph | MEDIUM-HIGH |
| G-CHI-GIRTH | smallest k-chromatic graphs of girth >= g (three cells) | MEDIUM |
| G-P1F-K64 | perfect 1-factorisation of K_64 | MEDIUM-LOW |
| G-NONHAM-G8 | non-Hamiltonian / hypohamiltonian graphs of girth 8 | MEDIUM |
| G-FOLKMAN-G127 | G127 -> (3,3)^e | LOW-MEDIUM |
| G-UNIQHAM | uniquely Hamiltonian graphs ({4,5}, {4,6}; planar min degree 3) | MEDIUM |

## Candidates

(appended below, one section per candidate)

### Candidate G-SNARK-G7 — smallest snark of girth at least 7 (construction target)

- **Exact statement.** A *snark* here is a cyclically 4-edge-connected cubic graph of girth >= 5 with chromatic index 4
  (the convention of Brinkmann–Goedgebeur). Let s7 be the minimum order of a snark of girth >= 7.
  Known: 44 <= s7 <= 298. Open questions: (a) determine s7; (b) *existential/constructive sub-goal*: exhibit a snark of
  girth >= 7 on fewer than 298 vertices (any explicit example improves the upper bound).
- **Source.** G. Brinkmann, J. Goedgebeur, "Generation of cubic graphs and snarks with large girth", J. Graph Theory 86
  (2017) 255–272, arXiv:1512.05944, https://arxiv.org/abs/1512.05944 (accessed 2026-09-26). Verbatim (from the arXiv PDF):
  "the smallest snark with girth 7 is currently still unknown. The smallest snark with girth 7 obtained by Kochol's method
  has 298 vertices, but there is no reason to assume that this is the smallest snark with girth 7." and "we generated all
  snarks with girth at least 7 up to 42 vertices (which took about 12 CPU years). As this did not yield any snarks, this
  shows that the smallest snark of girth 7 must have at least 44 vertices." Existence of girth-7 snarks: M. Kochol,
  "Snarks without small cycles", JCTB 67 (1996) 34–47 (disproved the Jaeger–Swart girth conjecture).
- **Source date.** 2015 (arXiv) / 2017 (journal); Kochol 1996.
- **Area.** Graph colouring / snarks / cubic graphs.
- **Last confirmed open-status date.** 2026-09-26. Method: 4 web searches (girth-7 snark smallest order; superposition
  2021–2026; "girth seven" snark); checked Karabáš–Máčajová–Nedela–Škoviera "Girth, oddness, and colouring defect of snarks"
  (arXiv:2106.12205, text-grepped: only arbitrarily-large-girth existence, no small girth-7 example); Máčajová–Škoviera
  "Superposition of snarks revisited" (Europ. J. Combin. 91 (2021) 103220; abstract only); Brinkmann–Van Overberghe
  "Algorithms for the Generation of Snarks", Ann. Combin. (2026), https://link.springer.com/article/10.1007/s00026-026-00858-2
  (abstract only via search snippet: complete lists of girth-4 snarks to 40 vertices, girth>=5 snarks to 38 vertices, strong
  snarks to 40; nothing on girth 7 in the abstract — FULL TEXT NOT ACCESSED, must be re-checked); Kochol's publication list
  http://www.mat.savba.sk/~kochol/zoz.htm (no girth-7-minimisation paper). No smaller girth-7 snark found.
- **Strongest known result.** 44 <= s7 <= 298 (lower bound exhaustive, upper bound Kochol-type superposition).
  Related: a smallest counterexample to the 5-flow conjecture is a snark of girth >= 11 (Kochol, JCTB 100 (2010) 381–389).
- **Known computational range.** All cubic graphs of girth >= 7 up to 42 vertices screened (about 1.01e13 connected cubic
  graphs of girth >= 7 at n = 42 per Table 3 of the source; 12 CPU-years). Lower-bound extension to 44 is
  out of reach for a 4-CPU machine (next order is ~10-20x larger).
- **Relevant algorithms.** Superposition (Kochol; Máčajová–Škoviera 2021), voltage/cyclic lifts of small snarks with girth
  filtering, local search maximising colouring *resistance*/defect, SAT/MaxSAT for 3-edge-colourability (non-colourability
  is a parity-type UNSAT, potentially hard for plain CDCL on large instances; XOR-aware solving or tree-decomposition DP
  as an independent check).
- **Likely certificate type.** Explicit graph (graph6 / edge list). Verification: girth by BFS; cyclic 4-edge-connectivity
  by max-flow on cycle-separating cuts; non-3-edge-colourability by SAT UNSAT with DRAT proof checked by drat-trim, plus an
  independent exhaustive colouring counter (transfer-matrix / DP along a path decomposition).
- **Estimated computational cost.** Per-candidate test: milliseconds to seconds for <= 200 vertices (to be measured,
  UNSAT hardness is the risk). Structured searches: CPU-hours. Exhaustive lower bound: infeasible here (hundreds of
  CPU-years).
- **Estimated conceptual difficulty.** Medium. Random girth-7 cubic graphs are almost surely 3-edge-colourable (they are
  a.a.s. Hamiltonian), so blind random search is hopeless; success needs a structured family in which uncolourability is
  forced (superposition gadgets, lifts, parity obstructions) while short cycles are avoided.
- **Obvious attack vectors.** (1) Reconstruct the 298-vertex Kochol-type graph and optimise its supervertices/superedges
  (smallest girth-7 "superedges" with the right flow-transfer properties); (2) enumerate small cyclic (Z_m) voltage lifts of
  Petersen/Blanuša/flower snarks and test girth + colourability; (3) resistance-guided local search (edge switches that keep
  girth >= 7); (4) combine a girth>=7 cubic-graph SAT encoding with a fixed uncolourable "core" (CEGAR loop over colourings).
- **Publication potential.** Moderate. A girth-7 snark well below 298 vertices (e.g. < 150) is a short-note result (Tier D),
  plausible venues Discrete Math., Art Discrete Appl. Math., Australas. J. Combin.; a structural family of girth-7 snarks
  with explicit order bound is stronger. Exact s7 (Tier A) is not realistic.
- **Prior-art risk.** Moderate. Active groups (Brinkmann/Goedgebeur/Van Overberghe; Máčajová/Škoviera; Kochol) could hold
  smaller examples; the 2026 Ann. Combin. paper must be read in full before investing. No sign of AI-lab activity.
- **Qualitative U(P).** MEDIUM. Pr(new result) moderate (298 looks loose, nobody reports trying hard to minimise it);
  verification strong and cheap; value modest; compute cheap; main risk = conceptual (needs structured family) and an
  unseen recent improvement. Target type: construction.

### Candidate G-PERMSNARK-6MOD8 — does a permutation snark of order 6 (mod 8) exist? (existential)

- **Exact statement.** A *cycle permutation graph* is a cubic graph with a 2-factor consisting of two chordless cycles
  (two m-cycles joined by a perfect matching given by a permutation). A *permutation snark* is a cycle permutation graph
  that is a snark (not 3-edge-colourable; cyclically 4-edge-connected, girth >= 5). Question: is there a permutation snark
  of order n = 2m with n ≡ 6 (mod 8)? (Permutation snarks exist for infinitely many orders, covering all n ≡ 2 (mod 8).)
- **Source.** Posed in G. Brinkmann, J. Goedgebeur, J. Hägglund, K. Markström, "Generation and properties of snarks",
  JCTB 103 (2013) 468–488, arXiv:1206.6690, https://arxiv.org/abs/1206.6690. Current status: J. Goedgebeur, J. Renders,
  S. Van Overberghe, "Generation of Cycle Permutation Graphs and Permutation Snarks", arXiv:2411.12606 (v1 2024-11-19,
  v4 2026-05-07), https://arxiv.org/abs/2411.12606 (accessed 2026-09-26): "A smallest permutation snark of order 6 mod 8
  has order at least 54" (their Proposition 4); cycle permutation graphs generated to order 34, permutation snarks to
  order 46. Máčajová–Škoviera (2019) showed such a snark must be cyclically 5-edge-connected (as cited there). A 2025
  paper "Are there any permutation snarks on 6 (mod 8) vertices?" (Procedia Computer Science, 2025,
  https://www.sciencedirect.com/science/article/pii/S1877050925036415; full text 403, known only from search snippet,
  accessed 2026-09-26) reports: no such snark known; exhaustive searches give order >= 54; and "if there exists a
  noncritical permutation snark, then there is also one on 6 (mod 8) vertices".
- **Source date.** 2013 (question); 2024–2026 (latest range); 2025 (reduction to noncritical permutation snarks).
- **Area.** Snarks / cubic graphs / edge colouring.
- **Last confirmed open-status date.** 2026-09-26 (search for the exact question; arXiv v4 of 2411.12606 dated
  2026-05-07 still lists it as open).
- **Strongest known result.** None exists of order < 54; any example is cyclically 5-edge-connected; existence of a
  noncritical permutation snark would imply existence.
- **Known computational range.** Exhaustive: permutation snarks up to 46 vertices (next 6 mod 8 order is 54).
- **Relevant algorithms.** Orderly/canonical generation of cycle permutation graphs (Goedgebeur–Renders–Van Overberghe);
  colourability = existence of a 2-factor with only even cycles; SAT/CEGAR over the permutation with colouring
  counterexamples; structured families (superposition, dot products that preserve the permutation-graph property).
- **Likely certificate type.** One explicit permutation of {0..26} (n = 54) or larger; verification = SAT UNSAT
  (3-edge-colourability) with DRAT + independent colouring enumerator; cyclic connectivity and girth checks trivial.
- **Estimated computational cost.** Exhaustive at n = 54 is far beyond 4 CPUs (the census at 46 was already a
  large computation). Constructive search per candidate is cheap; success probability per candidate tiny unless a
  structured family is found.
- **Estimated conceptual difficulty.** High. The mod-8 phenomenon suggests a hidden parity obstruction; the answer may
  well be "no", which would need a proof (Tier A theorem, conceptual).
- **Obvious attack vectors.** (1) Search for a *noncritical* permutation snark (which suffices by the 2025 reduction)
  among structured permutations (e.g. affine/"rotational" permutations of Z_m, products of known small ones);
  (2) data mining of the 2 (mod 8) snarks for an invariant explaining the gap (Tier E); (3) CEGAR SAT at n = 54 with strong
  symmetry assumptions (cyclic symmetry of order dividing 27).
- **Publication potential.** High if an example is found (answers a 2013 question); a proof of non-existence would be
  higher; a partial range extension alone is low value.
- **Prior-art risk.** HIGH: the Goedgebeur–Renders group (2024–2026) and Máčajová–Škoviera are actively working on
  exactly this; no AI-lab activity seen.
- **Qualitative U(P).** MEDIUM-LOW. Clean existential question with cheap verification, but the natural computational
  frontier was just pushed by the experts with specialised generators, and structured constructions may not exist.
  Target type: mixed (counterexample-style construction or theorem).

### Candidate G-PLANAR-HYPOHAM — order of the smallest planar hypohamiltonian graph (23 <= h <= 34)

- **Exact statement.** A graph is *hypohamiltonian* if it is non-Hamiltonian but every vertex-deleted subgraph is
  Hamiltonian. Let h be the minimum order of a planar hypohamiltonian graph (h_g: of girth g). Known: 23 <= h <= 34;
  27 <= h_4; h_5 = 45. Targets: (a) raise the lower bound (show no planar hypohamiltonian graph on 23, 24, ... vertices);
  (b) find one on fewer than 34 vertices; (c) the same for h_4 (27 <= h_4 <= 34 if one of Tsai's 34-vertex graphs has
  girth 4 — TO BE CHECKED) and h_3 (girth exactly 3; 23 <= h_3 <= 240 in 2017, possibly improved since — TO BE CHECKED).
- **Source.** Lower bounds: J. Goedgebeur, C. T. Zamfirescu, "Improved bounds for hypohamiltonian graphs",
  Ars Math. Contemp. 13 (2017) 235–257, arXiv:1602.07171, https://arxiv.org/abs/1602.07171 (text-grepped 2026-09-26):
  Theorem 3.2 "The smallest planar hypohamiltonian graph has at least 23 vertices", Theorem 3.3 "... with girth at least
  4 has at least 27 vertices", Corollary 3.4 "23 <= h <= 40; 23 <= h_3 <= 240; 27 <= h_4 <= 40; h_5 = 45".
  Upper bound 34: C.-C. Tsai, "Small planar hypohamiltonian graphs", J. Graph Theory (2025), doi:10.1002/jgt.23205,
  arXiv:2403.18384 (v2 2024-04-08), https://arxiv.org/abs/2403.18384 (accessed 2026-09-26): two planar hypohamiltonian
  graphs on 34 vertices (previous record 40, Jooyandeh–McKay–Östergård–Pettersson–Zamfirescu, JGT 2017, arXiv:1302.2698).
  Structure theorem: Jooyandeh et al. show the smallest planar hypohamiltonian graph lies in a family M4f obtained from
  duals of plane graphs of minimum degree >= 5 by repeated "2-path inflation" into 4-faces (quoted as Theorem 3.1 in
  Goedgebeur–Zamfirescu).
- **Source date.** 2017 (lower bounds, unchanged since); 2024/2025 (upper bound).
- **Area.** Hamiltonicity / planar graphs / extremal graph theory.
- **Last confirmed open-status date.** 2026-09-26: two web searches for 2024–2026 bounds; Tsai (2025) and search snippets
  state "It is not known if 34 is the smallest possible ... 23 being the best currently known lower bound". No 2025–2026
  lower-bound paper found.
- **Strongest known result.** 23 <= h <= 34; 27 <= h_4; h_5 = 45 (unique graph).
- **Known computational range.** Exhaustive (generic hypohamiltonian generator with planarity pruning) up to 22 vertices.
  Timings from Table 7 of Goedgebeur–Zamfirescu: n=20: 13,517 s; n=21: 109,294 s (~30 CPU-h); n=22 run on a cluster;
  growth factor ~8–11 per order. So the generic method at n=23 needs ~10^6–10^7 CPU-s: NOT feasible on 4 CPUs as is.
- **Relevant algorithms.** plantri (planar generation with face-size / min-degree restrictions), the M4f structure theorem
  (duals of min-degree-5 plane graphs + 4-face inflations; the base family looks tiny — own arithmetic, NOT from the sources:
  by Euler's formula a simple plane graph with 23 faces and minimum degree >= 5 must be 5-regular on 14 vertices, and
  5-regular planar graphs on 14 vertices are recalled not to exist; to be checked before relying on it), canonical augmentation, fast Hamiltonicity/hypohamiltonicity tests (DP over subsets or
  SAT), Grinberg-type face arguments for pruning.
- **Likely certificate type.** Upper bound: explicit planar graph (graph6), verification = planarity + non-Hamiltonicity
  (exhaustive/ SAT UNSAT) + n Hamiltonian cycles of vertex-deleted subgraphs (explicit, trivially checkable).
  Lower bound: exhaustive-generation certificate (counts per order, two independent generators).
- **Estimated computational cost.** Lower-bound extension via the generic method: infeasible here. Via the M4f structure
  theorem: unknown, possibly small (needs a pilot; the key risk is the blow-up of the inflation tree). Upper-bound
  constructive search around Tsai's graphs: CPU-hours.
- **Estimated conceptual difficulty.** Medium: must re-derive/verify the M4f reduction exactly (it is the whole leverage)
  and design isomorph-free inflation; constructive side needs Tsai-type local surgery ideas.
- **Obvious attack vectors.** (1) Implement M4f enumeration with plantri seeds, pilot for n <= 22 to reproduce the known
  "no graph" result (a strong correctness check), then extend to n = 23..28; (2) local search / SAT-guided surgery on
  Tsai's 34-vertex graphs and the 40-vertex family for smaller examples; (3) girth-4 variant h_4 (27 <= h_4) — the M4f
  family is exactly the 4-face-rich world, so the lower bound for h_4 may be cheapest to extend.
- **Publication potential.** Moderate-to-good: this problem has a steady publication trail (JGT 2017, AMC 2017, JGT 2025);
  a lower bound 23 -> 26+ or an example on <= 33 vertices would be publishable (Tier C/D); determining h exactly would be
  a strong result.
- **Prior-art risk.** Moderate: Goedgebeur/Zamfirescu/Tsai are active; a 2025–2026 lower-bound improvement might exist in
  a thesis or preprint not surfaced by the searches. No AI-lab activity seen.
- **Qualitative U(P).** MEDIUM-HIGH. Old (2017) lower bound, exact verifier, structure theorem that may cut the search
  drastically, active but small community. Target type: mixed (finite extension + construction).

### Candidate G-CHI-GIRTH — smallest k-chromatic graphs of girth >= g: cells n_7(4), n_5(5), n_4(6)

- **Exact statement.** n_g(k) := minimum order of a graph with chromatic number k and girth >= g. Open cells targeted
  here (bounds as of the sources below): n_7(4) in [30, 171] (4-chromatic, girth >= 7); n_5(5) in [29, 80]
  (5-chromatic, girth >= 5); n_4(6) in [32, 40] (smallest triangle-free 6-chromatic graph; equals the vertex Folkman
  number F_v(2^5;3)). Sub-goals: explicit graphs below the current upper bounds (construction), or new exhaustive lower
  bounds.
- **Source.** G. Exoo, J. Goedgebeur, "Bounds for the smallest k-chromatic graphs of given girth", DMTCS 21(3) (2019),
  arXiv:1805.06713 (v4 2019-03-05), https://arxiv.org/abs/1805.06713 (PDF text-grepped 2026-09-26): Table 1; "a 4-chromatic
  graph of girth 7 ... has 171 vertices and is an LCF(9;19)" graph; "An LCF(4;20) graph on 80 vertices with chromatic number
  5 and girth 5"; Questions 1–2 in the conclusion. J. Goedgebeur, "On minimal triangle-free 6-chromatic graphs",
  J. Graph Theory 93 (2020) 34–48, arXiv:1707.07581: 32 <= n_4(6) <= 40 (author believes the truth is close to 40).
  Newest movement in the same table: G. Rampone, "Improved bounds for the smallest 4-chromatic graph of girth six",
  arXiv:2608.23652 (2026-08-24), https://arxiv.org/abs/2608.23652 (accessed 2026-09-26): 29 <= n_6(4) <= 64 via SAT modulo
  symmetries + Lean 4 certificate; also no 4-chromatic Cayley graph of girth 6 on 54–63 vertices.
- **Source date.** 2019/2020 (cells targeted here), 2026-08 (neighbouring cell).
- **Area.** Graph colouring / extremal graph theory (Erdős girth–chromatic problem, small cases).
- **Last confirmed open-status date.** 2026-09-26 (searches for 2023–2026 updates of the n_g(k) table found only the
  n_6(4) paper above; its abstract does not touch n_7(4), n_5(5), n_4(6)).
- **Strongest known result.** See bounds above; lower bounds for n_7(4) (30) required ~12 CPU-years of geng
  (degree 3..4, girth >= 7, n = 29), for n_6(4) ~2.5 CPU-years (now superseded by SMS).
- **Known computational range.** Lower bounds exhaustive to the stated values; upper bounds from limited structured
  searches (LCF / semiregular / voltage graphs, 2018).
- **Relevant algorithms.** Voltage lifts / graphs with semiregular automorphisms (LCF), tabu/annealing for odd-cycle-rich
  structure, SAT for k-colourability (with symmetry breaking under the automorphism group), SAT modulo symmetries (SMS),
  DRAT/LRAT or Lean-checked refutations.
- **Likely certificate type.** Explicit graph + (i) girth by BFS, (ii) non-(k-1)-colourability via DRAT/LRAT-checked SAT
  refutation (can be large: Exoo–Goedgebeur report some chromatic-number checks needed hours on hundreds of CPUs), plus
  an explicit k-colouring.
- **Estimated computational cost.** Construction search: CPU-hours per family, but each UNSAT verification of a 100–170
  vertex girth-7 graph may cost CPU-hours or more (to be piloted). Exhaustive lower bounds: CPU-years; not here.
- **Estimated conceptual difficulty.** Low-medium for upper-bound improvement (structured search engineering);
  high for lower bounds.
- **Obvious attack vectors.** (1) Enumerate Z_m / small-group voltage lifts of small base graphs, girth-filter, SAT-test
  3-colourability for n_7(4) < 171 (gap is wide: 30 vs 171); (2) same for n_5(5) < 80 with 4-colourability tests;
  (3) for n_4(6): Droogendijk-style modifications of the 750k known triangle-free 6-chromatic graphs of order 40 plus SAT.
- **Publication potential.** Moderate: any new upper bound in this table is a short paper (Tier D); several cells together
  with certificates would make a respectable DMTCS/EJC-type note.
- **Prior-art risk.** HIGH for competition: the Aug 2026 SMS+Lean paper shows this table is being attacked right now
  with modern tooling (style consistent with heavily automated work); the natural next cells are exactly these.
  Scooping risk over the next months is real.
- **Qualitative U(P).** MEDIUM. Cheap-to-verify existential improvements with a wide gap (n_7(4): 30..171), but
  verification of non-colourability is not always cheap and competition is active. Target type: construction.

### Candidate G-P1F-K64 — a perfect 1-factorisation of K_64 (smallest open case of Kotzig's conjecture)

- **Exact statement.** A 1-factorisation {F_1, ..., F_63} of K_64 is *perfect* if F_i ∪ F_j is a Hamiltonian cycle for all
  i != j. Kotzig (1964) conjectured every K_{2n} (n >= 2) has a perfect 1-factorisation (P1F). Target: construct a P1F of
  K_64 (the smallest open order), or of the next open orders (66, 70, 76, 78, ...).
- **Source.** D. A. Pike, "A perfect one-factorisation of K_56", J. Combin. Des. (2019), arXiv:1810.08734,
  https://arxiv.org/abs/1810.08734 ("affirmatively settles the smallest unresolved case"). Known infinite families:
  2n = p+1 and 2n = 2p (p odd prime), plus sporadic orders; see M. J. Gill, I. M. Wanless, "Perfect 1-factorisations of
  K_16", Bull. Aust. Math. Soc. (2020), arXiv:1905.07535. List of smallest open orders {64, 66, 70, 76, 78, 88, 92, 96,
  100} taken from a search-engine summary (accessed 2026-09-26) — TO BE RE-VERIFIED against Wanless's list before use.
  Recent theory: Y. Cheng, A. Sgueglia, "The perfect 1-factorisation conjecture holds asymptotically", arXiv:2607.09459
  (2026-07-10), https://arxiv.org/abs/2607.09459: only an approximate version ((1-o(1))n of the factors pairwise
  perfect) — does NOT settle any finite case; S. Glock, A. Sgueglia, arXiv:2510.01949 (random-graph version).
- **Source date.** 1964 (conjecture); 2019 (K_56 settled); 2026 (asymptotic approximate version).
- **Area.** Graph factorisation / combinatorial designs.
- **Last confirmed open-status date.** 2026-09-26 (search for K_64 P1F 2024–2026: no construction reported; the 2026
  asymptotic paper does not mention K_64).
- **Strongest known result.** P1F known for all 2n <= 62 and many larger orders; K_64 open.
- **Known computational range.** Not a range problem: previous attempts are heuristic searches with prescribed
  automorphisms (starters in groups of order 63, hill-climbing); failed attempts are rarely published, so the amount of
  prior search is unknown (the main risk).
- **Relevant algorithms.** Starter-based constructions (perfect starters / "patterned" starters in groups of order 63:
  Z_63, Z_3 x Z_21, Z_3^2 x Z_7, non-abelian groups), P1F with an automorphism of order 21/9/7 fixing some points, hill
  climbing on 1-factorisations with a "Hamiltonicity defect" objective, SAT/CP-SAT with symmetry assumptions.
- **Likely certificate type.** Explicit list of 63 perfect matchings (or one starter + group); verification = O(63^2 * 64)
  union-is-Hamiltonian checks, trivially independent-checkable.
- **Estimated computational cost.** Unbounded (heuristic search); each structured subspace (e.g. all starters in a given
  group with extra symmetry) can be exhausted in CPU-hours to CPU-days — pilots needed.
- **Estimated conceptual difficulty.** Medium-high: needs a structured ansatz that experts have not already exhausted.
- **Obvious attack vectors.** (1) Exhaust starter-like ansätze in all 4 groups of order 63 under extra multiplier
  symmetry; (2) P1F of K_64 invariant under a large group acting with fixed points (e.g. Z_9 x ... acting on 63 + 1);
  (3) SAT/CP-SAT with strong symmetry (orbits of matchings) and incremental Hamiltonicity cuts.
- **Publication potential.** HIGH if found (smallest open case of a 60-year-old conjecture; J. Combin. Des. level);
  a documented negative census of a structured class is low value.
- **Prior-art risk.** Moderate-high: design theorists (Pike, Wanless, Meszka, Rosa, ...) have certainly tried; possible
  overlap with a design-theory scout. No AI-lab work found.
- **Qualitative U(P).** MEDIUM-LOW: very high value, cheap verification, but low Pr per CPU-hour and unknown depth of
  previous failed searches. A good "background lottery" target, not a primary one. Target type: construction.

### Candidate G-NONHAM-G8 — non-Hamiltonian and hypohamiltonian graphs of girth 8

- **Exact statement.** (a) Does there exist a hypohamiltonian graph of girth >= 8? (b) Determine the orders of the
  smallest non-Hamiltonian cubic graphs of girth 8 that are e-edge-connected, e = 1, 2, 3 (Haythorpe's (3,8,e)-prisons).
- **Source.** J. Goedgebeur, C. T. Zamfirescu, Ars Math. Contemp. 13 (2017), arXiv:1602.07171 (text-grepped
  2026-09-26): "as Máčajová and Škoviera mention ..., no hypohamiltonian graphs of girth greater than 7 are known, and
  Coxeter's graph is the only known cyclically 7-connected hypohamiltonian graph of girth 7"; their Theorem 2.9: "The
  smallest non-hamiltonian cubic graph with girth 8 has at least 50 vertices" and "with girth 9 has at least 66
  vertices"; also "The 28-vertex Coxeter graph is the only non-hamiltonian cubic graph with girth 7 up to at least 42
  vertices". M. Haythorpe, "Non-Hamiltonian 3-regular graphs with arbitrary girth", arXiv:1902.10344 (2019),
  https://arxiv.org/abs/1902.10344 (text-grepped 2026-09-26): a (3,8,e)-prison "must contain somewhere between 46 and
  62 vertices (the latter bound is obtained by using the bridge construction ... on two copies of the Tutte–Coxeter
  graph)"; Conjecture 4.1 (n(3,g,3) <= n(3,g,e)); Conjecture 4.2 (cyclic connectivity of a (3,g,3)-prison equals g);
  "Whether ... non-Hamiltonian 3-regular graphs exist with arbitrarily large cyclic connectivity ... is still an open
  problem." Combined bounds: n(3,8,1) in [50, 62]; n(3,8,2), n(3,8,3) in [50, ?] (no small explicit upper bound found;
  girth-8 snarks of Kochol type exist but are large).
- **Source date.** 2017, 2019. Status re-checked 2026-09-26 (two searches). J. Jooken, "Computer-assisted graph theory: a
  survey", arXiv:2508.20825 (2025-08-28) covers generators for (almost) hypohamiltonian graphs; an automated summary of it
  mentioned girth->=8 hypohamiltonian graphs as a target, but this was NOT verified verbatim.
- **Area.** Hamiltonicity / cubic graphs of large girth.
- **Last confirmed open-status date.** 2026-09-26 (no example of a girth->=8 hypohamiltonian graph found in searches;
  no post-2019 update of the prison bounds found).
- **Strongest known result.** See bounds above; hypohamiltonian graphs exist for every girth 3..7 only.
- **Known computational range.** All cubic graphs of girth >= 8 up to 48 vertices are Hamiltonian (2017; the number of
  such graphs at 50 vertices is ~10^11, so exhaustive extension is out of reach here).
- **Relevant algorithms.** Excision/lifting constructions of girth-8 graphs; Tutte-fragment / "prison" gadgets; exhaustive
  generation of small near-cubic girth-8 graphs (degree sequence 2,3,...,3); Hamiltonicity via DP/SAT with cycle-blocking;
  hypohamiltonicity check = non-Hamiltonian + n Hamiltonian vertex-deleted subgraphs.
- **Likely certificate type.** Explicit graph; verification = girth (BFS) + non-Hamiltonicity (exhaustive/SAT UNSAT with
  DRAT) + explicit Hamiltonian cycles of all G - v (for hypohamiltonicity).
- **Estimated computational cost.** Small for sub-goal (b, e = 1): n(3,8,1) = 2h where h is the least order of a
  girth->=8 graph with one vertex of degree 2 and all others of degree 3 (removing the bridge of a bridged cubic graph
  leaves two such pieces; elementary, PROOF_DRAFT-level remark, to be checked); 25 <= h <= 31 (h odd; the upper bound by
  subdividing an edge of the Tutte–Coxeter graph), so an exhaustive search over near-cubic girth-8 graphs on 25, 27, 29
  vertices decides n(3,8,1) (care: Haythorpe's prisons have girth exactly g, so pieces of girth > 8 need a separate
  check) — likely CPU-minutes. Sub-goals (a) and (b, e = 3): open-ended construction searches.
- **Estimated conceptual difficulty.** (b, e = 1) low; (b, e = 2, 3) medium; (a) high (girth-8 hypohamiltonian graphs may
  need genuinely new gadgets; Coxeter-type rigidity).
- **Obvious attack vectors.** (1) Decide n(3,8,1) exactly (quick, low value, good pipeline test); (2) search girth-8 lifts
  and Haythorpe-type 3-edge-connected gadget combinations for a 3-connected non-Hamiltonian cubic graph of girth 8 with
  explicit order (first explicit upper bound for n(3,8,3)); (3) targeted search for a girth-8 hypohamiltonian graph (not
  necessarily cubic) using Thomassen/Máčajová–Škoviera-type flower constructions with girth-8 building blocks.
- **Publication potential.** (a) high if an example is found (answers a question visible in several papers since 2006);
  (b, e = 3) moderate (explicit first/improved upper bound, Tier D); (b, e = 1) low on its own.
- **Prior-art risk.** Moderate: Goedgebeur/Zamfirescu/Jooken group works on these classes; no 2020–2026 paper on girth-8
  hypohamiltonian graphs found. No AI-lab activity seen.
- **Qualitative U(P).** MEDIUM. Mix of a near-certain small computation (low value) and a high-value existential
  question with uncertain feasibility. Target type: mixed (construction + finite classification).

### Candidate G-FOLKMAN-G127 — does Exoo's graph G127 arrow (3,3)^e? (single hard SAT instance; F_e(3,3;4))

- **Exact statement.** Let G127 be the 127-vertex Cayley graph on Z_127 whose connection set is the set of nonzero cubic
  residues mod 127 (the graph used by Hill and Irving for R(4,4,4) >= 128; K4-free). Question: does every red/blue
  colouring of E(G127) contain a monochromatic triangle (G127 -> (3,3)^e)? If yes, the edge Folkman number
  F_e(3,3;4) <= 127 (currently 21 <= F_e(3,3;4) <= 786). Graham's 2012 $100 challenge asks whether F_e(3,3;4) < 100.
- **Source.** S. P. Radziszowski's dynamic survey "Small Ramsey Numbers", Electron. J. Combin. DS1 (Folkman section);
  A. Lange, S. Radziszowski, X. Xu, "Use of MAX-CUT for Ramsey arrowing of triangles", J. Combin. Math. Combin. Comput.
  (2014) (upper bound 786, SAT/MAX-CUT); A. Bikov, N. Nenov, "On the independence number of (3,3)-Ramsey graphs and the
  Folkman number F_e(3,3;4)", Australas. J. Combin. 77 (2020) 35–50, https://ajc.maths.uq.edu.au/pdf/77/ajc_v77_p035.pdf
  (lower bound 21). Status statements (search-engine summaries of RIT/Radziszowski material, accessed 2026-09-26):
  "It is still unknown whether G127 -> (3,3)^e ... resists direct backtracking, eigenvalue methods, semi-definite
  programming methods, and state-of-the-art 3-SAT solvers"; the RIT course page CSCI-761 Spring 2026
  (https://www.cs.rit.edu/~spr/COURSES/CCOMP/761.html) lists "Time for the G127 arrowing problem to be settled!".
- **Source date.** Exoo's conjecture c. 2004; Graham challenge 2012; bounds 2012/2020; open-status evidence spring 2026.
- **Area.** Ramsey theory / Folkman numbers / SAT.
- **Last confirmed open-status date.** 2026-09-26 (two searches; the newest Folkman paper found, Z. R. Hassan,
  S. Radziszowski, S. Van Overberghe, "On Small Folkman Graphs Arrowing K2 or K3", arXiv:2605.16542 (2026-05-15),
  https://arxiv.org/abs/2605.16542, does not report resolving G127 in its abstract).
- **Strongest known result.** 21 <= F_e(3,3;4) <= 786; G127 undecided.
- **Known computational range.** One instance; extensive but mostly unpublished SAT attempts (2004–2026).
- **Relevant algorithms.** CDCL (CaDiCaL/Kissat), cube-and-conquer, symmetry breaking with Aut(G127) (contains the affine maps x -> ax + b,
  a a nonzero cube mod 127: a group of order 127*42 = 5334), XOR/parity reasoning, MAX-CUT/SDP relaxations, "local" sub-instances (G127 minus vertices,
  Exoo's G94).
- **Likely certificate type.** If G127 does NOT arrow: an explicit 2-colouring (tiny, instantly checkable) — this would
  refute Exoo's conjecture. If it arrows: a DRAT/LRAT UNSAT proof (likely enormous) checked by drat-trim/cake_lpr.
- **Estimated computational cost.** Unknown and probably very large for UNSAT; a satisfying colouring (if one exists)
  could be found by local search cheaply — but people have run local search for 20 years.
- **Estimated conceptual difficulty.** High (known hard instance); success needs a new structural reduction, e.g.
  exploiting the order-5334 affine symmetry group to split into a certified cube-and-conquer tree small enough for 4 CPUs.
- **Obvious attack vectors.** (1) Symmetry-reduced encoding (orbit representatives of partial colourings under
  Aut(G127)); (2) cube-and-conquer on a sub-graph G' (G127 minus a vertex set) to certify "G' arrows" which suffices;
  (3) local search/SAT on the complementary question (find non-arrowing colourings of large induced subgraphs to map
  where the difficulty is) — informative but not publishable alone.
- **Publication potential.** Very high if settled either way (a named challenge; F_e(3,3;4) <= 127 or refutation of
  Exoo's conjecture); nothing publishable from failed attempts.
- **Prior-art risk.** High effort by experts (RIT group, SAT community); AI-lab interest unknown. Not "already solved"
  as far as found.
- **Qualitative U(P).** LOW-MEDIUM: enormous value x very low Pr on 4 CPUs. Worth at most a bounded pilot (measure how
  far symmetry-reduced cube-and-conquer gets on G127 minus k vertices). Target type: theorem (computational).

### Candidate G-UNIQHAM — uniquely Hamiltonian graphs: degree sets {4,5} and {4,6}; planar minimum-degree-3 case

- **Exact statement.** (i) Is there a uniquely Hamiltonian graph (exactly one Hamiltonian cycle) all of whose degrees lie
  in {4,5} (resp. {4,6}) with both degrees occurring? (The set {4} is Sheehan's conjecture that no 4-regular graph is
  uniquely Hamiltonian.) (ii) Bondy–Jackson conjecture (1998): every planar uniquely Hamiltonian graph has a vertex of
  degree 2; equivalently, no planar uniquely Hamiltonian graph of minimum degree >= 3 exists. A single graph resolves
  (i) positively or refutes (ii).
- **Source.** G. Brinkmann, M. De Pauw, "Uniquely hamiltonian graphs for many sets of degrees", DMTCS 26:3 (2024-12-01),
  arXiv:2304.08946 (v6 2024-11-26), https://arxiv.org/abs/2304.08946 (accessed 2026-09-26): constructions for "all sets with
  minimum 4, except {4}, {4,5}, and {4,6}". Planar case: B. Klocker, H. Fleischner, G. R. Raidl, "A lower bound for the
  smallest uniquely hamiltonian planar graph with minimum degree three", Appl. Math. Comput. (2020),
  https://www.sciencedirect.com/science/article/abs/pii/S0096300320302022 (TU Wien TR https://www.ac.tuwien.ac.at/files/tr/ac-tr-19-007.pdf):
  lower bound 25 vertices (improving 18 of Goedgebeur–Meersman–Zamfirescu, "Graphs with few hamiltonian cycles",
  Math. Comp. 89 (2020), arXiv:1812.05650). Authorship/exact bound taken from search snippets — TO BE RE-CHECKED.
- **Source date.** 1998 (Bondy–Jackson); 2020 (planar bound); 2024 (degree sets).
- **Area.** Hamiltonicity / uniquely Hamiltonian graphs.
- **Last confirmed open-status date.** 2026-09-26 (searches found no construction for {4,5}/{4,6} and no planar
  counterexample; no newer lower bound than 25 surfaced).
- **Strongest known result.** Uniquely Hamiltonian graphs exist for all degree sets with minimum 4 except {4}, {4,5},
  {4,6}; planar min-degree-3 uniquely Hamiltonian graphs need >= 25 vertices (if they exist).
- **Known computational range.** Planar: exhaustive to 24 vertices (with structural restrictions). Degree sets: no
  published exhaustive range found.
- **Relevant algorithms.** Brinkmann–De Pauw "seeds" and gluing constructions; SAT with Hamiltonian-cycle enumeration
  (CEGAR: find graph + Hamiltonian cycle C, then forbid every other Hamiltonian cycle found); plantri (planar graphs of
  min degree 3, triangle-free restrictions for minimal counterexamples); fast Hamiltonian-cycle counting (stop at 2).
- **Likely certificate type.** Explicit graph + its unique Hamiltonian cycle; uniqueness certified by an exhaustive
  cycle enumeration (two independent implementations) or a DRAT proof of "no second Hamiltonian cycle".
- **Estimated computational cost.** Constructive searches CPU-hours; planar lower-bound extension beyond 25 via plantri
  with the minimal-counterexample restrictions: to be piloted (may be CPU-days).
- **Estimated conceptual difficulty.** Medium-high: Fleischner-type min-degree-4 uniquely Hamiltonian graphs rely on
  delicate gadgets with high-degree vertices; forcing all degrees into {4,5} is exactly where these gadgets fail.
- **Obvious attack vectors.** (1) Automate gadget search: small "seed" graphs with prescribed boundary behaviour, found
  by SAT with degree constraints {4,5}, then combine per Brinkmann–De Pauw; (2) planar: plantri generation of
  triangle-free (girth >= 4) planar graphs with min degree 3 at 25–28 vertices + Hamiltonian-cycle counting.
- **Publication potential.** High for (i) (explicit open cases of a 2024 DMTCS paper, adjacent to Sheehan's conjecture);
  moderate for a planar lower-bound extension (Tier C).
- **Prior-art risk.** Moderate: Brinkmann/De Pauw and the Fleischner/Raidl group are active; no AI-lab activity found.
- **Qualitative U(P).** MEDIUM. Clean existential questions with cheap verification; main risk is conceptual (gadgets).
  Target type: mixed (counterexample/construction + finite extension).

## Rejected / deprioritized leads (with reasons)

All checked 2026-09-26 by web search; "hammered" means several independent 2025–2026 papers on the same finite
frontier, which makes scooping likely and marginal returns low (Prompt2 sections 1 and 22).

1. **Erdős–Gyárfás conjecture (power-of-two cycles; cubic/general computational range; f(k)).** HAMMERED in 2026:
   arXiv:2605.22844 (May 2026, minimal counterexamples predominantly cubic), arXiv:2608.02675 (Aug 2026, cubic bipartite
   counterexamples need >= 60 vertices), D. Garcia arXiv:2609.04686 (2026-09-04; SAT + DRAT: every min-degree-3 graph on
   <= 23 vertices has a C4 or C8; corrects Exoo's f(5) construction; f(6) <= 32,640), G. Ducoffe, B. Dumitru
   arXiv:2609.28594 (2026-09-23; verified for general graphs <= 40, bipartite <= 66, cubic <= 48 vertices).
   https://arxiv.org/abs/2609.28594 , https://arxiv.org/abs/2609.04686 . Only conceivable angle: exact f(4) (Exoo's
   78-vertex construction) — but it sits inside the same hot cluster.
2. **Zarankiewicz numbers z(m,n;s,t).** HAMMERED: a burst of August 2026 arXiv papers (2608.26603 five new lower bounds for
   z(m,n;3,3); 2608.08549 seven exact values; 2608.08154; 2608.01606 z(43;2) <= 294; 2608.30555). https://arxiv.org/abs/2608.26603
3. **Seymour's second neighbourhood conjecture (small cases / min out-degree).** HAMMERED: arXiv:2606.30588 (June 2026,
   min out-degree 7 settled with OR-Tools CP-SAT), arXiv:2601.21563 (Jan 2026), arXiv:2607.18047 (July 2026), Graphs
   Combin. 2026. https://arxiv.org/abs/2606.30588
4. **Classical small Ramsey numbers (R(5,5), R(3,10), R(4,6), multicolour).** Deprioritized: expert upper-bound
   computations (Angeltveit–McKay line) and RL/LLM-evolution lower-bound pipelines ("Reinforced Generation of
   Combinatorial Structures: Ramsey Numbers", arXiv:2603.09172, March 2026). Radziszowski's DS1 not re-read in this
   session (no need once deprioritized).
5. **Small vertex/edge Folkman numbers with parts in {2,3}** (e.g. F_v(2,2,2,3;4) in [20,22], Bikov arXiv:1611.06418).
   Deprioritized: Hassan–Radziszowski–Van Overberghe arXiv:2605.16542 (May 2026) attack exactly this family; a 2026
   preprint reports F_v(3,3;5) = 8 (arXiv:2605.05526, seen only as a search snippet). Only the single hard instance G127 is
   kept (candidate G-FOLKMAN-G127).
6. **n_6(4) (smallest 4-chromatic graph of girth 6).** Just moved: G. Rampone arXiv:2608.23652 (2026-08-24), 29 <= n_6(4)
   <= 64 with SMS + Lean. Kept only as a warning inside G-CHI-GIRTH.
7. **Cage record graphs ((3,13) in [202-ish, 272], (3,14) in [258, 384], ...).** Deprioritized: Exoo, Goedgebeur, Jooken,
   Stubbe, Van den Eede, arXiv:2511.07247 (2025-11-10, revised 2026-07-22) set 11 new records with four complementary
   generators (lifts, tabu, hill climbing, excision) — the top experts are actively searching; lower bounds need CPU-years.
   https://arxiv.org/abs/2511.07247 . (Exact (3,13) lower bound not re-verified: sources disagree in search snippets.)
8. **Barnette's conjecture (cubic bipartite 3-connected planar graphs are Hamiltonian), computational range.** Verified to
   90 vertices (Brinkmann–Goedgebeur–McKay, per search summary); 2025 theory activity (arXiv:2508.03531: faces up to size 8;
   Bekos et al., GD 2025). Extension is generation-heavy and adds little value. Deprioritized.
9. **Graham's pebbling conjecture for the Lemke square L□L.** Active IP/bilevel-programming programme (arXiv:2411.19314,
   Nov 2024: all 64-pebble configurations supported on <= 4 vertices are solvable; earlier Kenter–Skipper–Wilson,
   Flocco–Pulaj–Yerger). Needs a major modelling advance; verification of a counterexample is itself expensive. Parked.
10. **Tutte's 3-flow conjecture, small-graph verification.** No documented computational frontier found (searches returned
   only theory, e.g. arXiv:2609.08377, Sep 2026); minimal counterexamples are 5-edge-connected (Kochol), so small
   exhaustive ranges are unlikely to be informative or publishable. Parked.
11. **Graph reconstruction / graceful tree verification ranges.** Not re-checked this session; generation costs are far
   beyond 4 CPUs and the fields are dominated by very large historical computations. Parked (unverified status).
12. **Conference matrix of order 66 / srg(65,32,15,16).** Recalled as a famous open existence case; belongs to the
   design-theory scout; not checked here.

## Summary ranking (qualitative U(P))

| rank | provisional key | one-line target | type | U(P) | main risk |
|---|---|---|---|---|---|
| 1 | G-PLANAR-HYPOHAM | smallest planar hypohamiltonian graph, 23 <= h <= 34 (lower bound unchanged since 2017) | mixed | MEDIUM-HIGH | M4f enumeration may still blow up; unseen recent work |
| 2 | G-SNARK-G7 | snark of girth >= 7 on < 298 vertices (44 <= s7 <= 298) | construction | MEDIUM | needs a structured family; 2026 Ann. Combin. paper unread |
| 3 | G-NONHAM-G8 | girth-8 non-Hamiltonian cubic (3-connected) / first girth-8 hypohamiltonian graph; n(3,8,1) exact | mixed | MEDIUM | (a) may be very hard; quick part is low value |
| 4 | G-UNIQHAM | uniquely Hamiltonian graphs with degrees {4,5} or {4,6}; planar min-degree-3 case (>= 25) | mixed | MEDIUM | gadget design (conceptual) |
| 5 | G-CHI-GIRTH | n_7(4) in [30,171], n_5(5) in [29,80], n_4(6) in [32,40] | construction | MEDIUM | active competition (Aug 2026); costly UNSAT checks |
| 6 | G-PERMSNARK-6MOD8 | permutation snark of order 6 (mod 8), must have >= 54 vertices | mixed | MEDIUM-LOW | experts just pushed the range; may not exist |
| 7 | G-P1F-K64 | perfect 1-factorisation of K_64 | construction | MEDIUM-LOW | unknown depth of failed prior searches |
| 8 | G-FOLKMAN-G127 | decide G127 -> (3,3)^e (F_e(3,3;4) <= 127?) | theorem (SAT) | LOW-MEDIUM | known extremely hard instance |

Recommendation to the portfolio step: G-PLANAR-HYPOHAM and G-SNARK-G7 are the best fits to Prompt2 section 22 in this
area (old/loose bounds, exact cheap verifiers, no sign of 2025–2026 swarm activity). G-NONHAM-G8's n(3,8,1) sub-question
is a cheap pipeline test. All open-status statements above are "no resolution found by the listed searches as of
2026-09-26", never claims of novelty (NOVELTY_REQUIRES_EXPERT_REVIEW for anything produced later).
