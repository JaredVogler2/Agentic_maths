# PS-L024 verification spec

## Object checked
A certificate (`work/A2_exact_certification/certs/<case>_<criterion>_L14.json.gz`) contains: rational parameters
(λ1, λ2, µ1, µ2, β1, β2, h1, h2, K1, K2, p), box size L, boundary rule `block`, criterion (average, or discounted with
rate α ∈ {1/10, 1/100}), a stationary policy (one action ∈ {1, 2} per state of {0..L}²), exact rationals f (relative
values w with w(0,0) = 0 and gain g, or discounted values v), and claimed strict violations.

## Model (Zayas-Cabán & Cochran 2023, Section 3 and operator T, p. 836; N = 1)
Events in state (x1, x2): arrival to 1 (λ1), arrival to 2 (λ2), abandonment at 1 (x1β1), abandonment at 2 (x2β2), and
under action 1 with x1 ≥ 1 a station-1 completion (µ1; to (x1−1, x2+1) w.p. p, to (x1−1, x2) w.p. 1−p), under action 2
with x2 ≥ 1 a station-2 completion (µ2, to (x1, x2−1)). Cost rate (h1+β1K1)x1 + (h2+β2K2)x2 (abandonment lump costs
in expectation, exactly as in T). Under action 1 with x1 = 0, or action 2 with x2 = 0, the server idles (T's
min{x_c, a_c} term).

Truncation `block`: arrivals that would leave {0..L}² do not occur; a station-1 completion that would be routed to a
full station 2 (x2 = L) leaves the system. Only states on the top/right edges are affected.

## Checks (`verify_certificates.py`, standard library only, no solving)
(E) evaluation equation at every state; (O) no action strictly better at any state (so (g, w) solves the ACOE, or v
the DCOE, of the truncated MDP and the policy is optimal); (I) the action-independent events make the chain
irreducible (needs λ1, λ2, β1, β2 > 0), so at a state where one action is strictly better, every optimal stationary
policy uses it; (V) each claimed violation has the strict sign pattern; (S) a rescan of [1, 8]² reproduces exactly
the claimed list. The script prints the counts of states, equations, optimality checks, claims and scanned states.

Why (I) gives uniqueness. Average cost: for any stationary π′ with stationary law ν′ (full support by
irreducibility), g′ − g = Σ_y ν′(y)[(Q_{π′}w)(y) − min_a (Q_a w)(y)] ≥ ν′(x)·gap(x) > 0 if π′ uses the strictly worse
action at x. Discounted: v′ − v = (αI − Q_{π′})⁻¹ d with d ≥ 0, d(x) > 0, and the resolvent has positive diagonal.

## Boundary of the conjecture
At (x1, 0) the action is station 1 (non-idling, Prop. 4.1(2)); at (0, x2) station 2. The x1-half from (x1, 0) needs
station 1 at (x1+1, 0): forced, holds. The x2-half from (0, x2) needs station 2 at (0, x2+1): forced, holds. Serving
an empty station is idling, which is never strictly optimal (Prop. 4.1(2); our certificates also satisfy (O) with the
non-idling action at every boundary state). So violations can only be interior; the verifier only accepts interior
claims.

## Negative controls (`negative_controls.py`)
Nine mutations of the C1 average-cost certificate must be rejected: w(1,1) perturbed by 10⁻⁹; g perturbed by 10⁻¹²;
policy flipped at (1,1) and at (2,1); wrong half claimed; a non-violating state claimed; the violation hidden (the
rescan catches it); a parameter changed; an average certificate relabelled as discounted. Positive controls: the
Theorem 4.5 and 4.6 baseline certificates pass with all 196 interior actions equal to 2 and 1 respectively.

## Truncation bound (discounted criteria only; `truncation_bound.py`)
For α > 0 the discounted claims are lifted to the infinite-state model by an exact error bound (lemma in the script's
docstring): the truncated and infinite models coincide until the state first has x1 = L or x2 = L; before that
S = x1 + x2 ≥ L must occur, and S is dominated by an M/M/∞ process Z (birth Λ = λ1 + λ2, death k·min(β1, β2)); all
discounted costs from |y| ≤ 2L are ≤ B(2L); so |v − v_L|(x) ≤ B(2L)·E_{|x|}[e^{−ατ_Z(L)}], the Laplace transform
being an exact product of first-passage factors φ_k. Δ is a combination of v at four states with weight ≤ 2(µ1+µ2).
The script recomputes v_L exactly at the chosen L, re-checks it with `check()` above, and then compares |Δ_L| with
the bound in exact rationals. Assumptions a red team should attack: (i) the pathwise domination S ≤ Z (birth-death
comparison with unbounded rates; non-explosive); (ii) that the infimum over all non-anticipating policies is
attained/approached by policies that can be run in both models with the same clocks; (iii) the claim that rates
differ only on the edges x1 = L or x2 = L of the block rule.

## What is NOT verified here
The infinite-state model under the AVERAGE criterion, and discounted claims whose bound is not small enough
(C5 and D2 at L = 30; see `truncation_bound_L30.out`). For those, truncation robustness is evidence only: exact Δ at the claimed states agrees between
L = 14, 20, 30 (block) to the printed precision, float values at L = 40, 80, 160 agree, and smoothed-rate truncation
(a different rule that perturbs all rates by O(x/L)) converges towards the same values as L = 80, 160, 320
(`work/A3_sweep/srt_convergence.out`). An average-cost truncation argument is the next gate.

## Re-run
```
cd publication_scout/opportunities/PS-L024_tandem-abandonment-switching-curve/verification
python3 verify_certificates.py      # 39 certificates, 8775 states, 40 claims
python3 negative_controls.py        # 9/9 mutations rejected + 2 positive controls
TB_L=30 python3 truncation_bound.py # C1-C6, D1, D2: 16/19 discounted claims lifted (~15 min, 1 core)
TB_L=20 python3 truncation_bound.py P46 P54 P55   # 8/8 lifted
```
