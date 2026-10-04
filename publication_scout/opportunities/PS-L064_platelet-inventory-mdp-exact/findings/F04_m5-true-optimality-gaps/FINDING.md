# F04 m = 5: true optimality gaps of the published Myopic and ADP policies and of the information-relaxation bound

Opportunity: PS-L064 · Date found: 2026-10-04 · Label: `EXPERIMENTAL_SIGNAL` · Track(s): P, O

## Claim
(Empirically estimated for ADP; exact for Myopic and for the LB looseness up to the LB's own Monte Carlo error.) On the
30 m = 5 settings behind S1's Table 3 (baseline intercepts c0 = 1.9, 3.1, 3.1, 2.5 with c1 ∈ {0, baseline, sens. 1-3};
κ ∈ {10,100} × θ ∈ {5,20,80}), using the exact optimum of F03:

| κ | quantity | min | mean | max |
|---|---|---|---|---|
| 10 | published ADP vs IR LB (Table 3 metric; we recover 7.23 mean / 22.49 max / 5.90 SD from the CSV with "ADP = best of iterations 0-10") | 2.36 | 7.23 | 22.49 |
| 10 | **true Myopic gap**, exact 100-period discounted cost from (0, 0) | 0.69 | 4.96 | 13.05 |
| 10 | **true ADP(best) gap**, published estimate vs CRN replica of the optimal policy | 0.95 | 3.73 | 12.05 |
| 10 | IR LB looseness (V* - LB)/V* | 1.22 | 4.34 | 9.66 |
| 100 | published ADP vs IR LB (Table 3: 2.9 / 5.9 / 9.7) | 2.87 | 5.79 | 9.73 |
| 100 | **true Myopic gap** (exact) | 6.82 | 20.68 | 37.78 |
| 100 | **true ADP(best) gap** (CRN) | 0.98 | 2.81 | 5.94 |
| 100 | IR LB looseness | 1.58 | 3.46 | 5.79 |

Observations:
1. Roughly half of the published ADP-vs-LB gap is LB looseness. The IR bound is below the certified V* in 36/36
   settings, as it must be.
2. The worst published case (κ = 10, θ = 80, logit sens. 3; 22.5% vs LB) is attributed in S1 §6.3.2 to "the quality
   of the lower-bound". That holds only in part. The LB is 9.66% loose, but ADP(best) is still about 12.05% above the
   optimum, and the exact Myopic policy is 12.22% above it. In that setting ADP does not beat Myopic.
3. In 6 of 30 settings the true ADP(best) gap exceeds 5%, all with θ = 80 or (κ = 100, θ = 80). In 7 of 30 the "best"
   ADP iterate is iteration 0, i.e. the Myopic policy itself. The final ADP iterate (iteration 10) is worse than the
   Myopic estimate in 9 of 36 settings.
4. Table 3's ADP row is recovered (to one decimal, except min 2.36 vs printed 2.3 and κ = 100 mean 5.79 vs 5.9) by
   taking the minimum simulated cost over iterations 0-10, evaluated on the same random numbers. That selection is
   optimistically biased. The Table 3 Myopic row is close to our recomputation but not equal (κ = 10: 2.4/8.6/22.8 vs
   2.4/8.7/22.9; κ = 100: 12.8/24.1/39.2 vs 12.8/23.6/37.8).

## Red-team correction (2026-10-04, `red_team/RED_TEAM_2026-10-04.md`)
The table above uses the wrong 30-setting subset. The Table-3 subset is the 5 Table-2 scenarios: baseline
endogenous, exogenous **empirical** (1.6/2.6/2.8/1.6) and the 3 sensitivities, **excluding exo-base**. That subset
reproduces S1 Table 3 exactly in all 16 cells (Myopic and ADP, min/mean/max/SD, both κ). The table above excludes
exo-emp instead. Corrected values (`red_team/rt_table3_subset.txt`; Myopic is CRN here, min/mean/max):
- κ = 10: true ADP(best) 0.95/3.66/12.05; LB looseness 1.31/4.40/9.66; Myopic 0.95/5.11/13.01.
- κ = 100: true ADP(best) 0.98/2.93/5.94; LB looseness 1.58/3.46/5.79; Myopic 6.66/20.31/36.30.
- ADP(best) > 5% in 5/30 settings. ADP(best) = iteration 0 in 7/30.

The worst case is unchanged and was re-derived independently: published 22.49% vs LB, LB looseness 9.662%,
ADP(best) 12.052%, Myopic (CRN) 12.379%. Wording changes:
- "ADP no better than Myopic" becomes "ADP(best) only about 0.3 pp better than Myopic (within MC error)".
- "splits into" becomes "is explained roughly half/half by". The three percentages are not additive: the LB is
  infinite-horizon, the costs are 100-period truncated, and the denominators differ.

## Evidence
`work/A1_exact_vi/m5_summary.csv`, `m5_summary.txt` (all 36), `m5_table3_comparison.txt` (30-setting subset),
`analyze_m5.py`. The published inputs are from the Figure 7 CSV of S2.

## Verification
- Exact parts (Myopic gap, V*, LB looseness) rest on F03's certified values. The Myopic 100-period cost comes from an
  exact finite-horizon policy evaluation; the CRN check agrees (exact 4.96% vs CRN 5.03% at κ = 10).
- ADP gaps use the published ADP estimates (1000 × 100 sample means; their CI half-widths are about 1%) paired with our
  replica of the same estimator under the exact optimal policy. Same seeds, so common random numbers. The paired
  difference has much smaller variance than either term, but no paired CI was computed because the per-replication
  ADP costs are not published.
- The authors' ADP code was not re-run. ADP policies are not in the repository (only the CSV of costs).
- All agent-produced (correlated). Not yet red-teamed.

## Novelty
No published true-gap numbers for these instances were found (deep_dive.md §2; S3 compared VI only with its own (s,S)
heuristics on 2 settings). Novelty class (§10): new result (benchmark), plus a partial correction of a published
interpretation (item 2).

## Caveats and open questions
- The gap for ADP(best) inherits the selection bias of the published "best iteration" (item 4). True ADP gaps of a
  pre-specified iterate are larger on average (final iterate: 4.64% / 3.01% mean).
- Gaps are for the start state (0, 0) and a 100-period horizon, matching S1's evaluation protocol. V*(0, 0) is the
  infinite-horizon value; the 100-period optimum is about 0.6% lower.
- Methods/benchmark result only. It says nothing about real hospital decisions (§3.2).

## Provenance
Run claude/jolly-faraday-7vsbpx, 2026-10-04. `python3 analyze_m5.py` regenerates the tables from `m5_results.jsonl`.

## Promotion
Not promoted. Together with F02 and F03 it is the core of a possible reproducibility/benchmark note.
