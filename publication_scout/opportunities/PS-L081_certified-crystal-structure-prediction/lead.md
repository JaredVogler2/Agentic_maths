# PS-L081 lead record

Source: `raw_leads.json` (scout_id TCPE-11, tier C, tracks P/O, scout_promise 3, safety PASS).

Title: Crystal structure prediction with optimality guarantees: extend the integer-programming CSP certificates of
Gusev et al. (Nature 619, 68-72, 2023, doi:10.1038/s41586-023-06071-y) with symmetry-reduced formulations, open
solvers and rigorous discrete-to-continuous energy gap bounds to new compositions.

Question (scout's wording): "For compositions beyond the five archetypes certified in Gusev et al. ... can one certify
the global minimum allocation (with fixed cell and force field) for further industrially relevant structure types ...
using symmetry-reduced encodings and open-source solvers, and bound rigorously the energy gap between the discretized
optimum and the continuous global minimum?"

## Corrections to the lead record (2026-10-03)
1. "Symmetry-reduced encodings" are not future work: the Nature code already constrains allocations to space-group
   orbits (`group` setting, orbit files CO{g}G{sg}.json; 13 of 16 Table-1 rows use a non-P1 group per the discovery run; ipcsp `typical_results/summary.txt` shows 15 of 16 non-P1 rows, Nature Table 1 not re-read). What the code
   ships is partly defective (F05: 62/246 orbit files are refinements, not orbits), but the idea is in the baseline.
2. The competing "Mathematical crystal chemistry" line (Koshoji; arXiv:2404.14181 -> PRMaterials 2024, 2503.20273 ->
   PRResearch 2025, 2606.07927) is rule-based GDP, not certified energy minimisation; it is not a direct competitor.
   The direct competitor/continuation is the Liverpool group itself (Gusev co-author of arXiv:2604.23921, Apr 2026).
3. ipcsp last commit 2023-05-15; README says the code will not be further updated.

## Comparative-advantage paragraph (§5)
An agent can cheaply re-implement the energy model from definitions, enumerate small instances exhaustively, audit
shipped data (orbit files, conventions) and run open solvers; this produced two code-level corrections and an
open-solver reproduction within one run. The advantage ends there: certifying new, larger compositions needs either
Gurobi-class nonconvex MIQP performance (open solvers are ~30-100x slower on our symmetric instances and fail on
P1 even at 5 atoms, F03) or new formulation research, and the scientific value is judged by chemists relative to a
fixed cell and force field. A rigorous discrete-to-continuous gap bound would require bounding the continuous global
minimum of a Coulomb-Buckingham energy over all configurations, which is a hard global-optimisation problem with no
cheap finite reduction visible.

## Red-team correction to the comparative-advantage paragraph (finalizer, 2026-10-03)
The sentence above that certifying larger compositions "needs Gurobi-class nonconvex MIQP performance" is wrong for
symmetric settings: a complete orbit enumeration certifies the hardest symmetric published rows (Gurobi 5326 s and
5263 s) in about 3.5 s on one core (F07; `red_team/RED_TEAM_2026-10-03.md` §2). The comparative advantage is therefore
real (score 3), but what it buys is cheap and of low novelty: exact open lattice-ordering methods exist since 2016
(`literature/sources.md` S14-S16). It remains true for P1 (F03; arXiv:2604.23921). The "gap bound" sub-question is
ill-posed without the hard-core constraint (F08).
