# F04 case33bw: 6,071 radial configurations have no AC solution, and none admits min|V| >= 0.95 p.u.

Opportunity: PS-L079 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
For MATPOWER case33bw with slack 1.0 p.u. and constant-power loads: (a) exactly 6,071 of the 50,751 spanning trees are
certified to have no AC power-flow solution at all (the bound iteration of certify.py drives an upper bound on some
|V|^2 to <= 0). Polar NR fails on exactly these 6,071 trees and converges on all others; the backward/forward sweep
fails on 6,116 trees, namely these 6,071 plus 45 solvable trees that hit its 200-iteration cap (corrected after red
team; disclosed in `reproduction/REPRODUCTION.md`). (b) For every
tree, every AC solution has min|V| < 0.95 p.u.; the largest certified upper bound on min|V| over all trees is
0.941287133 p.u., attained by {7,9,14,28,32}. So loss-minimising reconfiguration of case33bw with a 0.95 p.u. lower
voltage limit (and slack 1.0) is infeasible. Computationally certified.

## Evidence
(a) `verification/lb_vs_nr.py` log `verification/lb_vs_nr33.log` ("INFEASIBLE certificates 6071 (of which NR converged: 0)").
(b) `verification/vlimit_infeasible.py work/data/case33bw.m work/A1_enum33/trees33.json 19/20`, log
`verification/vlimit095_33.log` ("trees checked 50751 certified infeasible ... 50751 not certified: 0").

## Verification
Float cross-check: max over NR-converged trees of min|V| is 0.941287133 (same tree). Independent red-team
re-implementation (`red_team/replication/rt_part2_33.log`): 6,071 trees with vU <= 0, every one a float-sweep
failure; 6,116 sweep failures in total (45 not certified infeasible); largest certified upper bound on min|V| 0.941287133
at {7,9,14,28,32}; all 50,751 trees have min V^2 < 0.9025 certified (50,751 objects checked). No third solver
(pandapower / continuation) was run on the infeasible trees. Agent-only (correlated).

## Novelty
Not searched specifically. Likely known informally (practitioners use 0.90 for this case). Novelty class (§10):
stronger or certified verification of a known claim (at best). Use: any paper reporting min|V| >= 0.95 for case33bw
with slack 1.0 and constant-power loads must use different data or a different model.

## Caveats and open questions
Only the 0.95 threshold was run; the infeasibility of (a) concerns these specific loads.

## Provenance
PS-L079 deep-dive agent, run claude/jolly-faraday-03q2px, 2026-10-03. Disclosure status: private.

## Promotion
Not promoted.
