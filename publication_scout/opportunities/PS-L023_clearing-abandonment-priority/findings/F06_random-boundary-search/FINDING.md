# F06 Random rational search on the (C) boundary: no counterexample; on the C1 boundary Δ(1,n) → 0 from above

Opportunity: PS-L023 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
(a) **Random boundary search (discovery tool).** 4,000 seeded random parameter points were drawn: rates are random
rationals p/q with 1 ≤ p, q ≤ 40 (range 1/40..40), and the binding parameter sits exactly on the (C) boundary or at
relative slack 10⁻⁶, 10⁻⁴ or 10⁻². Cases: γ1 = γ2 (2,000 points, seed 1), w1 = w2 (1,000, seed 2), and w1 ≥ w2 with
µ1 ≥ µ2 (O1; 1,000, seed 3). Each was screened in float64 on the box [0..30]² and the strips n ≤ 2000. 554 points
had min Δ < 1e−12 and were all re-checked in exact arithmetic (box 30² plus strips to 600, ≈2,040 states each). All
554 are exact ties (Δ = 0 at (1,1), C2 tight), with no negative value. No counterexample to (ii) or O1 was found.
(b) **C1 boundary asymptotics (float screen).** For γ1 = γ2 and w1µ1 = w2µ2 exactly, the 42 parameter pairs scanned
(µ1 ∈ {1.1, …, 20}, µ2/µ1 ∈ {1.01, …, 10}) all have Δ(1,n) > 0 for every n ≤ 20,000, decaying to 0. n²Δ(1,n)
converges to a positive constant when µ1/γ ≳ 3 and grows when µ1/γ < 2. This matches F07: on edge A,
Δ(1,n) = w2[r/(µ2+1) − M(n)] with M(n) increasing to its limit.

## Evidence
`work/A3_random_boundary_search/random_search.py` (results `results/{G_n2000_seed1, W_n1000_seed2, O_n1000_seed3}.json`,
runtime 37 s + 83 s + 26 s); `c1_boundary_strip_scan.py` with output `c1_boundary_strip_scan_output.txt`.

## Verification
Float screening only; every flagged point was decided exactly with gmpy2 rationals. The strip function was checked
against the box DP (max difference 2.7e−15). Points with float min Δ above 1e−12 were not re-checked exactly, so this
is an observation, not a certified statement for those points.

## Novelty
Novelty class: stronger verification of a known claim (observational). Not a result on its own.

## Caveats and open questions
Float screening can in principle miss a negative Δ smaller than about 1e−12 in magnitude, and the exact grids
F02/F03/F05 are the certified counterpart. The C1-boundary decay is the delicate regime: a counterexample to (ii) for
γ1 = γ2 would have to come from higher-order terms there, and F07 reduces edge A to a sequence inequality that the
symbolic check proves for n ≤ 16.

## Provenance
Agent session 2026-10-03 (PS-L023 research agent). Reproduce: `cd work/A3_random_boundary_search && python3
random_search.py G 2000 1 30 2000 && python3 random_search.py W 1000 2 30 2000 && python3 random_search.py O 1000 3 30
2000`. Disclosure status: private.

## Promotion
Not promoted.
