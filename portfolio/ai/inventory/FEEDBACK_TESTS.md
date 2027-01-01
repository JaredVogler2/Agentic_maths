# Independent checks for the grid refinements

Run from the inventory directory with Python 3.10 or later and assertions enabled. Each program checks its saved evidence and prints a pass message.

~~~sh
python3 -B scripts/feedback.py
python3 -B scripts/feedback_retest.py
python3 -B scripts/slack_test.py
python3 -B scripts/one_grid.py
python3 -B scripts/refinement.py
python3 -B scripts/joint_grid.py
~~~

The examples are constructed. The finite checks probe formulas and timing. The limiting arguments in [the fixed-grid proof](FEEDBACK.md), [the refinement proof](REFINEMENT.md) and [the joint proof](JOINT_GRID.md) require independent mathematical review.

## The information and exposure polygon

[The first program](scripts/feedback.py) enumerates every deterministic stationary rule under a one-unit position cap, including choices larger than one tick. For each rule it identifies every closed communicating class by graph reachability. For each class it computes invariant weights by principal minors of the integer Markov chain Laplacian, using fraction-free elimination. It checks positivity, all balance equations, both formulas for $z$ and the slack bound (R3) for $1\le k\le g+2$. It then takes the convex hull of the resulting pairs. The linear inequalities extend to their convex combinations. For (R3) the positive part is the maximum of two affine functions.

The [record](evidence/feedback.json) covers 112 models, 10,794 deterministic rules, 2,702 distinct closed-class specifications, 15,064 slack inequalities and 12,390 separate checks of (F7). There are seven demand probabilities between $1/20$ and $19/20$. The grids are $1$ through $5$ at lead one, $1$ through $3$ at lead two and $1,2$ for leads three through six. The one-period inequality was also checked through grid 20. The observed maxima agree with the lead-one formula, with the lead-two half-unit formula and with the integer formula at all tested parameters. All longer leads in the checks have maximum observation rate strictly below the corresponding lead-one rate.

For example, let $L=g=2$ and $\alpha=1/5$. Ordered around the boundary, the vertices $(c,z)$ are
$$
 (0,0),\quad (5/7,1/2),\quad (125/162,287/324),\quad
 (130/171,161/171),\quad (5/7,1).
$$
Buying one tick whenever space permits gives observation fraction $130/171$. Waiting when there is one tick in transit and nothing on hand raises this to $125/162$, while reducing normalized exposure from $161/171$ to $287/324$.

**Second computation.** [An independent implementation](scripts/feedback_retest.py) generates the states as integer compositions and works with every direction normal to a saved polygon edge and both signs of each coordinate axis. For reward $f$ with these coefficients on the two state rewards in (F1), use any potential $h$. The minimum and maximum of
$$
 f(s)+\max_q \mathbb E[h(S')\mid s,q]-h(s)
$$
enclose the optimum average reward. For the lower bound take a maximizing action in each state and average using an invariant distribution. For the upper bound average against any feasible balance weights. A relaxed value iteration rounded to integer multiples of $10^{-13}$ in scaled reward units supplies trial potentials. Every enclosure is computed exactly by integers and rational fractions, so convergence of the iteration itself is unnecessary. [All 1,035 support checks](evidence/feedback_retest.json) enclose the claimed support value with interval width at most $10^{-7}$ after normalizing the sum of absolute coefficients to one.

**Exact lead-one frontier.** [The policy evaluation check](scripts/one_grid.py) solves two linear systems at once for each proposed positive-price policy of [Proposition 27b](ONE_GRID.md). One right side is the reading indicator and the other is stock in ticks. Each solution gives a stationary gain and bias. Adding the stock bias multiplied by the price to the reading bias gives all Bellman inequalities as affine functions of price. Their intersection must recover the proposed interval exactly. [The record](evidence/one_grid.json) covers 77 models with grids 2 through 10, 16 and 24 at seven probabilities. It checks 1,162 policies, 145,950 inequalities and 28 complete hulls against the independent enumeration above. For $g=5$ and probability one half, the maximum reading fraction is $32/33$ at exposure $31/55$. Keeping position full gives only $2/3$ of dates informative. The two adjacent, high-reading policies at $c=32/33$ and $c=30/31$ differ only in what to order at zero stock.

**Unused capacity.** [A rational logarithm check](scripts/slack_test.py) verifies (F9) at all 588 vertices, the full-exposure endpoint, and 77 feasible reading targets of the form $1-(1-\alpha)^k$ in (F8). For a target it intersects the saved polygon with the reading constraint and compares the largest feasible $z$ with the bound. For logarithms it reduces to $1\le x\le2$ by powers of two, uses $y=(x-1)/(x+1)$ and sums $2\sum_{i=0}^{11}y^{2i+1}/(2i+1)$, enclosing the remaining positive tail by $2y^{25}/(25(1-y^2))$. These bounds justify the signs by exact fractions even for nonintegral exponents. The [record](evidence/slack_test.json) gives the smallest lower bound after taking logarithms. Convexity of the exponential extends the vertex inequalities to the polygon.

## Magnitude of the correction

[The numerical check](scripts/refinement.py) compares closed antiderivatives of $F,G$ and the derivative of $xF$ with Simpson quadrature after setting $u=v^2$. It checks the maximizer against a grid of 500 positive arguments in each of six cases, including cases where the local family ends before the unrestricted maximizer.

For example with unit penalty, no initial observations in the limit and $K=2$, the [numerical record](evidence/refinement.json) gives $x_*\simeq1.246859$, $J(1)\simeq0.264894$. The correction in units of $A$ is approximately $0.517257\log(g)/g$. To illustrate the two directions separately, the script evaluates the constructed signal-thinning policy at $x_*$ and $-x_*$ for $L=1$ and four powers of two. It uses a reserve of $R=1+\log_2 g$ ticks. Its reading rate is $C=(1+1/(2g))^{-1}$ by (F2). The probability that the reserve is full is $C/g$, since exactly half the full dates transition to zero and these are the only way to reach zero. Its mean order is therefore $1-C/g$ ticks. The two normalized exposures are $3(1-C/g)/g$ and this quantity plus $1-R/g$.

These finite examples evaluate one policy at two drifts. They do not solve a finite-grid minimax game. The separate scaled directional corrections still differ substantially at the reported grids. The floating-point replay allows absolute differences below $2\cdot10^{-6}$. The other five programs use exact arithmetic.

## Joint growth and late observations

[The path program](scripts/joint_grid.py) enumerates 55,296 eleven-date demand paths across 27 settings, including deliberately excessive orders. It checks 497,664 pathwise position identities, 221,184 inequalities counting runs of zeros and 6,798 classes of observations. A class fixes the early sales indicators and the entire later demand string. If $h$ early outcomes are concealed, exactly $\binom hj$ compatible paths have $j$ concealed ones for every $j$. This checks the conditional-independence step used for (J5). The script separately verifies the zero-arrival implication even with excess stock and counts 109,000 dates with positive excess across the paths.

For 36,864 weighted paths the program checks the run-count expectation and variance including overlapping runs, and the reading quota of Section 2. The short paths exhibit no quota deficits, so an additional integer-mass recurrence considers 12 cases at 64, 128 or 160 dates with 64, 256 or 1,024 ticks per unit. All these cases have strictly positive expected shortages and meet the stated variance bound. The largest shortage in this test is about 0.06435 readings at lead three, 256 ticks, 128 dates and probability one half.

Finally the program recomputes the late-stage Bayes penalty of concealing $h$ readings. Let $N=d^2$, $\alpha=1/2$, $x=1$, and suppose the revealed early imbalance is $j$ more ones than zeros. Put $a=d-1$, $b=d+1$. At the two alternatives the probabilities of a unit are $a/(2d)$ and $b/(2d)$. Given this history the minimum testing error from $m$ further full observations is
$$
 e(m,j)=\frac{\sum_{i=0}^{m}\binom mi
        \min(b^{i+j}a^{m-i},a^{i+j}b^{m-i})}
               {(a^j+b^j)(a+b)^m}.
$$
The conditional excess from hiding those readings is $e(m,j)-e(m+h,j)$. The [exact record](evidence/joint_grid.json) checks 250 triples using $m=N/4$, $0\le j\le d/2$ and $d=8,12,16,24,32$. For a single concealed observation the gap vanishes in 23 of 51 cases by parity. For the remaining 199 cases with $h\ge2$, the excess times $N/h$ lies between 0.181 and 0.352. This illustrates why (J5) allows an additive error of order $1/N$.
