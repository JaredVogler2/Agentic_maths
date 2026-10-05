# PS-L017 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-04 (claude/jolly-faraday-q88f9i)
- **Selection:** randomized draw 2026-10-04T00:21Z, seed 6bd19ff748313cd5 (never worked before).
- **Did:**
  - Read S1 in full (CC BY PDF stored with its sha256).
  - Froze the statement and listed the checkable claims C1-C6.
  - Ran the novelty gate (§12 steps 1-8, 11) and wrote `deep_dive.md` §1-2 before the pilot compute. S4, S5 and S6 were
    blocked.
  - Wrote two exact implementations (Python, definition level; C, int128 V-shape enumeration) and cross-checked them.
  - Reproduced Examples 1-5, then checked Table 1 in distribution.
  - Explored the structure of optima. Proved Lemma L1 and tested conjecture P4.
  - Wrote the verification suite, with negative controls and `verify_all.sh`.
- **Found:**
  - F01: openness and equivalent forms.
  - F02: baseline reproduced exactly.
  - F03: Table 1 cell anomaly.
  - F04: local optima of the S1 heuristic.
  - F05: regular-family table to N = 27.
  - F06: P4 conjecture and Lemma L1.
  - F07: three rules falsified.
- **Process note (honesty):**
  - The kill criteria K1-K3 were written at the end of the pilot, not before it. The task asked for
    pre-registration, and this was missed.
  - A first `near`-mode cross-check crashed on C overflow-guard refusals; the driver was fixed and the cases rerun.
  - One mis-directed shell redirect created three empty files in `publication_scout/`. They were deleted at once and no
    other file was touched.
- **Compute:** about 22 CPU-minutes, at most 2 cores.
- **Decision:** PARK (see `deep_dive.md` §5).
- **Commits / CI:** none by this agent (the orchestrator commits).
- **Next:** owner reading tasks 1-3 in STATUS.md; then K1, or one proof run for P4 (K3).

## 2026-10-04 (salvage by claude/jolly-faraday-yp0iq0)
- Run claude/jolly-faraday-q88f9i died mid-way; state recorded as found; no new research.
- Found in the folder: a complete red-team report (`red_team/RED_TEAM_2026-10-04.md`) that the dead run never
  integrated. Verdict SURVIVES_WITH_CORRECTIONS for F01-F05; Conjecture P4 (F06) REFUTED by a certified n = 13
  counterexample; Lemma L1 correct but a special case of Ocetkiewicz 2009 (Automatyka); F03 has a second borderline
  cell (n = 16, k = 15).
- Did: re-ran `red_team/replication/p4_crosscheck.py` (0.4 s) and `node rt_p4_certificate.mjs` (81 s, 2 cores); output
  identical to the stored files apart from timings. Integrated the red team: F06 label CONJECTURE → FALSIFIED; added
  F08 (counterexample, VERIFIED_FINITE_RESULT) and F09 (L1 prior art, PARTIAL_PRIOR_ART); F03 correction note; SOURCES
  S11; STATUS K2 marked TRIGGERED; README, opportunity.json and next gate updated.
- Not done: the red team's cosmetic `venum.c` fix (reject N > MAXN before filling b[]) is left as a note; no code edited.
- Status: parked, ladder 2, `REPRODUCED_BASELINE` (unchanged).
- Next: owner reading of GKP 2006 / Gawiejnowicz monographs for F05; then KILL or one bounded proof run.
