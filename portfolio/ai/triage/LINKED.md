# Forecasts linked across maintenance models

The [main paper](paper.md) treats each predictor's accuracy report and sorted forecast list separately. If the same engine can be located on every list, it must receive a **single** remaining life. This supplement asks how many misses can occur in total under that restriction. It gives finite sharp sets, a hardness result even for two predictors with identical service selections, and a method efficient when few units participate in ranking disagreements.

## One cohort, several predictors

Row $i$ has forecasts $x_{ij}$ from predictors $j=1,\ldots,b$. The possible lives $y$ have multiplicities $N_y$. Assign one life $y_i$ to each row with these counts. A row is urgent if $y_i\le h$. Each predictor inspects its $k$ lowest forecasts. Let $m_i$ count the predictors that exclude row $i$. Total misses are
$$
K=\sum_{i:y_i\le h} m_i .
$$
This counts predictor–engine cases. A single engine can contribute as many as $b$ misses. Score ceilings apply separately to each predictor on each cohort. The data use squared error and $A_{13,10}$ summed over rows. Since cohort size is fixed, upper limits on RMSE and mean exponential score are equivalent to upper limits on these two sums.

### Theorem 5. Sharp sets on the linked archive

Assume the records correspond by position within each cohort. The prediction files have no engine identifier. See the [row linkage check](GROUPS.md) for the evidence and limitation. Use the five base predictors from [Hong Yan's 2026 archive](https://doi.org/10.5281/zenodo.21330745) in the main paper. Retain the same four cohorts, lives capped at 125, $h=15$ and $k=\lceil n/5\rceil$. Hold the forecast vectors fixed up to the choice of score precision specified below. Release the two observed score ceilings for each predictor and cohort. The last two columns add information for each predictor's own forecast quartiles. Quartile $j$ ends after position $\lceil jn/4\rceil$.

| Cohort | Observed | Score ceilings | Plus urgent counts | Plus full life histograms |
|:--|--:|--:|--:|--:|
| FD001 | 0 | 0–44 | 0–4 | 0–4 |
| FD002 | 33 | 11–161 | 17–52 | 17–51 |
| FD003 | 0 | 0–38 | 0–5 | 0–5 |
| FD004 | 19 | 0–158 | 10–40 | 10–39 |
| Combined | 52 | 11–401 | 27–101 | 27–99 |

Cohort entries give sharp **endpoints**. The combined sets contain **every integer** between the endpoints shown. The conclusions apply to archived forecasts, the stored four-decimal forecasts and any choice within half a stored unit of each center, always recomputing the observed ceilings at that choice. Even allowing each RMSE and each mean exponential score to exceed its observed value by up to 0.001 leaves these sets unchanged.

Consequently the same combined sets apply if each displayed three-decimal score may improve or tie. An improvement at full precision cannot worsen a monotone display. Conversely, a tie or improvement at display precision raises the unrounded value by at most 0.001. This statement **does not require equality** of the displayed scores. With exact real equality the earlier fitted-data uniqueness argument still gives only 52 at the two tested precisions.

With separate forecast lists the ceiling maximum was 488 and the quartile maximum was 192. With linked rows they are 401 and 99. Thus 488 is a sum of separate audit limits. One cannot interpret it as a joint scenario on these linked rows. Nor are the bounds predictions of how a trained system will behave.

An [independent grouped calculation](GROUPS.md) strengthens the same limits to permit a 0.01 increase on each score. Its exclusion calculation has different counts. The tables below preserve the first calculation. The [rank displacement analysis](DISPLACEMENT.md) gives the companion results for restrictions on rank movement.

## How to verify the linked limits

The [certificate](evidence/linked.json) stores relative forecast ranks for each model in the order of the first model, 33 synthetic assignments and several sets of multipliers. It contains no engine identifiers or observed label sequence. The [checker](scripts/linked.py) uses integer arithmetic independently of the searches for assignments and weights. See the [record](evidence/linked_check.json) for each cohort. The inputs are the same [derived distributions](evidence/distributions.json) as in the main paper.

### Attainment and score envelopes

For every assignment check the complete label counts, all required quartile restrictions, each score ceiling and the total misses. Each stronger regime also satisfies all weaker ones. Starting with the set $\{0\}$, add each cohort's witnessed counts to the running set in all possible combinations. The resulting three sets have respectively 391, 75 and 73 distinct consecutive integers.

For uniformity over precision let $d=1/20000$ and let $Q$ and $E$ be the squared and exponential sums at stored centers. Moving every forecast independently by at most $d$ changes $Q$ by at most $2d\sqrt{nQ}+nd^2$. This follows by expanding the squares and using Cauchy–Schwarz. Since $\log(1+A_{13,10}(e))$ is $1/10$-Lipschitz, $E+n$ stays between $(E+n)(1-d/10)$ and $(E+n)/(1-d/10)$. The stored centers are separated by more than $2d$ at the selection and quartile boundaries, preserving membership in these sets.

For attainment even the upper envelope of each proposed score is below the lower envelope of the corresponding recorded score. For exclusion use the upper envelope of the recorded scores. Allowing a further increase of $s=0.001$ in RMSE adds at most $2s\sqrt{nQ^+}+ns^2$ to the upper squared sum $Q^+$. Allowing the same increase in the mean exponential score adds $ns$ to the sum. For any proposed row–label pair the cost in each coordinate is bounded below by moving the forecast toward the proposed label by at most $d$. The code uses integer square-root bounds and the outward-rounded exponential series from the main audit.

### Arithmetic certificates

For the minima and both quartile maxima we can ignore the scores for exclusion. Let $a(i,y)$ be the zero-one vector indicating row $i$, label $y$ and any required quartile counts. Use the five model-specific quartile memberships of row $i$. Let $t$ contain all the reported count constraints including one label per row. For sign $\sigma=+1$ for a maximum or $-1$ for a minimum, check
$$
z\cdot a(i,y)\ \ge\ \sigma m_i\mathbf1_{\{y\le h\}}
\qquad\text{for all }i,y.
$$
Then $\sigma K\le z\cdot t$. The sparse vectors in the certificate are integer prices. There are 296,015 row–label inequalities across the four cohorts and five bounds per cohort.

The remaining maxima use nonnegative weights $w$ on the ten score ceilings, and unrestricted label prices $v_y$. Take the vector $\ell(i,y)$ of lower loss bounds as above and the vector $B$ of upper budgets. Put
$$
\begin{aligned}
p_i^0&=\min_{y>h}\{w\cdot\ell(i,y)+v_y\},&
p_i^1&=\min_{y\le h}\{w\cdot\ell(i,y)+v_y\},\\
a_i&=p_i^1-p_i^0,&
C&=w\cdot B+\sum_y N_y v_y-\sum_i p_i^0 .
\end{aligned}
$$
An urgent set $S$ must satisfy $\sum_{i\in S}a_i\le C$. Indeed the prices sum to the same number in every assignment, and the losses cannot exceed their budgets. Thus
$$
K\le V=C+\sum_i(m_i-a_i)^+ .
$$
More precisely, with $b_i=m_i-a_i$, the total penalty
$$
\sum_{i\notin S} b_i^+ +\sum_{i\in S} b_i^-\le V-K
$$
is necessary. Here $b_i^-=\max(0,-b_i)$. All stored weights and prices have denominator $10^{18}$ and the score bounds use denominator $10^{22}$.

For a proposed integer $K$, compute the minimum possible penalty in each suffix when exactly $r'$ more urgent rows and $k'$ more misses remain. At row $i$ the two alternatives are
$$
b_i^++D_{i+1}(r',k'),\quad
b_i^-+D_{i+1}(r'-1,k'-m_i).
$$
Take their minimum. The empty suffix has cost zero at $(0,0)$ and infinite cost elsewhere. Start with the known urgent count and $K$. Enumerate the choices, pruning any branch where spent plus minimum remaining penalty exceeds $V-K$. Check every surviving $S$ against further independent inequalities $\sum_{i\in S}a_i\le C$ of the same form.

| Cohort | Floor of $V$ | Counts tested | Surviving urgent sets | Remaining after extra prices |
|:--|--:|:--|--:|--:|
| FD001 | 46 | 45 and 46 | 36 and 12 | 0 |
| FD002 | 162 | 162 | 427 | 0 |
| FD003 | 39 | 39 | 13 | 0 |
| FD004 | 159 | 159 | 0 | 0 |

This exhausts all possible counts above the witnessed maxima. It does not require an integrality assumption about a relaxation. It proves Theorem 5.

### How the candidates were found

An assignment relaxation uses a nonnegative variable for every row–label pair, row sums one, prescribed label multiplicities and the score budgets. Bin restrictions add equalities. Relaxation prices supply initial multipliers. When a candidate urgent set survives, one can fix its two label classes, minimize a common relative budget violation and test the resulting dual prices against all remaining sets. Decimal solver prices were rounded to integers at the stated scale before verification. For attainment, restricted integer searches used active rows of the relaxation and nearby alternatives, followed by label exchanges, keeping bin memberships fixed where needed. Many witnesses were redundant for the combined interval and were dropped. The prices and witnesses suffice to recheck every endpoint, regardless of how the search is implemented.

## When two predictors suffice for hardness

A common sorted order permits the exchange argument of Theorem 1 in the main paper to optimize all upper limits simultaneously. For general costs, hardness of perfect matching with two budgets is classical. [Grandoni and Zenklusen](https://arxiv.org/abs/1002.2147v1) use opposite lengths to force an equality. The question here is whether the restriction to forecasts, an already feasible observed assignment and common service decisions avoids this obstacle.

**Theorem 6.** Given two rational forecast vectors and an observed assignment, deciding if both predictors can miss every urgent row with neither RMSE increasing is NP-complete. It remains NP-hard if, in addition, neither predictor's exponential score may worsen. These conclusions hold simultaneously with the following restrictions.

- All lives are 15 or 16 and the urgency threshold is 15. Both predictors select the same lowest fifth and have the same forecast quartile sets. Even preserving the life histograms in those quartiles is allowed.
- Each predictor initially catches exactly one urgent unit. Forecasts in each list are distinct and strictly between 17 and 19.
- For any fixed $\epsilon>0$, disagreement in the rankings can be confined to a contiguous block of at most $n^\epsilon$ rows, all outside the selected fifth.

**Proof.** Use [Subset Sum](https://doi.org/10.1007/978-1-4684-2001-2_9) with $m\ge2$ positive integers $a_j$, $0\le j<m$, and $0\le T\le\sum a_j$. First form $2m$ distinct positive items
$$
A3^j,\quad A3^j+a_j,\qquad A=2+\sum a_j.
$$
Write $t=T+A\sum_j3^j$. A subset of the items sums to $t$ exactly when it takes one from each pair and the added $a_j$ sum to $T$. Reduction modulo $A$ fixes the latter sum without carry, then the ternary digits fix the choices of pairs. The numbers have polynomial bit length.

Each row is specified by a pair $(u,v)$ representing forecasts $(18+u/R,18+v/R)$ for a common scale $R$ chosen below. Pick $m-2$ distinct positive integers $H_j$ each greater than the sum of the $2m$ items, for example consecutive integers just above it. Put $S=t+\sum H_j$. Let $B=2(1+S+\sum_{\rm items}z)$. Choose an integer $p\ge3m-1$ and $n=20p$.

| Rows | Count | Offsets |
|:--|--:|:--|
| Selected | $4p$ | $(-B-j,-B-j)$ for $0\le j<4p$ |
| Items | $2m$ | $(z,-z)$ for each item $z$ |
| Extra rows | $m-2$ | $(-H_j,H_j)$ |
| High row | $1$ | $(B+S,B-S)$ |
| Remaining rows | $16p-(3m-1)$ | $(3B+j,3B+j)$ starting at $j=0$ |

Take $R=4B+n$. The selected rows are the lowest fifth under both predictors. Every item, extra row and the high row also belongs to the first quartile. Only the items and extra rows can change rank between predictors. Taking $p=(3m)^c$ for an integer $c\ge\max(1,1/\epsilon)$ proves the size restriction with polynomial growth for fixed $\epsilon$.

The observed urgent rows have life 15. They are the selected row $j=0$, every extra row and the high row. All other rows have life 16. There are $m$ urgent rows, and the observed sums of their offset coordinates are $(t,-t)$.

At forecast $x$, moving from life 16 to 15 adds $2x-31$ to squared error. For fixed urgent count, the two ceilings therefore require urgent offset sums at most $t$ and $-t$, respectively. To miss every urgent row, the new urgent set avoids the selected rows. Outside them all coordinate sums $u+v$ are nonnegative, with positive values on the high and remaining rows. Summing the two upper bounds forces both to equality and excludes these positive rows. A single extra row precludes reaching $t$ with the first coordinate. Thus all $m$ urgent rows must be items with sum $t$. Conversely such a subset matches both squared errors, has no urgent row selected, and preserves the life counts in every quartile.

To check exponential losses, compare the offset lists on the old and new urgent sets. For the first coordinate the sum of the largest $j<m$ old offsets is at least $B+t$, by including $B+S$ and subtracting at most the sum of the $H_j$. The corresponding new sum is at most $t$. For the second coordinate the old partial sums are positive, the new ones negative. The total sums are equal in each coordinate. Hence the old urgent offsets majorize the new ones in both dimensions. All forecasts exceed 16. The increase in exponential loss from changing 16 to 15 is a positive multiple of $\exp(x/b)$ for the positive-error scale $b$. Its sum cannot increase by convexity under majorization. This covers either exponential convention, even simultaneously.

The rational squared-error decision belongs to NP by summing squares on the proposed assignment. We make only the hardness claim when comparisons of exact exponentials are also required. This is a polynomial-bit reduction from integer Subset Sum, without a claim of strong hardness. $\square$

## When only a few rows change order

**Theorem 7.** Use any number of predictors, all with the same capacity and distinct forecasts in each list. Let $d$ count the rows involved in at least one pair whose order differs between two predictors. For a ceiling on each of any number of convex loss sums on signed errors, all attainable vectors of miss counts can be found by assessing at most
$$
(n+1)(d+1)d!
$$
assignments, with polynomial bookkeeping per candidate. This bound counts loss evaluations up to polynomial factors. It does not assume exact real comparisons are free. The result also holds if predictors share an identical partition into consecutive rank bins and the true-life histogram in each bin is fixed. A bin means the same set of rows for every predictor.

**Proof.** Call the $d$ rows exceptional. Every ordinary row has the same relation to every other row in all rankings. Hence its selection status is common. Choose the urgency bits on exceptional rows and the number of urgent ordinary rows selected. In a feasible assignment, sort labels on the selected ordinary rows in increasing common order and do likewise on the excluded ordinary rows. Pairwise exchanges improve or preserve each convex score, and preserve every miss count. This completely fixes the urgency bits. The earliest appropriate number in each of the two lists is urgent.

Now work within each urgency class. If row $i$ is earlier than $j$ for every predictor but $y_i>y_j$, interchange those labels. Every score is nonincreasing by convexity, and the miss counts are unchanged. This terminates because each swap decreases inversions in the first predictor's order. Ordinary rows in the class must now have their corresponding values in the sorted label list for that class. Only the exceptional slots can still be permuted, with at most $d!$ choices over both classes. Testing all these candidates recovers the vector of any feasible assignment.

For common bins with known histograms, perform both exchanges only inside each bin. The urgency count of its ordinary rows is known after choosing the exceptional bits. Only the bin containing the cut can have both selected and excluded ordinary rows. Thus one additional count still suffices, and multiplying the within-bin factorial bounds gives at most $d!$. To count more closely, condition on the number $t$ of urgent exceptional rows. There are $\binom{d}{t}$ choices of those rows and at most $n+1$ ordinary counts. The exceptional permutations within the two urgency classes number at most $t!(d-t)!$, including when restricted to individual bins. Summing over $t=0,\ldots,d$ gives the stated bound. $\square$

The empirical quartile restrictions in Theorem 5 permit different bin memberships across models and use the direct certificates. Theorem 7 would require the common-bin assumption for that version.

### Finite checks

The [order audit](scripts/link_order.py) and [record](evidence/link_order.json) compare 1,104 Subset Sum instances to 183,636 selections among item and extra rows. They give 1,548 passing selections with the same multiplicities as the original solutions, and 8,712 strict majorization checks. On 63 further examples with two or three predictors, the reduced enumeration and 55,248 unrestricted permutations give identical sets of feasible decision vectors. The costs there are squared and asymmetric piecewise-linear losses, and 25 examples have different selections across predictors. These checks exercise the reductions. They do not determine publication priority.
