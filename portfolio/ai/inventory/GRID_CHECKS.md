# Tests for the observation and order grid results

These are constructed tests of [the local comparison](GRID.md), [the stopping argument](STOPPING.md) and [the finite plateau](LOTS.md). No sales records enter them. Run these commands from the inventory directory with Python 3.12 and assertions enabled.

~~~sh
python3 -B scripts/grid_checks.py
python3 -B scripts/grid_game.py
python3 -B scripts/grid_retest.py
~~~

The full replay compares the regenerated certificates with [finite checks](evidence/grid_checks.json) and [the policy and prior record](evidence/grid_game.json). All tests here use integer arithmetic or rational fractions. The limiting probability arguments require mathematical review independently of the tests.

## Verify the timing and the two oracle conditions

[The first program](scripts/grid_checks.py) solves 99 finite dynamic programs. It uses dates zero through $2L$, which give the last order a chance to exploit known stock when choosing whether to order extra. All states include the pending orders. For $L=1,2,3,4$ use probabilities $1/4,1/2,3/4$ with grids 1 and 2, adding grid 3 for $L\le3$. At fixed $r$ set the price to achieve one half, one or three halves of the finite-horizon threshold on $\Delta$. The unit rule matches the optimum below and at the threshold in all 66 cases. It loses strictly in all 33 cases above. The calculations visit 97,245 cached states counting separate programs separately.

At $r=1/2$ and grid 2 the total excess costs of the unit rule above the threshold are $1/4,1/8,1/16,1/32$ in increasing order of lead. Testing just the first few periods or releasing orders immediately can miss the difference.

The infinite-horizon check constructs the transition graph of the rule allowing a second unit in Section 1 of the local comparison. It solves the complete equilibrium balance equations by rational elimination at 12 leads and four probabilities. Every solution has positive overflow. The cost comparison changes sign at exactly the proposed threshold in all 48 cases. These are direct checks of a comparison policy. The proof of optimality below the threshold is the position bound, not a search over those 48 chains.

## Check which demands can be observed

Across 18,432 combinations of lead, reserve limit and binary string, the program checks the necessary string of preceding zeros at every blind date outside startup. It actually encounters 13,132 such dates. The test includes overlapping pending deliveries.

For the common rounding argument, the orders and demands are specified over three arrival dates. The four pairs of original and new grid denominators are $(2,3),(3,5),(4,7),(5,6)$. None of these grids are nested. The test includes integer demands of two and fractional quantities on both sides of one. It enumerates 11,853 pairs of order and demand paths and 43,956 shift cells. At each date it reconstructs the original sales using only the virtual stock and new sale, and checks exact equality of expected charges after averaging over all shifts. The arrival paths can be prefixed with the initial empty periods at any common lead.

## Check every decision in the finite example

[The first recursion](scripts/grid_game.py) uses the difference of observed counts to index the likelihood ratio. It propagates *two* costs to retain the conditional risks of an optimizing policy. For the first seven grids it recovers a prior and a mixture of at most two policies, and verifies equal regrets at both demand probabilities. Orders are bounded by the number of possible sales remaining after arrival and can be further restricted so as not to raise position above the number of remaining periods. At either cap, any extra quantity cannot increase sales or create an extra positive-stock observation.

[The second recursion](scripts/grid_retest.py) keeps unnormalized likelihood weights, propagates a single scalar loss, and uses only the first cap. It independently recovers all ten Bayes bounds across 37,185 cached states. In particular the grid-29 and grid-30 Bayes regrets at prior $211/332$ differ by exactly $1/968112$. Comparing rounded decimal costs would risk missing this change.

The second program also enumerates all 64 demand paths for each component of the explicit mixture and each law on 12 selected grids, for 3,072 weighted trajectories. The selected denominators run from 7 to 1,000,001. Only the positive-stock observations are available to these rules. The extension to every integer $g\ge30$ uses the difference constraints in the proof. It is not inferred from sampling large values of $g$.
