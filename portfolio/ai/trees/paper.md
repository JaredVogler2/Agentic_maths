# Designing speculative trees from target-path rank marginals

## Abstract

A speculative decoder can estimate how frequently its first, second and later choices match a target token at each depth. Those histograms need not determine the probability of a full matching prefix. We maximize worst-case matched depth over all joint rank laws with given marginal histograms and a fixed budget of verification nodes. A first-exit linear program reduces the adversary to a number of variables linear in the tree size for fixed rank width. Its dual implies that some optimal tree consists exactly of prefixes below an additive penalty threshold. This yields an exact search over ordered trees, including when each marginal is allowed to move within a total variation ball. Fractional penalties are necessary even with six binary depths. A tree optimized under independence can lose a factor arbitrarily close to the smaller of the depth and node budgets under dependence. We also give a sharp bound and an exact search when each parent must keep its earlier-ranked children. In a matched probe on 512 synthetic prompts at two sizes of Qwen3.5, the pooled robust tree improved the recomputed floor but lost observed matches at both sizes. Within templates, a nominal robust tree transferred from the other size lost to recalibration 70 times in 80 comparisons and tied ten times. Even one local calibration prompt often helped the product rule. Moving the tree from 2B to Dory 2.0 4B lost 1.544 matches per prompt against a local fit. A simple first-choice chain almost tied the local result there. The analysis concerns greedy paths and fixed trees, with no measured latency gain.

## The decision and the information boundary

A batch of contexts will use one fixed rank tree for the next verification pass. The root is the current context. At depth $d$ a proposal rule supplies an ordered list of distinct tokens for each reached prefix. The rule may be parallel across positions or may condition on the branch. The target is decoded greedily, using a fixed rule for ties. The verifier counts how many target tokens appear consecutively along a branch. We exclude any bonus token.

Imagine recording the target path independently of the tree. At position $d$, feed the **true preceding target tokens** to the proposal rule, including any proposal state it would maintain along that prefix. Let $R_d$ be the rank of the next target token. The default selectable labels are $1,\ldots,K$. Pool all later ranks as a forbidden symbol $\bot$. A target termination can likewise force $\bot$ at subsequent positions. For fixed horizon $D$, write
$$
q_{dj}=\Pr\{R_d=j\},\qquad 1\le d\le D,\quad j\in\{1,\ldots,K,\bot\}.
$$
These are unconditional histograms across contexts at a given position. A histogram collected only after earlier verification successes is a different quantity. A softmax probability assigned by a draft model is also a different object. A rule unable to supply off-path labels after a miss does not provide these marginals without an additional calibration pass.

A deterministic tree $T$ contains at most $B$ nonempty words of length at most $D$ on selectable labels. It includes every nonempty prefix of every node. For a rank path $r$ define
$$
L_T(r)=\sum_{d=1}^D {\bf1}\{r_{1:d}\in T\}.
$$
Let $\mathcal P(q)$ contain all joint laws with marginals $q$. We study
$$
V_q(T)=\min_{P\in\mathcal P(q)} E_P L_T,\qquad
V_q^*=\max_{|T|\le B} V_q(T).
$$
The law can depend on the selected tree. It can couple the ranks in ways no particular model would generate. The bound protects against all dependence consistent with the information retained. The objective assigns equal cost to all verified nodes. A latency model with shape-dependent cost would need an additional constraint.

### Which parts already exist?

Cai et al. [1] derive the sparse Medusa construction using products of per-head accuracies under independence. With a known joint law, each node contributes its prefix probability. These probabilities are nonincreasing along branches, so the $B$ largest, breaking ties in favor of ancestors, maximize the total. The same argument using products of marginal masses gives the independence-optimal tree. Adaptive tree construction is studied by Wang et al. [2]. Oda et al. [3] show how marginal drafting can lose dependencies and learn autoregressive corrections. TAPS [4] and TreeSpark [5] target prefix scoring or calibration. Hu et al. [6] study exact stochastic verification and target flow. Sharma [7] provides local acceptance certificates for greedy verification.

Dependence-robust optimization, multi-marginal transport and the cost of assuming independence have established foundations [8–10]. Robust optimization of other tree structures includes binary search trees and Huffman codes [11]. Our question is which *static rank prefixes* to buy when the joint rank law is unidentified. The claims concern the exact exit formulation, its consequences for tree shape and marginal drift, a fractional obstruction, and the extremal price for the product tree. The observation that marginals can lose dependence information is established.

## A small adversary and its dual

Make a set $E(T)$ of terminals. Every first missing child of the root or a retained node at depth below $D$ is an exit terminal, including $\bot$. A retained node at depth $D$ is a hit terminal. For terminal $e$ let $v_e$ be the word including its missing edge if applicable. Its reward $b_e$ equals $|v_e|-1$ on an exit and $D$ on a hit. Put $A_{dj,e}=1$ if $v_e$ reaches position $d$ with label $j$, zero otherwise.

**Theorem 1 (exit formulation).** The exact worst-case mean is
$$
\begin{aligned}
\min_{x\ge0}\quad &\sum_e b_e x_e\\
\text{subject to}\quad &\sum_e x_e=1,\qquad Ax\le q.
\end{aligned}
$$
There are at most $(K+1)(B+1)$ terminal variables and $D(K+1)$ marginal inequalities. A dual certificate consists of a scalar $M$ and nonnegative penalties $c_{dj}$ satisfying
$$
M-\sum_{d\le |v_e|}c_{d,(v_e)_d}\le b_e
\quad\text{for every terminal }e.
$$
The maximum certificate value $M-\sum_{dj} q_{dj}c_{dj}$ equals the minimum.

*Proof.* Any law on full paths gives terminal masses $x$ by stopping at its first exit or final hit. The used portion of each marginal is at most its total mass. Conversely, at depth $d$ the deficits $q_{dj}-(Ax)_{dj}$ are nonnegative and sum to the mass of terminals that ended before $d$. Assign those labels to the unfinished suffixes of exactly that mass, splitting paths as needed. This can be done separately at every later depth. A suffix extension cannot alter the first exit. This constructs a joint law with the desired marginals and reward. Finite linear programming duality gives the certificate. $\square$

Counting the missing label in $A$ is essential. Omitting it lets the adversary exit through a symbol whose known mass could be zero.

### A threshold characterization

For any $0\le M\le D$ and nonnegative $c$, form the following set over *all* symbols, temporarily including the forbidden one.
$$
T(M,c)=\left\{r_{1:t}:
 1\le t\le D,\quad t-1+\sum_{d=1}^t c_{d,r_d}<M\right\}.
$$
A certificate is usable only if this set has at most $B$ nodes and contains no forbidden symbol. Every prefix of a required word is required since shortening removes a unit of depth and a nonnegative penalty.

**Theorem 2 (optimal shape).** Some optimal tree is precisely $T(M,c)$ for a maximizing usable certificate. Its penalties can satisfy
$$
\min_j c_{dj}=0,\qquad
c_{dj}\le (M-d+1)_+.
$$
Within a depth, sort the selectable labels by *decreasing empirical mass*, with ties fixed. There exists an optimal tree closed under replacing any coordinate by any earlier selectable label in this order.

*Proof.* For a fixed tree, subtract $m_d=\min_j c_{dj}$ at each depth and subtract $\sum_d m_d$ from $M$. The objective is unchanged. The left side of an exit constraint decreases by the sum of the subtracted minima after the exit. Following minimum-penalty labels to the first exit or a hit shows that the adjusted $M$ is at most $D$. An optimum can have $M\ge0$ since zero is feasible.

Every word in $T(M,c)$ must then be included. If it were absent, the first missing edge at or before its end would violate a dual constraint. Conversely, a tree containing all these words satisfies every exit inequality, and terminal hits are safe because $M\le D$. Equality at the threshold permits omission. Truncating a penalty at $(M-d+1)_+$ changes no required word, since the penalty at its cap already prevents inclusion there and below. At these caps a forbidden symbol never needs to be selected. Indeed for a usable normalized certificate its penalty must reach the cap, as one can follow minimum-penalty symbols up to that position whenever $M>d-1$.

Now permute penalties among selectable labels separately at each depth, giving the smallest penalty to the largest $q_{dj}$. The number of required words is unchanged, forbidden symbols remain excluded, and the weighted penalty cannot increase by rearrangement. Starting with an optimal tree and its dual, this gives a usable tree with at least the optimal value, proving both claims. $\square$

The order can differ across positions and can reverse the numerical ranks of the proposal rule. It is estimated before choosing the tree.

## Marginal drift and an exact search

Let the center at depth $d$ be $q_d$. Allow a marginal $p_d$ in the ball $\frac12\|p_d-q_d\|_1\le\rho_d$. Joint dependence remains unrestricted. Order selectable labels by decreasing **center** mass, then place the forbidden label last. Define $q_d^-$ by moving up to $\rho_d$ of probability to the forbidden label, draining the first label completely before the second, and so on.

**Theorem 3 (variation budgets).** An optimal tree for this ambiguity set exists in the center order of Theorem 2. For any such ordered tree its value with uncertain marginals is exactly $V_{q^-}(T)$, evaluating the shifted rows *without sorting again*.

*Proof.* In the exit program also optimize over $p_d$ in its ball and use $Ax\le p$. The objective in the dual becomes
$$
M-\sum_d \max_{p_d:\ {\rm TV}(p_d,q_d)\le\rho_d}p_d\cdot c_d.
$$
This follows by dualizing the terminal capacities while leaving the marginal polytopes explicit. All sets are finite-dimensional polytopes, so strong duality applies. Normalization and truncation remain valid.

Suppose $q_i\ge q_j$ among selectable labels in one row and $c_i>c_j$. After swapping these penalties, any candidate marginal with $p_i\ge p_j$ incurs at most its former weighted penalty. For $p_i<p_j$, swapping those two probabilities moves the vector no farther from the ordered center in absolute distance, and the old penalties on the swapped vector give exactly the new weighted penalty. Thus the row maximum cannot increase. Repetition proves that center ordering remains sufficient.

For every initial segment of the ordered selectable labels, its mass under an admissible row is at least its center mass minus $\rho_d$, clipped at zero. The shifted row attains *every one* of these lower bounds. It is therefore stochastically largest in this order. Starting with any admissible joint law, replace each coordinate by a weakly later label with the shifted marginal, using the conditional kernel of the monotone quantile coupling at that depth. Coupling these changes conditionally on the old path preserves the new marginal requirements. An ordered tree has a reward nonincreasing in every coordinate, including a change to the forbidden label. This transformation can only decrease the reward. Since $q^-$ is admissible, equality follows. $\square$

For one depth, a budget of one node, center $(0.51,0.49,0)$ and radius $0.20$, the correct guaranteed mass is $0.31$. The shift gives $(0.31,0.49,0.20)$. Sorting that shifted vector afresh would favor the second choice and appear to give $0.49$. Its actual guarantee is $0.29$.

### Search cost and a drift diagnostic

Generate the ordered trees by starting empty and adding a node only after its parent and all immediate coordinate predecessors are present. Retain each resulting set once. Every ordered tree admits such an insertion order by successively reversing a maximal-element deletion. One can restrict the search to exactly $B$ nodes whenever that many exist. Adding a minimal missing node preserves order and cannot lower the reward.

If the word $(r_1,\ldots,r_t)$ in the sorted order is selected, the cost in nodes is at least
$$
\sum_{i=1}^t\prod_{j=1}^i r_j.
$$
All coordinate predecessors at every prefix must be present. Hence $t\le B$ and every selectable rank index is at most $B$. After ordering and shifting, pool lower-priority labels beyond $B$ with the forbidden mass and truncate the horizon at $B$. Any joint law after pooling lifts by splitting each pooled cell in proportion to the original masses inside it, preserving all selected prefixes. The remaining universe has size bounded by a function of $B$ alone. Solving the exit LP for each ordered set gives a fixed-parameter algorithm in $B$ for rational data. The enumeration can still grow rapidly. In the binary, six-depth example the counts at budgets 4, 6, 8, 10 and 12 are 6, 22, 80, 247 and 686.

A separate check works for any fixed tree. For two known marginal arrays with row total variation distances $\delta_i$,
$$
|V_q(T)-V_{q'}(T)|
 \le\sum_{t=1}^D\min\left(1,\sum_{i\le t}\delta_i\right).
$$
Take an extremizing coupling under $q$ and remap each coordinate by a maximal coupling to $q'$. At prefix $t$ the probability of any change is bounded by the union bound. Sum and reverse the roles. The inequality can be tight. For a single chain with all mass initially on it, place disjoint first errors of masses $\delta_i$ at successive depths when their sum is at most one.

## A finite obstruction to integer penalties

The threshold resembles a sum of integer costs because each step adds one unit. Restricting the additional penalties to integers can lose value even for two selectable ranks.

**Proposition 4.** At $D=6$, $B=68$ and binary rows $(1-\epsilon,\epsilon)$ with $0<\epsilon\le1/3$ and no tail mass,
$$
V_q^*=6-\tfrac52\epsilon .
$$
The best certificate with integral threshold and penalties gives $6-3\epsilon$.

*Proof.* Set $M=6$, charge the second symbol $1/2$ at the first five positions and zero at position six. First symbols cost zero. At each position $d$ the forbidden label has charge $7-d$, including when its probability is zero. The threshold tree requires respectively $2,4,8,16,26,12$ nodes, exactly 68. This gives the claimed lower bound.

Suppose a better certificate exists. By Theorem 2 take first-symbol charges zero and second-symbol charges $x_i\ge0$. Write $M=6-\eta$. Then
$$
0\le\eta<\tfrac52\epsilon<1,\qquad
\sum_i x_i<\tfrac52-\eta/\epsilon .
$$
All 30 nodes at depths one through four are required because the last sum is less than $3-\eta$. Set $z_i=x_i/(1-\eta)$. Then $\sum_i z_i<5/2$. Identify each binary word with the subset of coordinates carrying its second symbol. At depth five, any omitted word has weight at least $(2-\eta)/(1-\eta)\ge2$ under $z$. At depth six every subset of weight below one is required.

Let $A$ be the number omitted at depth five. The complement within the first five coordinates of each omitted subset has weight below $1/2$, even after adding coordinate six. These complements with and without coordinate six give $2A$ distinct required words at depth six.

At least 13 subsets of six coordinates have weight below one. To see this, if any coordinate weighs at least one, the other five sum to less than $3/2$. Each complementary pair on these five has a member below one, giving at least 16. Otherwise all six singletons and the empty set qualify. Temporarily sort the weights $a_1\le\cdots\le a_6$. We have $a_2+a_3<1$, as the reverse would make $a_2+\cdots+a_6\ge5/2$. If $a_1+a_6<1$, five pairs involving coordinate one and the pair $(2,3)$ qualify. If $a_1+a_6\ge1$, then $a_2+a_3+a_4+a_5<3/2$. When $a_2+a_5<1$, the six pairs connecting $\{1,2\}$ to $\{3,4,5\}$ qualify. Otherwise $a_3+a_4<1/2$ and all six pairs among the first four qualify.

The last two depths therefore require at least
$$
32-A+\max(13,2A)\ge39
$$
nodes. Together with the first 30 this exceeds the budget.

For the integer restriction, $M\le5$ gives at most $5\le6-3\epsilon$. At $M=6$ a better integer certificate would have total additional cost at most two across second symbols. Moving larger costs to earlier positions weakly decreases the node count. Before both positions are reached this only tightens the cutoff, and afterwards it permutes the words. Two unit charges in the first two positions require 70 nodes. A double charge in the first position requires 78. Lower costs cannot help. Three unit charges in the first three positions fit, proving the integer statement. $\square$

## What independence can cost

Let $T_\times$ maximize the sum of products of the corresponding marginal masses. The following ratio uses matched draft tokens, with no constant added for the current or bonus token.

**Theorem 5.** For $V_q(T_\times)>0$,
$$
\frac{V_q^*}{V_q(T_\times)}\le\min(B,D).
$$
The leading constant one cannot be improved uniformly. The ratio can grow linearly even with two selectable labels.

*Proof.* Write $g$ for the total probability of the first-level nodes of $T_\times$. Every coupling gives this tree mean at least $g$. Independence is one admissible coupling, so $V_q^*$ is no larger than the product objective of $T_\times$. Each selected prefix has product mass at most $g$, and the disjoint prefixes at any fixed depth have total product mass at most $g$. These two bounds prove the inequality. If $g=0$, the optimum also vanishes.

For positive integers $h$ and $s\ge3$, take $D=(s+2)^2$, $B=hD$ and $k=h(s+2)$ first labels. Give the first $h$ labels mass $1/(hs)$ each. Give each of the other $h(s+1)$ labels mass $(s-1)/(hs(s+1))$. The second rank has a common outcome of mass $1-1/s$ and an uncommon outcome of mass $1/s$. All later coordinates are deterministic. Unused labels can have zero probability.

Under independence, every continuation through a leading first label and the common outcome has larger mass than any nonleading first label or any uncommon continuation. Thus the unique product tree extends precisely $h$ common chains through depth $D$. A coupling sends every leading first label to the uncommon outcome. The product tree has worst mean $1/s$.

Instead include all $k$ first labels and extend each common chain to depth $s+2$, using exactly $B$ nodes. Its mean under every coupling is $1+(s+1)(1-1/s)$. The ratio to the product tree is $s^2+s-1$, asymptotic to $D$. With $h=1$ the horizon may also be lengthened arbitrarily without changing the first $B$ product choices or the guarantee of the alternative. This covers the regime in which the node budget binds.

For a binary example, let $B=D\ge20$. Use $(3/4,1/4)$ at the first four depths, then deterministic first symbols. Since $(3/4)^4>1/4$, the product tree consists of one chain. Its worst mean is $3/2$ by the union bound, attained by exactly one error uniformly placed among the first four positions. A tree that covers the no-error path and each single-error path through depth $\lfloor D/5\rfloor$ costs at most $D$ nodes. The expected error count is one, so at least half the mass has at most one error. The guaranteed mean is at least $\lfloor D/5\rfloor/2$. Even adding one fixed bonus token to both rewards leaves a linear separation in this binary family. $\square$

A small instance of the first family has five first labels, depth 25 and 25 verification nodes. The product guarantee is $1/3$, while branching on all five and extending each to depth five guarantees $11/3$.

![The two joint laws have identical histograms at both uncertain positions. The highlighted cell determines survival after the first token on the single chain. The five-chain alternative has a constant mean under either law.](figures/coupling.pdf)

### Hidden randomization changes the problem

With a hidden, independent lottery over trees, the adversary may choose the joint law before seeing the sampled tree. Finite minimax then gives the mixed value as the minimum over admissible couplings of the sum of their $B$ largest selectable prefix probabilities. For any fixed coupling, the best response buys those prefixes, which proves the identity. This supplies a convex optimization problem, though the explicit prefix universe can be large.

For $D=2$, $B=3$ and both rows $(0.51,0.49)$, a deterministic tree can keep two first symbols and one child, or one first symbol and both of its children. Both have best robust value $1.02$. Keep both first symbols and randomize uniformly between the two children of the leading first symbol. The mean becomes $1+0.51/2=1.255$ under every coupling. The joint table
$$
\frac{1}{200}
\begin{pmatrix}
51&51\\
51&47
\end{pmatrix}
$$
gives no tree a higher mean. This proves a strict gap and explains why a search restricted to one ordered shape needs the deterministic information assumption.



## When a parent must take its leading choices

Some implementations may generate or retain the first $m$ choices of a parent together. Model this by requiring the presence of every earlier numerical sibling whenever child $j$ is present. This is a restriction on the *verification set*. Computing a top-$j$ list and checking only selected entries from it would still permit the original model. Let $H(A)$ add exactly the missing earlier siblings to each child of a prefix-closed set $A$. No descendants of an added sibling are mandatory. Call $S$ legal when $H(S)=S$.

**Theorem 6 (price of leading siblings).** If $B\ge K$, every tree $T$ has a legal replacement $S$ within budget satisfying, on every path $r$,
$$
L_S(r)\ \ge\ \max\{{\bf1}\{L_T(r)>0\},\lfloor L_T(r)/K\rfloor\}
\ \ge\ \frac{L_T(r)}{2K-1}.
$$
The last factor is sharp uniformly over budgets and horizons for each $K$. It carries over to every expectation and every worst-case expectation under a common set of laws. When $1\le B<K$, no positive uniform fraction is possible.

*Proof.* Keep as a core each prefix of length $t\ge1$ with an extension in $T$ of length $Kt$, allowing equality. This is prefix closed. For each such prefix, choose one witnessing extension and charge its $K$ nodes at depths $(t-1)K+1$ through $tK$. These nodes are at or below the prefix. Distinct prefixes at the same depth have disjoint descendant sets, and distinct prefix lengths use disjoint depth intervals. Each core node therefore has $K$ distinct original nodes to pay for itself and all earlier siblings. At the first level include all $K$ children, using the charge of any one retained first-level node. If the core is empty include those $K$ children alone.

A matched path of length $L$ retains its first $\lfloor L/K\rfloor$ steps, and at least one for positive $L$. If $j=\lfloor L/K\rfloor\ge1$, then $L\le(j+1)K-1\le j(2K-1)$. The shorter paths satisfy the same bound with the single preserved match. For sharpness, take $D=B=2K-1$ with the target always at rank $K$. The free chain matches all steps. Each matched step costs a legal tree $K$ distinct nodes. It can match only one. With $1\le B<K$ it cannot match even one. For fixed $D$ the sharp denominator over budgets $B\ge K$ is $\min(D,2K-1)$. A positive match preserves at least one, and the same constant rank path attains equality at $B=\max(K,\min(D,2K-1))$. $\square$

When all rows decrease in native rank, Theorems 2 and 3 already give a legal optimum at no loss. More generally the optimal legal tree need not be closed under the frequency order. A two-step computation recovers it.

**Theorem 7 (exact search with leading siblings).** At each depth choose any linear order of the selectable labels consistent with
$$
i<j\ \text{and}\ q_{di}\ge q_{dj}\quad\Longrightarrow\quad i\text{ precedes }j.
$$
Enumerate *all* such order sequences. For each sequence enumerate prefix-closed sets $A$ that are coordinatewise down-sets in those orders and satisfy $|H(A)|\le B$. Maximize the guaranteed value of **$A$** over these candidates. The result equals the optimal legal value, and the hull of a maximizer attains it. For marginal variation, value each candidate by shifting the rows in its chosen orders with the forbidden symbol last.

*Proof.* Every candidate gives a lower bound by adding its missing siblings. The shift proof in Theorem 3 for an already ordered tree works in any specified row orders. For the reverse inequality, start with a normalized optimal dual for a best legal tree. Its strict threshold set from Theorem 2 has a feasible hull because it lies inside that legal tree.

Whenever a pair satisfies the displayed precedence rule but $c_{di}>c_{dj}$, swap these charges. The row penalty cannot increase by the exchange in Theorem 3. Within any parent at depth $d-1$, the required children at these two indices either stay both present or both absent, or a required $j$ moves to $i$. The largest required numerical child cannot increase. In fact
$$
|H(A)|=\sum_{w\in A\cup\{\varnothing\}}
\max\big(\{j:wj\in A\}\cup\{0\}\big).
$$
Below depth $d$ the required subtrees and their sibling additions are merely permuted. Costs at earlier depths do not change. Hence the new threshold set still has a feasible hull. Each strict exchange increases $\sum_{d,j\le K}j c_{dj}$ and there are finitely many permutations. Break remaining ties in increasing numerical order. The resulting threshold set is enumerated and its guaranteed value is at least the dual objective, proving equality. $\square$

For $K=2$ every such hull is itself a down-set in the same orders. An added rank-one leaf has its rank-two sibling present. Lowering an earlier coordinate of that sibling preserves membership in the core, so its lowered rank-one sibling belongs to the hull as well. A lowering in the final coordinate, if any, yields the original rank-two sibling. Thus for binary choices it suffices to score legal ordered sets directly. For arbitrary $K$, no label greater than $B$ can appear in a legal tree. One may first truncate those ranks into the tail and stop after depth $B$. The same splitting argument as before lifts pooled laws, also for variation balls. For a zero-mass pooled cell, distribute any added mass inside it arbitrarily. The enumeration is fixed-parameter in $B$.

At $K=B=3$, $D=2$, take the two rows $(1,4,2,0)/7$ and $(7,0,0,0)/7$. The legal solution $\{1,2,21\}$ scores $9/7$. The intermediate first order $2,1,3$ admits this set as a core. The largest feasible core score in frequency order is $8/7$, and in numerical order it is one. An added sibling can itself improve the score.

It is also unsafe to shift a general hull as if it were ordered. Suppose the first label is deterministic at rank one, the second row is $(1,3,2,0)/6$, and the radii are zero and $4/6$. The core $\{1,12\}$ respects second order $2,3,1$. Its hull $\{1,11,12\}$ misses child $13$. The shift in that order leaves mass $1/6$ on label one, but the true guarantee for the second step is zero. All mass on labels one and two can move to the tail.

### Closed form at two depths

Let $A_t$ be the total first-position mass in native ranks $1$ to $t$, $U_{tm}$ the sum of the $m$ largest first-position masses among them, and $C_s$ the total second-position mass in ranks $1$ to $s$. Write $[x]_+=\max(0,x)$. Allow $t=0$, with all empty sums zero. For $s=1,\ldots,K$ set $m(t,s)=\min(t,\lfloor(B-t)/s\rfloor)$. The legal optimum at $D=2$ is
$$
\max_{0\le t\le\min(B,K)}
\left\{[A_t-\rho_1]_+
+\max_{1\le s\le K}
[U_{t,m(t,s)}+C_s-1-\rho_1-\rho_2]_+\right\}.
$$

To prove this, fix $t$ and the number $b_i$ of children on each first branch, taking zero outside the first $t$ labels. Let $J_s=\{i:b_i\ge s\}$. For fixed marginals this is a discrete instance of the classical Makarov bound [16] on sums, using $-b_{R_1}+R_2\le0$ with the tail coded $K+1$. Minimum second-step success is the largest positive part of the sum of the masses of $J_s$ and the first $s$ columns minus one. Indeed send as much first-row mass as possible to *missing* second edges. The max-flow cut deficiency for any nonempty set of rows is its mass minus the mass of the union of their missing columns. Those columns form a suffix starting just after the smallest $b_i$ in that row set. Including every row with at least that many children maximizes the deficiency at this suffix. A zero minimum gives no positive deficiency. The unused mass can be coupled on the complete table, which proves the expression.

The sets $J_s$ nest within the first $t$ rows. Draining rows in decreasing $b_i$ order, with selected rows first at ties, into the tail minimizes all these masses and $A_t$ simultaneously within radius $\rho_1$. Draining columns in native order does the same for $C_s$. Whenever a positive part is nonzero, neither affected mass was clipped to zero. Finally $|J_s|\le m(t,s)$, and the upper bound for any chosen $s$ is attained by giving exactly $s$ children to the $m(t,s)$ heaviest selected rows. This proves the formula.

### A single switch at two depths

Let $\alpha=A_{\min(B,K)}$ and let $V_0$ be the nominal legal optimum at two depths. The complete response to arbitrary variation radii is
$$
V(\rho_1,\rho_2)=
\max\{0,\ \alpha-\rho_1,\ V_0-2\rho_1-\rho_2\}.
$$
Any nominal optimum remains optimal when $\rho_1+\rho_2\le V_0-\alpha$. When $\rho_1+\rho_2\ge V_0-\alpha$, taking the first $\min(B,K)$ root children is optimal. Both choices work at equality.

To see this, let a fixed legal tree have first-step success $a$ and nominal minimum second-step success $b$. The nested sets in the two-depth argument give
$$
[a-\rho_1]_+ + [b-\rho_1-\rho_2]_+
=\max\{0,\ a-\rho_1,\ a+b-2\rho_1-\rho_2\},
$$
since $b\le a$. Maximize each term over trees. The two nonconstant terms cross at the stated threshold, with $V_0\le2\alpha$ ensuring the crossing value is nonnegative.

This conclusion need not hold at three depths. Take $K=2$, $B=D=3$, and marginal rows
$$
(1,0,0),\qquad (0.6,0.4,0),\qquad (1,0,0).
$$
The unique nominal optimum is the chain $1,11,111$ with mean $2.2$. It is the only legal tree of depth three within budget. At radius $0.1$ in every row, the chain guarantees $0.9+0.4+0.3=1.6$ by the union bound, attained by disjoint first-rank errors. The tree $1,11,12$ guarantees $0.9+0.8=1.7$, the best possible without a third level by the two-depth formula. Taking only root children guarantees $0.9$.

An independent integral minimum-cost flow test checked 107,440 two-depth tree evaluations under variation, with widths one through six. The test compared 4,960 budget and radius combinations, including 310 ties at a positive switching threshold. Source-to-row arcs have capacities equal to the row center counts. A bypass of total capacity $n\rho_1$ covers positive deviations when the counts sum to $n$. Column-to-sink arcs use the analogous construction with $\rho_2$. Sending $n$ units through the complete bipartite network with edge costs equal to matched steps imposes exactly the two variation bounds. Integral capacities guarantee an integral optimum.

## Validation

### Independent optimization checks

The search code uses a numerical linear solver to propose primal and dual vectors. It then reconstructs rational entries, verifies feasibility and requires exact equality of the two objectives. The checks stop on a failed reconstruction. Exhaustive shape comparisons deliberately avoid using the ordering theorem in the reference calculation.

- With two selectable symbols, one forbidden symbol, two depths and row denominator five, we enumerated all 1,287 nonnegative integer $3\times3$ joint tables of total mass five. All 11,025 tree and marginal combinations agreed with the exit LP. The ordered and unrestricted optima agreed in 3,087 budget cases. They also agreed in 3,087 cases with variation radius $1/5$ per row. With three symbols total variation equals the largest coordinate difference. Thus at two depths these bands are integer row and column capacity intervals in a transportation network, and the enumeration contains an optimum by integral network flow.
- At three depths, testing each binary node mask yields 676 prefix trees. For seven marginal arrays, including zero, tied and reversed masses, 4,732 direct full-path LPs matched the compact LP. Recovered exit flows were completed to full joint laws for 105 winning cases. Separately, all 5,913 normalized and capped integer penalty profiles for Proposition 4 were checked at $\epsilon=0.1$. Their best score was $5.7$, versus $5.75$ with fractional penalties.
- The sibling compression check tests all 84,926 shapes at $(K,D)=(2,3),(3,2),(4,2)$, with 953,616 nonempty prefixes. Across 840 two-level cases the core search and formula agree with full-path optimizations of every legal tree. The reference imposes every subset variation inequality. These checks use 7,814 ordered-core evaluations and 4,116 full programs.
- The hidden-lottery table and the product separation families are checked separately. These finite tests challenge implementations and boundary conventions. The proofs supply the unbounded statements.

### A matched 2026 neural probe

Two questions guided the experiment. Does maximizing the guaranteed depth improve the observed depth? Can a tree fitted to one checkpoint be reused at another size in the same family?

We used the 2026 Qwen3.5 post-trained 0.8B and 2B checkpoints [12,15]. Each has a 24-layer hybrid text backbone and separate multi-token prediction (MTP) tensors. We loaded the text weights and single MTP layer strictly, in FP32 on CPU using Transformers 5.5.4 and PyTorch 2.10.0. The December 2026 vLLM implementation [13] provides a reference for the head structure. We implemented a controlled recurrence with public Transformers modules [14]. No serving engine or off-path decoding kernels were timed.

There are 128 prompts for each of four templates covering sorting job times, adding shift totals, formatting a JSON order and drafting a dispatch alert. The two checkpoints receive the same 512 prompts in the same non-thinking chat format. Each template uses a subset of six distinct two-digit numbers. A fixed seed per index gives the same draws across templates. Contexts contain 40 or 50 tokens, and the tokenizer is shared. These short prompts represent four deliberately narrow workloads. Even a held-out template can share numerical inputs with calibration prompts.

For each prompt $x_{1:n}$ the full model greedily selects an anchor $y_0$. The draft head receives embeddings of $(x_2,\ldots,x_n,y_0)$ and the final normalized target states at positions $1,\ldots,n$. It separately normalizes its two inputs, concatenates embedding before hidden state, projects, runs a causal full-attention decoder layer and applies the head's final normalization. Its last output is projected with the tied embedding matrix. We rank the target's next greedy token $y_1$ in these logits. For each later prediction the head uses its own previous output state and the embedding of the preceding true token. Its history is carried forward along the true branch. No fresh target states enter the draft after the anchor. Ties favor smaller token IDs.

All six positions are measured even after a rank falls outside the proposed tree. The two highest draft choices are selectable. All other ranks are pooled, as are positions after a stop marker. Neither checkpoint reached either stop marker within the measured span, including the anchor. The reward counts only verified draft tokens after the anchor.

We recomputed the first case of every template at each size, with the cache disabled and batch size reduced from 16 to one. All eight anchor and target sequences and 48 ranks matched. A separate implementation of the draft query, sharing the backbone, rechecked 16 prompts per checkpoint. It matched all 192 exact ranks. As a negative control, substituting fresh target states on subsequent steps changed 35 of 96 ranks for 0.8B and 32 for 2B. This changed 21 and 23 pooled labels respectively.

### Fitting and evaluation

For each template and a pooled set, calibrate on examples 0–63 and evaluate on 64–127, then reverse the halves. Additionally hold out each whole template, fitting on the other three. For budgets 4, 6, 8, 10 and 12 compare four deterministic choices.

1. The nominal robust design maximizes $V_q$ at the calibration histograms.
2. The product tree selects the largest independent prefix masses.
3. The empirical joint tree selects the largest empirical prefix masses. This requires joint calibration observations.
4. The variation-robust design uses radius $1/16$ per position, equivalent to moving four of 64 observations. It is a sensitivity setting with no confidence-level interpretation.

The robust methods break objective ties among ordered trees of full budget by the calibration product score, then deterministic enumeration. The other methods break equal masses by shorter prefixes then lexicographic order. Freeze all choices for evaluation. We distinguish the *recomputed floor* under the evaluation histograms from the *observed mean* on the actual evaluation paths. The floor is recomputed after observing the new marginals. It is not a prediction under arbitrary shift.

At each size 70 comparisons examined 29,148 ordered candidates for the two robust methods, counting repeated shapes. For each of 280 selected trees we separately solved full-path programs for the calibration law, the evaluation law and the calibration variation ball. All 840 checks per model agreed with the certified values or verified the indicated optimality bound. With three symbols the variation test can use coordinate bands directly.

### What changed between checkpoints?

Of 512 matched prompts, 508 changed their six-position string of labels (first choice, second choice or outside). In total 1,232 of 3,072 positions changed. At the second sorting position, 0.8B matched rank two on 106 of 128 prompts, while 2B always matched rank one. At the third arithmetic position, 0.8B missed the top two 122 times and 2B never did. The directions vary. The first five JSON positions were always first-choice hits on 0.8B, while the fourth JSON position alone was outside the top two 46 times on 2B. The number of distinct strings by template in the order sorting, total, JSON and dispatch was 37, 10, 2 and 4 for 0.8B and 13, 5, 5 and 9 for 2B.

The table reports **nominal robust minus product** differences in mean matched tokens. Each budget and split receives equal weight. Wins, ties and losses refer to the observed comparisons.

| Size | Evaluation | Cases | Fit floor | Test floor | Observed | W/T/L |
|:--|:--|--:|--:|--:|--:|:--|
| 0.8B | Within template | 40 | +0.05078 | +0.04727 | -0.01523 | 4/29/7 |
| 2B | Within template | 40 | +0.00469 | -0.00273 | -0.01133 | 0/37/3 |
| 0.8B | Pooled | 10 | +0.20977 | +0.20820 | -0.13203 | 2/2/6 |
| 2B | Pooled | 10 | +0.11953 | +0.12812 | -0.19102 | 0/0/10 |
| 0.8B | Unseen template | 20 | +0.15638 | -0.07578 | -0.07930 | 0/16/4 |
| 2B | Unseen template | 20 | +0.10599 | -0.07305 | -0.05312 | 4/7/9 |

The pooled contrast is stable in direction. Both checkpoints gain in floor and lose in observed mean. With reliable joint calibration, the empirical joint rule did better still on this pooled sample. Its observed means were 2.418 and 2.373, compared with product means of 2.129 and 2.290. The within-template gain in recomputed floor at 0.8B failed to carry over to 2B. Even at 0.8B, a larger fitted floor need not give a larger observed mean. For sorting, six nodes and calibration on the first half, the nominal robust floor was 2.625 versus 2.46875 for product. On the second half the observed means were $155/64$ and $171/64$ respectively.

The evaluation histograms fit inside all six $1/16$ balls only for the JSON and pooled half splits. At 0.8B their maximum row distances were $1/64$ and $5/128$. At 2B the corresponding distances were $1/16$ and $13/256$. All 80 included tree scores per size respected the variation guarantee. Holding out a template moved at least one row by $281/384$ or more at 0.8B, and by $169/384$ or more at 2B. A small variation budget offers little protection there.

### Ties and leading siblings

As a sensitivity check, permit hindsight selection among equal primary optima at the original budget. We enumerate ordered candidates for the robust rule. For product and empirical joint rules, a second recursion allocates the remaining budget between the children of each selected prefix and keeps the lowest and highest evaluation scores among primary optima. These ranges are diagnostics only. The observed within-template differences for robust versus product stay negative even over this full choice of ties. The intervals are $[-0.01719,-0.01523]$ for 0.8B and $[-0.12656,-0.00547]$ for 2B. For an unseen template at 0.8B the range includes zero, $[-0.13203,0.07656]$.

An implementation restriction can change the answer as well. On 0.8B, 22 of 40 within-template nominal robust choices used a second choice without the first at some parent. Requiring all earlier siblings strictly reduced the optimal fitted floor in eight cases, by at most $5/16$. For the four-node dispatch example fitted on the first half, rank two at the first position occurs 35 times out of 64. The unrestricted and restricted guarantees are $90/64$ and $70/64$. At radius $1/16$ the corresponding values are $66/64$ and $58/64$. At 2B, ten nominal trees skipped an earlier sibling but only two fitted floors strictly fell, by at most $9/32$. No pooled or unseen nominal or variation-robust choice skipped an earlier sibling.

### Transporting a fixed tree

The cross-size check was specified internally after seeing 0.8B and before exporting results at 2B. We trained on the source checkpoint and evaluated on the destination checkpoint's opposite half. The comparator was the same rule trained on the destination's calibration half with the same node budget. This gives 400 comparisons across both directions, five budgets, four methods and ten splits per direction. A second full-path optimization checked each transferred floor. The test concerns a change of checkpoint within one family. It cannot separate parameter count from changes in the learned predictors.

None of the 20 cross-size calibration-to-test histogram comparisons lay inside the $1/16$ budget at all depths. Within templates the nominal robust transfer lost $2581/2560$ observed tokens on average moving to 2B and $2509/2560$ moving to 0.8B. The frozen policy lost 70 comparisons and tied ten. Across the four rules, transferring lost 272 of 320 within-template comparisons and tied the rest. In pooled data, transfers sometimes won. For instance the 2B variation-robust policy applied at 0.8B won six pooled comparisons, lost four and had mean difference zero.

### How much local calibration was useful?

The size of the transfer loss motivated two exploratory checks. First, how much could a favorable tie rule rescue? For the source and destination we took the most favorable and least favorable evaluation values over their respective primary training optima. We used the same ordered class for both robust methods, and every full-budget binary prefix tree for both plug-in methods. Even the **best source minus worst destination** mean was negative in all eight within-template comparisons of method and direction. For nominal robustness the mean difference was at most $-0.4914$ moving to 0.8B and $-0.5098$ moving to 2B, rounding to four decimals. The mean conclusion need not hold at each individual budget and split.

Second, suppose new calibration is expensive. Refit the product or empirical joint rule on a uniform subset of one, two or four of the 64 destination calibration prompts in the given template. Leave the 64 evaluation prompts untouched. We average exactly over subsets, with the same deterministic tie rule as before. For a population with rank-string counts $n_w$, the multiplicity of a multiset with counts $k_w$ is $\prod_w\binom{n_w}{k_w}$. Grouping 10,199,296 possible subsets across the sixteen half panels gives 59,950 distinct within-panel multisets counting panels separately. A second implementation enumerates each single prompt and each pair directly. The two calculations agree on all 320 corresponding means.

![Changing checkpoint sizes. Each point is a mean over 40 combinations of template, half and budget for the indicated destination. The shaded group uses 64 calibration prompts on the other checkpoint. The remaining groups use the indicated number on the destination checkpoint. The horizontal axis is categorical.](figures/refresh.pdf)

For the product rule the source, one-prompt, four-prompt and full-refit means were 2.006, 2.751, 2.872 and 2.927 moving to 0.8B, and 1.485, 2.173, 2.485 and 2.626 moving to 2B. Define recovery as the improvement over the source mean divided by the improvement of the full refit over that mean. Using one prompt recovered 80.9% and 60.3% in these directions. Four prompts recovered 94.1% and 87.6%. One prompt determines only a single matching path and leaves many zero-mass ties. Even the worst choice over those ties, averaged over the prompt, beat the best source product ties by 0.249 and 0.276 tokens on average. The analogous joint result did not survive in both directions. Moving to 2B its adverse one-prompt comparison was $-133/5120$.

These calculations do not give a general sample-size rule. At individual settings the single-prompt product mean lost two of 40 comparisons on 0.8B and eight of 40 on 2B versus the original transfer. With four prompts it still lost two on 2B. Low diversity and repeated strings make these workloads unusually amenable to a small refit. All comparisons reuse prompts across methods, budgets and calibration directions. Neither draws from this finite set nor design comparisons are independent replications of a deployment.

### Cross-family comparison with a December 2026 checkpoint

We repeated the static-tree experiment with a one-loop draft and a four-loop target using NVIDIA Nemotron Labs Dory 2.0 4B. Model wrappers and tokenizers change together with the draft and target, but we always evaluate both competing trees on the same destination rank stream. The [cross-family report](DORY.md) describes the implementation, protocol timing and checks. On the same 512 messages, 484 of the six-position strings changed from Qwen3.5-2B. Moving its nominal tree to Dory yielded $1817/640$ matches on average against $11221/2560$ after local refitting. Transfer won three settings, tied 20 and lost 17.

For shift totals, the 2B tree selected only the second rank at the root. Every Dory path in this template started at the first. This accounts for 3,452 of the 3,953 lost matches over repeated budgets. A follow-up control that simply uses first-ranked children through level $\min(B,6)$ scored $11219/2560$ on Dory, tying 39 local means and losing one. The case for checking the decision when changing models is stronger than the case for an elaborate fit on this panel.

[Proposition 8](TIES.md) establishes that the ordered search can attain the best center-product tie score. A separate search considers all orientations. Allowing arbitrary primary winners in hindsight, the largest possible average gap for the 2B transfer to Dory is still negative at $-317/512$. Direction and magnitude may change under a different feasibility rule or workload.

### Protecting an existing chain on the same workload

A static design might be required to limit the expected loss relative to a first-choice chain on **each common law** with the specified marginals. A larger worst absolute score alone does not give this guarantee. [Theorem 9](PROTECTION.md) solves this design problem when the $K$ ranks have equal frequencies at every depth and the outside probability is zero. With depth and budget six, $K=2$ and no tolerated loss, the optimal guaranteed score is one. Without the protection requirement it is two. A $1/4$ allowance raises the optimum to $5/4$ with two equally likely entries and leaves it at one with a single tree. Here the unknown law cannot depend on the entry actually drawn. The supplement gives the exact frontier, a sharp count of equally likely choices and a regret comparison with a designer who knows the joint law. The measured model rows need not be uniform.

### Does a pass saving predict a time saving?

The [paired speed analysis](SPEED.md) is a separate test of a common proxy using December 2026 RWKV-7 measurements on an RTX 4090. The [posted protocol](SPEED_PLAN.md) required the same text and token count. All 94 recorded pass savings by the adaptive engine also saved decode time. In the reverse direction, the static engine reduced passes 15 times and lost time on 11. Under separate 2% timing errors in either direction, at least 91 of the 94 gains and six of the 11 losses persist. These data concern whole responses, a different draft architecture and multiple simultaneous changes to the engine. They cannot price the tree designs above.

## Limits and review priorities

The strongest use case is one where an operator retains only one-position rank histograms or can defend bounds on them. Reliable full-path observations carry additional information. A success-censored stream would require new instrumentation. A next experiment would record complete paths on a random calibration subset and compare fixed-tree decisions with those learned from the censored stream.

A reviewer should check missing-edge accounting, the center order after the variation shift and the adversary's ability to choose a coupling after seeing the tree. The extremal ratio is a limit on claims made from marginals alone. These probes cover three small checkpoints from two families, four synthetic templates, six draft positions and a controlled recurrence. These observations cannot validate stochastic verification or establish that an adverse law occurs in real traffic. Measuring the costs of materializing branches on a server and testing unrelated draft architectures remain essential for systems conclusions.

## References

1. Tianle Cai et al. [Medusa: Simple LLM Inference Acceleration Framework with Multiple Decoding Heads](https://arxiv.org/pdf/2401.10774), 2024.
2. Jikai Wang et al. [OPT-Tree: Speculative Decoding with Adaptive Draft Tree Structure](https://arxiv.org/pdf/2406.17276), 2024.
3. Yuma Oda et al. [Trees from Marginals: Autoregressive Drafting with Factorized Priors](https://arxiv.org/pdf/2607.06763), 2026, December revision.
4. Zhuoyu Wang, Junnan Huang and Xinyu Chen. [TAPS: Target-Aware Prefix Tree Selection for Diffusion-Drafted Speculative Decoding](https://arxiv.org/pdf/2606.00487), 2026.
5. Huapeng Zhou, Huayu Wang and Xinyu Wang. [TreeSpark: Calibrated, Load-Adaptive Draft Trees for Semi-Autoregressive Speculative Decoding](https://arxiv.org/pdf/2609.22098), 2026.
6. Shijing Hu, Xuancheng Ren, Zhihui Lu and Pan Zhou. [Where Draft Trees Lose Target Mass: Exit-Guided Speculative Decoding](https://arxiv.org/pdf/2610.11750), 2026.
7. Aaryam Sharma. [When Is a Draft Accepted? A Theory of Acceptance in Speculative Decoding](https://arxiv.org/pdf/2606.30265), 2026.
8. Shipra Agrawal, Yichuan Ding, Amin Saberi and Yinyu Ye. [Correlation Robust Stochastic Optimization](https://arxiv.org/pdf/0902.1792), 2009.
9. Brendan Pass. [Multi-marginal Optimal Transport: Theory and Applications](https://arxiv.org/pdf/1406.0026), 2014 manuscript.
10. Jason M. Altschuler and Enric Boix-Adserà. [Polynomial-time Algorithms for Multimarginal Optimal Transport Problems with Structure](https://arxiv.org/pdf/2008.03006), revision of 2022.
11. Spyros Angelopoulos, Christoph Dürr, Alex Elenter and Georgii Melidi. [Scenario-Based Robust Optimization of Tree Structures](https://arxiv.org/pdf/2408.11422), 2024.
12. Qwen Team. [Qwen3.5-0.8B checkpoint, configuration and tokenizer](https://huggingface.co/Qwen/Qwen3.5-0.8B/tree/2fc06364715b967f1860aea9cf38778875588b17), 2026.
13. vLLM contributors. [Qwen3.5 multi-token predictor, release 0.36.0](https://github.com/vllm-project/vllm/blob/v0.36.0/vllm/model_executor/models/qwen3_5_mtp.py#L65-L167), December 2026.
14. Hugging Face contributors. [Qwen3.5 in Transformers 5.5.4](https://github.com/huggingface/transformers/blob/v5.5.4/src/transformers/models/qwen3_5/modeling_qwen3_5.py), 2026.
15. Qwen Team. [Qwen3.5-2B checkpoint, configuration and tokenizer](https://huggingface.co/Qwen/Qwen3.5-2B/tree/15852e8c16360a2fea060d615a32b45270f8a8fc), 2026.
16. G. D. Makarov. [Estimates for the Distribution Function of a Sum of Two Random Variables When the Marginal Distributions are Fixed](https://doi.org/10.1137/1126086). Theory of Probability and Its Applications 26(4), 803–806, 1982.
