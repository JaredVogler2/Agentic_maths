# PS-L078 Critical connectivity of homogeneous Kuramoto networks: lower bound on µc

**Status:** parked · **Track(s):** P · **Ladder level:** 2 · **Label:** `PARTIAL_PRIOR_ART` · **Portfolio role:** none
(high-ceiling probe, 2026-10-03)

## The question
µc is the least µ such that every finite graph with (min degree + 1)/n ≥ µ has no non-synchronous local minimum of
the Kuramoto energy (Lepsveridze-Zhang, arXiv:2608.20010, 2026). Published bounds: 11/16 ≤ µc ≤ 3/4 − η
(Canale 2022 for the lower bound; Lepsveridze-Zhang 2026 for the upper). The probe asked whether a computer search
can certify a graph with a strict non-synchronous local minimum above the best known lower bound.

## Why it matters
It is the extremal ("minimum degree") version of global synchronisation, posed in print (S1; Randomstrasse101
Conjecture 5, which S1 refuted). It is relevant to landscapes of non-convex synchronisation problems.

## Why an agent can win here (§5)
Certificates are cheap and exact. For fixed class phases and masses, maximising the degree over block densities
is a convex problem (LP + LMI). However, a public AI-agent-produced repository (S7) already uses this structure and
is ahead, which removes most of the advantage.

## Where things stand
- **Competition (F01, `PARTIAL_PRIOR_ART`):** GitHub ssiddhantsood/kuramoto-11-16-witness (unrefereed,
  2026-07-29..09-26) claims certified finite witnesses above 11/16, up to µ ≈ 0.691553760567.
- **Reproduction (F02, `REPRODUCED_BASELINE`):** our own rigorous verifiers certify Canale's family (k = 4..68)
  and S7's best weighted template (µ ≈ 0.691553760567, class gap ≥ 1.4e−13) at the template level.
- **Search (F03, no signal):** template SDP + Nelder-Mead over m = 6-12 classes found no template with margin
  ≥ 1e−6 at µ0 = 0.6916. The search failed its own calibration, so this is not evidence of a ceiling.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | `PARTIAL_PRIOR_ART` | Public unrefereed GitHub catalog already claims witnesses above 11/16 (up to 0.69155) |
| F02 | `REPRODUCED_BASELINE` | Rigorous verifiers reproduce Canale's 11/16 family and certify S7's best template |
| F03 | `OBSERVED_PATTERN` | Probe search: no template above S7's value; the search is too weak to conclude anything |

- **Red team (2026-10-03):** an independent replication with different algorithms confirms F01-F03; no label
  changed. One remark on Canale's "first k" was corrected. The S7 author opened two new repositories today
  (block-limit optimisation, step-graphon persistence) covering our method, so this stays parked and leans toward
  kill. See `red_team/REDTEAM_2026-10-03.md`.

## Next gate
Parked. Revive only with an outer optimiser that first re-finds S7's basin from random starts (margin ≥ 1e−5 at
µ0 = 0.69), and only if S7 has not moved past the new target (see STATUS.md).

## Layout
`deep_dive.md` (novelty gate, pilot, scores, decision) · `literature/SOURCES.md` · `work/A1_template/` (search code
and raw runs) · `work/SEARCH_LEDGER.md` · `verification/` (verifiers, specs, controls, `verify_all.sh`) · `findings/` · `red_team/` (red-team report and independent replication, `replication/run_all.sh`).
