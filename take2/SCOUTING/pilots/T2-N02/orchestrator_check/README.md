# T2-N02: orchestrator's independent check of the colour-swap counterexample

The take2 orchestrator ran this on 2026-09-26 at about 17:05 UTC. `basin.py` is written from the definition of
Bulgarian solitaire:

* B(λ) removes one card from each pile and forms a new pile of size ℓ(λ).
* The preimages of μ are enumerated directly. There is one for each distinct part value c >= ℓ(μ) − 1.
* The cycle element of a word is the staircase (m−1, …, 0) plus 1 at each B position.
* The basin (orbit) size counts the cycle and every tree hanging off it.

It shares no code with the pilot's C/Python implementations.

Output (`basin_2026-09-26T1705Z.log`):

| P | k = 1 | k = 2 | k = 3 | c_P |
|---|---|---|---|---|
| BBWBWW (n = 18, 72, 162) | 65 | 1950 | 58500 | 30 |
| BBWWBW (n = 18, 72, 162) | 80 | 3040 | 115520 | 38 |
| BWWW (n = 7, 30, 69) | 15 | 225 | 3375 | 15 |
| BBWW (n = 8, 32, 72) | 15 | 150 | 1500 | 10 |

BBWWBW is a rotation of swap(BBWBWW) = WWBWBB, so the two necklaces are colour swaps of each other, yet c_P = 30 and
c_{P'} = 38. This confirms F1 of `../../verify_T2-N02.md`: the colour-swap clause of Pham's Conjecture 3.1.4, read
literally, is false. The geometric-growth clause holds in every case computed here. The thesis constants 15
(BWWW) and 10 (BBWW) are reproduced.

Label: `VERIFIED_FINITE_RESULT`. Three independent implementations agree: two by the pilot, plus this one.
