# VENUE FIT — PS-A02 (Chen–Whitt extremal orderings for higher moments of GI/GI/1 waiting times)

**Date:** 2026-09-27. Sources are journal and publisher pages found by WebSearch on this date (summary or snippet
level). Re-check before submission. No acceptance rates or editorial preferences are asserted.

**Contribution type:** a counterexample paper. It gives exact and interval-certified counterexamples to all six
conjectured orderings, a first-order (LP) method for testing extremality for any k, a rigorous steady-state
computation for lattice queues, and a reproduction of the 2022 paper's numbers. Planned length about 12–18 pages.

| venue | scope (source) | fit | format / reproducibility | AI policy (publisher level) | likely reviewer objections |
|---|---|---|---|---|---|
| **Queueing Systems (QUESTA)** (Springer) | Queueing theory with probability as the main analytic tool (link.springer.com/journal/11134/aims-and-scope) | **Highest topical fit.** It published the original theorems (2021), the transient paper (2022) and the correction (2022) | Springer submission guidelines (not read in detail) | Springer Nature: LLMs do not satisfy authorship criteria. AI use that generates content must be documented in the Methods section; AI-assisted copy editing is exempt (Springer Nature policy summaries) | "Counterexamples only; what survives?" Referees are likely to include the original authors' circle; the tone must be scholarly and factual |
| **Operations Research Letters** (Elsevier) | Short articles on all aspects of OR (ScienceDirect guide for authors) | Good for a compact note: Table 1 + Table 2 + method, with an online appendix | At most 8 journal pages; proofs and material can go to an online appendix | Elsevier: declaration above the references; AI cannot be an author | Would need the method compressed; steady-state details to the appendix |
| **Probability in the Engineering and Informational Sciences** (Cambridge) | Stochastic modelling with emphasis on queueing and reliability (cambridge.org/core/journals/probability-in-the-engineering-and-informational-sciences) | Good fit: applied probability and queueing | Cambridge author instructions (the page returned a consent interstitial; not read) | Cambridge AI policy not retrieved: **must be checked** | "Computational"; referees may ask for an analytic explanation of the n = 2 mechanism |
| **Stochastic Models** (Taylor & Francis) | Stochastic models incl. queueing (UNVERIFIED_FROM_MEMORY: scope not re-read on this date) | Plausible fit for the computational method (Wiener–Hopf with interval arithmetic) | T&F; reproducibility material via supplementary files | T&F: AI not an author; disclosure with tool name/version in Methods or Acknowledgements | "Method is standard"; must stress the certification aspect |
| **Preprint: arXiv** (math.PR; cross-list math.OC) | – | Timestamp and early visibility; **not peer review** | Code and certificates DOI | Authors take full responsibility; unchecked LLM content can lead to a one-year ban | – |

## Recommendation (for the human researcher)

1. Before anything else, read Chen's 2022 dissertation and the 2021a theorems.
2. Consider informing the original authors of the counterexamples. Contact requires the human researcher's explicit
   authorisation (prompt §23).
3. Submit to **Queueing Systems**, the venue of the original theorems and the correction. Post an arXiv preprint in
   parallel.

## Weaknesses to address

* The unread hypotheses of 2021a (see the expert-review packet).
* Relative sizes of the violations are small (10^−6 to 4 × 10^−2). State this clearly; it does not affect validity.
* Explain why n = 1 holds and n ≥ 2 fails: multilinearity versus the linear Tchebycheff structure.
* AI-assisted provenance: precise disclosure; human verification of the method's derivations (the Wiener–Hopf formula
  and the gradient formula).
