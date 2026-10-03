# F03 Rigorous certificate: {7,9,14,32,37} is the unique loss-minimising radial configuration of case33bw over ALL AC solutions

Opportunity: PS-L079 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
Data: MATPOWER case33bw exactly as distributed (rational inputs), constant-power loads, slack voltage 1 p.u., no line
limits. Decision space: the 50,751 spanning trees (F02). Objective: active losses = slack injection - total load.
Combined with the red team's independent Krawczyk enclosure (below), the optimal loss lies in
[139.551347221053, 139.551347231650] kW.
(a) Existence: the configuration with open branches {7,9,14,32,37} has an AC power-flow solution with loss in
[139.551347167774, 139.551347274333] kW, min|V| >= 0.937819116 and max|V| <= 1 (Brouwer test of the BFS fixed-point
map on a box of radius 1e-9 p.u., complex ball arithmetic, 128 bits).
(b) Lower bound: for every tree T and every AC solution of T (not only the operating one; no voltage-limit
assumption), loss >= LB(T), from a monotone branch-flow bound iteration in outward-rounded ball arithmetic. For all
50,750 other trees LB(T) > 139.551347274333 kW; for the winner LB = 139.551347221053 kW.
Hence, for any voltage limits that the winner's solution satisfies (in particular 0.90 <= |V| <= 1.05 or 1.10, or no
limits), {7,9,14,32,37} is the unique optimal configuration and the optimal loss lies in [139.551347221053,
139.551347274333] kW. Computationally certified (finite exhaustive check with rigorous arithmetic).

## Evidence
`verification/certify.py` (log `verification/certify33.log`, 8 s): "LOWER-BOUND PASS: trees checked 50751 {EXCLUDED:
50750, INFEASIBLE: 0, BOUND: 1}" and "CERTIFIED: unique optimal tree [7, 9, 14, 32, 37]". Mathematical basis (docstring
of certify.py): with receiving-end flows P_r, Q_r >= 0, v_parent = v_child + 2(r P_r + x Q_r) + |z|^2 l and
l = (P_r^2+Q_r^2)/v_child, so upper bounds on v and lower bounds on P_r, Q_r, l propagate and stay valid when
iterated from l >= 0.

## Verification
- Soundness cross-check: `verification/lb_vs_nr.py` (log `lb_vs_nr33.log`) computes LB for all 50,751 trees; LB <= NR
  loss up to NR float error (max excess 3.5e-7 kW, all arbitrated in favour of LB by the 50-digit BFS, F02); median
  NR - LB gap 2.4e-10 kW, i.e. the bound converges to the operating-point loss.
- Independent existence enclosures for the runner-up (139.978168601-139.978168706 kW) and third (140.279010199-140.279010307 kW).
- Negative controls `verification/negative_controls.py` (log `negative_controls33.log`): 4 run, 4 behave as required
  (shifted box rejected; runner-up cannot be certified; perturbed data moves the enclosure by 29.5 kW; non-spanning set rejected).
- Independent replication by the red team (blind, written before reading discovery code;
  `red_team/replication/rt_replicate.py`, `rt_part2.py`, logs `rt_replicate33.log`, `rt_part2_33.log`): a different
  existence method (Krawczyk operator on the 64 real rectangular-voltage unknowns of the bus-injection equations, arb)
  is contained at radii 1e-10, 1e-12 and 1e-13, giving loss [139.551347210457, 139.551347231650] kW and
  Vmin >= 0.937819116; a separately derived and coded receiving-end branch-flow LB gives 139.5513472210534 kW for the
  winner and LB > U for all 50,750 other trees (50,751 objects checked). The red team also checked the derivation,
  the Brouwer inclusion, the outward rounding (`lower()`/`upper()` return exact point balls) and the loss identity
  (Tellegen) by hand and found no bug.
- The 3,226 "NR below LB" count uses the convention LB > NR + 1e-9 kW; with a direct float comparison it is 12,613
  (same maximum 3.48e-7 kW); all are NR float error (F02).
- Margin: runner-up minus winner = 0.4268 kW, about 4e6 times the width of the certified interval.
Two implementations by different agents, by different existence algorithms; all agent-written (correlated
verification, not independent human verification); the arb library (FLINT) is third-party and shared by both.

## Novelty
The optimum itself is known (F01: Morton & Mareels 2000; S1; Bohigas-Daranas et al. arXiv:2511.22957, brute force,
float). The bounding technique is not new: the monotone branch-flow bound belongs to the known existence/uniqueness
literature on radial load flow (Chiang & Baran, IEEE Trans. Circuits Syst. 37 (1990) 410-416; Wang, Bernstein, Le
Boudec, Paolone, arXiv:1602.08372; both at search-snippet level only). Any write-up must cite these; the contribution
is applying the bound as an all-tree, all-solution certificate, not the technique. We found no published certificate covering all AC
solutions with rigorous arithmetic (searches in `work/SEARCH_LEDGER.md`, snippet/abstract level; Jabr 2012 and
Taylor-Hover 2012 not read). Novelty class (§10): stronger or certified verification of a known claim.

## Caveats and open questions
Certificate is for the MATPOWER variant of the data; other circulating variants (S1 footnote 3) are not covered. Loads
are constant-power; ZIP loads, line limits or DG change the problem. The LB argument needs nonnegative loads and r, x >= 0
(true here).

## Provenance
PS-L079 deep-dive agent, run claude/jolly-faraday-03q2px, 2026-10-03. Reproduce (from the opportunity folder):
`python3 verification/certify.py work/data/case33bw.m work/A1_enum33/trees33.json work/A1_enum33/nr33.json 3`.
Disclosure status: private.

## Promotion
Not promoted (it is a component of the benchmark-suite unit, not a unit on its own).
