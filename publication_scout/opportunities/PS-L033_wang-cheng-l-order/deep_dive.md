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
| theses / dissertations | no | — | not searched (Kean/Columbia theses unlikely) |
| code and data repositories | no | — | none expected |
| author pages / errata | partly | Kean Digital Commons records 843/928/1742/1932/1401 (abstracts); columbia.edu/~bc2159 listing is 403 | no erratum, no follow-up on the l-order |
| negative results that could rule out the idea | yes | the source's own simulations (n <= 10) | lowers the prior for a counterexample at n <= 10 |
| source that poses the question verbatim | yes | p.7 quote above | open as of publication |
| competition | yes | 0 citations; not on any AI-targeted problem list (2026-10-03) | low |
| "assume it is already solved" | partly | Kochar 2022 Springer chapter "Stochastic Comparisons of Order Statistics" seen as GS snippet only (not read); Balakrishnan–Zhao 2013 survey predates the conjecture | residual risk: a 2023–2026 paper in a journal not indexed by GS citations; judged low |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` (no resolution found; residual risk from un-indexed venues).

## 3. Feasibility pilot
See `work/SEARCH_LEDGER.md` for the full list. Summary:
* Exact verifier `verification/verify_lr_pair.py` reproduces DKR (n=2), Zhao–Balakrishnan (n=2), Yan–Da–Zhao (n=2),
  Mao–Hu (n=3) and two n = 5 cases of Theorem 2.1, and rejects five negative controls (11/11 as expected).
* F01: exact infinitesimal reformulation; conjecture(n) iff W = max_{basic v} D_v Phi <= 0 on sorted x.
* A1 adversarial search (Nelder–Mead on a scale-free ratio Omega, about 150 s per (n, seed), n = 2..10): RESULTS_A1.
* A2/A1b: RESULTS_A2.

## 4. Scores (0–5, each with one evidence sentence)
SCORES

## 5. Decision
DECISION
