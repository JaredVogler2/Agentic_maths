# Weekly and monthly reviews

One file per ISO week, `YYYY-Www.md`, written by the first run that finds a weekly review due and claims it
(`[claims weekly-review]`, brief §1 Step 1, §16.2). A monthly review is a `## Monthly review` section in that week's file
(§16.3). The first weekly review is due 2026-10-09 (7 days after the first daily report, 2026-10-02); the first monthly
review is due 2026-11-01.

Inputs a review should regenerate first: `python3 publication_scout/tools/build_index.py` and
`python3 publication_scout/tools/build_candidate_matrix.py` (the §8.2 scores, diagnostic only: §8.3a).
