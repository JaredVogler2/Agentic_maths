# How much does protecting the greedy chain cost?

## A different question from comparing two lower bounds

The [December checkpoint comparison](DORY.md) found that a first-choice chain could tie a fitted tree in most settings. This suggests a second requirement for deployment. Can a verification tree improve its absolute guarantee while staying close to the old rule **on every common distribution** of rank paths? We solve this question for uniform ranks, arbitrary dependence, a hard per-draw budget, and any number of equally likely tree choices. This theoretical calculation was developed after the model comparison. The observed histograms need not be uniform.

**Example.** There are six positions, two equally likely ranks at each position, and six nodes. A tree containing all words of lengths one and two always matches twice. The chain that tries only rank one can have expectation as low as $1/2$. Yet on a fair mixture of the two constant paths, this chain has expectation three. No tree can guarantee more than one match while never losing against that chain in expectation. A random choice of tree cannot improve the no-loss value. Allowing an expected loss of $1/4$ on any common distribution raises the guaranteed value to $5/4$ for a two-entry list. The best deterministic rule still guarantees one.

This is a question about matched draft tokens, with no bonus or time weighting. The general principle of comparing a policy with a baseline in the **same** uncertain environment appears in [Petrik, Chow and Ghavamzadeh](https://arxiv.org/abs/1607.03842). That paper considers uncertain transition models. Here the uncertainty is in the joint law of finitely many rank labels, and the budget applies separately to each tree.

## 1. Exact boundary with a specified number of choices

Use the [paper's model](paper.md) with horizon $D\ge1$, positive integer node budget $B$ and $K\ge2$ selectable ranks. Every row is uniform on those $K$ ranks with zero probability outside. Write $\mathcal P$ for all joint laws with those marginals. Put $d=\min(D,B)$. The reference $C$ takes the first child repeatedly to depth $d$. A strategy is a list of $n$ feasible trees, with repeats allowed. Select one entry uniformly and independently. The unknown joint law is common to all choices and cannot depend on the realized index. A deterministic rule has $n=1$.

Write $L_T$ for the number of consecutive matches and average over the tree choice as well as the path. For tolerance $\epsilon\ge0$, a guarantee $x\in[0,D]$ requires
$$
 \mathbb E_P L_T\ge x,\qquad
 \mathbb E_P(L_T-L_C)\ge-\epsilon
 \quad\text{for every }P\in\mathcal P.                     \tag{G1}
$$
In particular, the second inequality does not compare the separate minima of $L_T$ and $L_C$. It is a requirement on expectations. Individual rank paths can lose.

For real $y=h+t$, where $h$ is a nonnegative integer and $0\le t<1$, set
$$
 S(y)=\sum_{j=1}^h K^j+tK^{h+1},\qquad
 N(y)=S(y)-Ky.
$$
The first quantity is the interpolated size of the complete tree. The second counts its nonconstant words, with the same interpolation. A constant word uses a single letter throughout.

**Theorem 9.** Set $y=\lceil nKx\rceil/(nK)$. A list of $n$ entries can satisfy (G1) if and only if
$$
 S(y)\le B,\qquad N(y)\le B-d+K\epsilon.                    \tag{G2}
$$
The answer is unchanged when every earlier sibling is mandatory. If arbitrary probabilities on the finite set of trees are allowed, simply use $y=x$. Each tree still has at most $B$ nodes.

Thus the maximal guarantee with a list is obtained by solving two piecewise-linear inequalities and rounding **down** to a multiple of $1/(nK)$. The upward rounding in the theorem is for testing a requested guarantee. If the unrestricted mixed optimum $x_*$ is rational, the smallest equal list attaining it is the denominator of $Kx_*$ in lowest terms. An irrational optimum cannot be attained by any finite equal list.

## 2. Why every strategy needs both bounds

Identify the letters with the residues modulo $K$, keeping the first letter distinguished. For any word of length $D$, take its $K$ simultaneous cyclic relabelings, all with the same shift at every position. A law uniform on this orbit belongs to $\mathcal P$. A list of $n$ entries has mean reward on the orbit in multiples of $1/(nK)$. Consequently the first inequality in (G1) implies an orbit mean of at least $y$. The same lower bound holds under any mixture of orbit laws. With arbitrary probabilities this argument holds with $y=x$.

**Total size.** The independent uniform law is one such mixture. Every node of depth $i$ earns $K^{-i}$ under it. For a fixed expected node count, filling shallow levels first maximizes that sum, even if prefix restrictions are ignored and fractional node inclusion is allowed. There are $K^i$ places on level $i$. To obtain $y$ the expected size must therefore be at least $S(y)$.

**Nonconstant words.** For each $j=2,\ldots,D$, consider a law under which the first $j-1$ letters agree and are uniform, letter $j$ is uniform on the other $K-1$ letters and later letters are independent uniform. This is another mixture of orbits by its invariance under simultaneous relabeling. No more than $j-1$ matches can precede the first departure. The expected contribution from levels $i\ge j$ must be at least $(y-j+1)^+$.

At each such level the only useful words have their first departure at position $j$. They have equal probabilities, with exactly $K(K-1)K^{i-j}$ places. Again the cheapest way to supply the required expectation fills the shallow levels first. For $2\le j\le h+1$ it requires at least
$$
 \sum_{i=j}^h K(K-1)K^{i-j}
       + t K(K-1)K^{h+1-j}
$$
nodes in expectation from this class. Omit any terms with zero coefficient beyond the horizon. The other $j$ have no requirement. The classes are disjoint, since a word can first depart only once. Summing gives at least
$$
 \sum_{i=1}^h (K^i-K)+t(K^{h+1}-K)=N(y)
$$
nonconstant nodes in expectation. The identity also covers $h=0$ and $h=D$.

**Comparison to the chain.** On the uniform mixture of the $K$ constant paths the candidate's expectation equals its expected number of constant words divided by $K$. The chain scores $d/K$. Protection therefore requires at least $d-K\epsilon$ constant words in expectation in addition to the nonconstant count. Combining them proves the second bound. The argument never restricts orientation or how the list is constructed.

## 3. Building the list without violating the per-draw budget

Suppose (G2) holds. If $h=D$, use the complete tree. If $h=0$, keep the first $a=\lceil Ky\rceil$ children of the root, taking at least one, then spend residual budget extending the first-choice chain. The guarantee is at least $a/K$. Each added chain node is shared with the baseline. If it is fully covered the comparison is immediate. Otherwise the only missing hits are on at most $a-1$ final chain nodes, each worth at most $1/K$, and the other $a-1$ first-level nodes together contribute exactly $(a-1)/K$. The resulting rule is safe without any allowance.

Now suppose $1\le h<D$. Include all nodes through level $h$ in each tree. Write
$$
 nKt=mn+r,\qquad 0\le r<n.
$$
At depth $h+1$, include the first $m$ children of each of the $K^h$ parents on every entry. Give each parent child $m+1$ on exactly $r$ entries. Use successive blocks of $r$ entries in cyclic order, continuing where the previous parent stopped. Then the counts of included boundary nodes differ by at most one across entries. Their mean is $tK^{h+1}$. Since the budget is integral, $S(y)\le B$ ensures every entry fits. All added nodes respect the earlier-sibling rule.

Before spending any spare budget, every admissible law gives the list expectation $y$. The first $h$ levels supply $h$. At the next level the inclusion probability given a path is one for its last letter among the first $m$, $r/n$ for the next letter and zero otherwise. This depends only on that letter. Its uniform marginal gives exactly $t$.

**Spending the spare nodes.** Entry $i$ has $a_i$ unused places, with mean $B-S(y)$ and with maximum and minimum differing by at most one. Extend the first-choice chain by as many new nodes as possible on that entry. There are at least $d-h-1$ available positions on this chain after the boundary is chosen. This number is nonnegative since $S(y)\le B$ and $h<D$. Each new position cancels the corresponding indicator of the baseline. The expected loss contributed by any uncanceled position is at most $1/K$, even when the other ranks are dependent.

If every $a_i\le d-h-1$, all spare nodes can be used and the expected gain over the chain, under any admissible law, is at least
$$
 y-\frac{d-(B-S(y))}{K}=\frac{B-d-N(y)}{K}\ge-\epsilon .
$$
Otherwise every entry has at least $d-h-1$ spare places. Use at least this many on the chain. The same argument yields a gain of at least $y-(h+1)/K\ge0$, by $h\ge1$ and $K\ge2$. This finishes the construction.

For arbitrary mixture probabilities, approximate a feasible $x$ from below by rational guarantees and use the corresponding uniform lists with growing denominators. Both functions in (G2) are nondecreasing. The simplex of probabilities on the finite set of feasible trees is compact. A convergent subsequence preserves every linear inequality in (G1) at the limiting value, proving the unrestricted assertion. $\square$

## 4. Regret against a better-informed designer

Let $u$ be the optimum of (G1) among the chosen strategies. Retain the baseline constraint. A designer who knows $P$ can choose the best static tree from the unrestricted prefix trees of budget $B$ before seeing the rank path. Write $H(P)$ for this designer's mean.

**Corollary 9a.** The smallest possible worst-case expected regret against this designer, over strategies satisfying the baseline constraint, is
$$
 \inf_T\sup_{P\in\mathcal P}(H(P)-\mathbb E_P L_T)
     =\min(B/K,D)-u.                                      \tag{G3}
$$
The learner may also be required to retain earlier siblings. The comparator in (G3) has unrestricted sibling choices. If the comparator may instead choose only the best single chain of length $d$, the answer is $d/K-u$, with the sign retained. The learner has a larger action set than a single chain.

*Proof.* No nonempty word has probability above $1/K$. This and the horizon give $H(P)\le \min(B/K,D)$. On each orbit law the $K$ paths have distinct first symbols. Their nonempty prefixes are disjoint, so buying a total of $\min(B,KD)$ prefixes on them attains the bound. A single chain has the analogous bound $d/K$ with equality by choosing one supported path. The necessity proof of Theorem 9 uses only orbit laws and mixtures of them. Thus no baseline-protected strategy can have mean strictly above $u$ on every orbit. There are finitely many orbits. This gives the regret lower bound. A strategy achieving (G1) at $u$ gives the matching upper bound. $\square$

In particular, for $B=D=\sum_{j=1}^h K^j$, the unrestricted guarantee without protection is $h$. With $\epsilon=0$ it is exactly one even with hidden randomization, since every increase above one requires a positive nonconstant count. For fixed $K$ the ratio grows logarithmically in $B$. This is an example of the cost of protecting a specific reference across all common laws. If one demanded pathwise dominance, the learner would have to retain every node of the reference by checking the all-first path alone.

## 5. Finite checks

For $D=6$ and $K=2$, the [table](evidence/protection.json) includes the following guarantees. A list entry is drawn independently of the ranks. The unrestricted mixture column allows arbitrary probabilities.

| Budget | Loss allowed | One tree | Unrestricted mixture | Shortest equal list for mixture optimum |
|:--|--:|--:|--:|--:|
| 4 | $0$ | 1 | 1 | 1 |
| 6 | $1/4$ | 1 | $5/4$ | 2 |
| 6 | $1/2$ | $3/2$ | $3/2$ | 1 |
| 6 | $1$ | 2 | 2 | 1 |
| 8 | $1/4$ | 2 | $25/12$ | 6 |
| 10 | $0$ | 2 | $7/3$ | 3 |

The [score calculator](scripts/protection.py) returns an explicit distribution by mixing the two closest boundary sizes and cyclically balancing parents at each size. This can use fewer distinct trees with unequal weights or more entries than necessary. The [equal-list solver](scripts/tickets.py) implements Section 3 directly and gives a minimal *equal* list when asked to attain the unrestricted mixed value.

The [alternative test](scripts/protection_test.py) generates trees by adding legal prefixes without any ordering by marginal frequency. It enumerates all vertices of the uniform-marginal polytope for two ranks through four positions and for three ranks at two positions. These give 2, 6, 48 and 6 laws respectively. On the smaller cases with at most three positions it independently solves the mixture program with one probability per tree. Every primal and dual certificate is reconstructed and checked exactly. Both sibling conventions are tested. Additional checks at two ranks and six positions, three ranks and three positions, and four or five ranks and two positions use all cyclic orbits. Those tests are restricted to orbit laws. They do not enumerate all joint-law vertices.

- Across the specified grids the program visits 57,516 trees, counting different horizons separately, compares 1,108 deterministic optima and checks 440 mixture programs. It evaluates the explicit distributions against the same test laws.
- A separate [list enumeration](evidence/tickets.json) checks all multisets of one through four trees in two small instances, under each budget and sibling convention. It counts 65,055 menus with repeated settings, and compares 312 optimal guarantees and oracle regrets. It also checks 3,877 constructions over orbit laws.

All these results concern rank labels, a fixed horizon and one unit cost per node. They do not establish that deployed ranks are uniform, that a server should randomize its tree or that a token guarantee yields a time guarantee. Comparing with classic variable-to-fixed coding also requires care. [Cicalese, Gargano and Vaccaro](https://doi.org/10.1109/ISIT.2007.4557207) consider optimization of Tunstall parse trees under multiple criteria. We screened the bibliographic record and abstract. The present question combines a uniform-marginal ambiguity set, a bound on the loss to a fixed chain and an integer list of verification decisions. Priority for this combination remains to be checked.
