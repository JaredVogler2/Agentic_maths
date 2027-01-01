# A small average discard can make the excess cost much larger

In [the margin problem](MARGIN.md), suppose $0<r_0<\alpha$ strictly. A rule is **valid** if its law over nonnegative integer discards $J$ is fixed, has finite support, is independent of the observations and makes $F_n=\sum_j w_j E_{n-j}$ eventually nonincreasing for each $0<r<r_0$ and every conditional positive-demand law and fixed lead in [Theorem 25](SIZE.md). The onset may depend on all these choices. Expectations in $E_n$ and $F_n$ are of deployed cost **above** the cost of ordering zero.

The least worst-case discard is positive and attainable. The infimum **mean** discard is zero and cannot be attained. To understand the consequence for decisions, write
$$
 H(r)=\alpha\log\frac{\alpha}{r}+(1-\alpha)\log\frac{1-\alpha}{1-r},
 \qquad H_0=H(r_0)>0 .
$$

**Proposition.** The following two orders are sharp.

1. For an integer $M\to\infty$, the infimum of $\mathbb E J$ over valid rules with $J\le M$ is
$$
 \Theta(M e^{-M H_0}).
 \tag{N8}
$$
2. For each fixed law with $0<r<r_0$ and each fixed lead, let $\gamma=H(r)/H_0>1$. As $\mu\downarrow0$,
$$
 \inf_{\substack{\text{valid rules}\\ \mathbb E J\le\mu}}
       \limsup_{n\to\infty}\frac{F_n}{E_n}
  =\Theta\left(\left[\frac{\log(1/\mu)}{\mu}\right]^{\gamma-1}\right).
 \tag{N9}
$$
The result also holds with liminf. The rule is held fixed as $n$ grows. Constants in (N9) need not be uniform as $r$ approaches $r_0$.

Thus rare large discards can smooth the curve with arbitrarily small mean discard. Every valid rule with such a small mean has a large asymptotic cost ratio on each interior law. The denominator is exponentially small. This does not imply a large absolute increase or a large ratio of total inventory costs.

## Why the exponential moment cannot disappear

Use $\rho(r)=r(1-\alpha)/[\alpha(1-r)]$, $\tau(r)=(1-r)/(1-\alpha)$ and abbreviate $H=H(r)$, $\rho=\rho(r)$, $\tau=\tau(r)$. For each fixed nonnegative $j$, (N5) yields
$$
 \rho e^{jH}\ \le\
 \liminf_n\frac{E_{n-j}}{E_n}
 \ \le\ \limsup_n\frac{E_{n-j}}{E_n}
 \ \le\ \rho^{-1} e^{jH}.
 \tag{N10}
$$
Indeed differences of the integer corrections lie in $[-1,1]$. Along the infinitely many phases with $E_{n+1}/E_n\to\tau>1$, nonincrease of $F_n$ requires
$$
 w_0(E_{n+1}-E_n)
 \le \sum_{j>0} w_j(E_{n-j}-E_{n+1-j})
 \le \sum_{j>0}w_j E_{n-j}.
$$
Divide by $E_n$ and apply (N10). Since the support is finite, now taking $r\uparrow r_0$ gives
$$
 \sum_{j>0}w_j e^{jH_0}
 \ge w_0 \rho(r_0)\big[\tau(r_0)-1\big].
 \tag{N11}
$$
This takes the training-size limit for each fixed $r$ first. No uniform asymptotic approximation near $r_0$ is needed.

When the mean is at most $1/2$, the right side is bounded below by a fixed $c>0$. With $J\le M$, the left side is bounded above by
$\mathbb E J\max_{1\le j\le M}e^{jH_0}/j$. For large $M$ this maximum is $e^{MH_0}/M$, since $jH_0-\log j$ is convex and the right endpoint eventually exceeds the left. This proves the lower bound in (N8). Larger means satisfy it immediately.

For (N9), put $t=\log(1/\mu)/(2H_0)$. The contribution of $1\le j\le t$ to (N11) is at most $e^{tH_0}\mu=\sqrt\mu$. The rest is therefore at least $c/2$ for small $\mu$. Its probability is at most $\mu/t$. Since $H$ decreases strictly on $(0,\alpha)$, Jensen's inequality with exponent $\gamma>1$ gives
$$
 \sum_{j>t} w_j e^{jH}
 \ge (c/2)^\gamma (t/\mu)^{\gamma-1}.
$$
Use the lower bound in (N10) to conclude.

## A rule attaining the orders

Fix $q$ so large that $a_q/q>\theta(r_0)$ in (N7), with $a_j=\lfloor j\alpha\rfloor$. Recall
$$
 R_j(r)=\left(\frac{1-r}{1-\alpha}\right)^{j-a_j}
         \left(\frac r\alpha\right)^{a_j}.
$$
Then $R_q(r_0)<1$. Since $a_q/q>\theta(r_0)>r_0$, the function $R_q$ increases on $(0,r_0]$ by direct differentiation. For all sufficiently large $T$, $a_T/T>r_0$ as well. Consequently for $r<r_0$,
$$
 R_T(r)\le R_T(r_0)
 =e^{-TH_0}\rho(r_0)^{-\{T\alpha\}}
 \le e^{-TH_0}/\rho(r_0).
$$
Take any constant
$$
 K>\frac{q}{\rho(r_0)[1-R_q(r_0)]},\qquad
 \varepsilon_T=K e^{-TH_0}.
$$
For sufficiently large $T>q$, discard zero with probability $1-\varepsilon_T$ and otherwise discard a uniform number in $T-q,\ldots,T-1$. Its exact increment is
$$
 F_{n+1}-F_n
 =(1-\varepsilon_T)(E_{n+1}-E_n)
 +\frac{\varepsilon_T}{q}(E_{n+1-T+q}-E_{n+1-T}).
$$
Divide by $E_{n+1-T}$. By the $j$-step ratio in the margin proof, the limsup is at most
$$
 R_T(r_0)-\frac{\varepsilon_T}{q}[1-R_q(r_0)]<0.
$$
This proves eventual strict decrease. The mean discard is $\varepsilon_T(T-(q+1)/2)$. Taking $T=M+1$ proves (N8). Mean zero would require $J=0$ almost surely, which fails by Theorem 25.

For (N9), choose the smallest sufficiently large $T$ in this construction with mean at most $\mu$. Then $T=O(\log(1/\mu))$, since $T=\lceil 2\log(1/\mu)/H_0\rceil$ already works for small $\mu$. Failure of the preceding $T-1$ to meet the mean constraint gives $\varepsilon_T>e^{-H_0}\mu/T$. By (N10),
$$
 \limsup_n F_n/E_n
 \le 1+\rho^{-1}\varepsilon_T e^{TH}
 =1+\rho^{-1}K^\gamma\varepsilon_T^{1-\gamma}
 =O\left(\left[\frac{\log(1/\mu)}{\mu}\right]^{\gamma-1}\right).
$$
This proves both claims. $\square$

For scale, take $\alpha=1/2$, $r_0=1/4$, $q=2$, $K=48$ and $T=80$. With probability $48(3/4)^{40}$ the rule discards 78 or 79 observations by a fair coin. Otherwise it discards none. The mean is less than 0.038 observations. At $r=1/8$ the smaller of its two limiting excess-cost ratios already exceeds $38$ billion. Both excesses tend to zero. This deliberately extreme choice illustrates why optimizing the mean discard alone can be misleading.

The [arithmetic checks](scripts/discard.py) compare the leading factors on all rational phases for several choices of $\alpha$ and $r_0$. They check the windows, a uniform-residue failure case and the two possible cost multipliers when $\alpha=1/2$. They do not substitute these factors for finite-sample inventory costs.
