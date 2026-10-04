# PS-L063 Certified Hopf classification of the next-smallest bimolecular mass-action reaction networks

**Status:** active · **Track(s):** P · **Ladder level:** 0 · **Label:** `OPENNESS_UNCONFIRMED` · **Portfolio role:** none

## The question
Banaji and Boros (arXiv:2207.04971, 2023) classified every bimolecular 3-species, 4-reaction, rank-3 mass-action network
for nondegenerate Hopf bifurcation (86 of 6486 classes). They left two directions open in print: the 19 (3,4,3) classes
where nondegenerate Hopf is ruled out but purely imaginary eigenvalues occur ("will be examined further in future
work"), and larger classes such as (3,5,3) or (4,4,3). The target is a certified census of one of these.

## Why it matters
Small oscillating networks are the building blocks of biochemical oscillators; a certified census tells modellers which
minimal motifs can oscillate and how (super/subcritical, Bautin, bistability of cycle and equilibrium).

## Why an agent can win here (§5)
Tedium at scale: enumeration plus symbolic Hurwitz/Lyapunov conditions with exact certificates over many networks,
which the authors deferred. Temporary advantage; the authors' group is active (see `lead.md`).

## Where things stand
Run claude/jolly-faraday-0vi36n (01:22 UTC) selected this lead, downloaded S1 (PDF complete; text extraction
truncated) and died before any research. Salvage run claude/jolly-faraday-yp0iq0 recorded the state, quoted the open
directions verbatim and found one error in the lead record (57 supercritical, not 54). No result, no reproduction.

## Findings
| finding | label | one-line claim |
|---|---|---|
| – | – | none yet |

## Next gate
Level 1: novelty gate over 2023-2026 follow-ups (citing works of S1, arXiv:2609.07265, Banaji 2026, Boros-Hofbauer).
Level 2: reproduce Lemma 3.4 (14670 / 10853 / 6486) with an independent enumerator. K2 kills on a collision.

## Existing material elsewhere in the repositories
None.
