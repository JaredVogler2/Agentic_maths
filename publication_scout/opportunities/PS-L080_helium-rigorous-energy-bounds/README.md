# PS-L080 Certified sub-ppm helium energy enclosure

**Status:** active · **Track(s):** P, O · **Ladder level:** 2 · **Label:** `REPRODUCED_BASELINE` · **Portfolio role:** none

## The question
Can a modern computer-assisted calculation give a genuinely certified lower bound for the nonrelativistic helium ground-state energy within 1 ppm of the best variational upper bound, without substituting an estimated excited-state pole where the theorem requires a true bound?

## Why it matters
Variational upper bounds are extraordinarily accurate, while practical lower-bound calculations still distinguish between theorem-valid bounds and numerically useful estimates. A compact certificate would turn an error estimate into a reproducible enclosure.

## Where things stand
Bazley (Phys. Rev. 120, 144, 1960) explicitly reports a rigorous lower bound of -2.9037474 hartree. Against the modern reference -2.903724377034..., this is about 7.929 ppm low. Ronto et al. (2023) report far tighter PM values, but their practical helium calculation uses an estimated lower bound for the first excited state. The narrow target is therefore not “first rigorous helium lower bound”; it is a substantially tighter, machine-checkable rigorous enclosure.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | REPRODUCED_BASELINE | The published 1960 rigorous lower bound is ~7.929 ppm below the modern reference; current PM calculations are tighter but do not by themselves close the proof-valid pole gap. |

## Next gate
Produce a theorem-valid lower bound for the first excited-state threshold and feed it into an outward-rounded Temple/Lehmann/PM or equivalent certificate. First milestone: a standalone exact/ball-arithmetic checker that improves -2.9037474 without any estimated spectral input.
