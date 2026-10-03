# F05 Ternary small-cell SLP sweep and flip-and-flow restarts of the 70 remaining open cases: no further refutation

Opportunity: PS-L075 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim (observed, floating point, negative search result over a stated domain)
1. A sequential-linear-programming optimiser (adaptive shrinking cell; `work/A6_ternary_slp_search/slp.py`) was run on
   all 70 open cases other than 78 and 123. For each case it tried every cell composition (n1, nr, ns) with 2 to 4
   discs and at least two sizes (22 compositions), plus the 6 compositions with 5 discs that use all three sizes.
   Each composition got 2N+2 deterministic random starts (seed = 1000N + i), for 18,620 runs and 56 CPU-minutes in
   total. Phase 2 took 12 near-miss cases (67, 87, 90, 82, 127, 148, 157, 114, 85, 102, 134, 57) and re-optimised
   1,284 more starts. These came from 2x1, 1x2 and 2x2 supercells of the best sweep cells, with 1 or 2 discs changed
   in size (usually forced to use all three sizes), positions jittered and the cell expanded by 8%. Phase 2 also ran
   the 10 ternary compositions with 6 discs, 8 starts each.
   - No open case has a periodic packing found that beats δ_T by more than 1e-7.
   - The only flag is case 16. Its competitor is the triangulated binary b4 (0.920151), already explained in F03.
2. Calibration. The optimiser recovers the following from random starts:
   - hexagonal packing for 1 to 4 discs;
   - the case-73 counterexample (16/16 starts);
   - the 6-disc b2 competitors of F01 for cases 78 and 123 (7/16 and 6/16 starts; the A4 SLSQP search could not do this);
   - the triangulated ternary cells of cases 82, 87, 134 and 127 (11, 7, 4 and 1 of 16 starts).
   The sweep re-found δ_T to within 1e-12 in the 11 open cases whose triangulated cell has at most 5 discs:
   45, 68, 82, 83, 85, 87, 88, 102, 121, 127, 134. In those cases no other packing with a cell of at most 5 discs
   (6 for the phase-2 cases) came out denser. Pipeline controls: case 73 (a published counterexample) is flagged with
   margin +3.98e-3. Case 53 (proven ternary-optimal) is not flagged.
3. Near-tie, case 57 (two-corona; δ_T cell has 6+7+6 discs). A non-triangulated 5-disc cell with radii (1, 1, r, s, s)
   reaches 0.909382320, which is 8.9e-7 below δ_T = 0.909383211. It has 13 contacts, so it is not triangulated
   (that would need 15). It is jammed, and further polishing does not move it. Configuration:
   `work/A6_ternary_slp_search/analyse57_out.txt`. Supercell flips did not improve it.
4. In 24 cases the best small cell equals the A1 binary-flow competitor to within 4e-15. These are 16, 22, 48, 61, 67,
   71, 72, 75, 89, 91, 94, 103, 107, 114, 122, 125, 145, 147, 148, 150, 155, 156, 157 and 158. The cells are 2 to 4
   discs of two sizes, for example (1, s, s) for case 67 and (r, r, s, s) for case 114. So for these near-miss cases
   the published binary flows are also the best small cells found.

## Evidence
- Code: `work/A6_ternary_slp_search/slp.py`, `controls.py`, `search.py`, `phase2.py`, `analyse57.py`, `summarise.py`.
- Outputs: `controls_out.txt`, `sweep_[01].jsonl` (the best cell, its B, F and seed for each case), `phase2_[01].jsonl`,
  `control_{73,53}.jsonl`, `summary.txt` (the full per-case table).

## Verification
Floating point only. Nothing came within 1e-7 above δ_T, so no candidate needed an exact certificate, and
verify_packing.py / verify_packing_iv.py were not run. Those verifiers only support radii {1, s}; a ternary hit would
first need a 3-radius extension. This is a search outcome over the stated domain, not a theorem. A local optimiser can
miss the global optimum even inside the domain. The calibration in item 2 shows only partial recovery for 5-disc
cells (case 127 was found in 1 of 16 starts).

## Novelty
Novelty class: none (negative result / search record). The case-57 near-tie is an observation only.

## Caveats and open questions
- Not covered:
  - cells with more than 5 discs (more than 6 in phase 2), which includes the triangulated cells of 59 of the 70
    cases and every flow with a large cell;
  - the implicit r6<->1 and rx<->r5 flows, unless their optimum fits in 4 discs;
  - mixtures of large binary phases with the third size.
- The ternary compositions do much worse than the binary ones in most cases: the best ternary-composition margin is
  usually -1e-2 to -3e-2. This suggests competitors with all three sizes need large cells.
- A better attack would be:
  - SLP from the authors' triangulated packings themselves (parse `c/packings3discs.py`), with flip moves on their
    contact graphs;
  - 6- to 12-disc cells with many more starts, aimed at case 57 (the near-tie) and cases 67, 87 and 90;
  - extending the exact verifier to three radii.
- All evidence comes from agents of one model family and is correlated.

## Provenance
claude/jolly-faraday-8pbn9a (discovery agent), 2026-10-03. About 62 CPU-minutes on 2 cores.

## Promotion
Not promoted.
