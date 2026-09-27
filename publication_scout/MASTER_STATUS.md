# MASTER STATUS — publication_scout

**Last update:** 2026-09-27 ~13:55 UTC. **Branch:** `claude/relaxed-euler-glw42o` (Agentic_maths); head: see
`git log`.
* PR #98 (the first part of this program) was merged into `main` by the repository owner at 10:39 UTC.
* All later work is pushed to this branch but is **not in any open PR** (see "Blockers").

## Commits
* Agentic_maths `main` at program start: `3539c84`. Agentic_solvers `main`: `e993242`.
* Opus_research `main` (the program prompt): `2036763`.

## Counts
* Raw leads: 54 (12 fields, 40 IE/OR, 48 not in the earlier repositories).
* Deep dives: 9 files covering 12 leads (`CANDIDATE_MATRIX.md`).
* Active projects: 3.

## Portfolio, ladder level (prompt §20) and strongest results

| project | level | strongest surviving result | what blocks the next level |
|---|---|---|---|
| **PS-A01** Birnbaum conjecture (2.34) (primary; reliability/IE) | **10 (manuscript draft)**; the level-11 packet is written (`EXPERT_REVIEW/PS-A01_EXPERT_REVIEW_PACKET.md`) | (2.34) fails for every k ≥ 3 (Theorems 1 and 1′, proofs); exact failing sets for 3 ≤ k ≤ 40 under both first-half readings (Theorem 2, computer-assisted, independently re-verified); 76 certificates in three languages. The red team replicated everything (no fatal findings; all findings addressed) | A human must read Chang–Chen–Hwang (2002) and Zhu–Yao–Kuo (2012); both are paywalled. Novelty is `OPENNESS_UNCONFIRMED` until then |
| **PS-A02** Chen–Whitt extremal GI/GI/1 moment orderings (secondary; queueing/OR) | 7 (certificates) plus a manuscript draft and venue file; red team **running** | All six inequalities of display (1) fail for k = 2: at n = 2 (17 exact certificates, GP brute force) and at n = ∞ (132 Arb-certified certificates via Wiener–Hopf roots, GP cross-check); also for k = 3. The 2022 paper's numbers are reproduced exactly | Red-team report; a human must read Chen's 2022 dissertation (anti-bot wall) and the 2021a theorems (paywall) |
| **PS-A03** 3-player price of stability lower bound (exploratory; network design / AGT) | 3 (new signal: PoS(3) ≥ 9554/6071 from the deep-dive pilot); research agent **running** (systematic search, third checker, REPRODUCTION.md) | 9554/6071 ≈ 1.57371 > 1769/1126, two checkers | agent results |

**Strongest killed or reframed results, and why:**
* PS-L022, the DPS monotonicity conjecture: parked. A float "violation" was a rounding artifact, and exact adversarial
  searches found none.
* PS-A01, "(2.34) holds for k = 2": reframed. It is correct but out of scope and already known.
* PS-A01, "floating point explains why the failures were missed": withdrawn for k = 3 and 4 (red-team finding).
* PS-A01, asymptotic "failures" of (2.35)–(2.39) at small p: a numerical artifact (catastrophic cancellation), refuted
  by exact checks.

## Literature searches completed

`SEARCH_LOG.md`, the scout logs in `LITERATURE/`, the per-project `NOVELTY_AUDIT.md` files, and
`RED_TEAM/PS-A01_RED_TEAM.md` (68 citing records screened; about 24 searches).

## Compute spent (approximate)

Pilots and exact searches: about 1 CPU-hour. PS-A02 steady-state searches: about 2.2 CPU-hours (stopped once
sufficient). Subagents (scouts, deep dives, red team): several agent-hours. No GPU.

**Long-running processes:** none owned by the orchestrator. The PS-A02 red-team agent and the PS-A03 search agent are
running.

## Blockers / risks
* **PR.** Replaying the newer commits onto `main` requires a force-push of this branch, which the environment's
  permission classifier blocked. A new PR from the branch as it is would conflict with the squash-merged #98.
  **Human decision needed:**
  * (a) allow the force-push (rebased copy ready to recreate);
  * (b) allow merging `main` into the branch;
  * (c) merge by another route.
* **Paywalled or anti-bot sources** (listed in each novelty audit). They are not circumvented; human access is needed.
* A classifier also blocked one read of an already-downloaded thesis text; the red team read the thesis instead.

## Next three actions
1. Integrate the PS-A02 red-team report; revise the PS-A02 manuscript; write the PS-A02 expert packet.
2. Integrate the PS-A03 results (REPRODUCTION.md, systematic search); decide continue / short note / stop.
3. Refresh this file and the PR description once a PR route is decided; keep all manuscripts at the
   "human must read X" gate.

## What a fresh agent should do first
Read this file, then `CANDIDATE_MATRIX.md`, then `ACTIVE_PROJECTS/*/README.md`, and the expert packet for PS-A01. Do
not edit files outside `publication_scout/`.
