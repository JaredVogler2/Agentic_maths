# PS-A02 novelty addendum (red team, 13-step protocol of prompt §16)

**Date:** 2026-09-27. **Author:** red-team subagent.

**Scope.** This complements, and does not replace, `ACTIVE_PROJECTS/PS-A02_chen_whitt/NOVELTY_AUDIT.md`, which is
unchanged. Every source below lists its bibliographic data and **inspection level**. Statements recalled from memory
and not re-read are marked `UNVERIFIED_FROM_MEMORY`.

**Access.** No anti-bot wall was circumvented. When a page returned a challenge (Anubis or Cloudflare), a
JavaScript-only page, or HTTP 403, the attempt was recorded and abandoned.

## Verdict

**Recommended label: `OPENNESS_UNCONFIRMED`.** The project's `OPEN_CONFIRMED_AS_OF_2026-09-27` should be downgraded
until a human has read the three unread Chen–Whitt documents below. The label applies to:
* "prove or disprove display (1) for k ≥ 2";
* the consequence found by the red team: steady-state counterexamples to case (c) **for the mean**, with bounded
  support (report F2).

**Why the downgrade.**
1. The correction (Queueing Systems 102:553–556) cites, as its ref. [3], a post-correction working paper by the same
   authors: *"Extremal higher cumulants for GI/GI/1 queues given two moments: exploiting Tchebycheff systems"*
   (Columbia, 2022). It "develop[s] new extremal results for the higher cumulants of the steady-state waiting time"
   (WebFetch reading of the correction page; not verbatim-verified).
   * Semantic Scholar lists it as *"Extremal Cumulants in GI/GI/1 Queues Given Two Moments: Exploiting Tchebycheff
     Systems"*, Yan Chen, 2022, CorpusId 255097506, with no abstract and no PDF.
   * The project's audit does not examine it. Its deep dive mentions "cumulants 2022" only as a title among citing
     works.
   * It is exactly the place where the authors would discuss which higher-order steady-state statements survive the
     correction. The red team's Spitzer argument (report F2) shows that steady-state cumulants of order ≥ 2 **do** obey
     display (1). This is very probably that paper's content, and it is also the mechanism behind the project's
     steady-state moment counterexamples.
2. The 2021b working paper (*three-point and two-point distributions*) and Yan Chen's dissertation remain unread.
   These are where k = 1 steady-state counterexamples, including case (c), would most likely appear.
3. Nothing found contradicts novelty. No readable source (abstracts, reference lists, citing-work titles and
   abstracts) gives counterexamples to display (1) for k ≥ 2, or steady-state case-(c) counterexamples for the mean.

The label `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW` becomes appropriate once a human has checked items R1–R3 in the
table at the end.

## Protocol steps

| # | step | what the red team did (2026-09-27) | finding |
|---|---|---|---|
| 1 | Freeze the statement | Re-read display (1) in the published 2022 paper (author's copy, `Chen_Whitt_Opt_2022.txt`, lines 51–71) and in the April 2021 preprint. | The quote in the project README §1 is accurate, including "for interarrival-time and service-time distributions with bounded support" and "for all n, 1 ≤ n ≤ ∞ … and k ≥ 2". |
| 2 | Assumptions and definitions | 2022 paper §2: W_0 = 0, the Lindley recursion, P(μ, c², M) on [0, M]. Supplement §4–5: service support [0, ρM_s]. 2021a abstract read (Springer landing page; IDEAS/RePEc). | The conventions match the project. The 2021a abstract says the paper obtains "**sufficient conditions** for classical two-point distributions to yield the extreme values". The theorem hypotheses remain unread (paywall). The red team tested two common-support readings and densities (report §4). |
| 3 | Earliest relevant work | Crossref metadata for classical comparison and bound papers. | The following were found (none bears on display (1) for k ≥ 2 according to titles and metadata): Bergman, Daley, Rolski & Stoyan (1979), bounds for cumulants of GI/GI/1 waiting times, the earliest direct antecedent on cumulant bounds (metadata only); Rolski & Stoyan (1976), comparison of GI/G/1 waiting times (metadata only); Whitt (1984), extremal distributions (metadata); Daley, Kreinin & Trengove (1992), survey (`UNVERIFIED_FROM_MEMORY`). |
| 4 | Strongest current work | 2021a (abstract and metadata); 2022 paper and supplement (full text); correction (HTML full text via WebFetch; the PDF endpoint is JavaScript-gated); cumulants working paper (not located). | After the correction, display (1) is conjectural. Corrected results exist only for the **higher cumulants** (Theorems 7–8 of 2021a re-proved in [3]). No source addresses moments of order k ≥ 2. |
| 5 | Citing works | Semantic Scholar Graph API citations of 10.1007/s11134-020-09675-7 (two runs: 16 items, then 17 including a 2026 arXiv item), 10.1007/s11134-021-09725-8 (2 items) and 10.1007/s11134-022-09797-0 (none returned). The IDEAS/RePEc cited-by list (4 items). OpenAlex found the work (W3101444841, cited_by_count 7), but the citing-works query failed on a daily rate limit. | Citing items: the correction; the 2022 paper; van Eekelen & van Leeuwaarden (2022); **van Eekelen (2023) PhD thesis** (not in the project's list); van Eekelen et al. (2025, M/M/s); Kleer et al. (2024); Páles & Szostok (2025); **Wei You (2026) arXiv 2603.00982** (not in the project's list); Whitt & You (2020, heavy-traffic limits, unrelated); the Chen–Whitt PEIS paper (set-valued approximations); and Chen working papers (cumulants 2022; three-/two-point 2021; 2018; 2019). None, by title or abstract, disproves display (1) for k ≥ 2. The two theses and two working papers are unread. |
| 6 | Exact equations and values | Phrase searches for "Extremal GI/GI/1", "higher cumulants", "Extremal Cumulants", "second moment" plus "counterexample", "not a stationary point", and similar (WebSearch, 16 queries). | Only the Chen–Whitt papers, the correction, Wolff–Wang (2003) and unrelated work. |
| 7 | Equivalent formulations | MAD dispersion; distributionally robust views; s-convex orders; Spitzer and cumulant formulations. | van Eekelen, den Hertog & van Leeuwaarden (2022) solve the extremal problem for **all moments** of W under **mean absolute deviation** (MAD), not variance (abstract read). This is a different constraint set, so it is not a collision, but it should be cited. The cumulant formulation is probably covered by the unread working paper [3] (see Verdict). |
| 8 | Recent preprints (2023–2026) | arXiv web search (2 queries; the export API returned HTTP 406 through the proxy); Semantic Scholar abstracts. | Wei You (2026), *Robust Queueing for Single-Server Queues with Abandonment*, arXiv 2603.00982 (abstract): robust approximations, unrelated. Kleer, van Leeuwaarden & Verseveldt (2024), arXiv 2409.17962 (abstract): two-point reductions for pricing, unrelated. Nothing on display (1). |
| 9 | Theses | (i) Yan Chen, *Extremal Queueing Theory*, PhD, Columbia 2022, DOI 10.7916/jev0-cy73. (ii) Wouter van Eekelen, *Distributionally robust views on queues and related stochastic models*, PhD, Tilburg University (CentER) 2023, ISBN 978 90 5668 729 8. | (i) DataCite has no abstract; Academic Commons returned an **Anubis challenge** (not circumvented). A search-engine snippet describes it as studying tight bounds for the transient and steady-state **mean** waiting time, with reductions to D/GI/1 and GI/D/1 (snippet only). **Unread.** (ii) Portal page read (open-access abstract). The PDF returned **HTTP 403 / Cloudflare challenge** (not circumvented). It cites 2021a. **Unread.** |
| 10 | Code and data | Searches. | None found. The project's code is the only implementation known. |
| 11 | Author pages and errata | The correction; Whitt's index `allpapers.html` (Cloudflare challenge, an earlier project attempt); direct PDFs on Whitt's pages (2022 paper, supplement, 2021 preprint: already in the scratchpad). | No further erratum was found. The correction's working paper [3] was not found on the web. |
| 12 | Negative results | Wolff & Wang (2003), Adv. Appl. Probab. 35(3):773–792, DOI 10.1239/aap/1059486828: abstract read (Cambridge Core). The correction's Lemma 5 counterexample. Supplement §5.1–5.2 read. | Wolff–Wang give a k = 1 counterexample (pure-batch arrivals). The supplement confirms F_0 is not stationary for G_0 (k = 1). It also states that "the accumulated evidence indicates that G_u is optimal given F_0 for the steady-state mean". The red team's F2 refutes that statement for bounded support. |
| 13 | Search with result-derived terms | "cumulants … Spitzer identity … s-convex … two-point extremal"; "F0 Gu steady-state mean not a stationary point bounded support"; "higher moments waiting time extremal two moments counterexample Tchebycheff conjecture disproved". | Found only Rao & Feldman (2001), ORL 28(2):51–62, DOI 10.1016/S0167-6377(00)00048-1, on variance bounds (metadata only; the ScienceDirect page returned 403). No collision. |

## Source list

| # | source | peer reviewed | inspection (date 2026-09-27) | relevance |
|---|---|---|---|---|
| 1 | Y. Chen, W. Whitt, *Extremal GI/GI/1 queues given two moments: exploiting Tchebycheff systems*, Queueing Systems 97(1–2):101–124 (online 9 Nov 2020), DOI 10.1007/s11134-020-09675-7 | yes | abstract and metadata (Springer page, IDEAS/RePEc, Crossref) | states Theorems 1–3; hypotheses unread |
| 2 | Y. Chen, W. Whitt, *Applying optimization theory to study extremal GI/GI/1 transient mean waiting times*, Queueing Systems 101(3–4):197–220 (2022), DOI 10.1007/s11134-021-09725-8 | yes | full text (author's copy) | display (1); k = 1 status; (F_0, G_u) stationarity evidence |
| 3 | Supplement to 2 (29 Nov 2021), Columbia web page | no | full text | support [0, ρM_s]; "G_u is optimal given F_0 for the steady-state mean" (§5.2) |
| 4 | Y. Chen, W. Whitt, *Correction to: Extremal GI/GI/1 queues…*, Queueing Systems 102(3–4):553–556 (2022), DOI 10.1007/s11134-022-09797-0 | yes | HTML full text via WebFetch (summarised, not verbatim); the PDF is JavaScript-gated | Lemma 5 and Theorem 5 errors; Theorems 1–3 become conjectures; cites [3] |
| 5 | Y. Chen, W. Whitt, *Extremal higher cumulants for GI/GI/1 queues given two moments: exploiting Tchebycheff systems*, working paper, Columbia (2022); Semantic Scholar CorpusId 255097506 | no | **reference in the correction and S2 metadata only; not located** | **main collision risk** for the steady-state results and for F2 |
| 6 | Y. Chen, W. Whitt, *Extremal GI/GI/1 queues given two moments: three-point and two-point distributions*, working paper (2021); S2 CorpusId 244462260 | no | metadata and citations only | k = 1 counterexamples; possibly case (c) |
| 7 | Y. Chen, *Extremal Queueing Theory*, PhD thesis, Columbia (2022), DOI 10.7916/jev0-cy73 | thesis | DataCite metadata; snippet; **Anubis-blocked** | possible later statements or counterexamples |
| 8 | W. van Eekelen, *Distributionally robust views on queues and related stochastic models*, PhD thesis, Tilburg University / CentER (2023), ISBN 978 90 5668 729 8 | thesis | portal abstract; **PDF Cloudflare/403** | cites 2021a; extremal GI/G/1 under dispersion constraints |
| 9 | W. van Eekelen, J.S.H. van Leeuwaarden, *Distributionally robust views on extremal queues*, Queueing Systems 100(3–4):485–487 (2022), DOI 10.1007/s11134-022-09810-6 | yes | metadata and reference list (paywall) | cites the 2021b working paper |
| 10 | W. van Eekelen, D. den Hertog, J.S.H. van Leeuwaarden, *MAD dispersion measure makes extremal queue analysis simple*, INFORMS J. Computing 34(3):1681–1692 (2022), DOI 10.1287/ijoc.2021.1130, arXiv 1907.13019 | yes | abstract (Crossref, arXiv listing) | all moments, under MAD instead of variance |
| 11 | R.W. Wolff, C.-L. Wang, *Idle period approximations and bounds for the GI/G/1 queue*, Adv. Appl. Probab. 35(3):773–792 (2003), DOI 10.1239/aap/1059486828 | yes | abstract | k = 1 counterexample |
| 12 | R. Bergman, D.J. Daley, T. Rolski, D. Stoyan, *Bounds for cumulants of waiting-times in GI/GI/1 queues*, Math. Operationsforsch. Statist. Ser. Optim. 10(2):257–263 (1979), DOI 10.1080/02331937908842574 | yes | metadata | antecedent for cumulant bounds (F2) |
| 13 | T. Rolski, D. Stoyan, *On the comparison of waiting times in GI/G/1 queues*, Oper. Res. 24(1):197–200 (1976), DOI 10.1287/opre.24.1.197 | yes | metadata | comparison methods |
| 14 | B.V. Rao, R.M. Feldman, *Approximations and bounds for the variance of steady-state waiting times in a GI/G/1 queue*, Oper. Res. Lett. 28(2):51–62 (2001), DOI 10.1016/S0167-6377(00)00048-1 | yes | metadata (ScienceDirect 403) | k = 2 steady-state bounds |
| 15 | W. Whitt, *On approximations for queues, I: Extremal distributions*, AT&T Bell Labs Tech. J. 63(1):115–138 (1984), DOI 10.1002/j.1538-7305.1984.tb00005.x | yes | metadata | origin of the extremal problem |
| 16 | Y. Chen, W. Whitt, *Algorithms for the upper bound mean waiting time in the GI/GI/1 queue*, Queueing Systems 94(3–4):327–356 (2020), DOI 10.1007/s11134-020-09649-9 | yes | metadata | k = 1 main conjecture |
| 17 | Z. Páles, T. Szostok, *Orderings on measures induced by higher-order monotone functions*, J. reine angew. Math. (2025), DOI 10.1515/crelle-2025-0089, arXiv 2503.21678 | yes | abstract | higher-order monotonicity; no queueing content in the abstract |
| 18 | P. Kleer, J.S.H. van Leeuwaarden, B. Verseveldt, arXiv 2409.17962 (2024) | no | abstract | unrelated |
| 19 | W.J.E.C. van Eekelen, G.A. Hanasusanto, J. Hasenbein, J.S.H. van Leeuwaarden, *Second-order bounds for the M/M/s queue with random arrival rate*, Queueing Systems 109 (2025), DOI 10.1007/s11134-024-09931-0 | yes | abstract | unrelated |
| 20 | W. You, *Robust Queueing for Single-Server Queues with Abandonment*, arXiv 2603.00982 (2026) | no | abstract | unrelated |
| 21 | M. Denuit, C. Lefèvre, M. Shaked, *The s-convex orders among real random variables, with applications*, Math. Inequal. Appl. 1 (1998) 585–613; S. Karlin, W. Studden, *Tchebycheff Systems* (1966) | yes | `UNVERIFIED_FROM_MEMORY` (not re-read) | 3-convex extremal laws used in F2 |

## What must be read before any novelty claim

| # | item | why |
|---|---|---|
| R1 | Working paper [3] of the correction (extremal higher cumulants, 2022) | It may contain the cumulant ordering (red-team F2) and remarks or counterexamples on moments. |
| R2 | Yan Chen's dissertation (DOI 10.7916/jev0-cy73) | It may contain updated statements after the correction, or steady-state case-(c) results for the mean. |
| R3 | The 2021b working paper (three-point and two-point) and 2021a in full | k = 1 case (c) at n = ∞, and the exact hypotheses of Theorems 1–3. |
| R4 | van Eekelen (2023) thesis, the chapter on extremal GI/G/1 queues | It may restate or test the Chen–Whitt higher-moment claims. |
