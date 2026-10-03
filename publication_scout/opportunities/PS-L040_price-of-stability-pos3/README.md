# PS-L040 Price of stability of 3-player undirected Shapley network design games

**Status:** parked · **Track(s):** P · **Ladder level:** 3 · **Label:** `INDEPENDENTLY_VERIFIED_CANDIDATE` · **Portfolio
role:** none

Imported 2026-10-03 from the earlier program's project PS-A03 (branch `origin/claude/relaxed-euler-glw42o`, commit
`2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; never merged to `main`). Path mapping and caveats: `work/README.md`.

## The question
Worst-case price of stability PoS(3) of undirected Shapley (fair cost-sharing) network design games with 3 players.
Known: 1769/1126 ≈ 1.5710 ≤ PoS(3) ≤ 286/175 ≈ 1.6343 (DFKM 2015; Bilò–Bove 2011); DFKM: "already for k = 3 players,
the exact worst-case price of stability is unknown".

## Why it matters
Small-k exact values calibrate the general H_k-type bounds; a small AGT audience.

## Why an agent can win here (§5)
Systematic exact search over small graphs and deviation patterns had never been done; checking an instance is exact
enumeration in milliseconds.

## Where things stand
* Certified instance with PoS ≈ 1.5738080 > 1769/1126, four independent exact checkers (F01).
* Exact affine family: PoS(3) ≥ 4819/3062 ≈ 1.5738080 as a supremum (F02; one exact implementation); DFKM topology
  gives 1451/922 (F03).
* Systematic search on ≤ 6 vertices found nothing higher (F04, partly exhaustive) → **kill criterion 2 met; PARKED**
  by the orchestrator 2026-09-27. Gain 0.00276 = 4.4 % of the gap to 286/175.
* Committed verifiers re-run 2026-10-03: all pass, regenerated families byte-identical (`verification/rerun_20261003/`).
* Ladder 3: levels 5–7 evidence exists for the F01 instance (four checkers, exact certificate, mechanism), but no
  hostile red team (level 4) was run, and levels are not skipped.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `INDEPENDENTLY_VERIFIED_CANDIDATE` | integer instance, unique NE, PoS = 2409499999991081/1531000000000000 ≈ 1.5738080 |
| F02 | `CANDIDATE_CONSTRUCTION` | family PoS = 4819/3062 − (8919/1531)δ on (0, 10^-4] ⇒ PoS(3) ≥ 4819/3062 |
| F03 | `CANDIDATE_CONSTRUCTION` | DFKM topology: supremum 1451/922 |
| F04 | `EXPERIMENTAL_SIGNAL` | negative: nothing above ≈ 1.5738 on ≤ 6 vertices (incomplete) |
| F05 | `PROOF_DRAFT` | identical pairs ⇒ PoS = 1 |
| F06 | `OBSERVED_PATTERN` | extremal structure: P3+K2 terminals, direct-edge NE, Hamiltonian-path OPT |

## Next gate
None while parked. Unpark only on an owner decision (short note with k = 4, 5 tables, or an upper-bound idea); then
first read Bilò–Bove 2011 and Lee–Ligett EC 2013 in full, search ETH theses, and run a hostile red team.

## Existing material elsewhere in the repositories
None on `main`. Originals only on branch `origin/claude/relaxed-euler-glw42o` (`publication_scout/ACTIVE_PROJECTS/PS-A03_pos3/`, `DEEP_DIVES/PS-L040_*`, `DEEP_DIVES/pilots/PS-L040/`, `REPRODUCTIONS/PS-L040_REPRODUCTION.md`); byte-identical copies here.
