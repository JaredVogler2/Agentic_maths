# PS-L025 venue fit (brief §14)

Date: 2026-10-03 (run `claude/jolly-faraday-ajtslt`). Pages were fetched with WebFetch/curl through the session proxy.
Several publisher sites returned **HTTP 403** to the agent; where that happened, what is recorded below comes from search
snippets or a publisher-level page and is marked as such. **No acceptance rates or editorial preferences are given**
(none were looked up, and none may be invented). Everything here was compiled by an AI agent; the owner must re-check
each policy on the venue's own page at submission time.

Contribution to place: a short, fully proved theorem (about 8–15 pages with proofs) in piecewise-affine dynamics,
answering part of an open question from an arXiv math.DS preprint about an operations-management model; symbolic
computations are short and hand-checkable; code is small and exact.

## Access log

| page | result |
|---|---|
| sciencedirect.com ORL aims-and-scope; sciencedirect.com ORL journal page | **403 blocked** (WebFetch and curl) |
| elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals | fetched |
| siam.org SIADS page; epubs.siam.org/journal/sjaday; siam.org information-for-authors | **403 blocked** |
| aimsciences.org/dcds-b | fetched (scope; no AI statement on that page) |
| aimsciences.org/index/AuthorInformation | 404 |
| publishingsupport.iopscience.iop.org: Nonlinearity "about" page; ethical policy for journals | fetched |
| tandfonline.com IISE Transactions aims & scope; journal page | **403 blocked** |
| taylorandfrancis.com/our-policies/ai-policy | fetched |
| pubsonline.informs.org Operations Research editorial statement / journal page | **403 blocked** |
| info.arxiv.org moderation and endorsement help pages | fetched |

## 1. Operations Research Letters (Elsevier) — strong fit for a short OR-dynamics note

* **Scope** (official page blocked; from search snippets reproducing the journal's text): "rapid review and fast
  publication of short articles on all aspects of operations research and analytics"; limit of **eight journal pages**,
  with the option to put proofs and additional material in an online appendix; "pure methodological papers and applied
  papers with firm methodological grounding". To re-check on the journal's own page.
* **Precedent:** the two-worker blocking/instantaneous-walk-back classification [S4] appeared in ORL (2009).
* **Computer-assisted work / code:** not found (page blocked).
* **AI policy (Elsevier, fetched):** AI tools may not be authors ("Authorship implies responsibilities and tasks that
  can only be attributed to and performed by humans"); a separate declaration is required for AI use in manuscript
  preparation, placed "at the end of your manuscript, immediately before the references"; AI used in the research
  process (analysis, design, code) "should be described in detail in the Methods section".
* **Fit:** good in length and audience (the model's home community). **Weaknesses reviewers would raise:** one ordering
  class of four workers only; no measure or throughput consequence; typical outcome (standard cycle) already folklore [S11]; the
  8-page limit forces most of the proof into an appendix; an AI-produced proof needs a human author who vouches for it.

## 2. Operations Research (INFORMS) — strong field journal; probably too narrow

* **Scope / policy:** pages **403 blocked**. A search found only INFORMS' generative-AI policy for *reviewers* (2023,
  connect.informs.org); the author-side policy was not read.
* **Precedent:** [S2] and [S3] appeared there. **Fit:** the original bucket-brigade venue, but a partial n = 4 dynamics
  result without managerial consequences is likely too narrow. Listed for completeness; not recommended as first choice.

## 3. IISE Transactions (Taylor & Francis; focus issue "Operations Engineering & Analytics") — applied venue

* **Scope** (journal pages blocked; from search snippets): flagship IISE journal, papers "with a strong methodological
  focus motivated by real problems that impact engineering practice and research"; four focus issues incl. Design and
  Manufacturing and Operations Engineering & Analytics.
* **AI policy (Taylor & Francis, fetched):** "Generative AI tools must not be listed as an author"; authors must state
  "the full name of the tool used (with version number), how it was used and the reason for use"; AI must not be used
  to "generate text or code without thorough revision".
* **Fit:** weak unless the note is extended with practical content (e.g. throughput of each exceptional orbit, design
  advice on worker sequencing). **Weaknesses:** little engineering consequence as it stands.

## 4. A dynamical-systems journal — Nonlinearity (IOP), DCDS-B (AIMS), or SIAM J. Applied Dynamical Systems

* **Nonlinearity (fetched):** for "mathematicians and physicists interested in research on nonlinear phenomena"; research
  papers judged on "a significant contribution to the general mathematical or physical understanding of nonlinear
  systems". **IOP AI policy (fetched):** authors are "fully responsible for all material"; material AI contributions to
  research or manuscript must be disclosed "in a separate AI disclosure statement as part of the Acknowledgement
  section"; AI may not be used to generate reference lists. **Fit:** the significance bar ("general understanding")
  is probably too high for a four-worker case.
* **DCDS-B (fetched):** "interactions between mathematical modeling, analysis and scientific computations"; "bridge
  mathematics and sciences", incl. engineering. No AI statement on the fetched page; the AIMS author-information page
  returned 404, so the **AI policy is unknown** (note: "AIMS Press" is a different publisher; its policy was seen in
  search results but does not apply). **Fit:** good thematically (model + rigorous dynamics + exact computation).
* **SIADS (SIAM):** pages **403 blocked**; scope not read. SIAM's AI policy was seen only in a third-party summary
  (policycheck.tools.biorender.com: disclosure in Acknowledgements; AI not an author; editor discretion). This is
  **secondary and unverified**; check on siam.org. **Fit:** plausible for applied dynamics, but SIADS papers are
  typically longer and broader; would likely want n ≥ 5 or more orderings.
* **Weaknesses for all dynamics venues:** narrow (n = 4, one ordering), no measure statement; dynamics referees may see
  the method (monotone invariant + expanding return maps) as standard.

## 5. Conference / workshop

The agent did not check any conference call. Candidates to check: a SIAM dynamical-systems conference, an INFORMS
Annual Meeting session on manufacturing/OR dynamics, or an IFAC manufacturing-modelling meeting (IFAC is where
Bratcu and coauthors published bucket-brigade dynamics in 2001-2002, per the re-audit). Talks there are a public disclosure. **Not checked.**

## 6. Preprint route: arXiv (math.DS, cross-list math.OC) — public disclosure

* [S1] is in math.DS, so this is the natural category.
* **arXiv policy (fetched):** significant use of generative AI must be reported as part of methodology; "authors each
  individually take full responsibility for all its contents, irrespective of how the contents were generated"; AI
  may not be listed as an author.
* **Endorsement (fetched):** first-time submitters need endorsement (institutional e-mail route or an endorser in the
  category).
* **Consequences:** posting is a **public disclosure** and establishes a public date (useful given the risk that the
  ADLM group does n = 4 next), but it also exposes an AI-produced, human-unreviewed proof. Recommended only after the
  expert reading and the owner's authorship decision.

## Recommendation (for the owner to decide)

1. Expert reading first (packet §10–§12).
2. Then, if the expert finds no gap: arXiv math.DS preprint and submission to **Operations Research Letters** (shortest
   path, home community) or **DCDS-B** (if a longer version with full proofs in the main text is preferred).
3. Extending the result (measure statement, more orderings, n = 5) would open SIADS-type venues.
