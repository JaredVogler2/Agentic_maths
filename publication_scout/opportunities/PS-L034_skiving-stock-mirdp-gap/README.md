# PS-L034 MIRDP gap of the one-dimensional skiving stock problem

**Status:** active · **Track(s):** P · **Ladder level:** 2 · **Label:** `REPRODUCED_BASELINE` · **Portfolio role:** exploratory

## The question
Skiving stock problem (SSP, "dual bin packing"): from items of lengths l_i with availabilities b_i, build as many
objects of total length >= L as possible. Gap Delta(E) = z_LP - z_IP for the Gilmore-Gomory pattern LP. The MIRDP
(Zak 2003) conjectures Delta(E) < 2 for every instance; it is open (Martinovic 2020/2022). The largest gap in print
found is 1.1795 (Kartak-Ripatti, J. Global Optim. 2019). Target: a certified instance with a larger gap, or a step
toward a counterexample.

## Why it matters
The size of the LP gap governs how good LP-based bounds and branch-and-price for skiving/bin-covering can be; MIRDP is
the SSP analogue of the long-open MIRUP for cutting stock.

## Why an agent can win here (§5)
Gap records are found by computational search, and every candidate is exactly certifiable (rational primal/dual LP
pair plus an IP optimality proof) in seconds. The weakness: the record holders use a refined branch-and-bound with
dominance cuts; beating them needs a faster implementation and more CPU than one core-hour.

## Where things stand
Exact evaluator and independent certificate checker built; two published gaps (43/42, 20/21) reproduced and certified;
exhaustive region L <= 16, n <= 8 contains no gap > 1; 10 CPU-min annealing reaches 11/10 (certified), below 1.1795.

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | OPEN_CONFIRMED_AS_OF_20261003 | MIRDP open; largest SSP gap in print found 1.1795 (not 1.2) |
| F02 | REPRODUCED_BASELINE | published gaps 43/42 and 20/21 certified exactly |
| F03 | OBSERVED_PATTERN | no gap > 1 for L <= 16, n <= 8 (one implementation) |
| F04 | VERIFIED_FINITE_RESULT | annealing best gap 11/10, certified; below record |

## Next gate
Get the record instance (JOGO 2019) and re-certify it; C++ guided search with a pre-registered budget (STATUS.md).

## Existing material elsewhere in the repositories
None.
