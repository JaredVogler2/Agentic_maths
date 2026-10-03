# PS-L062 Malinovsky (2020) Conjecture 2 on optimal nested generalized group testing

**Status:** active · **Track(s):** P · **Ladder level:** 7 · **Label:** `INDEPENDENTLY_VERIFIED_CANDIDATE` · **Portfolio role:**
secondary

## The question
Units u_1..u_N are independently defective with known p_i, all in the "R-range" [1-1/sqrt2, (3-sqrt5)/2]
(~[0.2929, 0.3820]). Malinovsky (2020, Conjecture 2) conjectured that the generalized pairwise testing algorithm
(GPTA), run in the best fixed initial order, is an optimal nested (Sobel-Groll) group-testing procedure. Malinovsky and
Skorniakov (2025) proved the order-preserving version (Conjecture 1) and wrote "Conjecture 2 remains open".

## Current state (2026-10-03, run k2ueab)
The N = 7 counterexample (F01) survived a hostile red team and a blind replication in another language. F05 extends
it to every p = (a,a,a,a,b,b,b) with a < b in the range: GPTA* - OPT >= a^2 b (1-a)(b-a), an exact polynomial identity
for the two best orders, checked by two implementations. No violation at N <= 6 in 1.75e8 exact instances (F06).
Statement fidelity: faithful under the literal fixed-order reading of GPTA only. Under an adaptive-pairing reading the
conjecture is supported (F03). No prior report found. Next: a short correction note (level 7).

## Why it matters
Pooled-testing theory for heterogeneous risk. If GPTA were optimal, the best nested procedure would be a closed-form
pairing rule plus an ordering problem. A counterexample shows the optimal procedure has to choose pairs adaptively.

## Why an agent can win here (§5)
The counterexample needs N = 7 with mixed p values and a DP over all nested procedures without any fixed order. No
published work ran that DP. With exact rational arithmetic it takes minutes, and the result is checked by brute
force in seconds.

## Where things stand
F01 (`CANDIDATE_COUNTEREXAMPLE`): p = (3/10 x4, 3/8 x3). The optimum over all nested procedures is
33126821/5120000. The best GPTA over all 5040 orders is 33135893/5120000, so the gap is 567/320000. An explicit
decision-tree certificate is checked by an independent exhaustive simulator. N <= 6 shows no violation on any
instance checked (F02). In every instance checked, the nested optimum equals the best adaptive pairwise procedure
(F03), which suggests a corrected conjecture. Baseline reproduced (F04). Open risks: (1) the published IEEE TIT 2026
text has not been read; (2) the conjecture may intend an adaptive reading of "order".

## Findings
| finding | label | one-line claim |
|---|---|---|
| F01 | CANDIDATE_COUNTEREXAMPLE | N=7, p=(3/10 x4, 3/8 x3): OPT_nested < min_order GPTA by 567/320000 (exact) |
| F02 | OBSERVED_PATTERN | no violation for N<=6 on exact grids and random samples |
| F03 | OBSERVED_PATTERN | OPT_nested = best adaptive pairwise procedure in every instance checked (N<=10) |
| F04 | REPRODUCED_BASELINE | Malinovsky 2020 Table 1, Huffman bound and Yao-Hwang reproduced exactly |

## Next gate
Read the published TIT 2026 version, Skorniakov MCAP 2025 and the 2025 encyclopedia entry. Write a
statement-fidelity memo. Done when no source already reports the counterexample or defines GPTA adaptively.

## Existing material elsewhere in the repositories
None.
