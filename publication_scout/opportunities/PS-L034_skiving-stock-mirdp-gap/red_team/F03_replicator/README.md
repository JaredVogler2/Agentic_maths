# F03 red-team replicator (2026-10-03)
Written without reading the discovery agent's work/ code.
1. `g++ -O2 -o enum_ip enum_ip.cpp && ./enum_ip 3 16 2 8 > resid.txt 2> enum_ip.log` (5 s): all multisets, exact z by bitmask subset DP,
   certified skip when sum(l) <= L(z+1) (dual u = l/L).
2. `python3 lp_certify.py resid.txt full_result.json` (5.5 min, 1 core): exact rational dual certificate b.u <= z+1 for every residual,
   dual feasibility checked by exact unbounded-knapsack DP over ALL packing patterns.
3. `g++ -O2 -o zdump_bin zdump.cpp && python3 controls.py` : negative controls (needs resid.txt at /tmp/claude-0/rt34/resid.txt).
4. Boundary probe (outside the claim): `./enum_ip 3 13 9 9` then lp_certify -> probe_n9.log.
