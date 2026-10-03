# F08 Without the closeness (hard-core) rule the energy is unbounded below; any gap bound must keep it

Opportunity: PS-L081 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
The Buckingham pair term A exp(-r/rho) - C/r^6 with C > 0 (O-O: C = 175 in the ipcsp force field) tends to -infinity
as r -> 0, so the continuous fixed-cell problem has no global minimum unless the closeness constraint
(r_ij >= 0.75 (R_a + R_b)) is carried into the continuum. On the SrTiO3 g=4 P1 grid, dropping the closeness rule
lowers the minimum from -158.4196662083 eV to -301.0631249455 eV (O-O at 0.975 A).
The divergence is elementary analysis; the grid number is a computed control.

## Evidence
`work/RT_cpp_full_enum/run_g4_noclose_control.out` (all 152,490,240 placements enumerated, closeness off).

## Verification
Single agent-written enumerator (the red team's); the closeness-on run of the same code reproduces F01 exactly.
Correlated evidence.

## Novelty
Novelty class (§10): rediscovery (a standard property of Buckingham potentials); recorded because it fixes the
lead's frozen statement and kill criterion K3.

## Caveats and open questions
A gap bound E_discrete* - E_continuous* is only meaningful with the hard-core constraint; with it, the continuous
problem is a constrained global optimisation with no finite reduction found (K3 sub-goal dropped).

## Provenance
Red team, run claude/jolly-faraday-rc4neg, 2026-10-03 (`red_team/RED_TEAM_2026-10-03.md` §2, §5). Private.

## Promotion
Not promoted.
