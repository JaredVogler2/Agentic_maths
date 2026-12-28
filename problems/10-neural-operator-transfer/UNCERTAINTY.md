# When can a randomized model choice beat every fixed model despite score uncertainty?

[Problem](README.md) · [Exact calculation](scripts/uncertain.py) · [Certificates](results/uncertain.json) · [Adversary check](scripts/check_uncertain.py) · [Source audit](SOURCES.md)

**28 December 2026 UTC · Result for review.** A model lottery can beat the best fixed choice on every table consistent with four-decimal rounding of the archived RealPDEBench RMSEs. After real fine-tuning, the guaranteed advantage disappears if every score may vary independently by 1.5%. Checking only the endpoints of each interval would give the opposite conclusion. A two-system example below shows why endpoint checks can fail at arbitrarily small radii.

The [manuscript](selection.pdf) sharpens the bound below to nm(3m−1)/2, proves the minimum dimensions for failure of endpoint tests and extends the model to a separate polytope for each system. This note preserves the original certificate construction.

## The decision and the comparison

Take a positive loss table X with n systems and m models. Each entry lies independently in a known closed interval [L,U] with positive lower endpoint. Independence here describes a rectangular uncertainty set. No probability distribution on tables is assumed. Use the same models for selection and normalization. For each system s let

    R_si = X_si / min_k X_sk,
    C_j(X) = max_s R_sj,       C(X) = min_j C_j(X),
    W(p,X) = max_s Σ_i p_i R_si.

The decision maker commits to one probability vector p over models before learning X or the system. A new draw selects a single model. The test compares worst expected relative loss across systems against the best single model **chosen with knowledge of the entire realized table**. Both procedures face the same X. The maximum over systems occurs outside the expectation. The result does not apply when the system is selected after observing the draw.

Define the guaranteed advantage

    V = max_p min_X [ C(X) − W(p,X) ].

Multiply V by 100 for a difference in percentage points of relative excess RMSE. Positive V guarantees strict improvement on every admissible table. Negative V means every policy loses on some admissible table, which can depend on the policy. With a fixed table this reduces to the advantage of the [earlier minimax rule](README.md#progress-log). Subtracting two worst-case losses optimized over unrelated tables would answer a different question.

## A finite game for arbitrary positive score intervals

**Claim.** At most 4nm² payoff rows suffice to compute V exactly. The m columns correspond to models. Row entries are rational if the input bounds are rational.

**Proof.** For fixed p the adversary minimizes over a comparator j, a challenged system t and a table X. Minima commute because the expression is the minimum over j,t of

    C_j(X) − Σ_i p_i R_ti.

There is no need to guess which system is worst for the comparator. On every s ≠ t, put model j at its lower bound and all other models at their upper bounds. This minimizes R_sj and leaves every R_ti unchanged. The smallest attainable contribution to C_j from outside t, bounded below by one, is

    a = max(1, max_{s ≠ t, i ≠ j} L_sj / U_si).

On row t write x_i for the scores and omit t from the interval endpoints. Name one minimizing model k, permitting ties. Its score b can be any point of [L_k, min_i U_i]. Skip the interval if empty. For fixed b set x_k = b and raise every coordinate except j,k to its upper bound. This can only decrease the objective.

If j ≠ k the remaining terms that involve x_j are

    max(a, x_j/b) − p_j x_j/b.

Their slope is −p_j/b below ab and (1−p_j)/b above. An optimum is therefore x_j = min(U_j, max(L_j, ab)), which is at least b. If j = k its value is already fixed at b. Between consecutive breakpoints the entire objective is affine in 1/b. Test the two endpoints and the two possible interior breakpoints L_j/a and U_j/a. The choices work even when some probabilities vanish, since zero slope simply gives ties.

Each resulting choice gives a payoff row with entries max(a, x_j/b) − x_i/b. Its expected payoff under p is the expression to minimize. Every row comes from a feasible table. The reduction takes a minimum over no more than four rows per triple j,t,k and works for every p at once. This proves the claim.

A feasible p bounds V from below by its smallest row payoff. Any distribution q over payoff rows bounds V from above by the largest column payoff averaged under q. Matching bounds certify optimality. In the [implementation](scripts/uncertain.py), the optional floating-point search identifies supports. The replay reconstructs the weights by rational elimination and checks both bounds exactly against every row and column.

## A small counterexample to checking only endpoints

Consider three models A, B, C and two systems. Put 0 < δ ≤ 1/2.

| System | A | B | C |
|---|---:|---:|---:|
| First | 1 | 2 | 3 |
| Second | 6 | 4 | y ∈ [2−δ, 2+δ] |

At y = 2 the normalized rows are (1,2,3) and (3,2,1). Every lottery has average ratio two across these systems, so its maximum is at least two. Model B attains two and also minimizes the worst ratio throughout the interval. Indeed its worst ratio is max(2,4/y), bounded above by both 6/y and 3. Thus **V = 0**.

For the two endpoints alone, choose probability 4/(8−δ) on A and the rest on C. Substitution gives a guaranteed gain of δ/(8−δ) > 0. To see optimality, let a,c be the masses on A,C. Compare the first system at the upper endpoint and the second at the lower endpoint. The gain is at most

    min( a−c, ((2+δ)c−2a)/(2−δ) ).

For fixed a+c these two lines have opposing slopes in a. They intersect at a = 4(a+c)/(8−δ). The best upper bound is (a+c)δ/(8−δ), attained above with a+c = 1. Thus the endpoint conclusion fails for arbitrarily small positive widths.

## Benchmark results

Use all five systems, the same ten models as the earlier analysis, and separate score tables for training in simulation and fine-tuning on real measurements. **Both tables evaluate real test data.** No simulation-only model ranking is inferred. The absolute interval ±0.00005 is a sensitivity assumption for values displayed at four decimals. Relative perturbation r permits each reported score x to range from x(1−r) to x(1+r). These are stress tests without an empirical error distribution.

| Uncertainty | Simulation training, gain in pp | Real fine-tuning, gain in pp |
|---|---:|---:|
| None | 15.986885 | 3.334577 |
| Absolute ±0.00005 | 15.392056 | 2.831874 |
| Relative ±1% | 13.015349 | 1.170649 |
| Relative ±1.5% | 11.607963 | **−0.044358** |
| Relative ±1.5%, endpoints only | — | **+0.160549** |

For example, the rounding-aware fine-tuned policy selects DPOT-L-FT about 80.27% of the time and U-Net otherwise. Freezing the earlier nominal policy instead gives 2.122801 points of guaranteed improvement under rounding. At 1.5% the failure applies even after optimizing the draw for the uncertainty set.

For the endpoint game all entries must equal lower or upper endpoints. The same outside rows suffice. On the challenged row take every coordinate except j and a nominated minimum k high, then enumerate both endpoints of those two. This includes a minimizing corner because increasing any other entry leaves the minimum and comparator fixed. A separate exact check enumerates every possible endpoint vector per system.

### A three-system witness without a solver

The discrepancy also appears in a 3 × 3 subpanel of the fine-tuned scores. Multiply RMSEs by 10,000 and consider just these entries.

| System | DPOT-L-FT | DPOT-S-FT | U-Net |
|---|---:|---:|---:|
| Cylinder | 394 | 440 | 632 |
| Foil | 109 | 109 | 94 |
| FSI | 97 | 99 | 84 |

Use a uniform relative radius of 1.5% on every entry. The [standalone certificate](scripts/three_systems.py) enumerates all 512 endpoint tables. The simple draw (81%, 0%, 19%) wins on each, by at least 0.1247 percentage points. Now consider two admissible tables.

- In A, put column one low and the rest high.
- In B, put column two low and the rest high, then set the Foil U-Net score to 154889/1650 ≈ 93.8721, strictly inside [92.59, 95.41]. This ties the DPOT-S-FT ratios on Foil and FSI.

Compare the best fixed worst-case ratio on each table with the lottery's ratio on Cylinder in A and Foil in B. Each difference bounds the corresponding actual gain from above. Mix these two differences with weight 194045/903537 on A. For every pure column this average is at most −2549291/5747097678, as [checked with fractions](results/three_systems.txt). By linearity this holds for every lottery. At least one of the two tables must therefore defeat it. This smaller case uses the three displayed models as its comparison set. The preceding analysis certifies the full ten-model game separately.

Run `python3 -B scripts/three_systems.py` without downloading any files.

### Maximum uncertainty compatible with a strict guarantee

The sets grow with the radius, so V cannot increase. The following pairs of tested radii have strictly positive and strictly negative exact values respectively. They bracket the supremum radius for positive advantage. No unique zero or closed form is assumed.

| Table | Relative radius, percent | Absolute radius, RMSE units |
|---|---|---|
| Simulation training | 4.60854 to 4.60855 | 0.0012622 to 0.0012623 |
| Real fine-tuning | 1.48164 to 1.48165 | 0.0001620 to 0.0001621 |

These narrow brackets describe exact arithmetic on the printed numbers. They do not estimate measurement precision. The two regimes use different scales and margins. The comparison cannot identify a causal effect of fine-tuning.

## Independent checks and replay

The [second calculation](scripts/check_uncertain.py) uses normalized variables y_si = z_s X_si with z_s the inverse row minimum. For fixed j,t,k and the tested p it minimizes c − Σ_i p_i y_ti subject to

    z_s ≥ 0,   L_si z_s ≤ y_si ≤ U_si z_s,   y_si ≥ 1,
    y_tk = 1,   c ≥ y_sj for all s.

If the minimum of a different row exceeds one, divide that row and its z by this minimum. This preserves its original scores and can only help the adversary. Thus the relaxed program is exact for this objective. The [check](results/check_uncertain.txt) solved 1,270 feasible programs over 16 policies and matched their respective minima to within 10⁻¹⁰. It also tested 5,120 endpoint vectors with exact fractions and three widths of the synthetic example. The LP tests check the adversary at the certified policies. Optimality over policies follows from the exact dual bounds.

Use Python 3.12 with assertions enabled, NumPy 2.3.5 and SciPy 1.17.0. From this directory download the pinned JSON as described in the [README](README.md). Set f to that file. Only the last two commands need the scientific libraries. The search may find another optimal basis.

```bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -B scripts/uncertain.py "$f" results/uncertain.json | diff -u results/uncertain.txt -
python3 -B scripts/check_uncertain.py "$f" | diff -u results/check_uncertain.txt -
python3 -B scripts/uncertain.py "$f" --search > "$(mktemp)"
```

The [certificates](results/uncertain.json) give the rational policy, value, support indices and dual rows in order (probability, comparator, challenged system, minimizing model, minimum score). Indices start at zero in generation order. The [summary](results/uncertain.txt) includes the frozen nominal rule. Neither predictions nor new systems were observed. Correlated score errors, the effects of data reuse and performance on unseen systems require separate study.
