# Search log

Append-only record of literature and web searches (prompt §5, §16). One row per search or source read. Scout agents
write their detailed logs in `LITERATURE/scout_<field>.md`; this file indexes them and records the orchestrator's own
searches.

Columns: date (UTC) · agent · query or source · what was read (snippet / abstract / full text) · outcome.

| date | agent | query / source | read | outcome |
|---|---|---|---|---|
| 2026-09-27 | orchestrator | repository audit of Agentic_maths `3539c84`, Agentic_solvers `e993242`, Opus_research `2036763` | full text of status/prompt files (see `REPO_LESSONS.md` §0) | seed inventory and lessons |
| 2026-09-27 01:33–01:56 | scout S1 scheduling & sequencing (subagent) | see `LITERATURE/scout_scheduling.md` § Search log | snippets, abstracts, full texts as marked per source | 10 leads; **stopped early by the account session limit (~01:56 UTC)**, so coverage of the field is partial |
| 2026-09-27 01:33–01:56 | scout S2 stochastic & manufacturing systems (subagent) | see `LITERATURE/scout_stochastic_manufacturing.md` § Search log | snippets, abstracts, full texts as marked per source | 7 leads; **stopped early by the account session limit (~01:56 UTC)**, so coverage of the field is partial |
| 2026-09-27 01:33–01:56 | scout S3 reliability & combinatorial-optimization structure (subagent) | see `LITERATURE/scout_reliability_combopt.md` § Search log | snippets, abstracts, full texts as marked per source | 9 leads; **stopped early by the account session limit (~01:56 UTC)**, so coverage of the field is partial |
| 2026-09-27 01:33–01:56 | scout S4 Tier B adjacent fields (subagent) | see `LITERATURE/scout_tierB_adjacent.md` § Search log | snippets, abstracts, full texts as marked per source | 6 leads; **stopped early by the account session limit (~01:56 UTC)**, so coverage of the field is partial |
| 2026-09-27 01:33–01:56 | scout S5 Tier C computational sciences (subagent) | see `LITERATURE/scout_tierC_sciences.md` § Search log | snippets, abstracts, full texts as marked per source | 6 leads; **stopped early by the account session limit (~01:56 UTC)**, so coverage of the field is partial |
| 2026-09-27 01:35–01:50 | orchestrator | slow-server problem (arXiv 2607.22580; de Véricourt–Zhou 2006); bowl phenomenon (arXiv 1211.6406; JMS 2016 review, 403); process flexibility (Désir et al. 2016; arXiv 2606.14995); open-shop open problems (Woeginger STACS 2018, Elements of Scheduling Ch. 11, full text); Sevastianov 1995 citing works (OpenAlex, 52 titles); Sevastyanov 2019 SEMI (full text); Chernykh–Sevastyanov 2017 (full text); online bin stretching; UMRG (arXiv 2412.20684, 2603.01256); MIRUP (snippets) | as marked in `LITERATURE/orchestrator_leads.jsonl` and `LITERATURE/openshop_normality_sources.md` | leads O-01..O-10; Nor(3) upper bound corrected from 8.5 to 7 |
| 2026-09-27 01:50–01:53 | orchestrator | Chen–Whitt correction (Springer, full text via redirect); Chen–Whitt 2021 preprint `Extremal_Opt_040421sub.pdf` (full text, sha256 4212b6c4…fd1f) | full text | exact statement of the withdrawn Theorems 1–3 (display (1)) |
| 2026-09-27 10:38 | orchestrator | consolidation (`tools/build_leads.py`) | – | 54 leads, 12 canonical fields, 40 IE/OR, 48 new; PS-L031 and PS-L040 are the same question (merged in triage) |
