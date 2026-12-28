# A bound for continuation under a shared price path

[28 December 2026 · Research log](README.md) · [Code](scripts/variable_prices.py) · [Results](results/variable_prices.txt)

Within a panel take a common finite sequence of prices pₜ, possibly negative, a common terminal target and fixed charging efficiency η = 0.88. Use unit discharge efficiency and allow either charging or discharging in a given period. Let s denote stored energy, y the next inventory and z = y−s. Subject to inventory limits and a period-specific feasible increment interval [−uₜ,vₜ] containing zero, the energy revenue is

    gₜ(z) = −pₜ z       if z ≤ 0
          = −pₜ z / η   if z ≥ 0.

There are no extra fees, reserve products, self-discharge or ramp constraints. Both initial inventories must have feasible paths to the same target. Let Vₜ(s) be the maximum remaining revenue with all prices known. Let L and H be the least and greatest of all pₜ and pₜ/η. For feasible s₁ > s₀ we claim

    L(s₁−s₀) ≤ Vₜ(s₁)−Vₜ(s₀) ≤ H(s₁−s₀).

## Proof by backward induction

At the terminal step the feasible set is a singleton. Recursing backwards, feasible inventories remain closed intervals because they are an interval of feasible next inventories expanded by the increment bounds and intersected with the storage limits. Optima exist by compactness and continuity of the finite path problem.

Write δ = s₁−s₀. Each feasible next interval is the intersection of the common next feasible set with [sᵢ−uₜ,sᵢ+vₜ]. Its endpoints move to the right by between zero and δ as the initial inventory increases. For the upper bound take an optimal y₁ and project it onto the interval for s₀ to obtain y₀. Then 0 ≤ h = y₁−y₀ ≤ δ. The increment for the higher start is smaller by δ−h. The one-period revenue difference is bounded above by H(δ−h), even across zero, since the negatives of both one-sided slopes lie between L and H. Induction bounds the continuation difference by Hh. Add and use optimality at s₀. For the lower bound start from an optimal y₀ and project onto the interval for s₁. The identical increment relation yields at least L(δ−h) in this period and Lh in future periods. This proves both bounds.

## Transferring the bound to the archived panels

The final liquidation for each policy is P times its inventory, where P is the common positive closing price. Thus a panel’s continuation difference is its liquidation difference multiplied by some value in [L/P,H/P]. Suppose every path has prices between fP and bP for common factors f ≤ b with b ≥ 0. It suffices to allow the interval [min(f,f/η), b/η]. To bound corrected minus baseline revenue from above, multiply positive liquidation differences by the upper endpoint and negative ones by the lower. Reverse these choices for the lower bound. In both cases add the archived change in energy and ancillary revenue excluding liquidation. The use of closing-price multiples avoids estimating the actual inventory.

These are bounds. If an upper bound crosses zero, that alone does not exhibit a profitable alternative. Common target and price path are required within a panel, and may differ across panels. Dispatch in the archived weeks remains fixed. A finite dynamic program checks all sequences of four prices chosen from −2, 0, 3 on a six-level store with varying limits and every terminal level, including negative prices for which a concavity argument could fail.
