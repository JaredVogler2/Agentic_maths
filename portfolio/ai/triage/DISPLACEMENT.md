# What if every forecast rank moves by only one place?

This supplement to the [linked analysis](LINKED.md) considers the largest rank change. Theorem 7 there uses the number of rows participating in disagreements. Many disjoint exchanges of neighbors can involve almost every row even when no row moves more than one place. We show that limiting rank movement alone still leaves a hard decision problem. Bounding the number of distinct remaining lives as well gives a finite search that also allows model-specific quartile membership.

## Disjoint exchanges outside the service set

**Proposition 6a.** In Theorem 6 of the linked analysis, replace the two possible life values by rational lives in $[15,16]$. The two-RMSE decision remains NP-complete when the rankings differ only by disjoint exchanges of adjacent pairs, all outside the common service set. The same restriction gives NP-hardness when also imposing either or both conventions for the exponential score. Both predictors initially catch the sole urgent row. The service set, quartile sets and life histograms within quartiles can all be held fixed. Every forecast is rational, strictly between 17 and 19, and distinct within each predictor.

**Proof.** Take an instance of [Subset Sum](https://doi.org/10.1007/978-1-4684-2001-2_9) with positive integers $a_1,\ldots,a_m$, $m\ge2$, sum $A$ and target $0\le T\le A$. Set
$$
\begin{aligned}
p&=2m+3,&n&=20p,&R&=100000(A+1),\\
d&=-2(A-T)/R,&\eta&=1/(2m+4),&y_j&=15+j\eta .
\end{aligned}
$$
Use the following rows, in order. The mean of the two forecasts on a row is its center.

- There are $4p$ selected rows with common forecasts increasing in $(17,17.10]$. Use spacing $1/(400p)$ and end at $17.10$. Call the last row $s$.
- The next row $a$ has forecasts $17.11+d$ and $17.11-d$.
- For each item $i$ put $u_i=17.5+(i+2\sum_{j<i}a_j)/R$ and $v_i=u_i+2a_i/R$. Give the two item rows forecasts $(u_i,v_i)$ and $(v_i,u_i)$, respectively. These are the only ties of centers. The pair intervals are disjoint and ordered, and all endpoints are below $17.501$.
- Two rows have the common forecasts $18.80$ and $18.81$.
- The remaining $15p$ rows have common forecasts equally spaced in $(18.9,19)$ in increasing order.

All rows through the two at $18.80,18.81$ form the first quartile in both rankings. The first fifth is exactly the selected group.

First define a family of proposed all-miss assignments. Give the selected group $y_1$, row $a$ the urgent value $y_0$, item pair $i$ the values $y_{2i},y_{2i+1}$ in either order, the two rows at $18.80,18.81$ the increasing values $y_{2m+2},y_{2m+3}$, and the remaining rows $y_{2m+4}$. Call pair $i$ positive if the larger life goes to the larger first-model forecast. Define the **observed** assignment by making every pair positive, exchanging the lives of $s$ and $a$, and exchanging the lives at $18.80$ and $18.81$. It catches the urgent unit. All proposed assignments preserve its quartile histograms.

For fixed life counts, minimizing squared loss in predictor $j$ maximizes $\sum_i x_{ij}y_i$. Meeting both RMSE ceilings therefore forces the dot product with the centers to be at least its observed value. This observed value equals that of each proposed assignment. Indeed, in the two exchanges the change is $+0.01\eta$ on $s,a$ and $-0.01\eta$ on the later two rows.

Among all assignments missing the urgent unit, the proposed assignments **exhaust** the maximizers of the center dot product. The urgent value must be outside the first fifth. If assigned past $a$, exchanging it with the life at $a$ strictly raises the dot product. Once it is on $a$, sorting all other lives by center maximizes the dot product, with strict improvement at any inversion of unequal lives across unequal centers. Thus only orientations of item pairs are free. This reasoning also works when no histograms are imposed.

The sum of the two predictor dot products is now fixed, so both must equal their observed levels. In the first predictor the dot product with forecast minus center on the proposed assignment is
$$
d y_0+\frac{\eta}{R}\left(2\sum_{i\in I} a_i-A\right)
$$
for the set $I$ of positive pairs. The observed value is $d y_1+\eta A/R$. Equality holds exactly when $\sum_{i\in I}a_i=T$.

It remains to check that a solution also passes the exponential ceilings. All errors are positive. For forecasts $x<X$ and lives $y,y+\eta$, the extra cost from assigning the lives in decreasing order has the form
$$
(1-e^{-\eta/b})\,e^{(\zeta-y)/b}(X-x)/b,
\qquad x<\zeta<X ,
$$
by the mean value theorem, with $b=10$ or $13$. The observed assignment incurs this extra cost at $18.80,18.81$ with gap $0.01$ and $\zeta-y>2.8$. The changes to $s,a$ and to any item pairs could increase the cost of the proposed assignment, but their total forecast gap is at most
$$
0.01+|d|+2A/R<0.01004,\qquad \zeta-y<2.501 .
$$
The later exchange more than pays for all those changes since $e^{0.299/13}>1.004$. Each proposed assignment therefore strictly improves either exponential score on each predictor.

All numbers have polynomial bit length. Rational square comparisons verify an assignment in polynomial time. We only claim hardness with the added exponential ceilings. This proves the proposition. $\square$

The same example can use integer lives if their range may grow. Apply $z\mapsto15+c(z-15)$ to every forecast and life with $c=2m+4$. Rank, urgency and square comparisons are unchanged. Exponential comparisons replace $b$ by $b/c$, making the displayed strict inequality stronger. A common multiple of all denominators makes the forecasts integral too, with polynomial bit length. This rescaling gives up the fixed numerical ranges.

## Bounded movement and few distinct lives

**Proposition 7a.** Order rows by the first predictor, using one-based indices. Suppose the forecasts within each predictor are distinct and
$$
|\operatorname{rank}_j(i)-i|\le w\quad\text{for every }i,j .
$$
Let $s$ count the distinct lives. Use a common service capacity $k$ and $q$ forecast bins with the same rank boundaries for all predictors. The rows in a bin may differ across predictors. Allow no additional report ($q=1$), an urgent count for each predictor and bin, or the full life histogram for each predictor and bin.

For any number of predictors and ceilings on sums of convex losses of signed errors, all attainable vectors of miss counts can be found by assessing at most
$$
(n+1)2^{(6s+2)qw}
$$
assignments, with polynomial bookkeeping per candidate. As in Theorem 7, exact comparison of the specified scores is a separate cost. In particular for a fixed quartile report, rank movement and the number of distinct lives jointly give a fixed-parameter bound.

**Proof.** A pair more than $2w$ places apart in reference order has that same relative order under every predictor. Wherever constraints allow, exchanging inverted lives on such a pair preserves or decreases every convex loss sum by the two-row exchange argument in the [main paper](paper.md).

We use one counting observation repeatedly. In a reference-ordered sublist with $t$ marked positions, suppose no unmarked position is followed more than $2w$ sublist places later by a mark. All positions through $t-2w$ must be marked, since an earlier hole would require a mark past $t$. Likewise positions later than $t+2w$ are unmarked. There are at most $4w$ undetermined bits. A separation of more than $2w$ in the sublist implies that separation in the original order too.

**Rows close to boundaries.** Take the union $J$ of positions $c-w<i\le c+w$ about each internal bin cut and the service cut $k$. There are at most $2qw$ such positions. Every remaining row has common bin and service memberships. For full histograms, enumerate the life on each row of $J$. Subtract the corresponding counts in each predictor. For a feasible branch the residual bin histograms agree across predictors and have the required sizes. For urgent counts alone, enumerate only the urgency bits on $J$ and subtract those counts. In the absence of bins the known total urgent count plays the same role. These choices cost at most $2^{2qws}$ since $s\le2^s$ and $s\ge1$.

**Assigning urgency elsewhere.** Each remaining bin has a known number of urgent rows. At most one bin can straddle the service cut. Choose the number of its remaining urgent rows on the selected side, using at most $n+1$ trials. This gives known urgency counts on at most $q+1$ sublists, each with the same service and bin membership under every predictor. Exchange any nonurgent row with a later urgent row more than $2w$ sublist places away until no such pair remains. Each swap preserves the service vector and every required count and decreases the sum of positions occupied by urgent rows. By the counting observation at most $4w(q+1)$ urgency bits need enumeration.

**Assigning the actual lives.** For full histograms keep the chosen lives on $J$ fixed. Work on each urgency class separately within each remaining bin. Its multiset of lives is known. With urgent counts alone, or no bins, work instead on each urgency class across all rows, including $J$. Its multiset is known globally, and exchanges within the same class preserve all reported counts.

Within each such list exchange inverted lives more than $2w$ sublist positions apart until none remain. Each exchange decreases the inversion count in reference order. The service vector and the required histogram constraints are unchanged. For every distinct life level except the largest in that list, mark the rows whose life is at most that level. Their number is fixed. The counting observation leaves at most $4w$ bits per level, since an unmarked row followed by a distant marked row would be an inversion. There are at most $q(s-1)$ such levels over all the lists. Enumerate the undetermined bits and keep only nested threshold sets of the right sizes. These fix every life value.

Starting with any feasible assignment, the exchanges lead to a tested assignment with the same service vector and no larger losses. Conversely, test all proposed assignments directly. For $q\ge2$ the exponent is at most
$$
2qws+4w(q+1)+4wq(s-1)\le(6s+2)qw.
$$
If $q=1$ the single bin has the same known life multiset as the entire instance. Only the urgency bits on $J$ need be fixed. For $s\ge2$ the exponent is at most $2w+8w+4w(s-1)=(4s+6)w\le(6s+2)w$. If $s=1$ there is only one assignment. This proves the bound. $\square$

The two propositions concern different parameters. Disjoint adjacent swaps allow one independent binary choice per pair when the number of distinct lives grows. With bounded movement and few distinct lives, only the positions near boundaries of ordered label groups can change. The [finite checks](scripts/displacement.py) and [record](evidence/displacement.json) exercise both arguments.

## Independent finite checks

Run the following standard-library Python program.

~~~sh
python3 -B scripts/displacement.py
~~~

For the two-life construction in Theorem 6 of the linked analysis, the script checks 4,912,408 possible all-miss sets on 43 instances, including every set intersecting the last three quartiles. Direct squared-error substitution gives exactly the 32 subset solutions and leaves 15 instances infeasible. The 128 exponential comparisons on feasible sets improve strictly.

For Proposition 6a the script generates 111 instances, including repeated weights, endpoints and 15 infeasible cases. Direct integer squared-error comparisons on a common denominator grid select exactly the 144 subset solutions among 3,096 orientations. For each instance with $m=2$, it fixes the selected rows to their proposed labels and exhausts the remaining first-quartile permutations. Among all 110,880 such permutations, exactly the specified pair orientations maximize the center objective for each instance. All 12,384 exponential comparisons over the orientations, both models and both conventions improve strictly. The script encloses $e^z$ for $0<z<1/2$ by the recurrence $H_{j-1}=1+(z/j)H_j$ with $1\le H_{35}\le2$ and $H_0=e^z$, rounding outward at scale $10^{40}$.

For the window bound use 31 small panels with five to nine rows and two to four predictors. Nineteen panels have different service sets and 21 have different bin memberships. The script exhausts every distinct assignment and applies the observed report restrictions before any exchanges. It filters the results independently by the necessary windows for canonical assignments.

| Report | Admissible assignments | Passing the windows |
| :-- | --: | --: |
| None | 138,840 | 62,897 |
| Bin urgency | 19,972 | 14,456 |
| Bin histograms | 505 | 443 |

For every admissible assignment, the exchanges reach one in the filtered set, preserve all reports and the entire miss vector, and decrease or preserve the sorted top partial sums of each predictor's signed errors, keeping the total equal. The 3,683,873 partial-sum checks test majorization and hence all convex losses simultaneously. For cases without bins or with common bins, a separate implementation of the ordinary-row argument in Theorem 7 passes 3,361,988 partial-sum checks on 143,562 assignments. These checks test the reductions on small panels. They do not benchmark the upper runtime bound.
