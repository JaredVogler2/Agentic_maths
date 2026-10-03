# PS-L075 search ledger

| attack | method | domain covered | result | status |
|---|---|---|---|---|
| A1 | sweep of the binary flip-and-flow flows of Fernique 2022 (all explicit flows in lower_bound.sage + interstitial-type 0<->r8/r9 families + hexagonal), evaluated at r, s, s/r for all 164 cases (`work/A1_binary_flow_competitors/`) | all 164 cases; flows r6<->1 and rx<->r5 NOT included | reproduces the 45 + 16 published cases; open cases beaten: 16, 17, 18 (by triangulated b4/b5, not counterexamples), 78, 123 (non-triangulated b2 flows) | done |
| A2 | exact certificates for 78 and 123 (+ positive control 73) (`work/A2_b2_flow_certificates/`) | 2 cases | certified, see F01 | done |
| A3 | port of implicit r6<->1 flow | - | naive cell reading gives overlaps | dead for now (`work/A3_b6_flow/NOTES.md`) |
| A4 | small-cell periodic search, binary cells (n1, ns) in {(1,1),(1,2),(2,1),(1,3),(2,2),(3,3)}, SLSQP, 12 random restarts, Gauss-reduced lattice, translates |k|,|l| <= 2 (`work/A4_small_cell_search/`) | 17 open cases with A1 margin in (-2.5e-3, 0), 3 ratios each | see F03; the optimiser is weak (it does not reliably recover b2 with 6 discs), so a negative result here means little | done (exploratory) |

Not yet tried: ternary flip-and-flow from neighbouring ternary triangulated packings, the flows A and B (bA, bB) at
other ratios beyond the explicit rc/rb flows, larger cells, and ternary small cells.
Margins (A1) of the closest open cases (competitor - δ_T): 67 -2.2e-4, 87 -2.8e-4, 90 -2.9e-4, 82 -4.9e-4, 127 -5.9e-4,
148 -9.5e-4, 157 -1.3e-3, 114 -1.3e-3, 85 -1.4e-3 (full list in `work/A1_binary_flow_competitors/compare_out.txt`).
