# A strict service advantage for every matched binary pair

Use the [one-period lead model](paper.md), with real nonnegative orders and independent demands equal to $a$ and $a+d$ with probabilities $1-s$ and $s$, where $a\ge0$, $d>0$ and $0<s<1$. Match each constant order to the projection target equal to its stationary mean stock immediately before demand. This is the matching convention of [Yuan, Guan and Jiang](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7442398).

**Theorem 19.** For every constant rate strictly between $a$ and $a+ds$, the matched projection has strictly higher mean sales. It has both less expected carry and fewer expected lost units, so its expected long-run cost is strictly smaller at every positive holding and penalty rate.

With unit holding cost and penalty $p>0$, ordering $a$ each period is optimal among all nonanticipating policies if $(1+p)s\le1$. Otherwise the best projection costs strictly less than the best constant order. Consequently a strict reversal of these optimized costs needs at least three demand values at lead one. [Theorem 1](paper.md) attains this support size. The result concerns the ordering of the two policy classes and does not assert optimality of projection among all policies.

## 1. Equal mean stock reduces the problem to overflow

Translate and scale by [Lemma 16b](FIFTH.md) to $a=0,d=1$. For policies serving less than the original lower demand value, the pointwise one-period comparison below applies directly without translation. Put $t=1-s$ and $b=st$. Let $0<r<s$ be the normalized constant order, $X$ its stationary stock before demand, and
$$
 U=\mathbb E X,\qquad e_c=\mathbb E(X-1)^+ .
$$
The stationary carry is the all-time maximum, including zero, of a random walk with increments $r-D$. From empty, the carry after the initial lead period has the law of successive finite maxima, by reversing independent increments. Negative drift and bounded increments give an exponential tail for the all-time maximum by the exponential Markov inequality and a geometric sum. This proves convergence of the relevant moments, and stationarity follows by adding an independent increment and reflecting at zero. The stock obeys $X'=r+(X-D)^+$. Flow balance and independence give
$$
 r=s(U-e_c).
$$
The overflow $e_c$ is strictly positive since sufficiently many consecutive zeros create arbitrarily high stock.

For the matched projection write $Z$ for stationary stock, $Y=\min(Z,1)$, $M=\mathbb E Y$ and $e=\mathbb E(Z-1)^+$. The projection recursion is
$$
 Z'=U+(s-D)Y .                                                   \tag{B1}
$$
From the empty start the order is nonnegative by the pathwise argument in the main paper. The two maps are contractions with factors at most $\max(s,t)<1$ on the bounded reachable set. Starting in the remote past therefore gives a stationary copy and convergence of expected costs from empty. Equation (B1) gives $\mathbb E Z=U$, so $M=U-e$. The service comparison is exactly $e<e_c$. Indeed sales have mean $sM$ for the projection, while carry is mean stock minus mean sales and lost units are mean demand minus mean sales.

We use two lower bounds for the constant rate. First, for each integer $j\ge1$, conditioning on $j$ preceding zeros and using convexity gives
$$
 e_c\ge t^j(U+jr-1),\qquad
 e_c\ge L_j(U):=\frac{t^j[(1+js)U-1]}{1+js t^j}.                    \tag{B2}
$$
Second,
$$
 U\ge r+\frac{rt}{2(s-r)}.                                       \tag{B3}
$$
Indeed let $J=X-r$ be carry and $V=(D-X)^+$ the lost amount. Then $\mathbb E V=s-r$ and $0\le V\le1-r$. Squaring $J'=(J+r-D)^+$ and using stationarity gives
$$
 2(s-r)\mathbb E J=st+(s-r)^2-\mathbb E V^2
 \ge st+(s-r)^2-(1-r)(s-r)=rt .
$$

## 2. Easy ranges

If $U\le t$, the recursion keeps $Z\le1$ so $e=0<e_c$. If $U\ge1+t$, it gives $Y=1$ in stationarity and sales $s>r$.

Now let $1\le U<1+t$. Put $h=1+t-U\in(0,t]$. By conditioning on the demand in (B1),
$$
 1-M=\mathbb E(1-Z)^+=b\,\mathbb E(Y-(U-1)/t)^+\le s h M ,
$$
using $(y-c)^+\le(1-c)y$ for $0\le c,y\le1$. Thus $sM\ge s/(1+s h)$. If $r$ reached this last quantity, the increasing right side of (B3) would force
$$
 U\ge\frac{s}{1+s h}+\frac{t}{2s h}>1+t-h=U.
$$
For the strict inequality, the difference between the two sides being compared has derivative $1-s^2/(1+sh)^2-t/(2sh^2)<0$ since $h\le t$ and $2st\le1/2$. At $h=t$ its sign is the sign of $1-s+s^2(2s-1)>0$.

For $t<U<1$ and $s\le1/2$ write $v=U-t$. Only a zero demand can produce overflow. Thus
$$
 e=b\,\mathbb E(Y-(1-U)/s)^+\le t v M,\qquad
 sM\ge\frac{sU}{1+t v}.
$$
If $r\ge sU/(1+t v)$, (B3) gives
$$
 1\ge\frac{s}{1+t v}+\frac{t}{2s(1-v)}>1.
$$
The strict inequality is equivalent to $1+t v>2s(1-v^2)$, true since $v>0$ and $2s\le1$.

## 3. Thresholds reached after two or more inverse steps

It remains to treat $t<U<1$ with $s>1/2$. Put $F(x)=\mathbb E(Y-x)^+$ for $x\ge0$. For $0\le x\le1$ conditioning on (B1) gives the exact relation
$$
 F(x)+e=\mathbb E(Z-x)^+
 =
 \begin{cases}
 bF((x-U)/s),&x\ge U,\\
 U-x+bF((U-x)/t),&x\le U.
 \end{cases}                                                     \tag{B4}
$$
The second line follows by adding the expected shortfall to $U-x$.

Start at $x_0=1$ and iterate $x_{i+1}=(x_i-U)/s$ until the first $j$ with $x_j\le U$. This takes finitely many steps since $U>t$ and $x_i\le1$ imply a decrease of at least $(U-t)/s$ per step. The last $x_j$ is nonnegative. Set
$$
 c=(U-x_j)/t,\qquad A_j=\sum_{i=0}^j s^i,\qquad B_j=\sum_{i=0}^j b^i .
$$
Iterating (B4), using $F(1)=0$ and $s^j x_j=1-U A_{j-1}$, gives
$$
 B_j e=t^j(U A_j-1)+b^{j+1}F(c).                                 \tag{B5}
$$
If $j\ge2$ use $F(c)\le M\le U$ and
$$
 A_j+s^{j+1}t<1+js,\qquad B_j\ge1+js t^j .
$$
For the first inequality $(1+js)-A_j$ includes $s-s^2=st>s^{j+1}t$. For the second, $j t^{j-1}\le1$ gives $b\ge js t^j$. Thus (B5) gives $e<L_j(U)\le e_c$.

## 4. The single inverse step

Now $j=1$ and $c=((1+s)U-1)/b\ge0$. By (B5) and the constant-order update, respectively,
$$
 \begin{aligned}
 (1+b)e&=t[(1+s)U-1]+b^2 F(c),\\
 (1+b)e_c&=t[(1+s)U-1]+t\,\mathbb E(1-r-X)^+
                                  +s\,\mathbb E(X+r-2)^+ .
 \end{aligned}                                                     \tag{B6}
$$
The second line uses $r=s(U-e_c)$. For $c\ge1$ the first correction vanishes, while the last expectation is strictly positive by unbounded support of $X$.

If $c\le U$, write $F(c)=U-e-c+\mathbb E(c-Y)^+$. By (B1) the shortfall can only occur after unit demand and is then bounded by $t$ times the preceding clipped stock. Hence $\mathbb E(c-Y)^+\le bU$. Substitution in (B6) gives
$$
 B_2 e=t^2(A_2 U-1)+b^2\mathbb E(c-Y)^+
       \le t^2(A_2 U-1)+b^3 U .
$$
This is the same sufficient bound used for $j=2$ in Section 3.

Suppose finally $U\le c\le1$. Then
$$
 U_0=\frac1{1+s^2}\le U\le U_1=\frac{1+b}{1+s},\qquad
 F(c)\le t(1-c),
$$
as only a zero demand can produce $Y>c$. In particular
$$
 e\le E(U):=\frac{t[(1+s)U-1]+b^2t(1-c)}{1+b}.
$$

**If $s\le2/3$**, both $E(U)$ and $L_2(U)$ are affine in $U$ at fixed $s$. The sign of $L_2(U)-E(U)$ at $U_0$ is the sign of
$$
 (2-s)(1+st)-(1+s^3 t)(1+2s t^2)
 =t(1-s^2t)(1+2s^2t)>0 .
$$
At $U_1$ its sign is the sign of
$$
 [1+(1+2s)t]\,(1+st)-(1+s)(1+2s t^2)=1-s^2-s^3>0 .
$$
Thus $e<L_2(U)\le e_c$ throughout.

**If $s\ge2/3$**, put $v=(1-2r)^+$. A preceding unit demand clears stock at most one. Two preceding zero demands add $2r$ to the earlier stock. Consequently
$$
 \begin{aligned}
 \mathbb E(1-r-X)^+&\ge s v\,\Pr(X\le1),\\
 \mathbb E(X+r-2)^+&\ge t^2(U+3r-2)
             \ge t^2(U-1/2-3v/2).
 \end{aligned}
$$
If $v>0$, compare the constant rate $r<1/2$ with rate $1/2$ under identical demands. The latter carry, in half units, has the stationary geometric law with ratio $t/s$ by balance of the two neighboring transitions and reflection at zero. Monotonicity of the carry update gives
$$
 \Pr(X\le1)\ge 1-(t/s)^2\ge3/4>3t/2 .
$$
For example, start the smaller process empty and the larger one in this stationary law, then take the limit. The geometric law assigns probability $(t/s)^2$ to carry at least two half units, exactly the event that stock exceeds one.

The last two terms on the second line of (B6) therefore sum to at least $st^2(U-1/2)$, including when $v=0$. But
$$
 U-\tfrac12>st(1-U)\ge st(1-c).
$$
The first inequality holds at $U_0$ because $(1+s)/2>s^3$, and only strengthens at larger $U$. Thus the two terms strictly exceed $s^2t^3(1-c)\ge b^2F(c)$. This proves $e<e_c$ in the last case.

## 5. Optimization

The mean cost of any nonnegative stock level $x$ chosen before the binary demand is $ps+x-(1+p)s\min(x,1)$. If $(1+p)s\le1$, this is minimized at zero. In the untranslated system, stock below $a$ costs strictly more than stocking $a$, proving the unrestricted optimum claimed above. If $(1+p)s>1$, the target $U=t$ has no overflow and costs $ps+[1-(1+p)s]t<ps$, so zero ordering is strictly beaten too.

A minimizing constant order exists. The mean carry is lower semicontinuous as the supremum of expected finite maxima and diverges as $r\uparrow s$ by (B3). Higher rates have diverging mean carry by drift. At $r=s$ the expected positive part of the centered partial sum already diverges by the central limit theorem, hence so does the expected carry. The matched comparison therefore gives strict superiority after optimizing the policies whenever $(1+p)s>1$. Existence of a minimizing projection also follows from contraction, continuity and the increasing cost for $U\ge1+t$. $\square$

The comparison uses both the two-point geometry and a one-period delivery lead. It need not hold for an arbitrary three-point law, even with mean stock matched, as in [the worked comparison](REVISIT.md).

## 6. Independent finite checks

The [rational retest](scripts/dominance.py) works with conditional expectations of clipped stock over a finite horizon. Start with $f_0(y)=y$ on $0\le y\le H=\min(1,U/t)$. Iterate
$$
 f_{n+1}(y)=t f_n(\min(1,U+sy))+s f_n(\min(1,U-ty)).
$$
Both arguments stay in the interval. These functions are piecewise affine. All new interior breakpoints are inverse images of old knots including the endpoints, so interpolation at rational knots is exact. Since stationary $Y$ has $\mathbb E f_n(Y)=M$, the condition $\min_y f_n(y)>r/s$ certifies the service comparison without estimating stationary probabilities of the projection.

For $r=1/d$, carry in units of $1/d$ rises by one or falls by $d-1$ with reflection. Taking $s=(1-x)/(1-x^d)$ for $0<x<1$ makes the stationary distribution geometric with ratio $x$. Its boundary and positive-site balances are $1-x=s(1-x^d)$ and $x=t+s x^d$ respectively. Thus $U=r/(1-x)$. The [record](evidence/dominance.json) contains 975 exact comparisons at these matched targets across all proof cases. For a further 111 pairs with nonreciprocal rates an exact finite walk from empty supplies a lower bound on $U$. Even a projection targeting this lower level has strictly higher sales in every tested case, giving lower cost for all positive penalties there. This last test compares costs at a certified lower target. It also implies the matched service comparison in these 111 cases by a direct coupling. If targets differ by $\Delta>0$ and both start empty, the clipped-stock difference lies between zero and $\Delta/t$. Indeed, if the current difference is $v$ in this interval, the next difference before clipping is $\Delta+sv$ or $\Delta-tv$, still in the interval. Clipping preserves the bounds. Thus increasing the target cannot reduce mean sales.

For a finite menu of three explicit projection targets at penalties of at least one, see [the independent construction](TARGETS.md). The empirical training example is in [the sample-size comparison](SAMPLE.md).
