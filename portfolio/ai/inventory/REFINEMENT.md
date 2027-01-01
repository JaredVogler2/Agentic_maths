# How quickly the value of observing every demand is recovered

A small order can make a stockout visible. The retailer must also leave room for that order to arrive, even if a sequence of earlier demands is zero. Here we quantify the resulting cost. Use [the fixed-grid limit](FEEDBACK.md) with positive lead $L$, $0\le\kappa<1$ and $K>0$. Hold these parameters and the penalty fixed. Take the operating-horizon limit first for each number $g$ of ticks per unit, then let $g$ increase.

For $\Phi,\phi$ the standard normal distribution and density, define
$$
 v(u)=\kappa+(1-\kappa)u,\qquad
 F(x)=\int_0^1\Phi(-x\sqrt{v(u)})\,du,\qquad
 G(x)=\int_0^1\phi(x\sqrt{v(u)})\,du .
$$
Write $x_*$ for the unique maximizer of $xF(x)$ over $0\le x\le K$. Thus [the full-observation value](GRID.md) in units of $A$ is $J(1)=x_*F(x_*)$.

**Theorem 28.** The normalized limiting regret $B_{L,g}=\lim\sqrt N\,V_{n,T}/A$ with only sales observed satisfies
$$
 B_{L,g}=J(1)
   +\frac{x_*/2-J(1)}{|\log(1-\alpha)|}\,\frac{\log g}{g}
   +o\!\left(\frac{\log g}{g}\right).
 \tag{R1}
$$
The coefficient is strictly positive. The lead affects $A=\sigma\beta/\alpha$ in the original cost units. It disappears from this first-order correction after normalization. If $\kappa=1$ the fixed-grid loss is zero already, as in Theorem 21. No joint horizon and grid expansion is claimed.

To see uniqueness, let $h(y)=\Phi(-y)-y\phi(y)$. It decreases for $0<y<\sqrt 2$ and is negative at and above one by the strict normal tail bound $\Phi(-y)<\phi(y)/y$. It has a single zero $y_0>0$. The derivative of $xF(x)$ at positive $x$ has the sign of
$$
 \int_{x\sqrt\kappa}^{x} y h(y)\,dy .
$$
The integral is positive when the interval lies below $y_0$, negative when it lies above $y_0$, and strictly decreasing while the endpoints straddle $y_0$. For $\kappa=0$ the function $xF(x)$ tends to zero as $x\to\infty$ since $\int_0^\infty y\Phi(-y)\,dy=1/4$. This proves uniqueness including truncation at $K$. Also $x_*>0$ and $F(x_*)<1/2$.

## 1. The upper bound

Set $t=1-\alpha$, $\lambda=-\log t$ and $\delta=\log g/(\lambda g)$. Use the polygon $\mathcal F$ of (F1). It has two feasible points, indexed by 0 and 1, such that as $g\to\infty$
$$
 c_0,c_1\ge1-1/g,\qquad z_0=O(1/g),\qquad z_1=1-\delta+O(1/g).
 \tag{R2}
$$
Indeed reserve $R=L+\lceil\log g/\lambda\rceil$ ticks, less than $g$ for large $g$. Within this reserve order one tick each time the position before ordering is below $R$. Otherwise order zero. For point 0 leave the remaining capacity unused. For point 1 replenish the remaining part to position $g-R$ every period. Each demand of one unit clears both parts, so the two accounts can be maintained from sales. Take a stationary law of the finite joint process on the states reachable from empty. Its aggregate frequencies satisfy (F1).

If reserve stock is zero the current arrival must be zero. Thus at placement $L$ dates earlier the reserve position was full before ordering, so at least $R-L+1$ ticks were on hand. This requires at least $R-L$ consecutive preceding zeros because arrivals are at most one tick. Hence the chance of no reading is at most $t^{R-L}\le1/g$. In stationarity the reserve's expected sale in ticks equals its mean order, at most one. Its mean stock is therefore at most $1/\alpha$ ticks, and its contribution to normalized exposure is at most $1/(g\alpha\beta)$. The remaining part contributes zero or exactly $(g-R)/g$ by flow balance. This proves (R2).

In the Gaussian experiment of [Theorem 27](FEEDBACK.md), reduce each signal to common information rate $\bar c=1-1/g$ by multiplying the standardized observation by $\sqrt{\bar c/c_i}$ and adding independent normal noise of variance $1-\bar c/c_i$. All conditional signal laws now agree at each stage for fixed $x$, regardless of the chosen point. Including the initial signal, the normalized cumulative reading at fraction $u$ on the decision grid is a unit-variance normal of mean $x\sqrt{\kappa+(1-\kappa)\bar c u}$. At zero elapsed information time take an independent standard normal. Set $b=1/(2G(x_*))$. Use point 1 if this reading exceeds $-b\delta$ and point 0 otherwise.

As the number of stages tends to infinity the error probabilities averaged over dates are Riemann integrals, uniformly for $|x|\le K$. For $0\le x\le K$ the mean probability of using point 0 at drift $x$ equals $F(x)-b\delta G(x)+o(\delta)$. The probability of using point 1 at drift $-x$ equals $F(x)+b\delta G(x)+o(\delta)$. The Taylor errors are uniform, since replacing $\bar c$ by one changes the square root by $O(1/g)$ even at $\kappa=0$. By (R2) the two losses are
$$
 \begin{aligned}
 x F(x)+\delta x[1-F(x)-bG(x)]+o(\delta),\\
 x F(x)+\delta x[bG(x)-F(x)]+o(\delta).
 \end{aligned}
$$
At $x_*$ both first-order coefficients equal $x_*/2-J(1)$. Every sequence approaching the largest loss has magnitude tending to $x_*$ by compactness and uniqueness. Continuity of the correction terms now proves the upper bound in (R1).

## 2. High exposure forces missing observations

A stationary pair $(c,z)\in\mathcal F$ has expected unused capacity $g(1-z)$ in ticks. For each integer $k\ge1$,
$$
 1-c\ \ge\ \frac{\alpha t^k}{k}
              \left(1-\frac{g(1-z)}{k}\right)^+ .
 \tag{R3}
$$
To prove this, use the stationary randomized policy given by the state-action weights. If fewer than $k$ ticks are free **after** ordering and the next $k$ demands starting with the current one are all zero, at least one of the following $k$ orders must be zero. There have been no sales to make room. By Markov's inequality applied to free capacity and independence of future demands, the expected number of zero orders among those $k$ is at least $t^k(1-g(1-z)/k)^+$. Stationarity gives the same mean zero frequency for arrivals. Every zero arrival following a demand of one gives zero stock. The arrival was determined before that preceding demand, by the positive lead. This proves (R3).

Fix $0<\epsilon<1$ and take $k=\lceil(1-\epsilon/2)\log g/\lambda\rceil$. There is a constant $b_\epsilon>0$ such that for large $g$,
$$
 1-z<(1-\epsilon)\delta
 \quad\Longrightarrow\quad
 1-c\ge h_g:= b_\epsilon g^{-1+\epsilon/2}/\log g .
 \tag{R4}
$$
Indeed the parenthesis in (R3) is then at least $\epsilon/(2-\epsilon)$ and $t^k\ge t\,g^{-1+\epsilon/2}$. In particular $\delta/h_g\to0$.

## 3. Early missed readings have a cost later

Consider an arbitrary rule in the $d$-stage experiment. Write $c(u),z(u)$ for the selected pair throughout its stage, chosen before the stage begins. Fix $x=x_*$ and use prior probabilities one half on each drift $\theta=\pm x$. Construct a full observation process
$$
 X_v=\theta v+B_v
$$
with a standard Brownian motion independent of the drift and of the rule's seed. Supply the rule with the initial increment through time $\kappa$. In each stage, give it the increment over the **first** fraction $c(u)$ of that stage's information interval of length $(1-\kappa)/d$. Divide each supplied increment by the square root of its length, using independent noise for length zero. This realizes the experiment exactly. The unused portions are concealed from the rule.

Let $D$ denote the average loss at the two drifts minus $J(1)$. At time $u$ the posterior difference in probabilities of the two signs from the full path through $v(u)$ equals $T_u=\tanh(xX_{v(u)})$. The minimum conditional error chooses its sign, and its average error is $\Phi(-x\sqrt{v(u)})$. Since $z(u)$ is available by this time, subtracting the full-information loss yields
$$
 D=x\int_0^1\mathbb E
   [T_u^+(1-z(u))+(-T_u)^+ z(u)]\,du.
 \tag{R5}
$$
Expectations in this section average over both drifts, the Brownian motion and independent randomization.

Fix $0<\tau<1$, $u_0=\lfloor d\tau\rfloor/d$. Let $Z$ be the sum of the unstandardized observed increments through $u_0$, including the initial increment, and let
$$
 H=(1-\kappa)\int_0^{u_0}(1-c(u))\,du
$$
be the concealed duration. Uniformly over rules and stages $\mathbb E Z^2\le 2(1+x^2)$ by orthogonality of the observed centered increments conditional on the drift. For every fixed $M>0$ there is $a_M>0$, depending on the fixed parameters and $\tau$, independent of $g,d$ and the rule, such that
$$
 D\ge a_M\mathbb E[H\mathbf1_{\{|Z|\le M\}}].
 \tag{R6}
$$

**Proof of (R6).** Condition on the drift, the independent seed and observations through $u_0$. The sum of the concealed increments so far has law $N(\theta H,H)$ and is independent of the entire future process of increments. To see this, each revealed length is chosen from past revealed values. Within each stage the unobserved remainder is conditionally independent of the supplied increment, and no future decision uses the remainder. Iterating the conditional laws gives the assertion.

Now let $(1+\tau)/2\le u\le1$. Reveal for the argument all increments after $u_0$ through $u$. Their total $W$ before this revelation has mean $\theta(v(u)-v(u_0))$ and variance $v(u)-v(u_0)\ge(1-\kappa)(1-\tau)/2>0$. For $|Z|\le M$ the conditional probability that $|Z+W|\le\sqrt H/2$ is at least $b_M\sqrt H$ for some $b_M>0$. This follows from a positive uniform lower bound on the normal density over the relevant compact interval.

Given these later increments, $z(u)$ is determined and the early concealed sum still has the conditional law above. For $H>0$ it exceeds $3\sqrt H/2$, or falls below $-3\sqrt H/2$, each with probability at least $\Phi(-3/2-x)>0$. On the event $|Z+W|\le\sqrt H/2$ the two tails thus give opposite full-information signs and a magnitude $|T_u|\ge\tanh(x\sqrt H)\ge\sqrt H\tanh(x)$ in either tail. The two multipliers in (R5) sum to one. The conditional expected integrand therefore has a positive constant times $H$ as a lower bound before the later revelation, on $|Z|\le M$. Integrating over this fixed interval of $u$ proves (R6). $\square$

## 4. The matching lower bound

Choose for each $g$ a stage count $d=d(g)\to\infty$ and a rule of worst-case loss at most $B_{L,g}+o(\delta)$ using (F3). By Section 1, its $D$ in (R5) is $O(\delta)$. For fixed $\tau,\epsilon,M$, (R4) and (R6) give
$$
 \mathbb E\int_0^{u_0}\mathbf1_{\{1-z(u)<(1-\epsilon)\delta\}}\,du
 \le \frac{D}{a_M(1-\kappa)h_g}
       +\frac{2(1+x^2)}{M^2}.
$$
Take $g\to\infty$, then $M\to\infty$ and $\tau\uparrow1$. The expected fraction of the whole experiment in the indicated set tends to zero. Everywhere else, $1-z(u)\ge(1-\epsilon)\delta$. The first nonnegative term of (R5) alone implies
$$
 \liminf_{g\to\infty} D/\delta
 \ge x(1-\epsilon)\int_0^1\mathbb E T_u^+\,du.
$$
By symmetry of the two normal densities,
$\mathbb E T_u^+=1/2-\Phi(-x\sqrt{v(u)})$. For example integrate half their difference over the positive half-line. Send $\epsilon\downarrow0$ and recall $x=x_*$. The right side becomes $x_*/2-J(1)$. Worst-case loss is at least the prior average, proving the other half of (R1). $\square$

## 5. A strict gap at every fixed grid

In fact for every fixed $g\ge1$, $L\ge1$ and $\kappa<1$,
$$
 B_{L,g}>J(C_{L,g}).
$$
Thus the maximum feasible observation rate alone cannot determine the value. For this claim write $C=C_{L,g}>0$ and compare with a full calendar running at rate $C$ during operation. Choose any positive $x$ maximizing $J(C)$. In (R5) replace $v(u)$ by $\kappa+(1-\kappa)Cu$, reveal the first fraction $c(u)/C$ of each stage, and subtract $J(C)$ instead of $J(1)$. The proof of (R6) applies with hidden duration
$$
 H=(1-\kappa)\int_0^{u_0}(C-c(u))\,du,
$$
since the later full increment retains variance at least $(1-\kappa)C(1-\tau)/2$.

If equality held, (F3) would give rules with $d\to\infty$ and $D\to0$. For fixed $M$ equation (R6) forces $\mathbb E[H\mathbf1_{\{|Z|\le M\}}]\to0$. The uniform second moment of $Z$ then gives $\mathbb E H\to0$ by sending $M$ to infinity. In particular, up to fraction $1/2$, the expected integral of $C-c(u)$ tends to zero. But $z(u)\ge c(u)/(g\beta)$ by (F1). The second term of (R5) on $[1/4,1/2]$ therefore has limiting lower bound
$$
 \frac{xC}{g\beta}\int_{1/4}^{1/2}
     \mathbb E(-T_u)^+\,du>0.
$$
Indeed the full reading is nondegenerate there and $0\le(-T_u)^+\le1$. This contradicts $D\to0$. $\square$
