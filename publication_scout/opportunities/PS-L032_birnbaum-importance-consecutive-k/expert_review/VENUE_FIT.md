# VENUE FIT — PS-A01 (conjecture (2.34) on Birnbaum-importance patterns)

**Date:** 2026-09-27. Sources are journal and publisher pages found by WebSearch on this date, read at snippet or
summary level unless noted. Before submission, re-read each venue's current author guide; policies change. No
acceptance rates or editorial preferences are asserted.

**Contribution type:** a short theory note. It disproves a published conjecture for every k ≥ 3, proves it for k = 2,
and adds exact certificates and an exact-arithmetic negative result for the other conjectures of the list. It is about
10–14 pages in a single-column preprint format.

| venue | scope (source) | fit | format / reproducibility | AI policy (publisher level) | likely reviewer objections |
|---|---|---|---|---|---|
| **IISE Transactions** (Taylor & Francis), Quality & Reliability focus issue | Flagship IE journal with focus issues including Quality and Reliability (tandfonline.com/journals/uiie21). The BI-pattern paper being corrected (Zhu, Yao & Kuo 2012) appeared in its predecessor, *IIE Transactions* | **High topical fit.** It corrects a pattern published in this journal's line | Online via ScholarOne; a **Reproducibility Report is required for new submissions after 15 July 2021** (search summary of the journal page). Our certificates and verifiers suit this well | T&F: AI tools cannot be authors. Disclosure with tool name and version, how and why it was used, in Methods or Acknowledgements; authors remain accountable (taylorandfrancis.com/our-policies/ai-policy/; authorservices.taylorandfrancis.com) | "Negligible practical impact on CAP heuristics." Possibly treated as a technical note, and may be judged too mathematical for an IE flagship |
| **IEEE Transactions on Reliability** | Refereed journal for reliability and allied disciplines (rs.ieee.org); importance measures fall within reliability theory | Good field fit | 15-page limit, IEEE double-column (search summary) | IEEE: AI-generated content must be disclosed in the acknowledgements, naming the system and the sections. Some IEEE guidance pages (conference-level) state that LLM-generated text is prohibited unless it is experimental content. **Verify the journal's own rule before submission**, since it may require the human authors to write all prose themselves | Same practical-impact objection; the theory may seem remote from engineering practice |
| **Operations Research Letters** (Elsevier) | Rapid publication of short articles on all aspects of OR; methodological papers welcome (ScienceDirect guide for authors) | **Good fit for a concise note** (theorem + certificates) | At most **8 journal pages**; proofs can go to an online appendix | Elsevier: declaration of generative-AI use above the references; AI cannot be an author (elsevier.com generative-AI policy) | "Too specialised for general OR"; reliability readers may not see ORL |
| **Naval Research Logistics** (Wiley) | OR, analytics and applied probability, with reliability explicitly listed among the areas (Wiley NRL author pages) | Moderate: NRL emphasises major methodological advances | Wiley author guidelines (not read in detail) | Wiley: disclosure in Methods (or Acknowledgements); AI tools cannot be authors (Wiley AI guidelines) | "Incremental"; a note-length contribution may be below NRL's bar |
| **Discrete Applied Mathematics** (Elsevier) | Algorithmic and applicable discrete mathematics; accepts short notes (ScienceDirect journal page; Wikipedia) | Good fit for the combinatorial core: products of k-bonacci numbers and the Binet-error sign theorem | Elsevier format; short notes accepted | Elsevier policy as above | "The reliability motivation is peripheral"; referees may want the general-p (uniform) statements |
| **Preprint: arXiv** (math.CO primary; cross-list math.PR) | Open preprint server | Timestamp and early expert visibility. **Not peer review**; must be labelled as a preprint | Include the code and certificates DOI | arXiv: every author takes full responsibility for all content however generated. Unchecked LLM content (e.g. hallucinated references) can lead to a one-year ban (Research Information and MIT SMR ME news items) | – |

## Recommendation (for the human researcher to decide)

1. Post an arXiv preprint after a human has checked the proofs and read Chang–Chen–Hwang (2002) and Zhu–Yao–Kuo (2012).
2. Submit to **IISE Transactions** as a technical note (direct lineage, and a reproducibility report is expected there),
   or to **Operations Research Letters** if a short format is preferred.
3. If the reliability venues judge the impact too low, submit the mathematical core to **Discrete Applied
   Mathematics**.

## Weaknesses any venue will probe (address in the manuscript)

* Practical relevance: the violations are below 10^{−13} relative. Frame the contribution as correcting the theory of
  BI patterns and explaining why numerical evidence misled, not as CAP impact.
* Whether the authors intended (2.34) for all t ≥ 2 and all n. This requires reading the 2002 paper and the IIE 2012
  version.
* An asymptotic theorem without an explicit n_0(k, t). Mitigated by exact certificates for k ≤ 40 and the observed
  n ≈ 2k(k − 1).
* AI-assisted provenance: the disclosure must be precise, and a human must check every proof step
  (`EXPERT_REVIEW/PS-A01_EXPERT_REVIEW_PACKET.md`).
