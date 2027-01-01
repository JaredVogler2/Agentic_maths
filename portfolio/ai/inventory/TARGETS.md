# Constant orders and projection with two demand levels

The [main paper](paper.md) supplies three-point demands for which the best constant order costs strictly less than every projected-inventory target. Can one remove a demand value? For lead one and a penalty at least as high as the holding rate, the answer is no.

**Theorem 19b.** Take independent demands equal to $a$ and $a+d$, with probabilities $1-s$ and $s$, where $a\ge0$, $d>0$ and $0<s<1$. Use real orders, one period of lead time, unit holding cost and penalty $p\ge1$ per lost unit. If $(1+p)s\le1$, ordering $a$ every period minimizes expected average cost among all policies. If $(1+p)s>1$, at least one of the three projection targets
$$
 a+d(1-s),\qquad a+\frac d{1+s},\qquad a+d(2-s)
$$
costs strictly less than the best constant order. In particular, when $p\ge1$ the minimum support size allowing the reverse strict inequality at lead one is three, using the example in the main paper. The displayed targets are feasible choices. They need not be the best projection targets.

[Theorem 19](BINARY.md) proves a stronger matched comparison without restrictions on the price. Here the additional conclusion is a choice from a fixed list of three targets independent of price and constant-order rate. We give a proof including a finite polynomial sign check. For $p\ge225/64$ the middle target and the polynomial computation can both be dropped. The proof for that range is entirely in Sections 1 and 2.

## 1. Two candidate targets and a bound for a constant order

By translation and scaling as in [Lemma 16b](FIFTH.md) take $a=0,d=1$. A rate or target below the original $a$ cannot help since ordering $a$ avoids all holding cost and sells at least as much. Put $t=1-s$ and $z=(1+p)s$. For a stock level $X$ immediately before demand, the conditional expected cost is
$$
 ps+X-z\min(X,1)=ps+(1-z)X+z(X-1)^+ .
$$
For $z\le1$ this proves the first assertion. Suppose henceforth that $z>1$.

If $U$ is the projection target, the next stock after a demand $D$ is
$$
 X'=U+(s-D)\min(X,1).                                          \tag{B1}
$$
This follows by setting the order to $U-X+s\min(X,1)$ as in (1) in the main paper. Starting empty, the order is nonnegative. After the first step, $\mathbb E X=U$ at each date.

- At $U=t$, (B1) keeps $X\le1$. The cost is $ps+(1-z)t$.
- At $U=2-s$, $X$ is at least one after the first step. The cost is $2t$.

For a constant order $0\le r<s$, the stationary mean carry is denoted by $J$ and the mean pre-demand stock by $W=J+r$. These means describe the long-run expected averages from empty. Indeed the carry is the reflected walk with increments $r-D$. Its law after $n$ increments is that of the maximum of the first $n$ partial sums and zero, by reversing the increments. Negative drift and bounded increments give an exponential tail for the all-time maximum by applying the exponential Markov bound at a small positive argument and summing the geometric series. The stationary law has a finite second moment. For $r>s$ the mean carry diverges by the drift. For $r=s$, the expected positive part of the unreflected sum alone diverges at least on the square-root scale by the central limit theorem.

In stationarity, the mean sales equal $r$ by flow conservation. Hence the constant order costs
$$
 J+p(s-r)=ps+W-zr/s.
$$
We have $W\ge r/s$ since sales have mean $s\mathbb E\min(X,1)$. We also have the useful bound
$$
 J\ \ge\ \frac{rt}{2(s-r)}.                                     \tag{B2}
$$
To see this, let $Y$ be the carry immediately before receiving $r$, and $V=(D-Y-r)^+$ the lost amount. Then $\mathbb E V=s-r$ and $0\le V\le1-r$. Squaring the reflected walk equation and taking expectations gives
$$
 2(s-r)J=st+(s-r)^2-\mathbb E V^2\ge st+(s-r)^2-(1-r)(s-r)=rt.
$$
The mean carry is lower semicontinuous as a supremum of expected finite maxima. By (B2) and divergence at the endpoint, an optimal rate exists. Consequently the constant order cost is at least
$$
 \frac{st}{2(s-r)}+p(s-r)-\frac t2
 \ \ge\ \sqrt{2pst}-\frac t2 .                                 \tag{B3}
$$

## 2. Two ranges requiring no polynomial check

At
$$
 p_0=s^{-2}-1,\qquad z_0=1/s,
$$
the two target costs above equal $2t$. Whenever $p>25t/(8s)$, (B3) is strictly above $2t$.

If $s<8/17$, then $p_0>25t/(8s)$. Thus the second target wins at and above $p_0$. At $z=1$ the first target ties zero ordering and beats or ties any other rate. For a given rate the cost and the cost of the first target are affine in $p$. Interpolating to $p_0$ proves strict advantage for the first target when $1<z\le z_0$.

If $s>25/33$, then $25t/(8s)<1$. The second target wins for every $p\ge1$.

In particular, for $p>225/64$ one may use the first argument below $s=8/17$ and (B3) directly at and above that probability. At $p=225/64$ the only potential equality left by this argument is at $s=8/17$. To attain (B3) there would require a rate strictly between zero and $1/2$, since the optimal upper comparison is strictly cheaper than zero ordering. At such a rate there is positive stationary probability of carry zero. Indeed bounded carry has positive probability for some finite bound, and a sufficiently long string of successes clears that bound. A zero demand followed by a unit demand starting from zero carry then has positive probability and yields $0<V=1-2r<1-r$ on the second period. This makes (B2) strict.

## 3. A third target

Write $b=st$, $A=1+b+b^2$, $H=1+s$. At the target $u=1/H$ we have
$$
 M=\mathop{\rm mean}\min(X,1)=\frac{1+b}{H A}.
$$
Indeed, let $e$ denote mean overflow $(X-1)^+$, so $M=u-e$. By (B1), $1-u=su$ and overflow can occur only after zero demand. Thus
$$
 e=b\mathop{\rm mean}(\min(X,1)-u)^+
   =b(bM-e).
$$
The second identity uses that the positive part of $X'-u$ has conditional mean $ts\min(X,1)$ and that capping $X'$ at one subtracts exactly the overflow. These equations hold for every limit point of the bounded Cesàro means of the expectations. The one-period shifts contribute vanishing boundary terms. The solution is unique, giving the stated $M$.

This candidate costs $ps+u-zM$. Its intersections with the first and second candidates respectively occur at
$$
 z_1=\frac{u-t}{M-t}=\frac A{A-t^2},\qquad
 z_2=\frac{2-s-u}{1-M}=\frac{(1+b)A}{H A-(1+b)} .
$$
Here $t<M<1$, $1<z_1<1/s<z_2$. The middle candidate lies strictly below the other two at their common point because $z_1<1/s$, equivalently $A>t$.

## 4. The finite sign check

For a constant order, the expected maximum identity for a random walk in [the cost analysis](PRICE_TURNS.md) gives
$$
 W=r+\sum_{k\ge1}\mathbb E\left(r-\frac{\operatorname{Bin}(k,s)}k\right)^+ .
$$
Retaining all no-demand events gives $r+\sum_{k\ge1}rt^k=r/s$. Retaining also the other nonzero terms through $k=14$ yields the lower bound
$$
 W\ge r/s+G,\quad
 G=\sum_{k=2}^{14}\ \sum_{j=1}^{k-1}
 \binom kj s^jt^{k-j}(r-j/k)^+.
$$

We check strict superiority of the middle candidate at the following slopes. We can include rates all the way to one in the polynomial check, independently of stability.

| Range of $s$ | Slope $z=N/V$ | Smallest normalized coefficient exceeds |
|:---|:---|---:|
| $[8/17,2/3]$ | $z_1$ | 0.00196 |
| $[2/3,25/33]$ | $2s$ | 0.00173 |
| $[8/17,25/33]$ | $z_2$ | 0.00295 |

Use the displayed numerators and denominators for $z_1,z_2$ and $V=1$ for $2s$. The desired difference, multiplied by $s H A V>0$, is
$$
 P=(r+sG)H A V-s A V-N[H A r-s(1+b)].
$$
For fixed $s$ this is piecewise linear in $r$, so the 65 reduced fractions $j/k$ from zero through one with $k\le14$ suffice. For each fraction and interval $[\alpha,\beta]$ in the table, expand
$$
 (1+x)^{26} P\left(\frac{\alpha+\beta x}{1+x}\right).
$$
The degree bound is 26. Every coefficient, including the first and last, is positive. The table divides coefficient $j$ by $\binom{26}j$ before taking the minimum. Positive coefficients imply strict positivity at every point of the closed interval using $0\le x<\infty$ and the leading term at the right endpoint. The [integer check](scripts/binary_service.py) and [second check](scripts/binary_service_retest.py) test all 5,265 signs.

For $s\le2/3$ in the table, interpolate from $z=1$ to $z_1$ against the first target, then to $z_2$ against the middle target. For $s\ge2/3$ the permitted range starts at $z=2s$. If $2s\le z_2$, use the middle candidate between those endpoints. At $z_2$ the last target matches the middle one, and above $z_2$ the cost for each stable rate increases with $p$ while the last target's cost is constant. This covers every $p\ge1$. $\square$

This support-size result depends on a one-period lead and on real orders. The proof does not extend the support claim to longer leads. The comparison of [training sizes](SAMPLE.md) uses the matched result when a manager refits both policies on binary demand.
