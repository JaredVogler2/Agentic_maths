# F07 Novelty re-audit of F01/F04 (cases 78 and 123): no prior-art collision found; BLOCKED on the full text of the journal version

Opportunity: PS-L075 · Date found: 2026-10-03 · Label: `OPENNESS_UNCONFIRMED` (novelty verdict for ladder level 8: BLOCKED on the paywalled journal version; no collision found in any readable source) · Track(s): P

## Claim
A level-8 novelty re-audit (§12 steps 2-12) was run specifically for the discovery in F01/F04. In cases 78 and 123, b2-flow binary packings beat every triangulated packing, so both cases are counterexamples to Connelly's conjecture.

No readable source anticipates the discovery. That means:
* no source lists 78 or 123 as a counterexample;
* no source derives a counterexample from b2;
* no source contains the competitor densities or bounds.

The authors' most recent public material all says "45 counter examples":
* thesis, Oct 2023;
* survey S4, Feb 2026;
* talks of Oct/Nov 2024;
* course notes, Dec 2025;
* JCB slides, 2 Feb 2026.

The authors' code repository is unchanged since 2023, at commit 9c0e7249.

The Computational Geometry 115 (2023) 102032 journal version could not be read at full-text level. We tried:
* ScienceDirect and SSRN: both 403;
* the Elsevier API: needs a key;
* HAL: no deposit;
* arXiv: only v1 exists.

It was checked only through metadata, an abstract search snippet ("40 pairs"), and two later full-text sources by the same authors that cite it:
* the thesis, whose footnote 6 says these results' journal version is [FP23a]; it gives a list of 45 without 78 or 123, and lists 78 and 123 as open;
* S4, which cites [FP23] for "at least 45".

Verdict: `BLOCKED`, with low residual risk. The verdict becomes `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW` once owner task O1 is done.

## Evidence
* Report with a claim-by-claim matrix: `literature/NOVELTY_REAUDIT_2026-10-03.md`.
* Forward citations of CG 115 (OpenCitations), three citers:
  * Connelly-Zhang, DCG 2025, read: cites CG 115 only for the q ≈ 0.651 ratio record;
  * Fernique's 2025 survey, read: "40 ... 75 open", with the case-110 example;
  * an Expert Syst. Appl. 2023 heuristic paper: not relevant.
* Semantic Scholar citers of seven seed papers: nothing new on ternary discs.
* arXiv API listings 2024-2026 (10 queries): nothing relevant.
* Web searches with discovery terms and exact numbers: no hit.
* GitHub: tooticki repos and code search: no fork, no fix, no updated case list.

## Verification
The relevant passages were read directly and quoted with line context:
* thesis (HAL copy): Thm 3.2 and §5.1.1/§5.1.2;
* S4 §3.3;
* arXiv v1 §4;
* S7 density section;
* Connelly-Zhang reference [21].

The sha256 prefixes of the downloaded files are in the report (§4).

Gaps:
* OpenAlex quota exhausted (HTTP 429), so OpenAlex citer lists were not obtained in this run;
* the 4th Crossref citer of CG 115 is unidentified (owner/agent task O2).

## Novelty
This finding is the novelty audit itself. F01 keeps its class, *new result (pending expert review)*, conditional on O1.

## Caveats and open questions
* **O1 (owner, about 5 min):** open doi:10.1016/j.comgeo.2023.102032. Check the counterexample list for 78, 123 and b2, and report in `HUMAN_INPUT.md`.
* **O2 (optional, about 5 min):** identify the 4th citer of CG 115 (Scholar "Cited by").
* Indexes lag. A very recent preprint, or a paywalled paper that cites none of the seeds, could be missed.
* One agent of the same model family as the discovery and red-team agents did this audit, so it is correlated evidence. No human has reviewed it.

## Provenance
Novelty-auditor agent, run claude/jolly-faraday-8pbn9a, 2026-10-03. Downloads were kept in the session scratchpad and were not committed. Disclosure status: private.

## Promotion
Not promoted. After O1, the orchestrator decides whether ladder 8 is reached.
