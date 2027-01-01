# The smallest worst-case number of observations to discard

In [the training-size comparison](SIZE.md), an independent rule discards a random number $J$ of observations before fitting a projected inventory policy. A fixed finite rule cannot remove all eventual increases for every $0<r<\alpha$ when $\alpha$ is irrational. A strict upper bound on $r$ below $\alpha$ changes this conclusion. Here we determine the exact smallest worst-case discard for that setting. We keep the fitting method and cost in Theorem 25.

Let $0<r_0\le\alpha<1$. The desired guarantee is eventual nonincrease of $F_n=\mathbb E E_{n-J}$ for **each** $0<r<r_0$, conditional positive-demand law $Y$ and fixed positive lead $L$ in Theorem 25. The onset can depend on these parameters. The law of the nonnegative integer $J$ is fixed, has finite support and is independent of all observations. Write
$$
 \theta(r)=\frac{\log((1-r)/(1-\alpha))}
                {\log(\alpha(1-r)/(r(1-\alpha)))},\qquad
 \theta(\alpha)=\alpha .
$$
Set
$$
 b_*=\min\{q\ge1:\lfloor q\alpha\rfloor/q\ge\theta(r_0)\},
 \tag{N7}
$$
where $q$ is an integer and the minimum of an empty set is infinity.

**Proposition.** If $b_*<\infty$, the smallest possible $\max\operatorname{supp}J$ is $b_*-1$. Taking $J$ uniform on $0,\ldots,b_*-1$ achieves eventual strict decrease. If $b_*=\infty$, no such finite rule works.

In particular a finite rule exists whenever $r_0<\alpha$, even for irrational $\alpha$. One has $b_*\le\lceil1/(\alpha-\theta(r_0))\rceil$ in this case. At $r_0=\alpha$ the answer reduces to the denominator of $\alpha$ when rational, and infinity otherwise. Theorem 26 also determines the least support size and mean discard when $r_0=\alpha$ and $\alpha$ is rational. This proposition concerns the **maximum** discard. It does not optimize the mean under a strict margin.

**Proof.** For $r<\alpha$, $\theta(r)$ is the average of $t$ over $[r,\alpha]$ with positive weight $1/[t(1-t)]$. In particular it is strictly increasing to $\alpha$. This gives the existence bound since $\lfloor q\alpha\rfloor/q>\alpha-1/q$.

For fixed positive integer $q$, let $a_q=\lfloor q\alpha\rfloor$ and define
$$
 R_q(r)=
 \left(\frac{1-r}{1-\alpha}\right)^{q-a_q}
 \left(\frac r\alpha\right)^{a_q}.
$$
By multiplying the finitely many adjacent ratios of Theorem 25,
$$
 \frac{E_{n+q}}{E_n}
 =
 \left(\frac{1-r}{1-\alpha}\right)^{q-k}
 \left(\frac r\alpha\right)^k (1+o(1)),
 \qquad k=\lfloor(n+q)\alpha\rfloor-\lfloor n\alpha\rfloor .
$$
The largest possible leading factor is $R_q(r)$, reached when $k=a_q$. Its logarithm is
$$
 \big(q\theta(r)-a_q\big)\log\frac{\alpha(1-r)}{r(1-\alpha)}.
$$
Hence $R_{b_*}(r)<1$ for every $r<r_0$ if $b_*$ is finite. For the uniform rule, $b_*(F_{n+1}-F_n)=E_{n+1}-E_{n+1-b_*}$. This proves sufficiency.

Now suppose $J\le s-1$ with $s<b_*$. We exhibit a single step length $1\le q\le s$ such that every allowed training size simultaneously has the **smaller** floor increment $a_q$ infinitely often. The $s+1$ points $x_j=\{j\alpha\}$ for $0\le j\le s$ are distinct, since any repetition would give a denominator at most $s$ and contradict (N7). Among $x_0,\ldots,x_{s-1}$ take the largest $x_i<x_s$ and the smallest $z>x_s$, using $z=1$ if there is no larger point. Let $q=s-i$. Then
$$
 \{q\alpha\}=x_s-x_i=:\delta,\qquad x_i<z-\delta .
$$
For $u\in[x_i,z-\delta)$ the interval $(u,u+\delta]$ contains none of $x_0,\ldots,x_{s-1}$. Thus for each $j<s$ we have $\{u-j\alpha\}+\delta<1$. If $u=\{n\alpha\}$, all $s$ increments from $n-j$ to $n-j+q$ equal $a_q$. Such $n$ recur infinitely often, by periodicity for rational $\alpha$ and density of irrational rotations otherwise.

Since $a_q/q<\theta(r_0)$, fix $0<r<r_0$ close enough to $r_0$ to have $R_q(r)>1$. On the recurrent subsequence, $E_{n-j+q}>E_{n-j}$ holds eventually for all $j<s$, even with $Y=1$ and lead one. Therefore $F_{n+q}>F_n$ infinitely often regardless of the weights. This rules out eventual nonincrease. $\square$

The same lower bound applies to the **span** of the support, since shifting all delays downward by their common minimum only translates the sequence $F_n$. A separate necessary condition on sparse rules follows from the same argument. For any $q$ with $a_q/q<\theta(r_0)$, every circular gap among the phases $\{j\alpha\}$ of positive-weight delays must be at most $\delta=\{q\alpha\}>0$. Otherwise an interval starting at the left endpoint of a larger gap permits the common smaller increment, by rotation of the preceding proof. Thus the number of support points is at least $\lceil1/\delta\rceil$. This is a necessary condition on the gaps.

For example, take $\alpha=\sqrt{2}-1$ and $r_0=7/20$. Here $a_q/q\le1/3$ for $q\le4$ and $a_5/5=2/5$. The inequalities $R_3(r_0)>1$ and $R_5(r_0)<1$ follow already from $0.414<\alpha<0.415$. Thus a uniform discard of zero through four observations works. No finite rule always discarding at most three can give the same guarantee.

The strict inequality $r<r_0$ matters in this proof. At an endpoint with $R_{b_*}(r_0)=1$ the leading factor alone does not settle the sign. No assertion about that endpoint is needed. The proof uses only Theorem 25's adjacent ratios, so the same worst-case bound also holds for the strict binomial tail itself.

The [exact arithmetic checks](scripts/margin.py) validate the common phase, the rule at margins including a boundary equality, and the irrational example. They do not estimate the onset of eventual decrease in deployment.
