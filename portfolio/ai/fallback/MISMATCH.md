# How much request mismatch would change a fallback decision?

## A sharp bound for a cascade

The [mobile check](MOBILE.md) encounters an evaluation problem. A seed can change what the agent is asked to do. Suppose a replay may combine different requests on at most a specified fraction of opportunities. How favorable a result could this produce? It matters whether the audit checks **the attempts reached before stopping** or **every label in the preassigned tuple**.

For the reached attempts the upper frontier has at most two rising pieces per template, for any number of arms. At every integer budget, permutations suffice. For all preassigned labels even mixtures of permutations can have a strict gap. We give the boundary for the latter claim below. These results were developed after the [dated plan](MOBILE_PLAN.md).

The problem is a finite transport problem with a binary stopping rule. [Lin and coauthors](https://arxiv.org/abs/2502.01164v2) use covariate matching and penalties to tighten causal bounds. [Le and coauthors](https://arxiv.org/abs/2108.07992v2) study multimarginal partial transport. Here the indicator of a class change depends on which outcomes are reached. We derive the frontier directly from binary marginal counts. The underlying unconstrained probability bounds and flow integrality are classical.

Take one template with $m$ labels and $h\ge2$ arms, called in order until the first success. Each arm has a fixed binary score at every label. Partition the labels into classes $g$, identical across arms. In the application a class means identical goal text within the template. This is an observable criterion. Equal text need not imply identical underlying state or randomness.

Before stopping, a replay draws the entire label tuple. Each coordinate is uniform. Dependence is unrestricted and the law may differ across templates, as in the taskwise U relaxation of the [paper](paper.md). A permutation schedule draws one label uniformly and applies a permutation to it for each arm. Equivalently, form $m$ tuples in which each column lists every label once. We express probabilities in **count units**, multiplying them by $m$. Count one mismatch if the labels used through the first success, or through the end on failure, are from more than one class. Count at most one per request. The budget $k$ bounds the expected count.

Let $R$ count rescues by arm $h$, and $N$ count failures of every arm. The backup is called $R+N$ times. Its incremental value at price $\lambda\in[0,1]$ is

$$
(1-\lambda)R-\lambda N.
$$

For a set of $n$ labels let $s_i$ and $f_i=n-s_i$ count successes and failures at position $i$. Compute

$$
r=\min(f_1,\ldots,f_{h-1},s_h),\qquad
b=\left(n-\sum_{i=1}^h s_i\right)_+ .
$$

Sum these numbers over the classes to obtain $R_0,N_0$. Compute them once on all $m$ labels to obtain $R_*,N_*$. Put $a=R_*-R_0$ and $d=N_0-N_*$, both nonnegative.

**Theorem 4 (reached attempts).** For every $k\ge0$,

$$
R\le R_0+\min(k,a),\qquad
N\ge N_0-\min(k,d).
$$

Both bounds are attained by the same law. At integer $k$ a permutation schedule attains them. At noninteger $k$ a mixture at the adjacent integers suffices. This gives the sharp upper value at every price. It gives the sharp upper recovery rate $R/(R+N)$ when the resulting denominator is positive. If the upper witness has zero denominator, the maximum rescue count is zero and every defined rate is zero.

To minimize value, complement the last arm's outcome and maximize at price $1-\lambda$, then negate the value. This exchanges $R,N$ and preserves every reached set. The lower rate follows by the same exchange, with the same convention on undefined ratios.

### Proof

**No mismatches and no restrictions.** On any group of $n$ labels the possible integer counts of calls to arm $h$ range from $L=(n-\sum_{i<h}s_i)_+$ to $H=\min_{i<h}f_i$. For any integer $D$ in that range, place the primary successes on the first $n-D$ rows. Use consecutive positions around a circle, continuing each arm where the previous arm left off. No arm needs to repeat a row and together they cover the circle. When $D=n$, there are no primary successes. Put as many backup successes as possible on the $D$ remaining rows. Choosing $D=\max(L,\min(H,s_h))$ gives $R=r$ and $N=b$. The bounds in the opposite direction follow from the capacities for $R$ and the union bound for $N$. Within each column, assign the actual labels of each binary type bijectively to the specified positions.

Applying this argument inside each class attains $R_0,N_0$ with all labels aligned by class. Applying it to all labels together attains $R_*,N_*$. These are the familiar intersection and union bounds. The budget couples the two constructions.

**Repair.** Take any law with reached mismatch count $c$. Keep all first labels. On requests with no reached mismatch, also keep every other reached label. For each later column, fill the remaining slots within the class of the first label. This is possible because that class originally supplies the same total mass to every column, and every fixed slot in it uses one label of the class. For fractional mass one can split slots according to the remaining label distribution. The repair can change only the outcomes of the $c$ mismatched requests. It gives the bounds $R\le R_0+c$, $N\ge N_0-c$, including at $c=0$.

**Attainment.** Start with the aligned schedule. A change below uses only labels in slots where they were never called, apart from the one request being changed. Exchange labels in each affected column to retain permutations. All other reached prefixes stay intact. Thus each step introduces at most one new mismatch.

1. For the first $\min(a,d)$ steps, turn a failure of all arms into a rescue. An unused final success is available since $R<R_*\le s_h$.
2. If $d>a$, the remaining steps must convert all-failure requests into earlier successes. Now $R=R_*$ and $N>N_*$. Necessarily $R=s_h$, since $R=H$ would preclude $N>0$. The number of unused earlier successes is
   $$
   \sum_{i<h}s_i-(m-R-N)=\sum_{i\le h}s_i-m+N\ge N-N_*.
   $$
   Each can resolve one all-failure request. The first column is always reached so none of these unused successes is in it.
3. If $a>d$, the remaining steps increase rescues with $N=N_*$. Here $N_*=0$. Otherwise $R_*=s_h$ and the current $R+N_*$ would be below $L$. Choose a request whose earlier success occurs at the **latest** possible position $j<h$ among the remaining earlier successes. In every primary column from $j$ onward, the only reached failures are the $R$ already rescued requests. Each such column has $f_i\ge R_*>R$ failures. Hence an unused failure is available in each column. In particular $j$ cannot be the first column. Use these failures and an unused final success to turn this request into a rescue. Choosing the latest success first is important because otherwise a needed failure might still be in use.

Stopping after any integer number of steps up to $\max(a,d)$ realizes the two counts. Both formulas are linear between successive integers, proving the mixture statement. $\square$

### Many templates and arbitrary stopping costs

With equal weights and a common number of labels, add the base values. For each template attach the following slope and length pairs.

| Value per additional mismatch | Available count |
|--:|--:|
| $1$ | $\min(a,d)$ |
| $1-\lambda$ | $(a-d)_+$ |
| $\lambda$ | $(d-a)_+$ |

Spend a pooled budget in decreasing order of slope. The pieces within each template are concave. Moving budget from a smaller marginal gain to an available larger one can only help, proving the rule. Each length is integral. At most one template needs a lottery. The [calculator](scripts/mobile_policy.py) implements both frontiers. These are **upper and lower bounds on a fixed cascade's incremental value**. They do not optimize a live policy or claim that a real service would choose a matching after seeing failures.

The same permutation conclusion extends to an arbitrary fixed payoff for each stopping position, including the all-failure outcome. The following flow argument also gives a check on why counting only reached labels matters.

**Proposition 5.** At an integer reached-mismatch budget the extremal payoff for one template, with arbitrary payoffs for the $h+1$ outcomes just described, is attained by a permutation schedule.

**Proof.** Send $m$ units of flow. An outcome $j\le h$ denotes first success at $j$, and $j=h+1$ denotes no success. Reserve some requests as class-consistent. In class $g$ their terminal counts $x_{gj}$ obey

$$
x_{gi}\le s_{gi},\qquad
\sum_{j>i}x_{gj}\le f_{gi}\qquad (i=1,\ldots,h),
$$

where the capacities are the class counts in column $i$. Their sum is at most $n_g$. Realize this by a chain with an exit at each success of capacity $s_{gi}$ and a continuing edge of capacity $f_{gi}$. Feed each chain from the source with capacity $n_g$. Connect terminal $j$ in each chain to a global terminal $j$. Allow a separate path from the source through one edge of capacity $k$ to any global terminal, bypassing the class chains. From the global terminals route all flow to a sink by a reversed copy of the chain with capacities on the **whole** template. This enforces the same inequalities on total terminal counts. Charge each terminal's payoff on the edge entering its global copy.

Any replay gives such a flow by putting mismatches on the bypass. Conversely, assign the reserved prefixes using distinct labels of the indicated types within each class and column. Assign the bypass prefixes from the leftover global labels. There are enough of each type by the global constraints, after subtracting the reserved usages. Complete the unused slots in each column arbitrarily. A bypass prefix can happen to be consistent, so the true count is at most the bypass flow. Fractional assignments work by splitting slots. With integer capacities an optimal flow may be taken integral. Indeed, at a fractional optimum the edges with noninteger flow contain an undirected cycle by conservation and integer supplies. One can perturb around the cycle in either direction, so the objective is flat in that direction. Continue until an edge becomes integral and repeat. All resulting column assignments are permutations. $\square$

The [flow constructor](scripts/mobile_flow.py) takes a goal class per label, the binary score arrays, an integer budget and a payoff for each possible stopping outcome. It returns the exact optimum and the label tuples. It checks that the residual network has no negative-cost cycle and evaluates the result from the returned permutations. Its tests compare against exhaustive schedules on 240 small instances with arbitrary payoffs and against the formula on 492 cases with up to eight arms.

## Auditing every preassigned label

Now count one mismatch if **any** labels differ in class, including the unused tail. Let $V(k)$ denote maximum net value under this stricter audit. At $k=0$ the bounds are unchanged by the repair argument. At positive budgets they can differ substantially.

### A compressed optimization and a sharp universal slope

For a block of mass $n$ with success masses $s_i$ define its unconstrained best total

$$
F(n,s)=(1-\lambda)\min(n-s_1,\ldots,n-s_{h-1},s_h)
       -\lambda\left(n-\sum_{i=1}^h s_i\right)_+ .
$$

The circle construction also works on divisible mass, using intervals in place of rows. In class $g$ withdraw mass $u_g$ from every arm and let $v_{gi}$ be the success portion in arm $i$. Use

$$
0\le v_{gi}\le s_{gi},\quad 0\le u_g-v_{gi}\le f_{gi},\quad
\sum_g u_g\le k .
$$

Then

$$
V(k)=\max_{u,v}\left\{
\sum_g F(n_g-u_g,s_g-v_g)+
F\left(\sum_g u_g,\sum_g v_g\right)\right\}.
$$

Indeed all tuples that are aligned in every column can be reserved. Each column has the same remaining mass per class. Pool those remainders to obtain the upper bound. Conversely, use optimal alignments on the retained blocks and one unconstrained alignment on the pool. Only pool tuples can be mismatched. All success and failure counts can be lifted to labels by uniform splitting within each type in each class. More explicitly, split the available label mass of each type between the retained block and the pool in proportion to its requested amounts. For integer counts use disjoint subsets of labels instead. The maximization is a linear program after introducing variables for the minima and positive parts. Its size is linear in the number of class and arm pairs.

**Proposition 6.** For $h\ge2$ and every $0\le\lambda\le1$,

$$
V(k)-V(0)
\le \frac{h-1-(h-2)\min(\lambda,1-\lambda)}{h}\ k .
$$

The coefficient is sharp.

**Proof.** Rematch the pooled portion alone within each class. This gives two laws on the same mass, with the same marginal binary scores. In probability units on that mass, let $x$ be the increase in rescues and $y$ the decrease in all failures when moving from the aligned to the pooled law. For an intersection of $h$ events of given probabilities $p_i$, the range is at most

$$
\min_i p_i-\left(\sum_i p_i-h+1\right)_+ \le (h-1)/h.
$$

So $x,y\le(h-1)/h$. Also $x+y\le1$, by bounding $x$ by the backup success fraction and $y$ by its failure fraction. Maximizing $(1-\lambda)x+\lambda y$ under these bounds gives the result.

For $\lambda\le1/2$ use $h$ distinct classes of size one. Encode an outcome by primary failure bits followed by the backup **success** bit. Each row has exactly one zero, in a different position for each row. By permuting columns independently, collect all zeros together. This gives $h-1$ rescues and eliminates one all-failure row at a cost of at most $h$ mismatches. For $\lambda\ge1/2$ use failure bits throughout. Start with $h-1$ all-one rows and one all-zero row, and spread the zeros to distinct rows. This gains one rescue and eliminates $h-1$ all-failure rows. The bound is attained in both cases. $\square$

### How far apart can the audits be?

Write $U(k)$ for the upper value in Theorem 4 and $V(k)$ for the all-label upper value. Here $U(k)$ is a function, while class U in the main study names the one-way marginal restriction.

**Proposition 7.** For all $k\ge0$,

$$
V(k)\le U(k)\le V(hk).
$$

The factor $h$ is best possible at every $\lambda<1$. At $\lambda=1$ the best factor is two.

**Proof.** A mismatch reached before stopping is also a mismatch of the full tuple. For the converse comparison, retain every reached prefix. In class $g$ let $w_{gi}$ count labels of that class consumed at column $i$ by the requests that already have a reached mismatch somewhere in their prefix. If their total request count is $c$, then $\sum_g w_{gi}\le c$ for every $i$. The remaining requests with first class $g$ have count $r_g=n_g-w_{g1}$. They are consistent through stopping.

To complete all $r_g$ tuples within $g$, the deficit of labels in column $i$ is at most

$$
e_{gi}=(r_g+w_{gi}-n_g)_+=(w_{gi}-w_{g1})_+ .
$$

At least $e_{gi}$ of the $r_g$ requests left column $i$ unused, by feasibility of the original prefixes. Set aside $\max_i e_{gi}$ of the $r_g$ requests, choosing those that stopped earliest. Since unused slots are nested suffixes, this frees at least $e_{gi}$ unused slots in every column $i$. Fill the other tuples within class, preserving reached labels even on the set-aside requests. Complete all remaining slots arbitrarily. The set-aside count is at most $\sum_g\sum_{i=2}^h w_{gi}\le(h-1)c$. This proves the factor, also for divisible mass.

For sharpness take $h$ singleton classes. The rows of primary-failure and backup-success bits are the $h$ unit vectors. For $\lambda<1$ the best possible payoff is $1-\lambda$. One reached mismatch suffices. Only one row fails initially, and it can take the uniquely useful label in every column. To achieve that value one whole unit of mass must be rescued, exhausting each label in at least one column. No fully consistent tuple can then be formed.

For $\lambda=1$ only the reduction of $N$ matters. In the attainment proof of Theorem 4 each unit reduction requires just one exchange between two rows. Stop once the desired reduction is reached and interpolate when needed. Two is necessary with the two singleton rows $10,01$ in the same encoding, since the first and last columns must be swapped relative to one another to eliminate all failures. Extra constantly failing primary arms preserve the example. $\square$

### Exactly when permutation lotteries suffice universally

A permutation lottery mixes schedules **before** applying the budget. It can include schedules costing more than $k$ provided that their mean cost meets the limit. This comparison concerns the maximum of the incremental net objective, with uniform one-way label margins. It does not impose any pairwise-uniform constraints.

**Theorem 5 (all preassigned labels).** For given $h,\lambda$, ask whether permutation lotteries always attain $V(k)$ for all $m$, scores and budgets. The answer depends on the allowed goal partitions.

| Number of arms | All partitions permitted | Only singleton classes |
|:--|:--|:--|
| $h=2$ | Every price | Every price |
| $h=3$ | $\lambda=0$ only | $0\le\lambda\le1/2$ |
| $h\ge4$ | No price | No price |

A single class on a template is harmless at every price. The quantifiers are universal over problem sizes. A negative entry says a counterexample exists.

**Positive cases.** Two columns reduce to a doubly stochastic matrix and the classical Birkhoff decomposition. Equivalently, a matrix with fixed integral row and column sums has integral extreme points by the same cycle argument as for Proposition 5.

For three columns it is enough to maximize net value minus $\mu$ times the mismatch count for each $\mu\ge0$. Indeed the feasible count and value pairs form compact polygons after taking mixtures. Their upper boundaries for a budget are determined by supports of nonnegative slope, including the limit as $\mu$ grows. The pool construction charges $\mu$ per withdrawn unit. This is exact. Any alignment may withdraw precisely its mismatched tuples, and constructing an alignment from the optimal withdrawals can only use fewer mismatches.

First take singleton classes. Use binary rows $(a,b,c)$ for two primary failures and a backup success. Let $x_t$ be the withdrawn count of each of the eight row types, between zero and that type's multiplicity. Write $n,A,B,C$ for the total withdrawn mass and its three bit sums. The support objective, apart from the original aligned value, is

$$
(1-\lambda)\min(A,B,C)
-\lambda(A+B-C-n)_+
-\sum_{t=(a,b,c)} x_t ab(c-\lambda)-\mu n .
$$

An integer optimizer suffices because all withdrawn counts can then be implemented by permutations.

The displayed objective is affine on pieces of the box. Choose a maximizing vertex of one piece. Away from $A+B-C-n=0$ the only non-box equalities needed are ties for the minimum. Indeed $A+B-C-n>0$ forces $C<\min(A,B)$. The possible tie equations have coefficients in $\{0,\pm1\}$. For two independent ties, use $A-C=B-C=0$. Every column of their coefficient matrix is $(a-c,b-c)$, with its nonzero entries having a common sign. Every nonzero two-by-two minor is therefore $\pm1$. With integer box endpoints, such a vertex is integral.

On $A+B-C-n=0$ we have $C\le A,B$. The objective on this entire section is affine. Choose a vertex of the section, with at most one free count. The coefficients $a+b-c-1$ have absolute value at most one except at type $001$, with coefficient $-2$. Thus the only case left is a half-integer count of $001$. The only positive coefficient is at $110$, so at least one unit of $110$ is present. Also $A-C=n-B\ge x_{001}$ and $B-C=n-A\ge x_{001}$. Put $t=1-\lambda$.

* If $\mu\le t$, increase $x_{001}$ by $1/2$. The minimum rises by $1/2$ and the positive part stays zero. The objective cannot decrease.
* If $\mu>t$, reduce $x_{001}$ by $1/2$ and $x_{110}$ by one. This preserves the section. The change is $3\mu/2-t/2-\lambda\ge0$ when $\lambda\le1/2$.

Either move gives integer counts. This proves the singleton case.

Now allow arbitrary classes and set $\lambda=0$. For class $g$ let $p_{gi}$ count ones in column $i$ of the same encoding and let $\ell_g=\min_i p_{gi}$. At a withdrawal $u_g$ we may reserve $\min(\ell_g,n_g-u_g)$ rescues in the retained block, assigning the most possible remaining ones in each column to the pool. Reserving fewer cannot help. Each unit of reservation sacrificed can raise each pooled column's supply by at most one and hence the pooled minimum by at most one. For the same reason one never needs $u_g>n_g-\ell_g$. Reducing such a withdrawal by a unit increases the reservation by one and costs at most one of each pooled supply. The argument holds for fractions of a unit as well.

The additional rescues are therefore

$$
\min_i\sum_g\min(u_g,p_{gi}-\ell_g).
$$

View each successive unit $j=1,\ldots,n_g-\ell_g$ of $u_g$ as a binary row with bit $i$ equal to one if $p_{gi}-\ell_g\ge j$. These rows are nested within each class. Drop the order constraint and optimize the pooled minimum less the withdrawal charge with a variable in $[0,1]$ for each row. The tie-minor argument above gives an integer optimum. Reordering the selected rows to take the earliest ones in each class cannot decrease any supply. All class and pool arrangements can now use permutations, proving the last positive case.

**Counterexamples.** All counts below use the same primary-failure and backup-success encoding. In a permutation, any mismatch forces at least two mismatched tuples. A changed column relative to the first must preserve each class count. In particular a lottery at budget $3/2$ has probability at most $3/4$ of using any such change.

* **Mixed classes, $h=3$, any $\lambda>0$.** Put $000,111$ together and put $110$ alone. At zero budget the best total is $1-2\lambda$. Withdraw all of $110$ and half a unit from the other class with withdrawn bit counts $(0,0,1/2)$. These are separate column withdrawals. The pool and the retained block each have size $3/2$ and bit counts $(1,1,1/2)$. Each admits half a rescue and no all-failure mass. The total is $1-\lambda$, the unconstrained optimum, at budget $3/2$. A permutation lottery gains at most $3\lambda/4$ above the aligned value.
* **Singletons, $h=3$, $\lambda>1/2$.** Use $110,001$. Withdraw the former and half the latter. At the same budget this gives $(1-\lambda)/2$, a gain of $(1+\lambda)/2$ over $-\lambda$. Deterministic schedules can gain at most one and require two mismatches for any gain, so the lottery gains at most $3/4$.
* **Singletons, $h=4$, $\lambda<1$.** Use $1100,0110,1010,0001$. Withdraw half of each of the first three and all of the fourth. Each pooled column has one available one, so one rescue and no all-failure mass are possible at budget $5/2$. A permutation achieving any positive value must make a rescue from at least three distinct labels. Each such label is unavailable for a fully aligned tuple. This requires at least three mismatches. The lottery earns at most $5(1-\lambda)/6$.

Extra constantly failing arms before the backup preserve these obstructions. Copy an existing label coordinate to extend a witness at no extra mismatch cost, and project out those arms to turn any permutation lottery into one on the smaller panel with weakly fewer mismatches. The second example covers $\lambda=1$ for the longer cascades as well. $\square$

## Independent checks

The [mismatch test](scripts/mobile_mismatch.py) checks all $2^9$ binary three-arm panels with three labels and all five partitions. A common relabeling gives 528 cases. Every fractional one-way-uniform vertex obeys Theorem 4, and deterministic permutations attain both counts together at each integer budget. At price $1/4$, all-arm permutation lotteries miss the optimum for some budgets in four cases with two classes and none with three. At $3/4$ they miss in 17 two-class and seven three-class cases. The search compares entire upper polygons.

For reproducibility, scale the uniform one-way constraints to unit slice sums. A vertex has independent positive-support columns, hence at most seven entries by rank. If a label has degree one, its edge takes weight one and isolates all three incident labels. The remaining two-label problem has either a permutation or the four equal-weight edges of a parity class. To see the latter, one-way rank four and minimum degree two force exactly four edges. Pair them along each of the three axes by common label. A repeated pairing leaves a bipartite graph and an alternating perturbation. Three distinct pairings give the complete graph on four edges and force weight $1/2$ at each. With no isolated label in the three-label problem there are six or seven entries. At six every degree is two. At seven each axis has one degree-three label, which we may name zero. The script tries those supports, solves all slice equations exactly and restores arbitrary label names. It obtains 1,386 vertices, including 36 permutations.

A separate recursion tests all 55,980 binary marginal specifications with two goal classes of sizes two and one and $h=2,\ldots,6$. It tracks the unresolved and ever-mismatched requests directly under every next-column permutation. Within a class, rearranging one column beforehand only permutes the candidate schedules. This is why counts by arm and class suffice here. These tests and all AndroidWorld comparisons are in the [transcript](evidence/mobile_mismatch.txt). The finite checks provide opportunities to falsify the general arguments. They do not establish them by extrapolation.
