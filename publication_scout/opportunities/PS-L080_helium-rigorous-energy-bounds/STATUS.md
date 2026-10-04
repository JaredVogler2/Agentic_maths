# PS-L080 status

Track(s): P, O · Ladder level: 2 · Label: `REPRODUCED_BASELINE` · Status: active · Role: none · Lead class: Tier C transfer / rigorous numerics

**Frozen statement:** Produce a mathematically rigorous enclosure [L,U] for the nonrelativistic helium ground-state energy with relative width at or below 1 ppm, with every spectral input and numerical operation certified.

**Strongest prior art inspected:** Bazley 1960 gives a rigorous helium lower bound -2.9037474; Ronto et al. 2023 obtains sub-ppm practical lower-bound estimates with correlated Gaussians but uses an estimated lower bound for the first excited state in the helium calculation.

**Attack strategies:** A1 certified excited-state threshold + Temple/Lehmann/PM: OPEN; A2 Lehmann-Goerisch/homotopy transfer: OPEN; A3 interval/ball evaluation of matrix elements and generalized eigenproblems: OPEN.

**Kill criteria (2026-10-04):** K1 kill/reframe if a primary source already gives a fully certified helium enclosure <=1 ppm under the same nonrelativistic Hamiltonian. K2 park after two implementation blocks if no proof-valid excited-state pole better than the 1960 route can be constructed. K3 park if interval evaluation of the required basis matrices cannot be made stable at a size that improves the 1960 bound.

**Evidence so far:** literature memo in `deep_dive.md`; arithmetic baseline in `work/check_baseline.py`; F01.

**Next gate:** certified excited-state threshold + outward-rounded lower-bound pilot.

**Human-only items:** optional MathSciNet/zbMATH citation-chain audit before level 8; none needed for the next computational block.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | dated novelty/openness search; historical rigorous baseline identified and narrow <=1 ppm target not found occupied |
| 2026-10-04 | 1 → 2 | published Bazley lower bound arithmetic reproduced independently in a tiny checker |
