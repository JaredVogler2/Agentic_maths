# Scout report S2: Stochastic and Manufacturing Systems (Tier A, IE/OR)

**Scout:** literature-scout subagent, publication-scout program (Agentic_maths `publication_scout/`).
**Date:** 2026-09-27. **Machine-readable twin:** `scout_stochastic_manufacturing.jsonl` (one JSON object per lead).
**Scope:** queueing theory and control, staffing approximations (Erlang B/C/A), flow lines, production control,
flexible/cross-trained servers, bucket brigades, inventory theory with exact computation, MDP structural results,
simulation methodology (warm-up rules, batch means), supply-chain resilience with exact analysis.
**Excluded by instruction (orchestrator covers):** slow-server threshold conjecture (Lin-Kumar and successors); bowl
phenomenon / buffer and workload allocation in exponential tandem lines (Hillier-Boling, Hillier-So); long-chain process
flexibility (Jordan-Graves, Simchi-Levi-Wei, Desir et al.). Also excluded: topics already in our repositories.

**Rules followed.** Only sources actually opened (WebFetch) or seen in search results are cited, each with an
inspection level (`full_text`, `abstract`, `metadata`, `snippet`). Anything recalled but not re-read is marked
`UNVERIFIED_FROM_MEMORY` and is not counted as a source. Status labels are `LEAD` or `OPENNESS_UNCONFIRMED`; openness
is never assumed from an old paper. The words SOLVED, NEW, FIRST, OPTIMAL, BEST, RECORD are not used as claims.

---

## Leads

### S2-01 — Extremal GI/GI/1 waiting-time moments given two moments: Chen-Whitt Theorems 1-3 withdrawn to conjectures (2022 correction)

- **Subfield:** Queueing theory: extremal queues / tight bounds given partial information | **Status:** `LEAD` | **Confidence open:** high | **Promise (1-5):** 4
- **Question.** For the GI/GI/1 queue with interarrival cdf F and service cdf G of bounded support and fixed first two moments, do the order relations E[W_n(F_u,G)^k] <= E[W_n(F,G)^k] <= E[W_n(F_0,G)^k] for all G, E[W_n(F,G_0)^k] <= E[W_n(F,G)^k] <= E[W_n(F,G_u)^k] for all F, and the joint version, hold for all 1 <= n <= infinity and k >= 2 (F_0/G_0 = two-point with mass at 0, F_u/G_u = two-point with mass at the upper support limit)? These were Theorems 1-3 of Chen and Whitt (2021, QUESTA 97); the 2022 correction states they 'become conjectures remaining to be proved or disproved'. Secondary, older question: is the tight upper bound of the steady-state MEAN wait (k=1) attained asymptotically by (F_0, G_u) (Daley-Kreinin-Trengove 1992 conjecture)?
- **Strongest known result.** Orderings (1) hold for k>=2 only as conjectures (proofs withdrawn 2022). For k=1 (mean), counterexamples exist to the one-sided lines for n<=infinity and to the joint line for finite n (Chen-Whitt 2021b, via two-point distributions; also Whitt 1984, Wolff-Wang 2003). The first line for n=infinity is proved when G is completely monotone (Chen-Whitt 2021a, Theorem 2 - status after correction should be re-checked). Steady-state mean joint conjecture unresolved.
- **Why maybe unresolved.** The correction (April 2022) explicitly says Theorems 1-3 remain to be proved or disproved; the only later related work found is by the same authors (cumulant version) and a 2025 ordering paper that does not address queues. Very few groups work on it.
- **Minimal publishable improvement.** (a) An explicit counterexample to one of the withdrawn Theorems 1-3 for some finite n and k>=2, certified in exact rational arithmetic (W_n for finite-support rational distributions is a finite discrete distribution computable exactly via the Lindley recursion); or (b) a proof for a restricted class (e.g., n=1,2 or k=2 for all n) plus a computer-assisted verification on a grid. Either is a QUESTA/OR Letters note.
- **Verification.** Yes: E[W_n^k] for rational two- and three-point distributions is an exact rational number; any counterexample is checkable by a few lines of exact code. Steady-state (n=infinity) claims need interval arithmetic or lattice Wiener-Hopf computation. **Tools:** Python fractions/sympy or python-flint; optional mpmath/arb interval arithmetic for n=infinity; nonlinear search (Nelder-Mead / Frank-Wolfe as in Chen-Whitt) over support points. **Compute:** Minutes to hours on 4 CPUs for n up to ~50 with exact arithmetic (support size grows polynomially on a lattice); search over parameter grids is embarrassingly parallel.
- **Data/benchmarks.** None needed; Chen-Whitt papers give numerical examples (e.g., H2/E2 service, parameter grids) to reproduce.
- **Saturation / competition 2024-2026.** Low-moderate (a handful of papers, essentially one group since 2018). / Low: no 2023-2026 resolution found in the citation graph.
- **Likely publication type.** Short note / counterexample paper (Queueing Systems, OR Letters, Stochastic Models, J. Appl. Probab.).
- **Reasons to reject quickly.** The orderings may well be true (Chen-Whitt had extensive numerical support), in which case only a proof is publishable and that may be hard; the 2021b working paper with Conjectures 1-2 was not opened (statement unknown).
- **Sources:**
  - Yan Chen, Ward Whitt (2022). *Correction to: Extremal GI/GI/1 queues given two moments: exploiting Tchebycheff systems*. Queueing Systems (QUESTA). 10.1007/s11134-022-09797-0 <https://link.springer.com/article/10.1007/s11134-022-09797-0> — accessed 2026-09-27; inspection: `full_text`; peer reviewed: True. Relevance: Primary source: withdraws proofs of Theorems 1-3 (errors in Lemma 5 and Theorem 5) and declares them conjectures.
  - Yan Chen, Ward Whitt (2021). *Extremal GI/GI/1 queues given two moments: exploiting Tchebycheff systems*. Queueing Systems 97. 10.1007/s11134-020-09675-7 <https://link.springer.com/article/10.1007/s11134-020-09675-7> — accessed 2026-09-27; inspection: `metadata`; peer reviewed: True. Relevance: Original paper whose Theorems 1-3 (orderings (1) for k>=2) are now conjectures; statement of (1) reproduced verbatim in Chen-Whitt 2022 (next source).
  - Yan Chen, Ward Whitt (2022). *Applying optimization theory to study extremal GI/GI/1 transient mean waiting times (preprint version dated April 4, 2021)*. Queueing Systems (published 2022); author PDF. 10.1007/s11134-021-09725-8 <http://www.columbia.edu/~ww2040/Extremal_Opt_040421sub.pdf> — accessed 2026-09-27; inspection: `full_text`; peer reviewed: True. Relevance: States the orderings (1), the unresolved mean conjecture, known counterexamples for k=1, and the open Conjectures 1-2 of Chen-Whitt (2021b).
  - Yan Chen, Ward Whitt (2020). *Algorithms for the upper bound mean waiting time in the GI/GI/1 queue*. Queueing Systems 94. 10.1007/s11134-020-09649-9 <https://link.springer.com/article/10.1007/s11134-020-09649-9> — accessed 2026-09-27; inspection: `snippet`; peer reviewed: True. Relevance: Algorithms for the conjectured tight mean bound; Theorem 3.2 gives an explicit upper bound to the conjectured bound (useful as a certificate threshold).
  - Semantic Scholar citation graph (API) (2026). *Citations of 10.1007/s11134-020-09675-7, 10.1007/s11134-020-09649-9, 10.1007/s11134-021-09725-8*. api.semanticscholar.org. n/a <https://api.semanticscholar.org/graph/v1/paper/DOI:10.1007/s11134-020-09675-7> — accessed 2026-09-27; inspection: `metadata`; peer reviewed: unknown. Relevance: Follow-up check: no 2023-2026 paper resolving Theorems 1-3 or the mean conjecture found; Paleś-Szostok 2025 (arXiv 2503.21678, checked, abstract) is pure stochastic-ordering theory and does not mention queues.
- **Verbatim quotes:**
  > "The error in Lemma 5 invalidates the proofs of Theorems 1 and 3. The error in Theorem 5 invalidates the proof of Theorem 2. Thus, Theorems 1–3 become conjectures remaining to be proved or disproved." (Chen & Whitt 2022 correction, as returned by WebFetch)

  > "A long-standing open problem is to determine the tight upper bound of the steady-state mean waiting time and the distributions that attain it, exactly or asymptotically; see Daley et al. (1992), especially §10, Wolff and Wang (2003) and references therein." (Chen & Whitt, Extremal_Opt preprint, p.1)

  > "A convenient formula is also developed in Theorem 3.2 of Chen and Whitt (2020a) for an upper bound to the conjectured tight upper bound, which provides a good approximation overall, but the main conjecture remains unresolved." (same, p.2)

  > "Unfortunately, this nice story in (1) breaks down for k = 1, i.e., for the transient and steady-state mean. Counterexamples to the first two lines of (1) for n ≤ ∞ and the final line for n < ∞ were constructed by considering the special case of two point distributions in Chen and Whitt (2021b)" (same, p.2)

  > "There is much yet to be done; e.g., to verify or refute Conjectures 1 and 2 of Chen and Whitt (2021b)." (same, conclusion)


