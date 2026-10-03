# PS-L047 search ledger

| date | attack | region / parameters | method | outcome | where |
|---|---|---|---|---|---|
| 2026-10-03 | A1 FP Thm 6.6 | all tori a×b with 2 ≤ a ≤ b, ab ≤ 24; plus (5,5), (2,13), (3,9), (4,7) | matrix-free power iteration + directed-rounding Collatz–Wielandt, 2 threads | all FP Table-4 values reproduced; best lower bound 0.3808176864 (p,q,u,s,v)=(2,1,2,2,6); best upper 0.4575469308 (= Lundow) | work/A1_fp_transfer/runs, fp_bound_*.out |
| 2026-10-03 | A1 feasibility | family limits L(p,q), ansatz h̆(k)=kλ+c/k | float extrapolation | needs slab thickness ≥ 7–9 (≥ 2^49 states) to reach 0.441075: A1 dead | work/A1_fp_transfer/extrapolate.out |
| — | A2 Csikvári gap + certified monomer-dimer pressure | not started | — | parked (competitor announced 0.002775, He 2026 fn. 1) | deep_dive.md §5 |
| — | A3 He diagonal layers as lower bounds | not started; no comparison inequality known for the lower side | — | idea only | deep_dive.md §5 |
