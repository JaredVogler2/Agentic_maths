# F05 Several ipcsp "space-group orbit" files are strict refinements of the true orbits

Opportunity: PS-L081 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P, O

## Claim
Of the 246 orbit files CO{g}G{sg}.json shipped with ipcsp, 62 do not equal the orbit partition of the g^3 grid under
the operations in G{sg}.txt (coordinates reduced mod 1); in every case the ipcsp blocks are a strict refinement (each
block lies inside one true orbit). Among the settings of the Nature paper's Table 1 runs: g8/206 (Y2O3_1,
Ca3Al2Si3O12_2): 17 blocks vs 15 orbits; g8/199 (Y2O3_2): 40 vs 28; g16/206 (Y2O3_3): 124 vs 93; g16/227
(Y2Ti2O7_2, MgAl2O4_2): 51 vs 45; g8/196 (MgAl2O4_3): 22 vs 20; g16/230 (Ca3Al2Si3O12_1): 62 vs 51. Unaffected:
all SrTiO3 settings (195, 200, 221) and g8/227. Cause (code reading, confirmed by witnesses): `generate_cubic_orbits`
wraps negative coordinates (x -> 1+x) but not coordinates >= 1, so images such as (1/8, 5/4, -1/8) are dropped.
Consequence: those IPs optimise over a superset of the G-symmetric allocations, so their certificates remain valid
(a fortiori) for the G-constrained problem when the optimum found is G-symmetric; but the stated "space group"
constraint and the IP sizes are not those of G.

## Evidence
`work/A2_orbit_audit/orbit_audit.py` -> `orbit_audit.out` (integer arithmetic, union-find, 246 files).

## Verification
`work/A2_orbit_audit/witnesses.py` -> `witnesses.out`: independent exact-Fraction search printing explicit witnesses
(point, operation, image in a different block) for all 6 affected Table-1 files; negative controls: 6 files reported
identical (g8/227, g8/195, g6/221, g6/200, g6/195) yield 0 witnesses over all op applications (98304, 6144, 10368,
5184, 2592). Agent-only, correlated.

## Novelty
Novelty class (§10): correction of a published claim (minor, code/data-level; does not invalidate published optima).

## Caveats and open questions
Re-use note (red team 2026-10-03): ipcsp `G227.txt` uses ITA origin choice 1; comparing against spglib's default
origin choice 2 fails spuriously. The red team reproduced all six affected counts from spglib operations
(`work/RT_orbits/rt_orbits.out`), with identical counts on the controls (correlated, agent-only evidence).
Whether the paper's text states orbit counts/IP sizes that would change was not re-checked. For g=6 with groups 227/230
the group does not map the grid to itself (1/4 translations); those files are restrictions, not orbits.

## Provenance
Run claude/jolly-faraday-rc4neg, 2026-10-03. Reproduce: `cd work/A2_orbit_audit && python3 orbit_audit.py && python3 witnesses.py`. Private.

## Promotion
Not promoted.
