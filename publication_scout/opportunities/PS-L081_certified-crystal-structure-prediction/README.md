# PS-L081 Certified crystal structure prediction (lattice-allocation integer programs)

**Status:** parked · **Track(s):** P, O · **Ladder level:** 2 · **Label:** `REPRODUCED_BASELINE` · **Portfolio role:** none

## The question
Extend the integer-programming optimality certificates of Gusev et al. (Nature 619, 68-72, 2023) to new compositions
with symmetry-reduced encodings, open-source solvers and rigorous discrete-to-continuous gap bounds.

## What was found (2026-10-03)
- F01: SrTiO3 g=4 P1 optimum reproduced by exhaustive enumeration (2,382,660 allocations): -158.4196662083 eV, ideal
  perovskite, unique up to translation, gap 4.87 eV; independent checker + second enumeration + controls pass.
- F02: HiGHS (open source) certifies SrTiO3 2x2x2 (P23, 66 s) and 3x3x3 (Pm-3m, 208 s) optima.
- F03 (negative): HiGHS with McCormick linearisation cannot close the gap on the 5-atom P1 instance in 500 s.
- F04: ipcsp's IP objective counts same-species Buckingham self-image energy twice (constant offset, -0.338 eV per
  SrTiO3); explains the published -158.758 vs true -158.420. GULP uses a Coulomb constant 14.3997584.
- F05: 62/246 ipcsp orbit files are refinements of the true space-group orbits (coordinates >= 1 not wrapped),
  including 6 Table-1 settings (Y2O3, Y2Ti2O7/MgAl2O4 at g=16, MgAl2O4 F-43m, garnet). Published optima stay valid.
- F06: direction open as of 2026-10-03, but the lead's "symmetry reduction as future work" premise is stale.
  Red team added the missed exact lattice-ordering literature (Huang et al. 2016, Larsen et al. 2018, pymatgen
  EwaldMinimizer) and recent heuristics (GOAC 2025, Saquai et al. May 2026).
- F07 (red team, re-run by finalizer): a complete orbit enumeration (C++, no energy pruning) certifies MgAl2O4_4 and
  SrTiO3_5 (published Gurobi 5326 s and 5263 s) in about 3.5 s, and SrTiO3_2 in 0.013 s. Certification in symmetric
  cells is easy; P1 is not.
- F08: without the closeness (hard-core) rule the energy is unbounded below (-301 eV vs -158.42 on the g=4 grid), so
  any discrete-to-continuous gap bound must keep it.

## Decision
PARK (reason revised after `red_team/RED_TEAM_2026-10-03.md`, verdict SURVIVES_WITH_CORRECTIONS). Not because open
tools are too weak (F07 refutes that for symmetric cells) but because certified optima in fixed symmetric cells are
cheap and of low novelty, P1 is hard for every method, the gap question needs the hard-core constraint, and new
compositions need a chemist. Possible track-O output: reproducibility/benchmark note (owner decision). All checks
are agent-written (correlated evidence). See `deep_dive.md`, `STATUS.md`.

## Layout
`lead.md`, `deep_dive.md`, `literature/sources.md`, `reproduction/REPRODUCTION.md`, `work/` (A1 enumeration, A2 orbit
audit, A3 HiGHS IP, ipcsp_src = clone of lrcfmd/ipcsp, MIT), `verification/check_energy.py`, `red_team/`, `work/RT_*` (red-team re-implementations), `work/FZ_verify` (finalizer re-run),
`findings/F01..F08`.
