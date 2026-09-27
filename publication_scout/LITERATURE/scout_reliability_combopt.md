# Scout S3 — Reliability Engineering and Combinatorial-Optimization Structure (Tier A, IE/OR)

Scout run date: 2026-09-27. Scope: (a) reliability/maintenance structure, (b) IP/combinatorial-optimization structure with exact certificates, (c) OR benchmark libraries with open instances, (d) algorithmic game theory tied to OR network design.

Excluded by instruction: all-terminal uniformly-most-reliable graph existence (Boesch/Gross–Saccoman), cutting-stock MIRUP, online bin stretching, and repo topics (covering systems, graph labelling, Diophantine tuples, Gog–Magog, Earth–Moon, BPSW, Hadwiger–Nelson).

Inspection levels: `full_text` (opened and read the relevant part), `abstract` (opened abstract page), `metadata` (bibliographic page only), `snippet` (search-result snippet only). `UNVERIFIED_FROM_MEMORY` marks recollections not confirmed by a source opened in this run; those are never counted as sources.

Machine-readable companion: `scout_reliability_combopt.jsonl` (one JSON object per lead).

---

## Leads

### S3-01 — Steiner tree bidirected cut relaxation (BCR): beat the 6/5 integrality-gap lower bound or certify Bernardelli et al.'s small-n conjecture

- **Field / subfield:** Integer programming / combinatorial optimization structure / Integrality gaps of LP relaxations (Steiner tree, BCR) (tier A)
- **Status:** `LEAD`; confidence open: **high**; promise: **3/5**
- **Question / gap:** Is the integrality gap of BCR for (metric) Steiner tree strictly larger than 6/5? Equivalently, is Conjecture 1 of Bernardelli–Vercesi–Gualandi–Mastrolilli–Gambardella ('alpha_{n,t} = 6/5 for all n >= 6 and 2 < t < n') false for some small n, or can it be certified exactly for n = 6 (and 7)?
- **Strongest known result:** Lower bound 6/5 (Vicari 2020, asymptotic; also attained by small instances found heuristically by Bernardelli et al. for n = 6..9). Upper bound 1.898 in general and 12/7 for MST-optimal instances (Paschmanns–Traub, Feb 2026). Quasi-bipartite: worst known example 8/7 (search snippet).
- **Why maybe unresolved:** The lower-bound side has moved only from 36/31 (2013) to 6/5 (2020); the 2024–2026 computational attempt used heuristics (no exhaustive certification for n >= 6), so both 'no gap above 6/5 for n = 6' and 'a gap above 6/5 exists at some n <= 12' are open.
- **Minimal publishable improvement:** (i) Any explicit instance with exact rational BCR value and exact Steiner optimum whose ratio exceeds 6/5 (new best lower bound; strong venue such as IPCO/Math Prog). (ii) Weaker unit: an exact, certified determination of alpha_{6,t} (proving or refuting Conjecture 1 at n = 6) via a symmetry-reduced MILP/bilevel formulation of the 'gap problem', with exact rational re-verification.
- **Public data / benchmarks:** No data needed; instances are generated. Bernardelli et al. describe their CM model and heuristics (OTC, PHI); SteinLib not required.
- **Independent verification:** Yes: a candidate instance is a small metric; verification = exact rational LP solve of BCR (dual certificate) + brute-force Steiner optimum over all Steiner-vertex subsets.
- **Tools:** Python, exact LP (SoPlex exact / QSopt_ex or rational re-solve with sympy/python-flint), HiGHS/SCIP for search, nauty for symmetry; **compute:** Hours for n <= 8 checks; days for systematic search at n = 9..12; exhaustive certification at n = 6 is the risky part (the competitor calls it intractable by plain vertex enumeration).
- **Saturation:** Moderate: few papers on the lower-bound side; upper-bound side is hot.; **2024–2026 competition:** Medium-high: IDSIA group (Bernardelli, Vercesi, Gualandi, Mastrolilli) updated the arXiv paper through 2026; Traub group active on upper bounds.
- **Likely publication type:** Journal note (ORL / Discrete Optimization / Math Prog Computation) or IPCO if the 6/5 barrier falls.
- **Reasons to reject quickly:** If 6/5 is the true small-n optimum the likely outcome is a null computational confirmation; the competing group already ran the obvious heuristics to n = 10.
- **Sources:**
  - A. M. Bernardelli, E. Vercesi, S. Gualandi, M. Mastrolilli, L. M. Gambardella (2024). *Lower bounds for the integrality gap of the bi-directed cut formulation of the Steiner Tree Problem*. arXiv math.OC (v1 May 2024; latest version reported by the arXiv HTML page as v4, 2026). https://arxiv.org/abs/2405.13773 [arXiv:2405.13773] — accessed 2026-09-27, inspection `full_text`, peer reviewed: unknown. Relevance: Direct competitor on the lower-bound side; heuristic vertex search for n <= 10 finds 6/5 as the best gap; states two conjectures; says exhaustive enumeration is intractable for n >= 6.
  - R. Vicari (2020). *Simplex based Steiner tree instances yield large integrality gaps for the bidirected cut relaxation*. arXiv cs.DS. https://arxiv.org/abs/2002.07912 [arXiv:2002.07912] — accessed 2026-09-27, inspection `abstract`, peer reviewed: unknown. Relevance: Source of the asymptotic 6/5 lower bound (gap between BCR and BCR+ / hypergraphic).
  - P. Paschmanns, V. Traub (2026). *The Bidirected Cut Relaxation for Steiner Tree: Better Integrality Gap Bounds and the Limits of Moat Growing*. arXiv (Feb 2026). https://arxiv.org/abs/2602.19879 [arXiv:2602.19879] — accessed 2026-09-27, inspection `full_text`, peer reviewed: unknown. Relevance: Current upper bound 1.898 (12/7 for MST-optimal instances); states the best known lower bound is 6/5 (Vicari).
  - J. Byrka, F. Grandoni, V. Traub (2024). *The Bidirected Cut Relaxation for Steiner Tree Has Integrality Gap Smaller than 2*. FOCS 2024; SIAM J. Computing. https://doi.org/10.1137/24M1717725 [10.1137/24M1717725] — accessed 2026-09-27, inspection `snippet`, peer reviewed: True. Relevance: First upper bound below 2 (1.9988).
- **Verbatim quotes:**
  - Bernardelli et al. (arXiv:2405.13773, HTML): Conjecture 1: "α_{n,t} = 6/5 for all n ≥ 6 and 2 < t < n"; Conjecture 2: "α^{CM}_{n,t} = 6/5 for all n ≥ 6 and 2 < t < n"
  - Bernardelli et al. abstract: "several vertices for graphs with a number of nodes <=10, which realize the best-known lower bounds on the integrality gap for the CM and the BCR formulations"
  - Paschmanns–Traub (arXiv:2602.19879): "the best known lower bound on the integrality gap of BCR is 6/5"
  - Paschmanns–Traub abstract: "We prove that the integrality gap of BCR is at most 1.898, improving significantly on the previous bound of 1.9988. For the important special case where a terminal minimum spanning tree is an optimal Steiner tree, we show that the integrality gap is at most 12/7"
  - Vicari abstract (as returned by WebFetch): "the integrality gaps tend at least to 6/5 = 1.2"
- **Notes:** The WebFetch summary of Bernardelli et al. says n = 4, 5 were enumerated completely and n = 6..9 were searched heuristically with best gap 6/5; this per-n table is a tool paraphrase, not a verbatim quote, and must be re-read before use. The same group earlier did the analogous 'gap problem' for TSP (see S3-02).

---

