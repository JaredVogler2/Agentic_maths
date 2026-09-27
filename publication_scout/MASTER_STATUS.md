# MASTER STATUS — publication_scout

**Last update:** 2026-09-27 ~12:25 UTC. **Branch:** `claude/relaxed-euler-glw42o` (Agentic_maths). PR #98 (the first
part of this program) was merged into `main` by the repository owner at 10:39 UTC. The later commits on this branch are
not yet in a PR (see "Blockers").

## Commits
* Agentic_maths base `main` = `3539c84` at program start; this branch: see `git log`.
* Agentic_solvers `main` = `e993242`. Opus_research `main` = `2036763` (the program prompt).

## Phase (prompt §26)
Steps 1–7 are done: audit, scouting, IE/OR emphasis, deep dives, cross-field comparison, portfolio, and baseline
reproduction for A01 and A02 (A03 is pending). Step 8 (research) is under way on all three projects.

## Counts
* Raw leads: 54 (12 fields, 40 IE/OR, 48 new).
* Deep dives: 9 files covering 12 leads (`CANDIDATE_MATRIX.md`).
* Active projects: 3.

## Portfolio and status (evidence labels of prompt §15)

| project | lead | status | headline |
|---|---|---|---|
| **PS-A01** Birnbaum conjecture (2.34), Lin/Con/k/n:F (primary; reliability/IE) | PS-L032 | finite counterexamples `INDEPENDENTLY_VERIFIED_CANDIDATE`; theorem `PROOF_DRAFT` | (2.34) holds for k = 2 (proof via a Fibonacci identity) and fails for every k ≥ 3 (proof via k-bonacci Binet error signs). There are 38 smallest-n certificates for k = 3..40, verified in Python, PARI/GP and Node. The violations are exponentially small (10^−13.7 down to 10^−463). The red-team / replication / novelty agent is running. |
| **PS-A02** Chen–Whitt extremal GI/GI/1 moment orderings (secondary; queueing/OR) | PS-L021 | `INDEPENDENTLY_VERIFIED_CANDIDATE` (finite n and steady state) | All six inequalities of display (1) fail at finite n (n = 2 or 3, k = 2, 3), with exact rationals and a GP brute-force check. At n = ∞, (a)-upper, (a)-lower, (b)-lower, (c)-upper and (c)-lower fail; each is certified with Arb interval arithmetic on Wiener–Hopf roots and cross-checked with GP. A search for (b)-upper at n = ∞ is running. The published baseline (2022 paper, Table 1 and Example 1 LP) is reproduced exactly. |
| **PS-A03** 3-player price of stability lower bound (exploratory; network design / AGT) | PS-L040 | `CANDIDATE_CONSTRUCTION` (from the deep dive) | PoS(3) ≥ 9554/6071 ≈ 1.5737 > 1769/1126 (published), with two independent checkers; the systematic search has not started. |

Backlog: PS-L004 (open shop), PS-L029/030 (2EC/1,2-TSP exact gaps), PS-L042 (FF(4) = 11), PS-L024 (tandem abandonment).
Parked: PS-L022, PS-L023.

## Blockers / risks
* **PR for the later commits.** PR #98 was merged at 10:39 UTC.
  * Replaying the newer commits onto `main` needs a force-push of this branch; the environment's permission classifier
    blocked that, so it was not done.
  * Opening a new PR from this branch unchanged would show the whole directory as conflicting with `main` (the
    squash-merge is not in the branch history).
  * Awaiting the user's decision: allow the force-push, merge `main` into the branch, or leave as is.
* Novelty gaps:
  * A01: the IIE Transactions 2012 version, the Kuo–Zhu 2012 book and Chang–Chen–Hwang 2002 are unread (the red-team
    agent is searching).
  * A02: Yan Chen's 2022 dissertation (anti-bot wall) and Chen–Whitt 2021a (paywall) are unread.
* A classifier also blocked one read of an already-downloaded thesis text file. The needed statements are already in
  the notes.
* Account usage limits: at most two concurrent subagents.

## Next three actions
1. Integrate the PS-A01 red-team report; fix findings; write the PS-A01 manuscript, venue file and expert packet.
2. PS-A02: finish the (b)-upper steady-state search; curate one certificate per inequality and per n ∈ {finite, ∞};
   red team; manuscript.
3. PS-A03: REPRODUCTION.md and the systematic search (nauty graphs ≤ 6 vertices, LP polish, exact certification).

## What a fresh agent should do first
Read this file, then `CANDIDATE_MATRIX.md`, then `ACTIVE_PROJECTS/*/README.md`. Do not edit files outside
`publication_scout/`. Re-run `python3 tools/build_matrix.py` after changing any deep-dive score table.
