# PS-L043 — Rigorous listing of equal-mass central configurations (planar n = 8; symmetric class n = 8..10)

Status: parked · Label: `OPEN_CONFIRMED_AS_OF_20261004` · Ladder level 2 (baseline reproduced) · Track P

Question: a computer-assisted proof of the complete list of planar CCs of 8 equal masses (Moczurad–Zgliczyński 2019
did n = 5, 6, 7 and state n = 8 was out of reach), or the weaker unit: all reflection-symmetric CCs for n = 8..10.

What is here:
- `deep_dive.md` — novelty gate, 12 scores, decision (PARK) and kill criteria.
- `findings/F01` openness/competition gate; `F02` MZ lists for n = 3..7 reproduced with arb Krawczyk certificates;
  `F03` n = 8 multistart + certification vs the non-rigorous count 20; `F04` cost of a rigorous symmetric-class
  exclusion search (feasibility estimate).
- `work/A1_multistart_krawczyk/` (search + certification code and outputs), `work/A2_symmetric_bnb/` (interval
  branch-and-bound cost pilot), `work/SEARCH_LEDGER.md`, `literature/sources.md`.

Red team 2026-10-04: see `red_team/RED_TEAM_2026-10-04.md` (F01-F03 survive; F04 downgraded to `OBSERVED_PATTERN`, the symmetric-unit cost is undetermined rather than infeasible).
