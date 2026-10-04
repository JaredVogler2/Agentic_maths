# F04 Public BBR (20-minute budget) does not close Otto instance_n=1000_26

Opportunity: PS-L015 · Date found: 2026-10-04 · Label: `INFEASIBLE_WITH_CURRENT_RESOURCES` · Track(s): P

## Claim
On Otto SALBP-1 instance_n=1000_26 (c = 1000, 1000 tasks, 1126 arcs; 2013 xlsx interval [515, 532]; current status
per instance unknown, F01), the public backtracking BBR code (STATE_SPACE 2e7, 1 core, 1200 s limit) stopped after
428 CPU-s ("DID NOT VERIFY OPTIMALITY", exit 1, after repeated heap resizing; state space exhausted, not the time
limit). Root lower bounds: 502 (LB1), 509 (LB2), 515 (bin-packing) — no improvement over the 2013 LB. Claimed
incumbent 531 (one below the 2013 UB 532) but the code does not print the improved assignment (F02), so the only
independently checked assignment has 540 stations (MHH heuristic, checked: 1000 tasks, 1126 arcs, 540 stations).
Negative pilot: no closure, no certified improvement.

## Evidence
`work/A3_bbr_open_attempt/bbr_bt_1000_26_1200s.out`; checker run in LOG.

## Verification
Checker on the 540-station assignment only. The 531 claim is unverified solver output (`EXPERIMENTAL_SIGNAL` level
at most) and is not reported as an upper bound.

## Novelty
None. Morrison et al. 2014 used 3600 s and a larger state space and solved 350/525; whether this instance is among
them is unknown.

## Caveats and open questions
A larger state space (machine has 15 GB) and the memory-saving setting could run longer; this would still be far from
PrecPack's engineering.

## Provenance
claude/jolly-faraday-ydip6g, 2026-10-04. Reproduce: `work/A3_bbr_open_attempt/README.md`.

## Promotion
Not promoted.
