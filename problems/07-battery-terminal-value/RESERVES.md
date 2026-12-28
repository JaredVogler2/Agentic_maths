# Sharp limits on the value of starting charge with five reserve products

[28 December 2026 UTC · Problem 07](README.md) · [Exact calculation](scripts/reserve_envelope.py) · [Solver checks](scripts/check_reserves.py) · [Sources](SOURCES.md)

**The five-hour comparison can reverse.** With continuation energy prices from zero to twice each panel's closing price, the W7 correction still loses at least $74.12 in total if each reserve price stays below 23% of that closing price. With a 25% cap there is a shared continuation within each panel that makes the correction gain at least $80.31. At 24%, one unreported closing price determines whether a reversal is possible. These are hypothetical stress limits. The archived actions within each week are fixed.

## Setting and result

Consider the [benchmark's interval constraints](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/src/ercot_rtcb_bench/methods/stochastic_lp.py#L93-L121). A store of capacity E = 400 MWh can charge and discharge at up to Q = 100 MW. At the beginning of a five-minute interval the inventory is s. Over the interval of length h = 1/12 hour, charging at c MW and discharging at d MW change it by h(ηc−d), with η = 22/25. Keep inventory in [0,E]. All awards and both power variables are nonnegative.

- Regulation Down plus c cannot exceed Q.
- Regulation Up, Responsive Reserve, ECRS and Non-Spin plus d together cannot exceed Q.
- Non-Spin cannot exceed s/H, with H = 4 hours.

Compare optimal future revenue from starting levels a < b, with δ = b−a. Use the same prices and the same feasible terminal target for both. Prices may vary by interval. Normalize them by a positive panel closing price P. Energy is in [0,u] and each reserve product in [0,r] in these units. Revenue in an interval is h times energy price times (d−c) plus h times the sum of award-price products. There is no reserve activation energy, degradation cost or ramp restriction. Both the continuous benchmark LP and a variant forbidding simultaneous charging and discharging satisfy the following bound.

Write V for optimal revenue in dollars, v = hηQ and n for the number of intervals. Then

    −rδ ≤ (V(b)−V(a))/P ≤ (u+r)δ/η + (rh/H) Σₜ min(δ, [E−a−tv]₊),

where t = 0,…,n−1 and [x]₊ = max(0,x). **Both extremes are attainable** over prices and common targets for every pair a,b when n ≥ 55. The final sum cannot increase after 55 slots even if the horizon is arbitrarily long.

## Proof by following the other store

**Upper bound.** Follow an optimal path of the higher start b, with states Bₜ. From a use the states

    Aₜ = min(Bₜ, a+tv).

This is feasible. In any slot with Aₜ = Bₜ the paths stay together. Before they meet, the lower store follows the maximum charging ramp or catches the higher store. Its increment is at least the higher store's and at most v. The gap Δₜ = Bₜ−Aₜ never increases, and is at most min(δ, [E−a−tv]₊). Both paths end at the target because it is reachable from a.

To increase the increment by Δₜ−Δₜ₊₁, first reduce discharge, then raise charge as needed. This order respects the ban on simultaneous operation if imposed. Upward capacity increases. Copy the awards, cutting Regulation Down by at most the added charging power and Non-Spin by at most Δₜ/H. The reduction of revenue in units of P is at most

    (u+r)(Δₜ−Δₜ₊₁)/η + rhΔₜ/H.

Indeed each stored MWh of reduced discharge costs at most u, and each stored MWh of increased charging costs at most (u+r)/η including lost Regulation Down. Sum, telescope and use optimality of V(a).

**Lower bound.** Follow an optimal path Aₜ from a. Starting from b set Bₜ = max(Aₜ, b−thQ). The same reachability argument works with maximum discharge. Reduce charging first and then increase discharge. The energy revenue cannot decrease. Downward capacity grows and the higher state relaxes the Non-Spin constraint. Trim upward awards only as necessary to fit the added discharge. This costs at most r times the decrease of the inventory gap, giving the lower bound after summation.

Both rules use only the current action and states. Thus the bounds also hold for optimal expected revenues on a common finite price scenario tree with nonanticipative decisions and a feasible common terminal requirement on every leaf. Simulate the other strategy on the observed history, apply the transformations path by path and take expectations. This comparison assumes both controllers optimize over the same information and action rules.

## Attainment

For the lower extreme, require empty stores at the end. Pay r for Regulation Up and zero for everything else. Starting with x MWh, at least x MWh must be discharged. Discharge exactly x and award all unused upward capacity. The optimal normalized revenue is r(nhQ−x).

For the upper extreme, require full stores. Pay u for energy, r each for Regulation Down and Non-Spin, and zero for other products. Charge at full speed until full, with a fractional last charge if needed. Never discharge. Sell all spare charging capacity as Regulation Down and s/H as Non-Spin. This is feasible because E/H = Q. It maximizes Non-Spin in every slot by taking the highest reachable state. For total purchased and discharged energy C,D, the target forces ηC−D = E−x. Energy plus Regulation Down earns at most

    u(D−C) + r(nhQ−C).

Substitution gives a nonpositive coefficient u−(u+r)/η for D. The stated policy achieves this upper bound with D = 0. Its starting-state difference gives the upper formula including every term in the sum. Both constructions fit within 55 intervals since 54v = 396 and 55v > E. They use no simultaneous charging and discharging.

## What the published summaries determine

Use the primary scarcity, calm and confirmatory scarcity panels, excluding the restated evaluation panel. Each panel can have its own continuation and common target. For u = 2 and n ≥ 55, let F be the aggregate difference in nonterminal revenue, corrected minus baseline. Let D₊ and D₋ sum the positive and negative liquidation differences separately, with D₋ signed. Each archived liquidation is L = P times the ending MWh. In each run only the primary scarcity panel has a positive difference. Write L₀ and L₁ for that panel's baseline and corrected liquidations.

The exact **maximum** total advantage over all allowed price paths and targets is

    M(P,r) = F + 2D₊/η + r(D₊/η − D₋ + J(P)),
    J(P) = (h/H) Σₜ min(D₊, [P(E−tv)−L₀]₊).

Here P is the primary scarcity closing price. Use the full-target witness on that panel and the empty-target witness on both negative panels. The lower extreme on those two depends only on the liquidation differences. Thus their individual closing prices disappear from M.

The published summaries give L₀ and L₁ but omit P. Capacity implies P ≥ L₁/E. Under this information alone J is nondecreasing and piecewise linear. It is smallest at L₁/E and largest from L₁/4 onward, since the last positive headroom E−54v equals 4. The upper end permits very high prices. This range records uncertainty in the summary, without assuming such prices occurred or that all implied states could arise under the original dispatch.

| W7 cap r | Lowest M given the summary, USD | Highest M given the summary, USD |
|---|---:|---:|
| 0 | −2,662.36 | −2,662.36 |
| 0.20 | −468.22 | −411.72 |
| 0.23 | −139.10 | −74.12 |
| 0.24 | −29.39 | +38.41 |
| 0.25 | +80.32 | +150.94 |

For W7, F ≈ −3,237.010420, D₊ ≈ 252.845734 and D₋ ≈ −10,676.170463 dollars. The smallest r permitting a tie ranges from **0.236586718 to 0.242678895**, rounded. At r = 0.24 the sign changes at **P ≈ $38.318292261/MWh**. The exact search checks the breakpoints Lᵢ/(E−tv) and interpolates on the unique sign-changing segment. At $30/MWh the best possible change is −$10.63, versus +$1.68 at $40/MWh. This identifies a single additional input needed for the conditional comparison, the last real-time energy price used to settle the June 1–7 UTC panel in W7.

For W5R the maximum is already **+$2,054.76** at r = 0. The construction proves a reversal is feasible. Zero future prices leave its original nonterminal difference negative. The two historical runs use different data and fits.

## A separate reversal with negative energy prices alone

Keep all reserve prices at zero. Use the full-target witness with energy at 2P on the positive panel. On each negative panel take a flat energy price fP with f = −1/4 and target zero. For the latter panels, the normalized advantage of the **higher** start is at most fδ. In the upper-bound construction each extra stored MWh in the lower path is obtained by reducing discharge or raising charge. The normalized higher-minus-lower revenue differences per such MWh are f and f/η, both at most f. This argument allows optimal cycling at negative prices.

Consequently this single choice guarantees an aggregate W7 advantage of at least

    F + 2D₊/η + fD₋ ≈ +$6.681590.

The [previous upper bound](VARIABLE_PRICES.md) of +$370.64 alone could not establish existence. The new witness works in both operating models. It makes no prediction about actual negative prices.

**Model caution.** At −$1/MWh in a single five-minute interval with 200 MWh at both ends and zero reserve prices, the LP can charge at 100 MW and discharge at 88 MW, earning $1. The exclusive model must idle and earns zero. This limits the general claim about simultaneous operation in [the benchmark design notes](https://github.com/karthikmattu06-hue/ercot-rtcb-bench/blob/8eb6c343340184bdd5d0491e9d47d3cf1310a32c/docs/decisions/0008-w3c-stochastic-lp.md#L172-L173) under a terminal equality. It does not establish that an archived run used simultaneous actions.

## Checks and limits

[Exact arithmetic](results/reserve_envelope.txt) treats printed dollar amounts as rationals, with rounding for presentation. A [separate formulation](scripts/check_reserves.py) optimizes individual awards and power decisions in SciPy/HiGHS. In each of the LP and mixed-integer models, [checks](results/reserve_checks.txt) cover 36 extremal panel comparisons, 40 variable-price paths, eight negative-price pairs and the one-slot counterexample. The extremal cases use illustrative larger starting states of 4, 270 and 400 MWh, preserving each pair's liquidation ratio. See the [replay instructions](REPRODUCE.md).

The interval constraints are a stylized benchmark. Real bidding rules, reserve activation, variable efficiencies and inventory costs could change the bound. Each week's archived dispatch remains fixed. Applying a terminal constraint inside those weeks, obtaining their true final states and testing continuous multiweek operation remain open.
