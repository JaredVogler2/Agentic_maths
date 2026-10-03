# PS-L032 Birnbaum-importance conjecture (2.34) for linear consecutive-k-out-of-n:F systems

**Status:** awaiting_human · **Track(s):** P · **Ladder level:** 7 · **Label:** `OPENNESS_UNCONFIRMED` · **Portfolio
role:** finish

Imported 2026-10-03 from the earlier program's project PS-A01 (branch `origin/claude/relaxed-euler-glw42o`, commit
`2d1b607cc92ba590d39d2550418a6dcfe65cea1c`; never merged to `main`). See `work/README.md` for the path mapping.

## The question
Yao (2011 PhD thesis, §2.3.2; journal version Zhu–Yao–Kuo, IIE Trans. 2012) lists open Birnbaum-importance (BI) pattern
conjectures (2.32)–(2.39) for Lin/Con/k/n systems with i.i.d. components. (2.34), attributed to Chang–Chen–Hwang (J.
Combin. Optim. 6, 2002): "i ≻c tk+1 for i > tk+1 and t ≥ 2", where ≻c is strict BI order at p = 1/2, i in the first
half, 2 < k < n/2. Is it true?

## Why it matters
BI patterns drive heuristics for the component assignment problem; the conjecture list has been open since 2002/2011
("We neither prove nor find counterexamples to disprove them", Yao 2011).

## Why an agent can win here (§5)
At p = 1/2 BI comparisons reduce to exact integer k-bonacci counts; exact search to n ≈ 3000 and certified Arb tail
bounds are cheap, and the earlier float tests (n ≤ 10k+1) never reached the failing range for most k.

## Where things stand
* (2.34) fails for every k ≥ 3 (Theorems 1, 1′; `PROOF_DRAFT`, red-team reviewed, no human check). F01, F02.
* Exact failing sets for 3 ≤ k ≤ 40 under both first-half readings (computer-assisted, two implementations). F03.
* 76 exact smallest-n certificates (k = 3..40 × 2 readings), verified in Python, Node and GP; re-verified 2026-10-03. F04.
* Other conjectures: no failure in exact finite tests (F07); a small-p "failure" was an artifact (F08).
* **Novelty is `OPENNESS_UNCONFIRMED`.** The 2002 origin and the 2012 journal/book versions were not readable
  (paywall/403). The 2002 paper's reported test grid contains violations that double precision detects for k = 3, 4,
  so the original statement may carry a qualifier. The earlier program recorded ladder level 10 (manuscript draft);
  this card records **7** because level 8 (novelty re-audit) and level 9 (clean-checkout CI) are not met.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `PROOF_DRAFT` | (2.34) fails for every k ≥ 3 (large n, i = ⌊n/2⌋, infinitely many t) |
| F02 | `PROOF_DRAFT` | fails even for adjacent components I_n(tk+2) < I_n(tk+1) |
| F03 | `PROOF_DRAFT` | exact failing sets of n for 3 ≤ k ≤ 40, both readings (computer-assisted) |
| F04 | `INDEPENDENTLY_VERIFIED_CANDIDATE` | smallest counterexamples k = 3..40 (k = 3: n = 72, i = 36, j = 34) |
| F05 | `OBSERVED_PATTERN` | first failing t = first t with e(tk) > 0; = k − 1 for 16 ≤ k ≤ 41 |
| F06 | `VERIFIED_FINITE_RESULT` | relative BI gaps 10^-13.7 … 10^-463.5 |
| F07 | `VERIFIED_FINITE_RESULT` | no failure of the other conjectures in exact finite ranges (negative) |
| F08 | `FALSIFIED` | small-p asymptotic "failures" were a cancellation artifact |
| F09 | `PRIOR_ART_COLLISION` | (2.34) for k = 2 holds but is known / out of scope |

## Next gate
Owner/human: read Chang–Chen–Hwang (2002), Zhu–Yao–Kuo (2012) and Kuo–Zhu (2012, ch. 8); record the exact wording of
(2.34) and any status note (checklist in `red_team/PS-A01_RED_TEAM.md` §7). Pass → level 8; then build
`verification/verify_publication.sh` + CI (level 9). Collision or qualifier → `PRIOR_ART_COLLISION` / reframe.

## Existing material elsewhere in the repositories
None on `main`. The originals live only on branch `origin/claude/relaxed-euler-glw42o` (`publication_scout/ACTIVE_PROJECTS/PS-A01_birnbaum_234/`, `RED_TEAM/PS-A01_*`, `MANUSCRIPTS/PS-A01/`, `VENUES/PS-A01_VENUE_FIT.md`, `EXPERT_REVIEW/PS-A01_EXPERT_REVIEW_PACKET.md`, `DEEP_DIVES/PS-L032_*`, `DEEP_DIVES/pilots/birnbaum/`, `REPRODUCTIONS/PS-L032_REPRODUCTION.md`); this folder holds byte-identical copies.
