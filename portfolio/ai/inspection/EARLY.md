# Sublinear guarantees for stopping at impossibility or a duplicate

[Brody, Diwan, Hellerstein and Lidbetter, Section 6](https://arxiv.org/abs/2609.36508v1) discuss stopping at impossibility and at the first duplicate. Their comparison for impossibility has a term $n/(n-d+2)$, which can be linear. The [ordinary collection algorithm](WEIGHTED.md) helps when there are many extra dice. It gives little information when completing the set is unlikely and very few repeats suffice to stop. Here we address that regime by separating collisions with an earlier color from repetitions internal to a proposed new block.

**Theorem.** There are $n$ independent unit-price dice with given rational distributions on $d$ colors. Choose one fixed permutation before any rolls and use it without skipping, stopping at the stated event or after all dice. For each fixed $\epsilon>0$ the following randomized polynomial-time approximation guarantees hold against the best fixed permutation.

* **First duplicate**, with any $d$ and allowing zero probabilities, $O_\epsilon(n^{1/4+\epsilon})$.
* **All colors or completion impossible**, with $2\le d\le n$ and full support,
$$
 O_\epsilon\!\left(\min\left\{\frac{n}{n-d+2},\ n^{3/10+\epsilon}\right\}\right).
$$

The guarantee is on expected cost including preprocessing randomness, with the same asymptotic bound holding with high probability over preprocessing for the cost averaged over rolls. The only outcome data used to generate the permutation are simulated in advance from the input laws. For the second rule, the full-support assumption is essential to our characterization of impossibility. The proof is an asymptotic algorithm and gives no claim of practical running time.

## 1. Repeat counts and pair weights

For a set $V$ of dice write $D(V)$ for the number of repeats, its size minus the number of distinct colors. Put $F(V)=\mathbb E D(V)$. For one color $c$ write
$$
 \lambda_c(V)=\sum_{i\in V}p_{ic},\quad
 W_c(V)=\sum_{i,j\in V,\ i<j}p_{ic}p_{jc},\quad
 f_c(V)=\lambda_c(V)-1+\prod_{i\in V}(1-p_{ic}).
$$
Then $F=\sum_c f_c$ and
$$
 \frac{W_c}{1+\lambda_c}\le f_c\le W_c,\qquad
 \sum_c W_c\le(2+F)F .
\tag{1}
$$
Indeed each occurrence after the first contributes a repeat. Its expected contribution is its probability times the probability of an earlier occurrence. If earlier probabilities sum to $u$, the latter probability lies between $u/(1+u)$ and $u$. This proves the first bounds and the sum uses $\lambda_c\le1+f_c$. Also, writing $G_c=\lambda_c-\max_{i\in V}p_{ic}$ with an empty maximum taken as zero,
$$
 f_c\ge\lambda_c G_c/[2(1+\lambda_c)]\ge\tfrac14\min(G_c,G_c^2)
\tag{2}
$$
by expanding $2W_c$.

For an integer $q\ge1$,
$$
 \mathbb E\min(1,D(V)/q)\ \ge\ \frac{F(V)}{q+2+F(V)}
 \ \ge\ \tfrac14\min(1,F(V)/q).
\tag{3}
$$
By the [Efron–Stein variance inequality](https://doi.org/10.1214/aos/1176349952) for independent variables, $\operatorname{Var} D(V)\le\sum_{i\in V}\mathbb E(D(V)-D(V\setminus\{i\}))^2$. This follows by bounding each conditional variance given the other dice by the mean squared error of the predictor deleting the die. The sum counts rolls of colors appearing at least twice, at most twice the repeats. Now use Cauchy–Schwarz on $\mathbb E D=\mathbb E[\sqrt{D/(q+D)}\sqrt{D(q+D)}]$. Equations (1)–(2) also apply when each die can independently be omitted, by replacing $p_{ic}$ by its probability times its inclusion probability and counting no color for an omitted die.

## 2. Finding productive blocks of previously unused dice

Fix a set of unused dice, a budget $k\ge2$ and integer $1\le s\le k$. We need the following property whenever some subset $T$ of at most $k$ unused dice satisfies $F(T)\ge s/8$. All algorithms below only know the unused dice, $k,s$, and the original instance size. They do not know $T$.

Choose a small fixed rational $\eta>0$, and let
$$
 A=\lceil n^{1/4+\eta}\rceil,\qquad B=\lceil n^{3/10+\eta}\rceil .
$$
Thus $A=O(B)$ and $A^2 n=O(B^5)$. We will generate polynomially many candidate nonempty blocks including at least one with
$$
 \begin{array}{ll}
 |V|\le k,\ F(V)=\Omega(s/B), &\text{or}\\
 |V|=O(B k),\ F(V)=\Omega(s).
 \end{array}
\tag{4}
$$
For $s=1$ we can replace $B$ by $A$ in the first line and use that line alone.

**The graph part.** For any chosen colors, put weight $\sum_c p_{ic}p_{jc}$ over those colors on edge $ij$. We use the [Bhaskara–Charikar–Chlamtac–Feige–Vijayaraghavan densest $k$-subgraph algorithm, Section 4 and Appendix A](https://arxiv.org/abs/1001.2891v1) at accuracy $\eta/2$. The combinatorial implementation enumerates the leaf choices. It gives a polynomial-time $O_\eta(A)$ approximation for maximum induced weight on at most $k$ vertices. To see the extension to weights, discard edges below the maximum edge weight divided by $2n^2$, losing at most a quarter of the optimum. Bin the rest by powers of two relative to the maximum, invoke the unweighted algorithm in each of $O(\log n)$ bins and compare true weights. This loses only $O(\log n)$ beyond the unweighted factor. A zero maximum or a budget exceeding the unused set is trivial.

If $s\le B^2/A$, use all colors. The returned block has total $W$ at least $\Omega(s/A)$ by (1). The same equation gives $F=\Omega(\min(s/A,\sqrt{s/A}))=\Omega(s/B)$. For $s=1$ it gives $\Omega(1/A)$ directly.

Now take $s>B^2/A$. Select the $\min(d,B^2s)$ colors with largest $\lambda_c$ over **all unused dice** and denote this list by $J$. For other colors
$$
 \lambda_c\le n/(B^2 s)\le A n/B^4=O(B/A)
$$
because the total mass is at most $n$. If $\sum_{c\notin J}f_c(T)\ge s/16$, use the graph on these other colors. By (1) the block with weight $\Omega(s/A)$ gives $F=\Omega(s/B)$. We also generate a block for the alternative $\sum_{c\in J} f_c(T)\ge s/16$.

### The large-color part

We give the details since a large pair weight by itself can count many pairs of a single color. Use a linear relaxation with $0\le x_i\le1$, $\sum_i x_i\le k$ and $0\le z_c\le n$ for $c\in J$, maximizing $\sum_{c\in J}z_c$. For one such color abbreviate $p_{ic}$ by $p_i$ and let $P(U)=\prod_{i\in U}(1-p_i)$. For every subset $U$ and each index $j\notin U$, require
$$
 z_c\ \le\ 
 \lambda_c(U)-1+\widehat P(U)(1-x_j p_j)+x_j p_j
        +\sum_{i\notin U\cup\{j\}}p_i x_i .
\tag{5}
$$
Also allow a dummy $j$ outside the instance with $x_j p_j=0$. Here
$$
 P(U)\le\widehat P(U)\le P(U)+1/(1000d).
$$
Every integral set $T$ gives feasible $x=\mathbf1_T$, $z_c=f_c(T)$. Indeed add $U$ for free, then take $j$ if selected, and bound the repeat contribution from each other selected die by $p_i$.

For a polynomial implementation, take $b=1+1/(10000nd)$, $w_i=\lfloor\log_b(1/(1-p_i))\rfloor$, using the first integer with $b^{w_i}\ge10000d$ for $p_i=1$. Then $\widehat P(U)=b^{-\sum_U w_i}$ has the required bounds by $b^n\le e^{1/(10000d)}$. For each $j$ use the layered shortest-path constraints from [the budget relaxation](WEIGHTED.md), omitting $j$. At index $i$ a path may include it in $U$ at length $p_i$ and weight increment $w_i$, or leave it out at length $p_i x_i$ and zero weight increment. For each final weight $w$ require the terminal distance to be at least $z_c+1-b^{-w}(1-x_jp_j)-x_jp_j$. This implements all inequalities (5) using polynomial size and rational data.

Let $y_i=\min(1,Bx_i)$ for an optimum and $U=\{i:y_i=1\}$. Initially imagine including dice independently with these probabilities. For each color set $v_c=(z_c-1/(1000d))_+$ and let $\bar f_c$ be the expected repeat contribution under this random selection and rolling. We have
$$
 \bar f_c\ge c_0\min(v_c,B^2 v_c^2)
\tag{6}
$$
with an absolute constant $c_0>0$. If $\bar f_c\ge v_c/2$ this is immediate. Otherwise use (5) with this $U$. Its first four terms, with the exact product instead of $\widehat P$, are $f_c(U)+x_jp_j(1-P(U))\le\bar f_c$. Therefore
$$
 \sum_{i\notin U\cup\{j\}}p_i x_i\ge v_c/2
$$
for **every** remaining $j$. After scaling, the remaining dice alone have $G_c\ge Bv_c/2$ in (2), proving (6). The extra distinguished index in (5) prevents one fractional die from accounting for almost all the mass.

We have $\sum_{c\in J}v_c\ge s/16-1/1000\ge s/20$ in the alternative under consideration. Summing (6) gives expected repeats $\Omega(s)$. Indeed either the terms with $v_c\ge B^{-2}$ carry at least half the mass or Cauchy–Schwarz on the others gives this bound from $|J|\le B^2 s$.

A block of size $O(Bk)$ attaining this conclusion is obtained deterministically. For the random subset $V$ its expected score
$$
 F(V)-n\,2^{|V|-16Bk}
$$
is $\Omega(s)$ for sufficiently large $n$. The expected penalty is at most $n\,2^{-16Bk}\prod_i(1+y_i)\le n\,2^{-16Bk}e^{Bk}$. The conditional expectation is computable exactly from products after any decisions, so choose the better inclusion or omission at each step. A positive resulting score forces $|V|<16Bk$. In branches where the construction is not needed, discard any empty or oversized block. This proves (4). As usual the implicit constants can be enlarged for bounded $n$.

## 3. Turning blocks into an order

For the moment stop upon obtaining $t$ repeats, or after all dice. Let $H_q=\sum_{i=1}^q 1/i$, $H_0=0$, and for the current prefix set $S$ put
$$
 q=(t-D(S))_+,\qquad \Psi(S)=\mathbb E H_q,\quad r(S)=\Pr(q>0).
$$
At each step generate (4) for all $k$ through the remaining size and all integers $s=1,\ldots,k$, together with every singleton. When $t=1$, use just $s=1$ and the first graph case. Select the block with largest estimated decrease in $\Psi$ per die and append its dice in any order. Continue until the permutation is complete.

Here is the density comparison. Suppose that for the best order a prefix of length $k<n$ leaves probability at most $r(S)/2$ of still needing repeats. Write $r=r(S)$, let $T$ consist of the dice of that prefix outside $S$ and put $k'=\min(k,n-|S|)$. Conditional on the previously rolled dice, the outcomes on $T$ retain their original joint distribution. On an event of probability at least $r/2$ we have $1\le q\le k'$ and adding $T$ supplies at least $q$ further repeats. The number supplied is at most
$$
 \sum_{i\in T}\mathbf1_{\{X_i\text{ has a color seen in }S\}} + D(T).
$$
If the expectation of the first sum divided by $q$, restricted to $1\le q\le k'$, is at least $r/4$, one singleton has expected harmonic decrease at least $r/(4k)$. Otherwise
$$
 \mathbb E[\mathbf1_{\{1\le q\le k'\}}\min(1,F(T)/q)]\ge r/4
$$
by the event bound, independence and concavity of truncation. Hence an event of probability at least $r/8$ has $1\le q\le \min(k',\lfloor8F(T)\rfloor)$. Take $s$ equal to that upper endpoint. Use budget $k'$ in (4). It is at least two because $F(T)>0$.

Now use (4). For any new block $V$, its internal repeats all increase the prefix repeat count. Thus for $q>0$ the harmonic decrease is at least $\min(1,D(V)/q)$. On the stated event of old outcomes, (3) yields expected decrease $\Omega(1/B)$ in the first line of (4), or $\Omega(1)$ in the second. In either case there is a candidate with density $\Omega(r/(Bk))$. For $t=1$ the same conclusion holds with $A$ replacing $B$, since then $q=1$ whenever positive and $F(T)\ge1/8$ in the internal-repeat case.

To implement the estimate, take polynomially many independent full outcome vectors up front and estimate all needed decreases by averages. With probability at least $1-n^{-2}$ every pair of disjoint subsets has error at most $n^{-6}$ simultaneously. This follows from Hoeffding's inequality, range at most $n$, and at most $3^n$ pairs. For example $100 n^{16}$ samples suffice for $n\ge2$. Sampling rational laws by rejection can be capped at a polynomial number of attempts per variate with total failure probability at most $n^{-2}$, since using the next power-of-two range accepts with probability at least $1/2$. On failure return any order. On the good event the selected density is of the same order whenever $r\ge1/n$, for all sufficiently large $n$ and small fixed $\eta$.

For completeness let $r^*(i)$ be the optimum prefix's repeat survival at length $i<n$, and put $r^*(n)=0$ to account for exhaustion. At starts of blocks with $2^{-j-1}<r\le 2^{-j}$, let $k_j$ be the first $i$ with $r^*(i)\le2^{-j-2}$. While $r\ge1/n$ and $k_j<n$, the density lower bound and $\Psi(S)\le2^{-j} H_t$ imply total block length in this level $O(B k_j H_t)$. For $k_j=n$ this length bound is automatic. Each die in these blocks costs at most $2^{-j}$ in expectation. The remainder with $r<1/n$ contributes at most one. Since
$$
 \sum_{j\ge0}2^{-j} k_j \le 8\sum_{i=0}^{n-1}r^*(i),
$$
by summing over $i<k_j$, the total approximation factor is $O(B H_t)$. The bad sampling event adds $O(1/n)$ in expectation. The factor for $t=1$ is $O(A)$. This proves the duplicate result and the general repeat-threshold guarantee.

## 4. When is collection impossible?

For full support, collection is impossible exactly when the number of repeats reaches $t=n-d+1$. If $d\ge n/2$, ignoring successful completion until exhaustion or $t$ repeats costs at most twice as much on every realization, since successful completion already takes at least $d$ rolls. Hence the preceding order gives the claimed power bound. Take $\eta<\epsilon$ to absorb $H_t$.

For every $d$ the ordinary collection cost on any order is at most $n/(n-d+2)$ times its early-stop cost pathwise. Success is identical and failure requires at least $t+1$ rolls. Using [the 11-approximation](WEIGHTED.md) therefore gives the first bound in the minimum, constant when $d<n/2$. Choose between the algorithms by the bounds, for example by using the ordinary algorithm when $n/(n-d+2)\le B H_t$ or $d<n/2$. No comparison of exact expected costs is required. $\square$

## Finite checks

The [checker](scripts/early.py) and [record](evidence/early.json) compare exact color-set probabilities with moment inequalities on 15 small collections. The 19,373 prefix comparisons include 19,067 using the singleton argument and 306 using internal repeats. Separately, the code evaluates 720 scaling cases for (6) and 768 rounds of conditional expectation on a small grid containing every integral point.

There is a useful failed simplification of (5). For one color let the two probabilities be $e$ and $1$, the fractional choices $1,e$ and $e=B^{-2}$. The inequalities with only the dummy index admit $z=e$ even with the exact product. After scaling by $B$, expected repeats are only $e/B$. Thus the dummy-only constraints cannot give any absolute constant in (6). The record includes four such failures.

These are finite tests of inequalities and ordering mechanics. On small cases the checker uses exact densities, exhaustive induced subgraphs, and an exact repeat-block benchmark. The separate LP check uses a grid and direct residual rows. It does not run the asymptotic graph algorithm or sample the full training set in the proof.

~~~sh
python3 -B scripts/early.py
~~~
