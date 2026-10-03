# PS-L041 reproduction

Run 2026-10-03 (claude/jolly-faraday-hmxakl), Python 3 standard library only, container with 4 shared CPUs.

Command: `python3 reproduction/build_baselines.py` (output `reproduction/build_baselines.out`).

| instance (source) | published count | brute force (all n! matchings) | lattice (rotation) counter |
|---|---|---|---|
| A351413 Latin n=2,3,4,5,6,7 (OEIS %e lines) | 2,3,10,9,48,61 | 2,3,10,9,48,61 | same |
| Ong et al. 2025 n=7 | 81 | 81 | 81 |
| Ong et al. 2025 n=9 | 365 | 365 | 365 |
| Ong et al. 2025 n=11, 13, 15 | 1690, 7123, 27059 | skipped (n > 9) | 1690, 7123, 27059 |
| power-of-2 Latin G(2), G(4), G(8) (Thurber 2002 G(n) as described in A371810; woman rank = n+1-man rank) | 2, 10, 268 (A005154) | — | 2, 10, 268 |

Also reproduced by search (not from a published instance): an order-4 instance with 10 and order-5 instances with 16
(SA `work/A1_backtrack_sa/sa.c` in seconds; CP-SAT `work/A4_cpsat/n4k10.txt`, `n5k16.txt`, `n5k16_v2_5.txt`), and
CP-SAT proofs that no order-3 instance has 4 and no order-4 instance has 11 stable matchings (M(3)=3, M(4)=10;
`work/A4_cpsat/v1_calibration.out`, `v2_calibration.out`).

Exact arithmetic: all counts are integers from exhaustive enumeration; no floating point is involved.
Discrepancies: none. Trust: the baselines are strong enough to trust extensions (two algorithms agree on every
published instance).
