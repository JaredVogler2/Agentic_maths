# PS-L075 search ledger

| attack | method | domain covered | result | status |
|---|---|---|---|---|
| A1 | sweep of the binary flip-and-flow flows of Fernique 2022 (all explicit flows in lower_bound.sage + interstitial-type 0<->r8/r9 families + hexagonal), evaluated at r, s, s/r for all 164 cases (`work/A1_binary_flow_competitors/`) | all 164 cases; flows r6<->1 and rx<->r5 NOT included | reproduces the 45 + 16 published cases; open cases beaten: 16, 17, 18 (by triangulated b4/b5, not counterexamples), 78, 123 (non-triangulated b2 flows) | done |
| A2 | exact certificates for 78 and 123 (+ positive control 73) (`work/A2_b2_flow_certificates/`) | 2 cases | certified, see F01 | done |
| A3 | port of implicit r6<->1 flow | - | naive cell reading gives overlaps | dead for now (`work/A3_b6_flow/NOTES.md`) |
| A4 | small-cell periodic search, binary cells (n1, ns) in {(1,1),(1,2),(2,1),(1,3),(2,2),(3,3)}, SLSQP, 12 random restarts, Gauss-reduced lattice, translates |k|,|l| <= 2 (`work/A4_small_cell_search/`) | 17 open cases with A1 margin in (-2.5e-3, 0), 3 ratios each | see F03; the optimiser is weak (it does not reliably recover b2 with 6 discs), so a negative result here means little | done (exploratory) |
| A5 | exact algebraic certification + corona enumeration for all triangulated packings (`verification/exact_algebraic/`, 2026-10-03, run claude/jolly-faraday-8pbn9a) | cases 78, 123 only; centre types 1, r, s; all count vectors over 6 neighbour pairs with angle sum <= 2 pi (no parity filter): 2486/1212/741 (78), 2465/1227/733 (123); control s := r2 | exactly 2 admissible coronas per size in both cases; bounds B78 = 0.91020792247 (degree 4), B123 = delta_T (degree 11); competitors certified exactly (degree 16 / 88) | done (F04) |
| A6 | SLP (adaptive shrinking cell, LP per step + exact rescaling to feasibility, Gauss reduction) periodic search, deterministic seeds; phase 2: ternary flip-and-flow (2x1/1x2/2x2 supercells of the best cells, 1-2 size flips, jitter, 8% expansion) + ternary cells with 6 discs (`work/A6_ternary_slp_search/`, 2026-10-03, run claude/jolly-faraday-8pbn9a) | all 70 open cases except 78/123: every non-unary (n1,nr,ns) with 2-4 discs + ternary with 5 discs, 2N+2 starts each (18,620 runs); phase 2 on 67, 87, 90, 82, 127, 148, 157, 114, 85, 102, 134, 57 (1,284 runs) | no packing > delta_T + 1e-7 (only flag: case 16 = b4, known); delta_T re-found in the 11 cases with triangulated cell <= 5 discs; case 57 non-triangulated 5-disc near-tie at -8.9e-7; calibration: recovers b2 (6 discs) and the case-73 counterexample; see F05 | done |

Not yet tried: flip-and-flow started from the authors' own triangulated packings (c/packings3discs.py, cells larger than 5
discs), the flows A and B (bA, bB) at other ratios beyond the explicit rc/rb flows, and cells with more than 6 discs.
Small ternary cells (at most 5 discs; 6 for 12 near-miss cases) are covered by A6.
Margins (A1) of the closest open cases (competitor - δ_T): 67 -2.2e-4, 87 -2.8e-4, 90 -2.9e-4, 82 -4.9e-4, 127 -5.9e-4,
148 -9.5e-4, 157 -1.3e-3, 114 -1.3e-3, 85 -1.4e-3 (full list in `work/A1_binary_flow_competitors/compare_out.txt`).

| attack | method | domain covered | result | status |
|---|---|---|---|---|
| RT-F01P | red-team re-run (`red_team/replication_F01proof/`, 2026-10-03, run claude/jolly-faraday-8pbn9a): unpruned corona count-vector enumeration, arb 400 bits, asin formula; exact incidence cone extreme rays; LP soundness control | cases 78, 123: all m in N^6 with \|m\| <= 10 for centres 1, r, s (8007 each, 48,042 total); soundness control: all 164 csv cases (floating-point prefilter, tolerance 1e-6, then arb) | 78/123: exactly hexagonal + 1 special corona per size, as in Lemma 4; B78, B123 reproduced; 162/164 cases give bound >= δ_T, failures 49/147 are inconsistent csv rows | done (F06) |
