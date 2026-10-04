# PS-L067 Eterna100 designability under ViennaRNA 2: settle the residual targets

**Status:** active · **Track(s):** P · **Ladder level:** 0 · **Label:** `OPENNESS_UNCONFIRMED` · **Portfolio role:** none

## The question
Under ViennaRNA 2, 19 Eterna100-V1 targets resisted heuristic design (Koodli et al. 2025) while 18 are proven
undesignable under the unique-MFE criterion (Zhou-Tang-Mathews-Huang, arXiv:2402.17206). Is there a target with neither
a design nor a proof, and can it be settled by an RNAfold-checked sequence or an exact undesignability certificate?

## Why it matters
Eterna100 is the standard benchmark for RNA design tools; a complete certified status table removes ambiguity about
which puzzles are solvable at all.

## Why an agent can win here (§5)
Weak to moderate (see `lead.md`): verification is cheap and exact, but the field is crowded and the residue may already
be reconciled.

## Where things stand
Run claude/jolly-faraday-0vi36n (01:22 UTC) selected this lead and died before any work; only template STATUS, LOG and
deep_dive existed. Salvage run claude/jolly-faraday-yp0iq0 recorded the state. No sources read, nothing computed.

## Findings
| finding | label | one-line claim |
|---|---|---|
| – | – | none yet |

## Next gate
Novelty gate: read arXiv:2402.17206 (Table 4), arXiv:2602.13610 and Koodli et al. 2025 in full and cross-match puzzle
names. If the 19-vs-18 residue is already reconciled in print → KILL (K2).

## Existing material elsewhere in the repositories
None.
