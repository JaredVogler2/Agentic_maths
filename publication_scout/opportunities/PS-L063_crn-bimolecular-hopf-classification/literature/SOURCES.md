# PS-L063 sources

Both files were downloaded by run claude/jolly-faraday-0vi36n (download time not recorded; that run died). The salvage
run claude/jolly-faraday-yp0iq0 inspected them on 2026-10-04.

| id | source | file (sha256) | inspection | relevance |
|---|---|---|---|---|
| S1 | M. Banaji, B. Boros, "The smallest bimolecular mass action reaction networks admitting Andronov-Hopf bifurcation", arXiv:2207.04971v3 (15 Jan 2023); published in Nonlinearity (2023) per the lead record (journal details UNVERIFIED_FROM_MEMORY) | `bb2022.pdf` (f0a179e24774be99b9d51cf6df8d19988958b8fbb894ace84dae391cd695f9e4; pdfTeX, 37 pages, created 2023-01-18) | salvage run: passages read in the text extraction (abstract, introduction, Lemma 3.4, Remark 4.8, line 1425), 2026-10-04 | baseline counts and the verbatim open directions |
| S1-txt | text extraction of S1 | `arxiv2207.04971.txt` (7ded25a0b30946b37250a311a95675e177f3314c7fe41bb08a4fb854671be03a) | TRUNCATED: 106,496 bytes, ends mid-sentence; regenerate with `pdftotext -layout bb2022.pdf` before use | - |

Verbatim (S1 text extraction, checked 2026-10-04):
- Introduction: "exactly 136 bimolecular (3, 4, 3) networks admit nondegenerate Hopf bifurcation on the positive orthant,
  and these fall into 86 distinct equivalence classes ... 57 admit a supercritical Hopf bifurcation; 54 admit a
  subcritical Hopf bifurcation, and 25 admit both ... a stable equilibrium and a stable periodic orbit can coexist in 29
  of the networks".
- Lemma 3.4: "Out of the 14670 dynamically nontrivial, bimolecular (3, 4, 3) CRNs (Lemma 2.4), exactly 10853 are
  nondegenerate. These fall into 6486 dynamically non-equivalent classes."
- Remark 4.8: "Up to dynamical equivalence, there are 19 bimolecular (3, 4, 3) networks where nondegenerate Hopf
  bifurcation is ruled out but an equilibrium can still have a pair of purely imaginary eigenvalues, and degenerate
  periodic orbits can occur. 15 of these networks are nondegenerate, while four are degenerate. These networks will be
  examined further in future work."

Correction to the lead record (RAW_LEADS.md, PS-L063): it says "54 supercritical"; S1 says 57 supercritical and 54
subcritical. Not yet corrected in RAW_LEADS.md (outside this folder).

Not yet searched (novelty gate open): citing works of S1 (2023-2026), arXiv:2609.07265 (Sep 2026, named in the lead
record as the group's latest paper), Banaji 2026 fold/cusp paper, Boros-Hofbauer 2025-2026, the reference [32] on the
exceptional degenerate-Hopf network.
