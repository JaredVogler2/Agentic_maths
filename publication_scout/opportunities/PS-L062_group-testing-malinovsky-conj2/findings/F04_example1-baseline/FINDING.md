# F04 Baseline: Malinovsky (2020) Example 1 / Table 1, the Huffman bound and Yao-Hwang reproduced exactly

Opportunity: PS-L062 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
For q = (0.62, 0.62, 0.65, 0.68): all 12 GPTA values E_P(T) of Malinovsky 2020 Table 1 are reproduced to the 4
printed decimals (exact values, e.g. 2403067/625000 = 3.8449072 for orders 2, 5, 7, 9); the Huffman lower bound
3.7977344 of Comment 1(d) is reproduced exactly (296698/78125); the optimum over all nested procedures equals
3.8449072 = GPTA* (no violation at N = 4). Comment 1(e) of the paper prints "3.8454" for the optimal orders while
Table 1 prints 3.8449 for the same orders; our exact value 3.8449072 agrees with the table (3.8454 is the
Kurtz-Sidi ordered value in the E_Ne column for order 2, so the text appears to quote the wrong column).
Yao-Hwang 1990: for homogeneous p in {3/10, 1/3, 19/50}, OPT_nested = pairwise for N = 2..9; for p = 1/4 pairwise is
strictly beaten (N = 3..9); for p = 2/5 individual testing is optimal (Ungar).

## Evidence
`work/repro_example1.out`, `work/huffman_bound.out`, `verification/negative_controls.out`.

## Verification
Exact rational arithmetic; two OPT implementations agree (A, C).

## Novelty
Reproduction only. Novelty class: none (baseline).

## Caveats and open questions
The E_Ne (Kurtz-Sidi ordered nested) column was not reproduced.

## Provenance
Agent session 2026-10-03. Reproduce: `cd work && python3 repro_example1.py`.

## Promotion
Not promoted.
