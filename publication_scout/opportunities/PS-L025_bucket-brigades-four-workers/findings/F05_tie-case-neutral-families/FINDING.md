# F05 Tie case v = (2,1,1,1): a continuum of neutral 4-cycles captures many orbits (Theorem A needs strict speeds)

Opportunity: PS-L025 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
In the no-station model (ADLM 2026 Sec. 1.2) with n = 4 and non-increasing but tied speeds v = (2,1,1,1):
(a) for every a = k/100, k = 1..99, the points (0,a,a) -> (1-a,1-a,1) -> (0,1-a,1-a) -> (a,a,1) (listing x2,x3,x4)
form an exact periodic orbit of period 4 (period 2 at a = 1/2). The orbit has opposite glue (gaps 1 and 3, then
2 and 4), and the family is a continuum of non-isolated periodic orbits;
(b) in exact iteration, 20 of 40 random rational starts (denominator 97) end after <= 500 resets on a member of this
family, not on the standard 4-cycle.
So the conclusion of Theorem A (F03: standard cycle or one of at most four isolated exceptional orbits) **fails when
v2 = v3 = v4**. The reason is that the opposite-glue face multiplier r2^2 equals 1. The strict inequalities in F03 are
necessary; a tie version (as in ADLM Thm 1.3, which allows v3 = v2) must include neutral families.
(a) is checked exactly at 99 points and holds for all a in (0,1) by a one-line affine computation (not written out).
(b) is a finite exact observation.

## Evidence
red_team/replication/rt_ties.py -> rt_ties.out (exact Fractions, red-team simulator rt_sim.py).

## Verification
Exact simulation with the red-team event simulator, which R1 checked against the closed-form map on 4000 instances.
Negative control: at strict speeds (2,11/10,21/20,1) the start (0,1/2,1/2) is not 4-periodic. Other tie cases
(3,2,2,1), (2,2,1,1) and (3,3,3,1) reached the standard cycle from 40/40 starts. Single implementation, single agent
(red team): correlated evidence.

## Novelty
Not searched specifically; it is a boundary remark on F03. Novelty class: new result (minor, boundary example).

## Caveats and open questions
Which tie patterns produce neutral families (presumably those making a face multiplier equal 1: r2 = 1, or
r1 r3 = 1, impossible when v1 > v4) is not classified.

## Provenance
Red-team agent, run claude/jolly-faraday-7qhvlh, 2026-10-03. Reproduce: `cd red_team/replication && python3 rt_ties.py`.

## Promotion
Not promoted (remark inside a paper built on F03).


## Update 2026-10-03 (run claude/jolly-faraday-ajtslt)
The tie phenomenon is now part of Theorem A′ (F07): the neutral family occurs exactly in the excluded case
v_2 = v_3 = v_4; at v_2 = v_3 > v_4 and v_2 > v_3 = v_4 the dichotomy holds. Confirmed exactly at 300 points across 6 speed
vectors by the F07 referee (`red_team/REFEREE_F07_2026-10-03.md`). The caveat "Theorem A needs strict speeds" is
superseded by that sharper statement.
