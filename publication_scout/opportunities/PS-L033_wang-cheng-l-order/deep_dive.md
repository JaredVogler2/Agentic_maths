# PS-L033 deep dive — Wang–Cheng l-order conjecture (2026-10-03)

## 1. Frozen statement
Source: J. Wang, B. Cheng, "Likelihood ratio ordering for parallel systems with exponential components", Comm. Statist.
Theory Methods 51(19):6741–6759 (online 2021-01-06), doi:10.1080/03610926.2020.1866205; full text read from the
co-author's posting http://www.columbia.edu/~bc2159/LR5.pdf (published layout, 19 pp.).

* Setting (p.1): X_i ~ Exp(lam_i) independent, T(lam_1..lam_n) = max X_i; "By symmetry, in the sequel, we assume
  lam_1 <= ... <= lam_n"; same for mu.
* Definition (p.2, quoted): "A vector v = (v1, v2, ..., vn) with v1 = 1 is called a basic l-vector if there exists an
  integer p, 1 <= p <= n, such that, for i <= p, vi is 1 or 0 while for i > p, vi is -1 or 0, and the number of 1's is
  no less than that of -1's. For instance, (1, 0, 1, 0, -1) and (1, 1, 1, -1, -1) are basic l-vectors, but
  (1, -1, 0, -1) and (1, 1, -1, -1, -1) are not. [...] A vector is called an l-vector if it is a positive linear
  combination of basic l-vectors [a_i >= 0]. For two vectors a and b, we say a is l-larger than b, denoted a >=_l b,
  if b - a is an l-vector." (Minus signs were lost by pdftotext; page 2 was rendered and read visually.)
* lr order (p.3 and Wang–Cheng 2017 SPL p.81): X >=_lr Y iff f_X(t)/f_Y(t) is increasing in t.
* Conjecture (eq. (2), p.3): (lam_1..lam_n) >=_l (mu_1..mu_n) => T(lam) >=_lr T(mu).
* Known: n = 2 consolidates Dykstra–Kochar–Rojo 1997, Zhao–Balakrishnan 2011, Yan–Da–Zhao 2013 (p.2); Theorem 2.1:
  n <= 5. p.3: "Our computer simulations show that the conjecture should hold for n <= 10. But a proof for general n
  is not currently available." p.7: "The conjecture for general n components remains open, although computer
  simulations seem to confirm its validity."
* Ambiguities: none material. "Positive linear combination" is defined with a_i >= 0 (so the zero vector is an
  l-vector, giving the trivial lam = mu case). The l-order is only defined for ascending vectors; the conjecture
  therefore quantifies over sorted pairs only.
* What counts: a counterexample = sorted rational lam, mu with mu - lam in the cone and f_lam/f_mu not
  nondecreasing, certified exactly; partial result = proof for n = 6 (or more), or a certified verification region.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | DKR 1997 / Boland–El-Neweihi–Proschan 1994 as cited in the source (not re-read: UNVERIFIED_FROM_MEMORY beyond the source's description) | n = 2 majorization => lr; general-n majorization fails |
| strongest current work | yes | the source, full text (2026-10-03) | n <= 5 proof; simulations n <= 10 (method and ranges not described) |
| papers citing the strongest work | yes | Google Scholar (no "Cited by" link, 6 versions), OpenAlex W3120746757 cited_by_count 0, Crossref is-referenced-by 0 (2026-10-03) | none |
| exact equations / distinctive numbers searched | yes | GS: "basic l-vector", "l-larger" hazard rate vector parallel system (2026-10-03) | only the source |
| equivalent formulations / older terminology | partly | "d-larger order" (Wang & Zhao 2016, Math. Methods Statist. 25:145–150, abstract via Kean repository) is a different sufficient order for general n; "reciprocal majorization", "p-larger", "weak majorization" orders (SPL 2017 full text) | no statement equivalent to the l-order conjecture |
| recent preprints (last 24 months) | yes | WebSearch (extended) for l-order / lr / parallel / exponential / counterexample / 2023–2025; GS with as_ylo=2021 | nothing on this conjecture; arXiv:2506.05773 (LFR extremes) read: does not cite it |
| theses / dissertations | partly | WebSearch "l-order" / Wang Cheng / parallel lr (2026-10-03, continuation) returned no thesis; ProQuest not accessible | none found; not exhaustive |
| code and data repositories | yes (cursory) | arXiv API queries (abs: "likelihood ratio" AND "parallel system"; "largest order statistic" AND "likelihood ratio"; "hazard rate vector"), 2026-10-03: no 2023–2026 hit on this question | none |
| author pages / errata | partly | Kean Digital Commons records 843/928/1742/1932/1401 (abstracts); columbia.edu/~bc2159 listing is 403 | no erratum, no follow-up on the l-order |
| negative results that could rule out the idea | yes | the source's own simulations (n <= 10) | lowers the prior for a counterexample at n <= 10 |
| source that poses the question verbatim | yes | p.7 quote above | open as of publication |
| competition | yes | 0 citations; not on any AI-targeted problem list (2026-10-03) | low |
| "assume it is already solved" | partly | Kochar 2022 Springer chapter "Stochastic Comparisons of Order Statistics" seen as GS snippet only (not read); Balakrishnan–Zhao 2013 survey predates the conjecture | residual risk: a 2023–2026 paper in a journal not indexed by GS citations; judged low |

**Continuation pass (2026-10-03, second agent; recent-resolution check 2023–2026).**
* Google Scholar "cited by" page for cluster 14255455864607260229 fetched directly: "Sorry, we didn't find any articles
  that cite" it (result page, 2026-10-03).
* Crossref is-referenced-by-count = 0 (metadata, re-queried 2026-10-03; index date 2022-09-07, so possibly stale).
  OpenAlex: cited_by_count 0 (re-queried); the cites: filter query hit the shared rate limit (not completed).
  Semantic Scholar: DOI not found.
* WebSearch (extended) `"likelihood ratio" order parallel system exponential components hazard rate vectors "l-order"
  OR "l-larger" conjecture 2024 OR 2025 OR 2026` and `"l-order" hazard rate "parallel systems" likelihood ratio "Wang
  and Cheng (2022)"`, plus a standard search for n >= 6 / proof: only the source, its Kean abstract, older n = 2 papers,
  and unrelated recent work. Nearest recent item: Masoumifard (2025), "Hazard Rate Order Between Parallel Systems With
  Multiple Types of Scaled Components", Appl. Stoch. Models Bus. Ind., doi:10.1002/asmb.70008 (snippet only; Wiley
  page 403): about a restricted p-larger order and hr/lr order for scaled multiple-type components; nothing in the
  snippet concerns the l-order or exponential lr conjecture. UNREAD beyond the snippet (owner action: fetch).
* Source re-downloaded to the scratchpad (not the repository): sha256 56c967de...4bb735 (matches LOG); pages 2–3
  rendered and read visually: the definition and eq. (2) quoted in §1 are confirmed with the minus signs.
* Verdict: no resolution found in 2023–2026 at the levels above. Residual risk: journals not indexed for citations
  (e.g. Chinese-language venues) and the unread Kochar (2022) chapter. Label stays `OPEN_CONFIRMED_AS_OF_20261003`.

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` (no resolution found; residual risk from un-indexed venues).

## 3. Feasibility pilot
See `work/SEARCH_LEDGER.md` for the full list. Summary:
* Exact verifier `verification/verify_lr_pair.py` reproduces DKR (n=2), Zhao–Balakrishnan (n=2), Yan–Da–Zhao (n=2),
  Mao–Hu (n=3) and two n = 5 cases of Theorem 2.1, and rejects five negative controls (11/11 as expected).
* F01: exact infinitesimal reformulation; conjecture(n) iff W = max_{basic v} D_v Phi <= 0 on sorted x.
* A1 adversarial search (Nelder–Mead on a scale-free ratio Omega, about 150 s per (n, seed), n = 2..10): best Omega
  negative for every n (n = 6: -0.0686 ... n = 10: -0.0339), identical across seeds, always at a tie boundary.
* A1-wide (continuation, 2026-10-03; gaps [1e-7, e^8], n = 6, 7, 8, 10 and balanced n = 6, 8): same limits; one float
  positive at n = 10 (Omega = +1.0, cancellation at lam_2 - lam_1 = 3.8e-6, t = 1e-5) disposed of by arb.
* A1b (clustered, n = 3..14) and A2 (375,555 random finite pairs, n = 6..8): only rounding-level positives, all
  disposed of by arb (`verification/arb_certify_candidates.py`, 27 points + 3 pairs x 2 grids, 5/5 controls).
* Outcome: F02 (`OBSERVED_PATTERN`): no counterexample in the searched region. Pre-registered kill criterion 2 is met.
* Total compute: about 95 CPU-minutes for searches plus about 3 minutes of verification, one core. (The earlier
  agent's searches started after the §2 audit was written, so the "novelty before compute" rule was respected.)

## 4. Scores (0–5, each with one evidence sentence)
| # | criterion | score | evidence |
|---|---|---|---|
| 1 | Novelty opportunity | 4 | Posed as open in print (source p.3, p.7) with 0 citing works in GS / Crossref / OpenAlex (2026-10-03). |
| 2 | Significance | 4 | A disproof would score 5 (published conjecture, Wang & Cheng 2022, eq. (2) p.3), but F02 makes that unlikely for n <= 10; the realistic target, the case n = 6, is a substantial special case of the open question (p.7). |
| 3 | Comparative advantage | 2 | The cheap-to-check counterexample route found nothing where the authors also found nothing; what remains is a proof, which needs an idea, or a computer-assisted n = 6 proof over a non-compact 6-dimensional domain with degenerate tie boundaries (F02 caveats). |
| 4 | Verification strength | 3 | Counterexamples would be exactly checkable (integer Wronskian, `verify_lr_pair.py`), but a computer-assisted proof would need delicate asymptotic lemmas that are hard to verify mechanically. |
| 5 | Compute feasibility | 4 | Searches and arb checks run in minutes on one core; an interval B&B for n = 6 is plausibly hours. |
| 6 | Data accessibility | 5 | No data; the source full text is author-posted. |
| 7 | Time to first falsifiable result | 4 | The search gave a falsifiable signal within one work block (negative). |
| 8 | Path to a publishable unit | 2 | Only a proof for n = 6 (thin note, given the authors' own n <= 10 simulations) or a general proof would publish. |
| 9 | Prior-art saturation / competition | 4 | Small community, 0 citations, not on AI-targeted lists. |
| 10 | Venue fit | 3 | Short note in Comm. Statist. Theory Methods / Statist. Probab. Lett. / PEIS if n = 6 were proved. |
| 11 | Reproducibility | 4 | All scripts single-file, seeded, reproduced in this run. |
| 12 | Human-expert dependency | 3 | A proof needs a probabilist's review; the negative search needs none. |

Track-P gates: criterion 3 = 2 < 3, so the lead fails the comparative-advantage gate.

## 5. Decision
**PARK.** The novelty gate is complete at the levels recorded in §2 (open as of 2026-10-03; residual risk from
un-indexed venues and two unread items). The only route where an agent has a clear edge, a certified counterexample,
produced nothing in a documented adversarial search of n = 2..10 (F02), matching the authors' own simulations, and
pre-registered kill criterion 2 is met. The remaining routes (general proof; computer-assisted proof for n = 6, A3)
fail the comparative-advantage gate (criterion 3 = 2) and lead at best to a thin note. Not KILL: the question is
open and the exact verifier and reformulation (F01) are ready if an owner wants A3 or if a citing paper appears.
Reopen triggers: a work citing doi:10.1080/03610926.2020.1866205; an owner request for A3 (kill A3 if the compact core
for n = 6 is not closed within 4 CPU-hours, STATUS kill criterion 4).
