# PS-L030 status

Track(s): P · Ladder level: 2 · Label: `VERIFIED_FINITE_RESULT` · Status: parked · Role: none · Lead class (brief
§5.1): exact small-instance integrality-gap computation
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** QSWV arXiv:1107.1630v3 §6: "Conjecture 2 The integrality gap of the
subtour LP for the 1,2-TSP is 10/9." Abstract: "We show computationally that the integrality gap is at most 10/9 for
all instances with at most 12 cities." (Subtour LP on K_n with x(δ(i)) = 2, x(δ(S)) ≥ 2, 0 ≤ x ≤ 1.)

**Why an agent can win here (§5):** weakly. The public complete lists make the n ≤ 13 computation cheap, but the data
owners can do the same, and n = 18 (the first new tight case) is out of reach.

**Strongest prior art (with inspection level):** QSWV (FULL §§1, 5, 6); CHP arXiv:2603.12995v5 (FULL); Mnich–Mömke
arXiv:1312.2502 (ABS); bonndata README (FULL). See `literature/SOURCES.md`.

**Attack strategies:** A1 recompute n ≤ 12 on complete lists: DONE (F01, nothing changes); A2 n = 13 at threshold
10/9: not run (about 75 CPU-min, over the pilot budget); A3 n = 14: days of CPU, not planned; A4 a {1,2}-specific
vertex enumeration reaching n = 18: idea only.

**Kill criteria (pre-registered 2026-10-03):** kill if 1,2-TSP small-n values appear from the Bonn or Lugano groups,
or if the conjecture is proved or refuted elsewhere.

**High-value signal (brief §9.6):** none. No ratio ≥ 10/9 was found except the known n = 9 example.

**Evidence so far (files in this folder, checkers, CI runs):** `work/gap12.c`, `work/runs/*.out`,
`verification/check_small.py` → `verification/check_small.out` (ALL CHECKS PASSED), `verification/manifest.sha256`.

**Next gate:** parked; optional n = 13 run (see README).

**Human-only items:** none.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | Openness checked: conjecture open; no 1,2-TSP recomputation on the CHP lists found (`deep_dive.md` §2) |
| 2026-10-03 | 1 → 2 | QSWV Table 1 (n = 6..12) reproduced exactly on the complete lists, with an independent checker (F01) |
