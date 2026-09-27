# CANDIDATE_MATRIX — evidence-based triage of the deep-dive candidates

**Date:** 2026-09-27. **Generated table:** `tools/build_matrix.py` parses the 12-criterion tables in
`DEEP_DIVES/PS-L*.md` and writes `candidate_matrix.csv`, `candidate_matrix.json` and the table below. Each score has a
one-sentence evidence statement in its deep dive (prompt §8). The criteria "saturation" and "expert dependency" are
oriented so that 5 = low risk / low dependency.

## Coverage

There are 9 deep-dive files covering 12 leads. PS-L004 bundles PS-L005 and PS-L010, PS-L029 bundles PS-L030, and PS-L040
is the same question as PS-L031.
* Scored: PS-L004, PS-L021, PS-L022, PS-L024, PS-L029, PS-L032, PS-L040, PS-L042.
* Parked without scores (statement inaccessible): PS-L023.
* By field:
  * queueing: PS-L021, PS-L022, PS-L023, PS-L024
  * scheduling: PS-L004 cluster
  * reliability: PS-L032
  * polyhedral combinatorics / TSP: PS-L029, PS-L030
  * algorithmic game theory / network design: PS-L031 = PS-L040
  * online colouring: PS-L042
* Ten of the twelve leads are IE/OR.

## Ranking (4 weighting schemes; primary = unweighted total)

| rank | id | candidate | decision | novelty | significance | tractability | verification | compute | data | time_to_signal | path_to_mpu | saturation_low | venue | reproducibility | expert_dependency_low | total /60 | rank range (4 schemes) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | PS-L032 | Deep dive PS-L032 — Birnbaum-importance pattern conjectures for Lin/Co | PROMOTE | 4 | 4 | 5 | 5 | 5 | 5 | 5 | 5 | 4 | 4 | 5 | 4 | 55 | 1–1 |
| 2 | PS-L021 | Deep dive PS-L021 — Chen–Whitt extremal GI/GI/1 higher-moment ordering | PROMOTE | 5 | 4 | 5 | 5 | 5 | 5 | 5 | 4 | 3 | 4 | 5 | 4 | 54 | 2–2 |
| 3 | PS-L040 | PS-L040 (= PS-L031) — Worst-case price of stability of 3-player undire | PROMOTE | 4 | 2 | 5 | 5 | 4 | 5 | 5 | 3 | 4 | 3 | 5 | 4 | 49 | 3–4 |
| 4 | PS-L004 | Deep dive PS-L004 (+ PS-L005, PS-L010) — Open-shop normality threshold | KEEP | 4 | 4 | 2 | 5 | 4 | 5 | 3 | 3 | 4 | 5 | 5 | 3 | 47 | 3–4 |
| 5 | PS-L024 | Deep dive PS-L024 — Monotone server allocation in a two-stage tandem q | KEEP_SCOUTING | 3 | 2 | 5 | 3 | 5 | 5 | 5 | 2 | 4 | 3 | 5 | 4 | 46 | 5–6 |
| 6 | PS-L029 | PS-L029 — Exact integrality gap of the 2-edge-connected subgraph LP (2 | PROMOTE | 3 | 2 | 5 | 4 | 4 | 5 | 5 | 3 | 3 | 3 | 5 | 4 | 46 | 5–6 |
| 7 | PS-L042 | PS-L042 — First-Fit on interval graphs: exact small-ω values FF(ω) (an | KEEP_SCOUTING | 3 | 2 | 5 | 4 | 3 | 5 | 5 | 2 | 3 | 3 | 5 | 4 | 44 | 7–7 |
| 8 | PS-L022 | Deep dive PS-L022 — Monotonicity of the mean sojourn time in the DPS w | PARK | 3 | 3 | 2 | 4 | 4 | 5 | 4 | 1 | 4 | 3 | 5 | 3 | 41 | 8–8 |
| – | PS-L023 | Deep dive PS-L023 — Chen–Gayon–Lemaire conjecture (strict priority opt | PARK | – | – | – | – | – | – | – | – | – | – | – | – | – | unscored |

Weighting schemes (fixed in `tools/build_matrix.py`):
* **unweighted:** all criteria × 1.
* **impact:** novelty, significance and path to minimum publishable unit × 2.
* **rigour:** verification, reproducibility and saturation × 2.
* **risk_averse:** saturation, expert dependency and path to MPU × 2; novelty × 0.5.

The "rank range" column is the spread of a candidate's rank across the four schemes. The top two are stable (rank 1
and rank 2 in every scheme). Ranks 3–4 (PS-L040 and PS-L004) swap under the impact weighting.

## Reading the numbers (uncertainty the scores do not show)

* **PS-L032 (Birnbaum (2.34)).**
  * Scores reflect evidence gathered after the deep dive: exact certificates for k = 3..40, a proof draft for every
    k ≥ 3, and the k = 2 case proved.
  * Main uncertainty: the conjecture's intended meaning (an independent red team is checking it) and two unread sources
    (the IIE Transactions 2012 version and the Kuo–Zhu 2012 book).
* **PS-L021 (Chen–Whitt).**
  * New since the deep dive: all six inequalities of display (1) have exact finite-n violations, including the joint
    upper bound (c) (`DEEP_DIVES/pilots/chen_whitt/cw_stationarity*.txt`, `cw_certificates*`).
  * The published baseline is reproduced exactly (`REPRODUCTIONS/PS-L021_REPRODUCTION.md`).
  * Main uncertainty: Yan Chen's 2022 dissertation (unread; behind an anti-bot wall) and the exact hypotheses of the
    2021a theorems (paywalled).
* **PS-L040 (price of stability, 3 players).**
  * A certified improvement of a published lower bound exists already (9554/6071 > 1769/1126).
  * It closes only about 4% of the gap, so its publication value depends on how far a systematic search moves it.
* **PS-L004 (open-shop normality).** Most significant if it succeeds; least tractable (pilots only reproduce known
  bounds).
* **PS-L029 / PS-L042.** Bounded quick wins with finite, certifiable outputs (exact 2EC gaps for n ≥ 11; FF(4) = 11)
  but low significance. Suitable as bundled notes or side tasks, not as flagships.
* **PS-L022, PS-L023, PS-L024.**
  * PS-L022 and PS-L023 are parked: no counterexample, or statement inaccessible.
  * PS-L024 (tandem abandonment) needs a rigorous infinite-state certificate before it is publishable.

## Portfolio (prompt §9)

| slot | project | lead | field | method / failure mode |
|---|---|---|---|---|
| primary | **PS-A01** Birnbaum-importance conjecture (2.34) | PS-L032 | reliability engineering (IE) | exact combinatorics + linear-recurrence asymptotics; fails if the conjecture's intended meaning differs or prior art exists |
| secondary | **PS-A02** Chen–Whitt extremal GI/GI/1 moment orderings | PS-L021 | queueing (OR) | exact transient computation + first-order optimality (LP) + steady-state certification; fails if the 2021a hypotheses exclude our laws or the dissertation already has the counterexamples |
| exploratory | **PS-A03** 3-player price of stability lower bound | PS-L040 | network design games (OR / AGT) | search + LP polish + exact equilibrium verification; fails if improvements stay too small to publish |

Checks against the portfolio rules:
* Two of the three projects are IE/OR in the strict sense, and the third is OR-adjacent.
* The three projects use different mathematics (k-bonacci/Galois arguments; Lindley recursions and moment LPs; game
  equilibria) and different verification pipelines.
* Their failure modes differ: an interpretation risk for A01, a hidden-hypothesis/dissertation risk for A02, and a
  low-significance risk for A03.
* No existing repository project was selected; none survived the cross-field comparison (see `REPO_LESSONS.md`).

**Backlog (reopen triggers):**
* PS-L004: a new rigidity idea for abnormal instances, or read access to Sevastianov 1998.
* PS-L029: 1–2 CPU-days are available for n = 11, 12. First check Petrich's 2026 thesis.
* PS-L042: an independent re-implementation of the FF(4) = 11 search; could become a short note.
* PS-L024: a rigorous truncation bound.
* PS-L022, PS-L023: a proof idea, or the paper supplied by a human.
