# PS-L079 reproduction of the 33-bus DNR baseline (2026-10-03)

Data: MATPOWER `case33bw.m` (sha256 b40831eeb444669ae876e2996f0dda9f05cd83e81b314b8dfca51e4890cca95d), 33 buses,
37 branches (32 sectionalising + 5 ties = branches 33-37), 12.66 kV, 10 MVA base, constant-power loads 3715 kW /
2300 kVAr, slack |V| = 1.0 p.u. Branch numbering = MATPOWER row order (1-based), identical to the Baran-Wu numbering
used in S1.

Commands (from the opportunity folder, about 2 minutes on 1 core):
```
cd work && python3 A1_enum33/enumerate_trees.py data/case33bw.m A1_enum33/trees33.json
python3 A1_enum33/bfs.py data/case33bw.m A1_enum33/trees33.json A1_enum33/bfs33.json
python3 A1_enum33/nr_polar.py data/case33bw.m A1_enum33/trees33.json A1_enum33/nr33.json
cd .. && python3 verification/certify.py work/data/case33bw.m work/A1_enum33/trees33.json work/A1_enum33/nr33.json 3
```

| quantity | published (S1, MATPOWER) | ours |
|---|---|---|
| spanning trees | 50751 (Morton & Mareels via S1) | 50751 enumerated = 50751 matrix-tree (exact Bareiss) |
| base {33..37} | 202.670 kW | 202.6771 kW (BFS, NR, 50-digit BFS agree) |
| optimum {7,9,14,32,37} | 139.552 kW | 139.5513472 kW (certified, F03) |
| {7,9,14,28,32} | 139.976 kW | 139.9782 kW |
| {7,10,14,32,37} | 140.279 kW | 140.2790 kW |
| {11,28,31,33,34} | 146.832 kW | 146.8324 kW |

Two independent float implementations: BFS converged on 44,635 trees, NR on 44,680; on the 44,635 common trees
max |NR - BFS| = 2.1e-7 kW. Both fail exactly on the 6,071 trees that `verification/lb_vs_nr.py` certifies to have no
AC solution (BFS also hits its 200-iteration cap on 45 slowly converging, solvable trees).
Small third-decimal differences to S1 (202.670 vs 202.677; 139.976 vs 139.978; 139.552 vs 139.551) are unexplained
(S1 footnote 3 mentions a modified resistance; possibly a different data variant).
