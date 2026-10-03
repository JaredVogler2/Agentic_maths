<!-- Written by the orchestrator from the subagent's returned report (subagents could not write .md files), 2026-10-03, run claude/jolly-faraday-k2ueab. Text is the agent's, verbatim. -->

# Statement fidelity and novelty re-audit, PS-L062 (2026-10-03)

**Verdict.** Statement fidelity is FAITHFUL_UNDER_LITERAL_READING_ONLY, and no prior report of the counterexample was found. Three gaps remain: the published IEEE TIT text, the ASMBI 2020 body and the MCAP 2025 body could not be opened. Separately, v1 (2018) of the conjecture paper claimed Conjecture 2 was "empirically verified for N <= 10", a claim later withdrawn, and this has to be disclosed.

## Details

Work done 2026-10-03. Nothing was committed, nothing made public, nobody contacted.

(A) Sources
- Full text read:
  - arXiv:1805.01345 v1 (2018-05-03), v2 (2018-09-12) and v3 (2020).
  - arXiv:2506.15797v1, re-read. arXiv still has only v1.
  - UMBC MDSOAR self-archived copies of both papers, found via api.mdsoar.org. Diffing shows they are the arXiv v3 text and the arXiv v1 text plus cover pages. The published IEEE text is NOT in the repository.
  - Malinovsky-Albert 2025 encyclopedia entry (doi:10.1007/978-3-662-69359-9_262): full published PDF, public domain, from MDSOAR. It only lists Malinovsky 2020 among GGTP works and says nothing about Conjecture 2 or GPTA.
  - Cizikoviene PhD thesis, Vilnius 2025 (doi:10.15388/vu.thesis.723): grepped and passages read. It calls the "generalized PT optimality conjecture stated in [Malinovsky 2020]" unresolved.
- Abstract only:
  - ASMBI 2020 (doi:10.1002/asmb.2555), via Crossref. Wiley returns 403. Wording matches v3.
  - IEEE TIT 2026, via Semantic Scholar. IEEE returns 418. The abstract only covers the order-preserving conjecture.
- Abstract plus preview: Skorniakov MCAP 2025 (art. 83), via a WebFetch summary. It is about the Kurtz-Sidi ordered procedure and Hwang 1973, and cites Malinovsky 2020 only for Result 1.
- Malinovsky home page and his CV of 23 Jan 2026: no later group-testing work and no erratum.
- Citers:
  - Semantic Scholar: 5 for 1805.01345, 1 for 2506.15797. None claims a resolution.
  - OpenAlex counts ASMBI 7, but the cited-by list was blocked by its daily budget, so up to 2 citers are unidentified.

(B) Searches
13 WebSearch queries, arXiv export API (au:Skorniakov, au:"Yaakov Malinovsky", abs:"generalized group testing", nested+pairwise) and Semantic Scholar keyword search. Nothing found beyond the papers above.

(C) Statement-fidelity memo
- Conjecture 2 wording changed. In v1/v2 it reads "GPTA is the unique (up to substitution) optimal nested algorithm for all N if and only if p_i in R-range". In v3, the ASMBI abstract and the 2025 restatement it reads "For all N and all p_i in [1-1/sqrt2,(3-sqrt5)/2] ... GPTA is the optimal nested procedure ... with respect to all possible testing orders" (2025: "applied to the units ... arranged in the (as-yet unknown) optimal order").
- GPTA uses a fixed initial order in every version.
- The returned unit goes to the FRONT. v1/v2 say it explicitly: "forms a new testing order Ij2, I3, ..., IN".
- The comparator is the Sobel-Groll nested class (v3 p.3). In 2025 the order-preserving class is explicitly Conjecture 1 and the unrestricted class Conjecture 2.
- The F01 instance is strictly inside the interval, so endpoints do not matter. The F01 checker enforces the Sobel-Groll rules (lines 18-50 read).
- New numerical check of the non-literal "order-preserving comparator" reading, written from the paper descriptions and independent of work/:
  - Controls: Table 1 reproduced (GPTA 12/12, Kurtz-Sidi ONP 12/12). A mutant ONP matches only 4/12 rows and is rejected. Homogeneous controls 32/32. Out-of-range p=1/10, N=6 is detected. 37 assertions in total.
  - F01 instance: GPTA* = 33135893/5120000 (matches F01). ONP* = 16621/2560 = 6.4925781. So GPTA* < ONP* by 106107/5120000, and the instance is NOT a counterexample under that reading.
  - Float screen of 552 random instances (N=3..7, seed 20261003): GPTA* > ONP* in 0/552.
  - Under the adaptive-pairing reading the conjecture is supported (F03).
- Verdict FAITHFUL_UNDER_LITERAL_READING_ONLY. The literal reading has the strongest textual support. Any write-up must state the reading, report all three readings, and disclose the withdrawn v1 "verified N<=10" claim. Two explanations fit that claim: the check used the Kurtz-Sidi comparator, or v1 had a computation bug (its Table 1 GPTA values were corrected in v2). This is inference, not fact.

(D) Novelty verdict: NO PRIOR REPORT FOUND. The openness label OPEN_CONFIRMED_AS_OF_20261003 stands.

## Problems and limits

Could not open:
- Published IEEE TIT body: IEEE Xplore returns HTTP 418 to both curl and WebFetch. The MDSOAR copy is only the arXiv v1 text.
- ASMBI 2020 body: Wiley returns 403.
- MCAP 2025 full text: paywalled. Only the abstract and a WebFetch summary of the preview were seen, not the raw page.
- OpenAlex cited-by lists: the daily budget was exhausted, so up to 2 citers of the ASMBI paper are unidentified.
- Two Semantic Scholar keyword queries were rate-limited.
- Google Scholar and MathSciNet/zbMATH were not checked.

Caveats:
- The order-preserving-reading screen uses floats and is a screen only. The F01-instance comparison is exact.
- The ONP code was written by the same model family as the discovery agent, so its agreement is correlated evidence.
- The explanation for the withdrawn v1 "verified N<=10" claim is inference.
- The adaptive-pairing result (F03) was not re-run.

## Files

* `red_team/STATEMENT_FIDELITY_2026-10-03.md`
* `literature/NOVELTY_REAUDIT_2026-10-03.md`
* `literature/SOURCES.md`
* `literature/pdf_SHA256SUMS`
* `literature/fidelity_check_2026-10-03/onp_reading_check.py`
* `literature/fidelity_check_2026-10-03/onp_reading_check.out`
* `literature/fidelity_check_2026-10-03/onp_reading_screen.py`
* `literature/fidelity_check_2026-10-03/onp_reading_screen.out`
