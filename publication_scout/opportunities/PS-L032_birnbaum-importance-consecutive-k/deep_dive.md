# PS-L032 deep dive (§8.1) — import of the 2026-09-27 deep dive and PS-A01 audit

Original deep dive (2026-09-27): `work/source_deep_dive_PS-L032.md`. Full novelty audit (13 steps, red-team agent,
2026-09-27): `work/PS-A01_birnbaum_234/NOVELTY_AUDIT.md`. This file restates the parts the current template asks for
and adds the 2026-10-03 check.

## 1. Frozen statement
See `STATUS.md` and `work/PS-A01_birnbaum_234/README.md` §1 (conjecture (2.34), ≻c at p = 1/2, both first-half
readings (F) n ≥ 2i and (C) i ≤ ⌈n/2⌉, scope 2 < k < n/2, t unbounded). A solution: a proof or an explicit
counterexample; partial: certified finite ranges.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partly | Chang–Chen–Hwang 2002 (abstract only; full text behind authentication), Chang–Cui–Hwang 1999 PEIS + 2000 corrigendum (metadata/abstract), 2026-09-27; NTU repository record of the 1999 paper re-seen 2026-10-03 (metadata) | origin unread; 1999 paper predates (2.34) |
| strongest current work | partly | Yao 2011 thesis ch. 1–2 (full text); Zhu–Yao–Kuo 2012 (metadata; 403); Kuo–Zhu 2012 book ch. 8 (unread) | thesis lists (2.34) as open; 2012 versions unread |
| papers citing the strongest work | partly | Semantic Scholar: 25 citers of the 2002 paper, 43 of the 2012 paper (titles/metadata), 2026-09-27 | none treats (2.34) |
| exact equations / distinctive numbers | yes | "i ≻c tk+1", "combinatorially B-important", "Lin/Con/3/72" etc., 2026-09-27 | only S1–S3 |
| equivalent formulations / older terminology | yes | k-bonacci Binet error sign, binary strings without k zeros + importance, 2026-09-27 | sign along tk not studied |
| recent preprints (24 months) | yes | arXiv via web search, 2026-09-27; general web search 2026-10-03 (snippet level) | nothing relevant |
| theses / dissertations | yes | TRACE (UTK) and web, 2026-09-27 | none later |
| code and data repositories | yes | GitHub search, 2026-09-27 | none tests (2.34) |
| author pages / errata | yes | Zhu, Kuo pages, 2026-09-27 | none |
| negative results | yes | Yao §2.3.1 | uniform analogue (2.22) disproved by Chang et al. for t ≥ 3; (2.34) left open |
| source that poses the question verbatim | yes | Yao 2011 pp. 38–39 (full text) | quoted in `STATUS.md` |
| competition | yes | 2024–2026: citing papers are metaheuristics for component assignment; web search 2026-10-03 | low |
| "assume it is already solved" | **no** | the three likeliest sources (2002 original, 2012 IIE, 2012 book ch. 8) could not be read | **blocking** |

Openness label: `OPENNESS_UNCONFIRMED` (unchanged since 2026-09-27). Specific red flag: Chang et al.'s reported grid
(k = 3..8, n = 60, 70, …, 200) contains violations detectable in double precision for k = 3, 4, so the 2002 statement
may carry a qualifier. Agreement among the AI agents that audited this is correlated evidence.

## 3. Feasibility pilot
Done (2026-09-27): `work/pilots/birnbaum/` and the full project. 2026-10-03: committed verifiers re-run, all pass
(`verification/rerun_20261003/`, ≈ 3 CPU-minutes).

## 4. Scores
From the 2026-09-27 deep dive (§4 of `work/source_deep_dive_PS-L032.md`, evidence sentences there): novelty 4,
significance 4, agent advantage 5, verification 5, compute 5, data 5, time 5, MPU path 5, saturation (low risk) 4, venue
4, reproducibility 5, expert dependency 4. Updated 2026-10-03: novelty opportunity should read "4, conditional on the
unread originals" — the red flag above could drop it to 0–1.

## 5. Decision
Gates: safety, data ethics, IP, licences — pass (pure mathematics, synthetic). Decision: **finish** — no more compute;
the package waits on the human-only novelty read (status `awaiting_human`). Kill criteria: qualifier in the 2002 or
2012 statements that excludes these counterexamples, or a prior report of the failure.
