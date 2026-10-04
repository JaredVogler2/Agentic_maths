# PS-L082 search ledger

## Data (downloaded 2026-10-04 from raw.githubusercontent.com/power-grid-lib/pglib-opf, branch master = v23.07)
sha256:
```
bd5c568621de65e4b0922317010868bc7fa94173807faa10ea8fdbbe77c28106  pglib_opf_case14_ieee.m
6e007be95df3f7171d0c9494c8cc3db1aca1a3a0f2073c3ffbfa43e7b0cd49a2  pglib_opf_case14_ieee__api.m
f79873ebac589619c45540e7b1020c1be1eae13f19b47af0925042c6a01f8f0a  pglib_opf_case14_ieee__sad.m
cae3290639d989731d32428aacf30c0b918bc91db73bc54791f3aa62d3f76c70  pglib_opf_case30_ieee.m
cadf7501a15c2d508820493cef6acc85757274197e74c40bcec4fc4ecf619e6f  pglib_opf_case5_pjm.m
6d4e93261d776c7165ed4cc167bd72ae54453ff62e585806b80d85fcb18e14d4  pglib_opf_case5_pjm__sad.m
```
Version diffs: `diff <(grep -v "^%" data/old/case14_sad_v21.07.m) <(grep -v "^%" data/pglib_opf_case14_ieee__sad.m)` (empty);
v19.05 differs only in angmin/angmax; api v21.07 vs v23.07 differs only in bus-6 Qmax/Qmin.

## Web searches (2026-10-04)
* "certified global optimality AC optimal power flow PGLib interval arithmetic rigorous lower bound verified" -> CS-TSSOS,
  IBP for SC-DCOPF (2511.15624), Gopinath-Hijazi 2022 benchmarking.
* "optimal power flow directed rounding verified SDP dual bound rigorous global optimality 2024 2025 PGLib" -> Oustry et
  al. PSCC 2022 (certified SDP bounds), Godard et al. QC-based B&B (HAL), Tang et al. 2025.
* "Oustry D'Ambrosio Liberti Ruiz AC optimal power flow conic relaxation iterative MILP" -> OJMO 2022 paper.
* arXiv abs page 2505.18435: only v1 (24 May 2025), no journal ref.

## Attacks
* A1 (`A1_pilot_case14/`): Shor SDP (real 2n lifting, Clarabel) + exact-rational Lagrangian certificate; SLSQP local
  solve with 1e-6 margins + Krawczyk/arb verification. Result: F03. Exact Fraction LDL^T scales badly (case30: 60x60
  matrix, see run_case30_ieee.log); replace by interval Cholesky (arb) for larger cases.
* Dead/unexplored: certified OBBT / spatial branching (A2) not started.
