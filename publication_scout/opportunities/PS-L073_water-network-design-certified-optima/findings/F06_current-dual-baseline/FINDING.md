# F06 — current MINLPLib dual baseline is stronger than the March-2026 BARON bound

**Label:** REPRODUCED_BASELINE  
**Date:** 2026-10-04

The current MINLPLib `waternd_fosspoly1` page (updated September 2026) lists dual bounds:
- COUENNE: 25,622.36892
- LINDO: 25,578.52896
- **SCIP: 26,582.03556**

Therefore the March-2026 paper's BARON lower bound 25,709 is no longer the strongest displayed dual baseline. Relative to the paper's nominal CVD UB 27,051, the SCIP bound would imply a nominal gap of only about **1.73%**, *if* the 27,051 design survives exact hydraulic certification.

This is a baseline update, not a new bound and not a proof certificate. The solver-reported SCIP dual must be independently reproduced/certified before being called rigorous.

## Revised optimization target
Do not spend effort merely improving 25,709. The lower-bound gate is now:
1. reproduce >=26,582.03556 from the current canonical instance;
2. export/check a certificate or independently validate the relaxation/B&B bound;
3. only then attempt a stronger bound.

The primal gate remains separate: recover the CVD 27,051 diameter vector and run fixed-design exact hydraulics.
