# Imported PS-A02 material (earlier program) — reference only

Source: branch `origin/claude/relaxed-euler-glw42o`, head commit `2d1b607cc92ba590d39d2550418a6dcfe65cea1c`
(2026-09-27). Imported 2026-10-03 (bootstrap step 4) with `git archive`; byte-identical, nothing edited. The PR from that
branch was squash-merged before these commits, so they never reached `main`.

| here | source path | last commit |
|---|---|---|
| `ACTIVE_PROJECTS_PS-A02_chen_whitt/` | `publication_scout/ACTIVE_PROJECTS/PS-A02_chen_whitt/` (README, ATTACK_PLAN, NOVELTY_AUDIT, GP certificates `finite.gpdata`/`steady.gpdata`, `verify/verify_cw.gp` + output, `mechanism/n2_matched_family.py`) | `cd0f9e13` |
| `RED_TEAM_PS-A02_replication/` | `publication_scout/RED_TEAM/PS-A02_replication/` (30+ `rt_*.py` attack/replication scripts with logs) | `2d1b607c` |

**Why imported.** A SHA-256 and file-name comparison on 2026-10-03 found none of these files in this folder: PS-L021
redid the work independently (2026-10-02/03) and did not reuse them. They are an independent earlier attack on the same
question (display (1) of Chen–Whitt 2022, k ≥ 2): exact n = 2 counterexamples (17 certificates, GP brute force) and
steady-state certificates (132, Arb via Wiener–Hopf roots), plus a hostile red-team replication. Agreement between
that work and PS-L021 is evidence from AI agents of the same model family: correlated, not independent human review.

**Status of these files.** Not re-run on 2026-10-03 (`verify_cw.gp` needs PARI/GP, which is not installed here). Not
reconciled with PS-L021's findings F01–F07; any claim built on them needs that reconciliation first. Paths inside refer
to the old layout (`DEEP_DIVES/pilots/chen_whitt/`, `RED_TEAM/PS-A02_RED_TEAM.md`, `MANUSCRIPTS/PS-A02/`, ...).

**Not imported (outside this task's scope; still only on the branch):** `RED_TEAM/PS-A02_RED_TEAM.md`,
`RED_TEAM/PS-A02_NOVELTY_ADDENDUM.md`, `MANUSCRIPTS/PS-A02/paper/manuscript.md`,
`EXPERT_REVIEW/PS-A02_EXPERT_REVIEW_PACKET.md`, `VENUES/PS-A02_VENUE_FIT.md`, `DEEP_DIVES/PS-L021_chen_whitt_extremal_moments.md`,
`DEEP_DIVES/pilots/chen_whitt/`, `REPRODUCTIONS/PS-L021_REPRODUCTION.md`. Retrieve with
`git show origin/claude/relaxed-euler-glw42o:publication_scout/<path>`.
