# F01 Exact N = 7 counterexample to Malinovsky (2020) Conjecture 2 (GPTA in its best order is not an optimal nested procedure)

Opportunity: PS-L062 · Date found: 2026-10-03 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Track(s): P

## Claim
Let N = 7 and p = (3/10, 3/10, 3/10, 3/10, 3/8, 3/8, 3/8). All p_i lie strictly inside
[1 - 1/sqrt2, (3 - sqrt5)/2] ~ [0.29289, 0.38197]. Then
* the minimum over all 7! initial orders of the expected number of tests of GPTA (Malinovsky 2020, Def. 1; the unit
  returned after "tested unit defective" stays at the front of the order) is exactly 33135893/5120000 = 6.47185410...;
* there is an explicit nested procedure (Sobel-Groll class) with expected number of tests exactly
  33126821/5120000 = 6.47008223..., which is also the optimum over all nested procedures (two independent DPs).
The gap is exactly 567/320000 = 0.001771875 > 0. Hence, under the stated reading of GPTA, Conjecture 2 ("the
generalized pairwise testing algorithm is the optimal nested procedure ... with respect to all possible testing
orders") is false for N = 7. Status: computationally certified (exact rational arithmetic, exhaustive over the 2^7
defect vectors and all 5040 orders); not reviewed by a human.

The same holds for every one of 500/500 random rational p vectors (N = 7) and 60/60 (N = 8) in the range (float
screen, gaps 1e-4..1.3e-3), and for 3432 of 6435 grid vectors (N = 7, p in {0.30,...,0.38}); homogeneous p never
violates (consistent with Yao-Hwang 1990).

Mechanism (from the optimal tree, `work/show_tree.py`): the optimum pairs a returned high-p unit (3/8) with a fresh
low-p unit (3/10), and pairs fresh units differently on the branch where nothing was returned. A fixed initial order
cannot make the partner depend on whether a unit was returned, so some branch ends up pairing like with like.

## Evidence
* Certificate: `../../verification/cert_N7_A.json` (explicit decision tree, produced by `work/extract_tree.py` from
  implementation A `work/nested_dp.py`).
* Checker: `python3 verification/verify_counterexample.py verification/cert_N7_A.json` (output
  `verification/verify_cert_N7_A.out`): enumerates 128 defect vectors, re-derives the nested bookkeeping, asserts
  legality of every test (proper subset of the contaminated set; subset of the binomial set otherwise), correct final
  classification, exact E[tests]; simulates GPTA for all 5040 orders x 128 vectors; prints VIOLATION CONFIRMED.
* OPT value reproduced by implementation C (`verification/opt_multiset.py`, multiset-state DP): 33126821/5120000.

## Verification
Three code paths written by the same agent in one session: A (bitmask DP + memoised GPTA recursion), B (direct
simulation of tree and of GPTA on all outcomes, no DP), C (multiset DP). A = B = C on the values above. Negative
controls (`verification/negative_controls.out`, 44/44): a no-violation N = 6 certificate gives "no violation";
three mutated certificates are rejected; Yao-Hwang homogeneous optimality reproduced for N = 2..9. Robustness to
the reading of GPTA (`work/gpta_readings.out`): returned unit to the front (R1), to position 1 (gap 1.77e-3), to
position 2 (gap 1.16e-2), to the end (gap 1.67e-2): violation in all readings. Correlated-evidence caveat: all
implementations come from one agent and share its reading of the definitions; no human or second agent has checked.

## Novelty
Malinovsky 2020 (arXiv:1805.01345v3, full text) states that only Conjecture 1 was empirically checked; Malinovsky &
Skorniakov (arXiv:2506.15797v1, full text, 2026-10-03) say "Conjecture 2 remains open". Citers (Semantic Scholar,
2026-10-03): Skorniakov MCAP 2025 (metadata only), TIT published version (metadata only). Searches for a
counterexample (2026-10-03) found nothing. Not read: published IEEE TIT 72 (2026) 1142-1148 text, Skorniakov MCAP
2025, Malinovsky-Albert 2025 encyclopedia entry. Novelty class (§10): correction of a published claim (disproof of a
published conjecture), pending the gaps above.

## Caveats and open questions
* Statement fidelity: the conjecture could be read as "some pairwise procedure using the Result-2 rule is optimal"
  (adaptive partner choice). Under that reading our data SUPPORT it (F03). The written definitions in both papers
  use a fixed initial order ("Let u_1..u_N be the fixed initial order"; "applied to the units ... arranged in the
  (as-yet unknown) optimal order"), so the fixed-order reading is the literal one. An expert must confirm.
* N = 7 is the smallest N with a violation on our grid and random samples (F02), but N <= 6 is not proved.

## Provenance
Agent session 2026-10-03 (branch claude/jolly-faraday-w0hui6), automated daily run; no owner direction on this
lead yet. Reproduce: `cd verification && python3 verify_counterexample.py cert_N7_A.json` (about 3 s). Disclosure
status: private.

## Promotion
Not promoted (it is the headline of PS-L062).

## Update 2026-10-03 (run claude/jolly-faraday-k2ueab)
* Blind replication (`red_team/blind_node_2026-10-03/REPORT.md`): a fresh agent, from the written statement only and
  without reading project code, in Node.js BigInt rationals (multiset DP + bitmask DP + tree walk), reproduced OPT =
  33126821/5120000, GPTA* = 33135893/5120000 (288 optimal orders, patterns ababaab and baabaab), built its own optimal
  tree (127 tests, all of size 1 or 2) and confirmed all 18 proper sub-multisets have no gap. Label raised to
  `INDEPENDENTLY_VERIFIED_CANDIDATE` (agents of one model family: correlated evidence).
* Red team (`red_team/redteam_minN_2026-10-03/REPORT.md`): a fourth OPT implementation in C (__int128) agrees; 13 GPTA
  variants evaluated; none consistent with the written Def. 1 reaches OPT.
* Statement fidelity (`red_team/STATEMENT_FIDELITY_2026-10-03.md`): FAITHFUL_UNDER_LITERAL_READING_ONLY. Under an
  order-preserving comparator reading the F01 point is not a counterexample (GPTA* < ONP*); under the adaptive pairing
  reading the conjecture is supported (F03). Note: arXiv v1 (2018) claimed Conjecture 2 "empirically verified for
  N <= 10"; removed in v2/v3. A write-up must disclose all three readings.
* Novelty (`literature/NOVELTY_REAUDIT_2026-10-03.md`): no prior report found; published IEEE TIT and ASMBI bodies
  still unread (blocked).
