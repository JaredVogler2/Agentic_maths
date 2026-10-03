# F01 Exact reset map for all n and reproduction of the published 2-/3-worker baselines

Opportunity: PS-L025 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
For the no-station bucket brigade with constant speeds v_1..v_n, instantaneous walk-back and blocking
(definition: ADLM 2026 [S1], Sec. 1.2), writing r_j = v_j / v_n and x_1 = 0, the reset map is
**x'_{i+1} = min_{j >= i} ( x_j + r_j (1 - x_n) ),  i = 1..n-1.**
Proof (short): between resets worker n moves linearly; by downward induction the trajectory of worker i is
y_i(t) = min(x_i + v_i t, y_{i+1}(t)), because y_{i+1} is concave piecewise linear and the gap
y_{i+1}(t) - (x_i + v_i t) is concave and starts >= 0, so once negative it stays negative (a blocked worker
stays blocked until the reset); the reset time is T = (1 - x_n)/v_n. Unrolling gives the min over j >= i.
For n = 3 this coincides with ADLM Lemma 2.1 (cases (1)-(4)).

Reproduced with this map (exact or certified):
- ADLM Theorem 1.3 (v3 <= v2 < v1): 900 random rational starts at three speed vectors all reach the standard
  3-cycle exactly; the theta-cycle is exact; exact enumeration of all isolated periodic orbits of period <= 6 at
  v = (3,2,1) gives exactly {fixed point, standard 3-cycle, theta-cycle (theta = 3/5, phi = 4/5)}, matching
  "There is no other asymptotic behavior" up to period 6.
- BBE99 Region 2 alternation (0, r1/(r1+1), 1) <-> (0, 0, r1/(r1+1)) at two speed vectors (exact cycle, spectral
  radius r1 < 1); Region 1 convergence at two speed vectors (one outside v1<v2<v3).
- BBE99 Sec. 5 list of 89 limit-cycle lengths along r2 = 0.75, r1 = 1.2..10.0: **all 89 values reproduced**
  (87 with burn-in 5e4, the two longest, 20345 at r1=1.3 and 18761 at r1=2.0, with burn-in 4e5). Short cycles
  (<= 400) were confirmed exactly (exact periodic point of the composed affine map, closure checked).
- Not reproduced: ADLM Sec. 3.1 "cycle of length 63,667" at v = (1.2, 3, 1): from 8 starts we saw the 3-cycle (2)
  or no period <= 150,000 (6). The paper says only "there are initial positions for which", so this is
  inconclusive, not a contradiction.
- Minor erratum observed in ADLM (proof of Thm 1.3, p. 7): the printed order "f(0,θ)=(θ,1), f(θ,1)=(φ,φ),
  f(φ,φ)=(0,θ)" is not the map's order; exactly, f(0,θ)=(φ,φ), f(φ,φ)=(θ,1), f(θ,1)=(0,θ). The cycle as a set
  (as stated in Thm 1.3(iii)) is correct. Cosmetic.

## Evidence
work/A1_exact_reset_map/: bb.py (map), baseline3.py/.out, baseline3b.py/.out, regionk2.py/.out, longcycles.py/.out,
enum_cycles.py (+ `python3 enum_cycles.py 6 3 2 1`).

## Verification
verification/verify_all.py V1 (closed form == independent event-driven ODE simulation on 3000 random rational
instances, n = 2..6; mutated no-blocking map rejected on 811), V2 (ADLM Lemma 2.1 transcribed literally ==
event sim on 3000 instances), V3 (standard and theta cycles exact on 4 speed vectors). Float period detection
(Region k long cycles) is numerical only. All checks written by one agent: correlated evidence.

## Novelty
Novelty class: rediscovery / reproduction (the min formula is implicit in BBE96/ADLM; not claimed as new).

## Caveats and open questions
Long-cycle lengths are float-detected (tolerance 1e-9).

## Provenance
Run claude/jolly-faraday-7qhvlh, deep-dive agent, 2026-10-03. Reproduce: `python3 verification/verify_all.py`.

## Promotion
Not promoted (baseline).
