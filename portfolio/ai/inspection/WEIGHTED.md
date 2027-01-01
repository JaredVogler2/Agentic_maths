# Constant-factor fixed orders for finite coupon collection

[Brody, Diwan, Hellerstein and Lidbetter, Theorem 7 and Section 6](https://arxiv.org/abs/2609.36508v1) give an $O(\log d)$ approximation for finite coupon collection at unit cost and suggest exploiting independence. Here independence gives a constant even with different prices. The argument also explains how an [exact last-item hardness result](DUPLICATES.md) can hold for a problem with good approximate orders.

**Theorem.** Let $n$ independent dice have given rational distributions $p_{ic}$ on $d$ colors and positive rational roll costs $c_i$. A permutation is fixed before any rolls. Roll each die at most once, in order, until all colors appear or all dice have been rolled. There is a deterministic polynomial-time algorithm with expected cost at most **11 times** the optimum over such orders.

Zero probabilities and deterministic outcomes are allowed. There is no early stop for impossibility. The construction gives a polynomial upper bound on computational complexity, with large linear programs. It does not claim this implementation is efficient at production scale.

The starting points are [Azar and Gamzu's submodular ranking](https://arxiv.org/abs/1007.2503v1), as used by Brody et al., the residual-cover idea of Carr et al. as described in [Chekuri and Quanrud, Section 1](https://arxiv.org/abs/1807.11538v2), and [Ageev and Sviridenko's pipage rounding](https://doi.org/10.1023/B:JOCO.0000038913.96607.C2). The [correlated one-sided certification problem of Ghuge, Moondra and Singh](https://arxiv.org/abs/2604.02611v1) also uses knapsack cover inequalities. Their probes reveal Bernoulli activations. Here each paid roll reveals one mutually exclusive color and failure to complete remains possible. The arguments to check here are the residual inequalities for the missing probabilities, the split between counted weight levels and the remaining product, and the backwards choice of the cost and probability coefficients.

## 1. Why missing colors are useful

For a subset $T$ of dice let $R(T)$ be the probability of missing at least one color and
$$
 \mu(T)=\sum_c\prod_{i\in T}(1-p_{ic}).
$$
This is the expected number missing. We use
$$
 1-e^{-\mu(T)}\le R(T)\le\min(1,\mu(T)).
\tag{1}
$$
For the lower bound, conditioning on the absence of a color, whenever possible, independently resamples rolls showing it onto other colors. This can only increase the chance that all the other required colors appear. Consequently the probability all required colors appear is at most the probability the first appears times the probability all the others appear. Iterate and use $1-x\le e^{-x}$. The upper bound is the union bound.

Write $m=\min_i c_i$, $C=\sum_i c_i$. The case $n=1$ is immediate, so take $n\ge2$. At a budget $k<C$ we seek a set with small $\mu$ using roughly $k$ cost. Instead of enforcing both bounds at once, we will round for any given nonnegative rational weights on **cost and residual probability**. Different budgets will use different weights.

## 2. A linear program for a budget

Set
$$
 M=100n,\quad b=1+1/M,\quad a=37(M+1)/100,\quad
 \alpha=12/5 .
$$
Use integer weights $w_{ic}=\lfloor\log_b(1/(1-p_{ic}))\rfloor$ when $p_{ic}<1$. For $p_{ic}=1$ use the smallest integer $w$ with $b^w\ge1000 d C/m$. In particular $1-p_{ic}\le b^{-w_{ic}}$. All integer weights are polynomially bounded in binary input length and computed by rational comparisons. For a fixed color omit its subscript and write $W_A=\sum_{i\in A}w_i$, $W=W_{[n]}$.

Minimize $\sum_c q_c$ subject to $0\le q_c\le1$, $0\le x_i\le1$, $\sum_i c_i x_i\le k$ and, for each color, all subsets $A$ and integer $1\le l\le3W+M$,
$$
 \sum_{i\notin A}\min(w_i,l)x_i \ \ge\ l-a q_c b^{W_A+l}.
\tag{2}
$$

Every set $T$ of cost at most $k$ gives a feasible solution with $x=\mathbf1_T$, $q_c=b^{-W_T}$ using the weights for each color. Indeed the left side is at least $\min(W_{T\setminus A},l)$. For deficit $v=l-W_{T\setminus A}>0$, the subtracted term on the right is at least $ab^v\ge v$, because $\sup_{v\ge0} v b^{-v}=1/(e\ln b)\le a$. Thus an optimal solution satisfies, for every such $T$,
$$
 \sum_c q_c\le b^n\mu(T)+m/(1000C).
\tag{3}
$$
Rounding down costs at most a factor $b$ per nondeterministic roll in a product. A color guaranteed by $T$ contributes at most $m/(1000dC)$ to the rounded sum.

For clarity, (2) is implementable by an ordinary polynomial-size linear program. Fix the color and $l$, and put $v_i=\min(w_i,l)x_i$. In layer $i$ use one variable $D_{i,z}$ for each reachable weight $z$ of a subset of the first $i$ dice. Start at $D_{0,0}=0$. For each transition impose
$$
 D_{i,z}\le D_{i-1,z}+v_i,\qquad
 D_{i,z+w_i}\le D_{i-1,z}
$$
from each reachable predecessor $z$. Impose $D_{n,z}\ge l-aq_c b^{z+l}$. The variables can equal the minimum path lengths to their states, so these constraints are equivalent to (2). The powers of $b$ also have polynomial bit length.

## 3. Splitting each color into two contributions

Start with the fractional vector $y_i=\min(1,\alpha x_i)$. Fix $A=\{i:y_i=1\}$ and leave its entries at one. The following construction and estimates are for one color at a time.

Among indices outside $A$, call $i$ large for this color if $p_{ic}>1/2$, and small otherwise. Large-index lists are disjoint among colors since each die shows just one color. Sort each large list by decreasing $w_i$, with arbitrary fixed tie breaking. For integer $j\ge1$ let
$$
 Y_j=\sum_{\{i\ {\rm large}:w_i\ge j\}} y_i,\qquad
 h=\max(\{j:Y_j\ge1\}\cup\{0\}),\qquad H=\sum_{j=1}^h\lfloor Y_j\rfloor .
$$
We will round so that every prefix of a sorted list has at least the floor of its initial fractional count. Then the integral choices account for large-index weight at least $H$ from their first $h$ levels. Set
$$
 r_i=\begin{cases}
 (w_i-h)_+, &i\text{ large},\\
 w_i, &i\text{ small}.
 \end{cases}
$$
The remaining weight enters the rational polynomial
$$
 \Phi_c(z)=b^{-W_A-H}\prod_{i\notin A}\left[1-(1-b^{-r_i})z_i\right].
\tag{4}
$$
For every admissibly rounded integral vector $z=\mathbf1_S$, the true probability of missing $c$ is at most $\Phi_c(z)$. All list quantities and coefficients in (4) are fixed **before** rounding.

We claim the initial value satisfies
$$
 \Phi_c(y)\le1.02 q_c .
\tag{5}
$$
The split at $h$ matters. Bounding the large list entirely by rounded-down prefix counts can lose almost one very large term.

### Proof of (5)

Use natural logarithm units $u=\ln b$. Put $H_0=uH$, $h_0=uh$, and define
$$
 B=\sum_{i\ {\rm large}} y_i(1-e^{-u r_i}),\qquad
 S=\sum_{i\ {\rm small}} y_i(1-e^{-u r_i}),\qquad
 D=H_0+B+S .
$$
We have $H_0\ge h_0$, $0\le B\le1$ since only indices above $h$ contribute and $Y_{h+1}<1$, and $\Phi_c(y)\le b^{-W_A}e^{-D}$. Also $D\le u W$ by $1-e^{-x}\le x$ and the disjoint accounting of weight levels. Choose $l=\lfloor D/u\rfloor+M$, so $L=ul$ satisfies $D<L\le D+1$.

We first prove the inequality
$$
 \sum_{i\notin A} y_i\min(u w_i,L)\le \alpha D .
\tag{6}
$$
The small terms are at most $\lambda S$ for $\lambda=7/5$, since $u w_i\le\ln2$ and $x/(1-e^{-x})\le 2\ln2<\lambda$ on this range, interpreting the value at zero by continuity. The large terms up to level $h$ sum to $u\sum_{j\le h}Y_j\le H_0+h_0$. Above that level they are at most $f(L-h_0) B$ by
$$
 \min(x,t)\le f(t)(1-e^{-x}),\qquad f(t)=t/(1-e^{-t}).
$$
This follows from monotonicity of $f$. Put $v=D-h_0$. We have $B\le\min(1,v)$ and $L-h_0\le v+1$. The elementary inequality
$$
 [f(v+1)-\lambda]B\le v
$$
holds for $0\le v\le1$ by $f(2)<\lambda+1$. For $v\ge1$ use $f(v+1)=v+1+(v+1)/(e^{v+1}-1)\le v+1+2/(e^2-1)<v+\lambda$. Combining the bounds gives
$$
 H_0+h_0+\lambda S+f(v+1)B
 \le 2h_0+\lambda v+v\le \alpha D .
$$
This proves (6).

Outside $A$, $y_i=\alpha x_i$. With (2), inequality (6) gives
$$
 a q_c b^{W_A+l}\ge l-D/u\ge M-1.
$$
Since $b^M<e$ and $M\ge200$,
$$
 \Phi_c(y)\le b^{-W_A-D/u}\le \frac{ae}{M-1}q_c<1.02 q_c.
$$
This proves (5).

## 4. Rounding for any pair of objectives

Write $F(z)=\min(1,\sum_c\Phi_c(z))$, and put $P_k=F(y)$. For any nonnegative rational weights $g,j$, we can return a set $S_k$ and rational upper bound $A_k=F(\mathbf1_{S_k})\ge R(S_k)$ with
$$
 g\,c(S_k)+j A_k\le g\,\alpha k+jP_k .
\tag{7}
$$
Here $c(S_k)$ sums its roll costs. Round the first two fractional coordinates of one large list by increasing one and decreasing the other by the same amount, choosing between the two endpoints where one becomes integral. Every intervening prefix has a single fractional coordinate, so the count stays within its original floor and ceiling. The other prefixes keep their count. A lone fractional coordinate in a list, or an unlisted coordinate, can be rounded on its own. Disjointness makes these operations compatible.

Along any such exchange each product in (4) is concave because its two varying factors have opposite slopes and all other factors are nonnegative. A single-coordinate move is affine in each product. The sum capped above by one remains concave. Thus $g\sum c_i z_i+jF(z)$ is no larger at one endpoint than at the current point. Choose that endpoint and continue. The initial cost is at most $\alpha k$, proving (7). Throughout, coordinates are sums and differences of input fractions and integers with polynomial bit length, so comparison is exact.

By (1), (3) and (5), for every comparison set $T$ of cost at most $k$,
$$
 P_k\le 1.62 R(T)+0.00102\,m/C.
\tag{8}
$$
Indeed $1.02 b^n<1.031$ and $\min(1,1.031 x)\le1.62(1-e^{-x})$ for $x\ge0$. For the latter check the ratio at $x=1/1.031$, its maximum.

## 5. One order from many budgets

Consider any increasing budget list $k_0,\ldots,k_{J-1}$ below $C$. Append the full set at stage $J$, and set $P_{-1}=1$. Construct sets **backwards**. At stage $i<J$ use (7) with $g=P_{i-1}$ and $j=c(S_{i+1})$, where $P_i$ abbreviates $P_{k_i}$. In the final order concatenate the sets **forwards**, using arbitrary internal orders and removing later occurrences of previously listed dice. To reach a stage after the first, its predecessor's set must have missed some color. Thus, with $A_{-1}=1$, the expected cost has the computable upper bound
$$
 \sum_{i=0}^{J} c(S_i) A_{i-1}
 \le \sum_{i=0}^{J-1}\alpha k_i P_{i-1} + C P_{J-1}.
\tag{9}
$$
For the inequality sum (7) over stages. The terms $c(S_{i+1})P_i$ cancel the corresponding predecessor terms, except at the end. For an empty list use the full set alone. This argument avoids paying an extra factor to achieve cost and miss guarantees separately.

Set $r=17/16$ and use sixteen lists, one for each residue of $i$ modulo 16 among budgets $b_i=mr^i<C$, $i\ge0$. Select the order with smallest left side of (9). Let $Z$ be the realized cost of an optimal fixed order. At $b_i<C$ the deterministic prefix of this order affordable at $b_i$ misses a color with probability $\Pr(Z>b_i)$. Hence (8) applies. Since the full set succeeding a budget costs at most $r^{16} b_i$, and the first cost bound of a list is bounded by $\alpha m r^j$ for residue $j$ even when the list is empty, the average right side of (9) is at most
$$
 \alpha m(r^{16}-1)
 +\frac{\alpha r^{16}}{16}\sum_{i:b_i<C}
 b_i\big[1.62\Pr(Z>b_i)+0.00102\,m/C\big].
$$
Here $16(r-1)=1$. For $m\le z\le C$, $\sum_{b_i<z} b_i\le16(rz-m)$. Apply this pathwise to $Z$ and at $C$ for the last term. The constant terms from the first list costs and $-1.62m$ have nonpositive sum. Since $m\le\mathbb E Z$, we obtain at most
$$
 \alpha r^{17}(1.62+0.00102)\mathbb E Z<11\,\mathbb E Z .
$$
There are polynomially many budgets in the binary input length. All lists, linear programs and rounding operations have polynomial size. Only rational quantities enter the algorithm. $\square$

## Finite checks

The [checker](scripts/weighted.py) uses the Python standard library. It compares 96,246 explicit residual rows with the layered minimization, then challenges (5) using 150 fractional profiles. In the latter calculation an approximate logarithm proposes an integer $l$. A single row (2) at that integer then certifies (5) by a rational comparison. No numerical tolerance is used. There are 49 positive cutoffs $h$ and 88 profiles with a saturated coordinate.

A separate test constructs all sixteen orders on four small dice collections, checking every budget against every affordable subset and the final bound against exhaustive permutation search. To keep the check independent of an LP package, it searches a finite set of points including **all integral choices**, minimizing the starting potential directly. This validates the rounding, concatenation and arithmetic of the bound. It does not run a production LP solver or estimate the worst approximation ratio. See the [record](evidence/weighted.json).

~~~sh
python3 -B scripts/weighted.py
~~~
