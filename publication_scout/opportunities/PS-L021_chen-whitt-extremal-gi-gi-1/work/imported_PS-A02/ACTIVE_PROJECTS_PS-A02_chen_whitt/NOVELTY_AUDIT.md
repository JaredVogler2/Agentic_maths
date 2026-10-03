# NOVELTY_AUDIT — PS-A02 (prompt §16, 13 steps)

**Date:** 2026-09-27. **Verdict:** `OPEN_CONFIRMED_AS_OF_2026-09-27` for "prove or disprove display (1) for k ≥ 2",
within the sources we could read. One unread source is a real risk: Yan Chen's 2022 dissertation. The label to use
in any manuscript is therefore `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW`.

| # | step | what was done | finding |
|---|---|---|---|
| 1 | freeze the statement | `README.md` §1, verbatim from the 2022 paper's display (1) | done |
| 2 | assumptions and definitions | classes P(1, c_a², [0, M_a]) and P(ρ, c_s², [0, ρM_s]); two-point laws F_0, F_u, G_0, G_u; W_0 = 0; bounded support. Parameterisation from the 2021 preprint §2.2. Conventions confirmed by reproducing the 2022 paper's Table 1 and Example 1 exactly (`REPRODUCTIONS/PS-L021_REPRODUCTION.md`) | the exact hypotheses of Theorems 1–3 in 2021a are **not read** (paywall) |
| 3 | earliest relevant work | Whitt (1984), *On approximations for queues, I: Extremal distributions* (BSTJ; metadata), and Daley–Kreinin–Trengove (1992), cited in the 2022 paper (not read) | the k = 1 steady-state extremal problem is long open; not the object here |
| 4 | strongest current work | Chen & Whitt 2021a, *Extremal GI/GI/1 queues given two moments: exploiting Tchebycheff systems*, Queueing Systems 97:101–124, DOI 10.1007/s11134-020-09675-7 (metadata and abstract; paywall); Chen & Whitt 2022 (full text); correction 2022, DOI 10.1007/s11134-022-09797-0 (full text via redirect) | Theorems 1–3 became conjectures; the correction's own counterexample concerns Lemma 5, not the theorems |
| 5 | citing works | Semantic Scholar list of 16 citers of 2021a (titles; deep dive §2) | none proves or disproves display (1) for k ≥ 2 |
| 6 | exact equations / values | searches for "Extremal GI/GI/1", "higher moments", "counterexample", "Tchebycheff" (2026-09-27) | only the Chen–Whitt papers and the correction |
| 7 | equivalent formulations | "tight bounds", "extremal queues", "moment problem", "distributionally robust" (W. van Eekelen, J.S.H. van Leeuwaarden, *Distributionally robust views on extremal queues*, Queueing Systems 100 (2022) 485–487, DOI 10.1007/s11134-022-09810-6; Crossref metadata verified) | the robust-optimisation view treats the mean; no k ≥ 2 counterexamples found |
| 8 | recent preprints | WebSearch 2023–2026 (snippets); arXiv 2310.09995 (M/M/s random rate; unrelated) | nothing relevant |
| 9 | theses | **Yan Chen, *Extremal Queueing Theory*, PhD thesis, Columbia University, 2022, DOI 10.7916/jev0-cy73** (DataCite metadata only; the full text is behind an Anubis anti-bot challenge, not circumvented) | **unread: main novelty risk**. It may contain updated statements or counterexamples written after the correction |
| 10 | code and data | none published by the authors; our code is the only implementation known | – |
| 11 | author pages and errata | Whitt's Columbia pages (PDFs readable; HTML index behind Cloudflare); the correction read | no later erratum found |
| 12 | negative results | the correction itself (proofs invalid); for k = 1, Wolff & Wang (2003) and Chen & Whitt (2021b) show F_0 is not extremal for G_0 in steady state (cited in the 2022 supplement; not read) | consistent with our k ≥ 2 findings; no one reports k ≥ 2 counterexamples |
| 13 | search with result-derived terms | "second moment waiting time two-point not extremal", "joint upper bound F0 Gu fails", "Wiener-Hopf certified steady-state" (WebSearch, snippets) | nothing |

## What a human must check before submission

1. Read Chen's dissertation (DOI 10.7916/jev0-cy73), especially any chapter on higher moments or on the correction.
2. Read Theorems 1–3 of 2021a with their exact hypotheses.
3. Ask one expert (for example, the authors) whether counterexamples are already known privately. The prompt forbids
   contacting anyone without explicit human authorisation; this is for the human researcher to decide.
