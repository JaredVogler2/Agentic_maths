# F04 ipcsp's IP objective counts same-species Buckingham self-image energy twice (constant offset)

Opportunity: PS-L081 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P, O

## Claim
In lrcfmd/ipcsp (commit 21b5e45), `integer_program.py` adds, for each same-species Buckingham pair type, the diagonal
term `x_i * x_i * buck[i, i]` with weight 1, where `buck[i, i]` (matrix_generator.BuckinghamTwoIons) is the full sum
over the ion's periodic images; the periodic energy per ion is 1/2 of that sum. (Coulomb diagonal terms use a kernel
with a built-in 1/2 and are correct.) Hence IP objective = true energy + sum over same-species ions of 1/2 x
self-image Buckingham sum. This is a constant for a given cell and composition, so the argmin (and every certified
allocation) is unaffected; only reported IP objective values are shifted. For SrTiO3 Z=1, a=3.9: offset
3 x 1/2 x (-0.2254534) = -0.338180 eV; true energy -158.419666 vs IP objective -158.757846, which matches the
published IP values -158.758 (ipcsp typical_results summary, quantum_SrTiO3 target) and -158.76 (arXiv:2604.23921,
Table 2, which lists it as "Ground truth" next to GULP-relaxed values for other rows).

Second, smaller discrepancy: GULP single-point energies of the same allocations are lower by 0.001435 eV per formula
unit (scaling exactly with the Coulomb energy); a single Coulomb constant 14.39975840 eV A reconciles all three
published GULP values (Z=1, 8, 27), vs 14.39964535 used by ipcsp.

## Evidence
Code reading (integer_program.py lines building the Buckingham part; matrix_generator.py BuckinghamTwoIons);
`verification/check_energy.out` V2, V3.

## Verification
Independent checker computes both conventions; V3 reproduces -158.758 to 2e-4 (published rounding). Not checked by
running ipcsp itself (needs Gurobi/numba). Agent-only, correlated evidence.

## Novelty
Novelty class (§10): correction of a published claim (minor, code-level: affects reported IP objective values only,
not the Nature paper's GULP energies or its optimality certificates).

## Caveats and open questions
Whether the Nature paper prints IP objective values anywhere was not re-checked (paper not re-read this run). Reporting
this upstream would be a public action requiring owner authorisation.

## Provenance
Run claude/jolly-faraday-rc4neg, 2026-10-03. Reproduce: `cd verification && python3 check_energy.py`. Private.

## Promotion
Not promoted.
