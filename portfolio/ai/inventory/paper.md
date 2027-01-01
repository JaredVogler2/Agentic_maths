# When constant ordering beats every projection target in lost-sales inventory

## Abstract

Can projected inventory match constant orders in a lost-sales system? We compare the two optimized one-parameter policies and the value of full adaptation. For demand on $1,2,6$ and lead one, the best target is $5/2$. It costs $2.0715\%$ more than the best constant order of two. A second fixed three-point law gives strict separation at every positive lead $L$. The projection penalty has order $\gamma^L L^{-3/2}$ with $\gamma\approx0.0536263$, while full adaptation saves less than $10^{-75L}$ on this instance. We identify the exponential base of the adaptive gain at a strict interior order kink and give a separate rate for bounded densities bounded away from zero near an interior optimum. For mean-one exponential demand and penalty-to-holding ratio $3/2$, the gain has order $(e/4)^L L^{-3}$. Here an optimized projection also gains on this scale. Every fixed projection target loses at every positive lead for a mixture of two exponentials with integer holding and penalty costs. A matched target wins at all such leads for a family of sums. In a lead-one example of Yuan, Guan and Jiang, optimizing both policies gives a projection saving of $17.8543\%$. On the same demand law the cheaper optimized policy switches twice as the penalty varies on a specified interval, at both leads one and two. With a two-period lead, a particular four-observation empirical law favors constant ordering, but adding any nonnegative fifth observation favors projection after refitting. Twelve of 7,422 eligible warehouse sales histories have the specified shape. We separately bound the effect of demand error on optimized and deployed policies.

## The comparison and its scope

A constant-order policy (COP) ignores the state and orders the same amount each period. A projected inventory-level policy (PIL) uses the outstanding orders and current inventory to keep expected inventory upon order arrival at one fixed target. Both have one parameter. A common motivation for the projection is that it can adapt when the pipeline is unusually high or low.

Van Jaarsveld and Arts [1] show that the best projection policy outperforms constant ordering under exponential demand. Their numerical study also finds strong performance on other distributions. Their discussion of policy improvement explains the special role of a quadratic bias for exponential demand. The finite-lead comparison outside that regime is the question here. None of the examples below contradict their exponential-demand result.

Goldberg et al. [2] and Xin and Goldberg [3] establish long-lead guarantees for constant ordering. Moradi, Arts and Drent [4] give a uniform asymptotic comparison for projections. Their numerical illustration reports a small reversal against COP for a particular choice of the projection target. Yuan, Guan and Jiang [5, Theorems 1 and 2] prove exponential bounds for squared order deviations and the absolute cost difference between matched policies under a finite positive mean. They impose a finite second moment in Corollary 1 for comparison with the adaptive optimum. Section 6 reports both signs in simulations of matched policies. We revisit their three-point example in Theorem 13.

Our proposed distinction is a strict bound against **every real target**, with both policy classes optimized exactly in one case. Theorem 3 permits the inputs to vary with lead time. Theorem 4 fixes both the costs and the demand law once for every positive lead. The different quantifiers matter for comparison with asymptotic results.

Theorems 5 and 6 compare constant ordering with the unrestricted adaptive optimum. Xin and Goldberg [3, Section 4, p. 1561] ask whether the exponential base of their general bound is tight under mild assumptions. They already describe an exception with an optimal order of zero. Our examples have strictly positive demand, a unique positive best constant order and a strict gain from adaptation at every lead. We find an exponential base strictly smaller than theirs under an explicit condition on the one-sided marginal costs. Theorem 6 gives a two-sided estimate at a moving inventory threshold even for periodic increments. A [general-demand supplement](GENERAL.md) gives the exponential base under weaker distributional assumptions, including a nonlattice example with unbounded demand. A [bounded-demand supplement](BOUNDED.md) shows how the ability to end an excursion just above zero changes the order of the gain. The discussion in [3] leaves the precise regularity assumptions open. A [continuous-demand supplement](SMOOTH.md) gives a different comparison under density assumptions and a positive interior order. For this class Theorem 7 gives a strictly smaller base than [3] and a feasible policy that realizes the resulting order of improvement.

## Model

Let $L\ge1$ be an integer. Throughout the main paper the demands $D_t$ are nonnegative, bounded and independent and identically distributed over periods. The supplements and statements referring to them below allow unbounded demand under their indicated conditions. An order $q_t$ arrives at the start of period $t$. Before seeing demand, the controller knows inventory $J_t$ carried in and arrivals $q_t,\ldots,q_{t+L-1}$, and specifies $q_{t+L}\ge0$. Write
$$
W_t=J_t+q_t,\qquad J_{t+1}=(W_t-D_t)^+,\qquad
S_t=\min(W_t,D_t).
$$
Unmet demand is lost. The objective $C$ is the limsup of expected cumulative cost divided by elapsed periods, with cost $hJ_{t+1}+p(D_t-W_t)^+$, $h,p>0$. Start empty with $q_0,\ldots,q_{L-1}=0$. Both targets and orders can be real-valued.

Let $\mathcal F_t$ denote the history before demand $D_t$. For PIL with fixed target $U\ge0$ use
$$
q_{t+L}=(U-\mathbb E[J_{t+L}\mid\mathcal F_t])^+ . \tag{1}
$$
From the empty start the positive part never changes the answer, as in [1, Lemma 1]. Here is the pathwise comparison. Suppose the untruncated order at $t$ was feasible. For the next forecast, $J_{t+1}\le J_t+q_t$. Apply the same string of $L$ demands to both forecasts. In the later one, each of $q_{t+1},\ldots,q_{t+L}$ is available one demand earlier, counting $q_{t+L}$ in the old forecast after its last demand. Moving an arrival earlier cannot increase ending inventory since $(x+q-d)^+\le(x-d)^++q$ for $q\ge0$. Thus the next forecast is at most the old forecast plus $q_{t+L}$, whose expectation totals $U$. The first order is feasible, proving the induction. In particular $\mathbb E W_t=U$ for $t\ge L$. For a fixed target all stocks are bounded, since the position
$$
P_t=J_t+\sum_{i=t}^{t+L-1}q_i
$$
satisfies $J_{t+L}\ge P_t-\sum_{i=t}^{t+L-1}D_i$ and hence $P_t\le U+L\mathbb E D_t$.

## An exact one-period result

**Theorem 1.** Set $L=1$, $h=31$, $p=61$ and let $D=1+X$ with
$$
\Pr(X=0)=1/6,\qquad \Pr(X=1)=1/2,\qquad \Pr(X=5)=1/3 .
$$
The unique best fixed projection target is $5/2$ at cost $266/3$. The unique best constant order is two at cost
$$
31\frac{\rho}{1-\rho}+\frac{427}{6},
\quad \rho+\rho^2+\rho^3+\rho^4=\frac12,\quad 0<\rho<1 .
$$
Thus the projection cost exceeds the constant-order cost by more than $2\%$ of the latter.

The mechanism is a sequence of light demands followed by a large demand. An order based on a high forecast can be particularly small just when the large demand clears inventory. Constant ordering maintains a floor on the stock available one period later. Comparing only mean stock misses this difference.

### A certificate that covers all targets

Shift stock and target by one, writing $v=W_t-1$, $u=U-1$. A negative $v$ is allowed. Define
$$
g(v)=\mathbb E(v-X)^+,\qquad T_x(v,u)=u+(v-x)^+-g(v).
$$
Equation (1) gives $v'=T_X(v,u)$ with $\mathbb E[v'\mid v]=u$. Let $C_0(v)$ denote the expected one-period cost given $v$. Introduce
$$
d(v)=(1-v)^+,\qquad n(v)=(-v)^+,\qquad z(v)=(v-5)^+ .
$$
Using $g(v)=\frac23v-\frac12+\frac12d(v)+\frac16 n(v)+\frac13z(v)$ gives
$$
C_0(v)=\frac{517}{6}+\frac v3+46d(v)+\frac{46}{3}n(v)+\frac{92}{3}z(v).
$$

Attach a marker $i\in\{0,1\}$ that records whether the last demand other than the middle value was low. The next marker $i'$ is $1,i,0$ for $X=0,1,5$ respectively. Start this marker independently at the first arrival with probability $1/3$ of one. It then has mean $1/3$ in every period. It has no effect on ordering.

Use the potential
$$
\Phi(v,i)=45d(v)+12i(v-u).
$$
For fixed $v,i,u$ put
$$
R=\mathbb E d(T_X)-\tfrac13 i(1-T_5)\ge0 .
$$
The inequality amounts to retaining a lower bound on a single outcome. Direct substitution gives the following identity.
$$
\begin{aligned}
C_0(v)+\mathbb E\Phi(v',i')-\Phi(v,i)
&=\frac{266}{3}+(v-u)+9(i-\tfrac13)(\tfrac12-u/3)\\
&\quad +(17+\tfrac32 i)n(v)+\tfrac{21}{2}i\,d(v)\\
&\quad +(30-12i)z(v)+45R .
\end{aligned}\tag{2}
$$
For example, the linear part of the new potential has expectation $12\{(T_0-u)/6+i(T_1-u)/2\}$. The other part is $45R+15i(1-T_5)$. Expanding these two expressions with the formula for $g$ proves (2). The average of $v-u$ vanishes, as does the average of the centered marker term. The potential is bounded for each fixed target. Summing and telescoping gives $C\ge266/3$ for **all** $U\ge0$.

At $u=3/2$, the two intervals
$$
0\le v\le 3/2\quad(i=0),\qquad
3/2\le v\le3\quad(i=1)
$$
are invariant with the marker transitions. For $0\le v\le1$ the three maps are $u+5v/6,u-v/6,u-v/6$. For $1\le v\le3$ they are $2+v/3,1+v/3,2-2v/3$. Thus $d(v')$ can be positive only on a high demand starting with marker one, and there $T_5\le1$. Every nonnegative term on the last two lines of (2) vanishes. The first positive arrival gives $v=u$ and either marker is valid. This proves attainment.

### Uniqueness

For any fixed $u$, $T_0$ is a contraction in $v$ with Lipschitz constant $5/6$. Repeating the low demand therefore brings any reachable state uniformly close to its unique fixed point $v_\infty$ with marker one. If equality holds in the average bound, every nonnegative term in (2) must vanish at this point and after any fixed finite string of further demands. Indeed a positive continuous residual at such a state remains positive in a neighborhood. A sufficiently long run of low demands followed by that string has a fixed positive probability before each sufficiently late observation. This gives strictly positive average residual, a contradiction.

At the fixed point $1\le v_\infty\le5$ follows from the $i\,d$ and $z$ terms. Now $u=2v_\infty/3-1/2$, so a high demand sends this state to zero with marker zero. From zero either a low or a middle demand gives state $u$, with different markers. The two cases require $1\le u\le5$ and $R=0$ with either marker. Subtracting the two formulas for $R$ gives $T_5(u,u)=1$. As $T_5(u,u)=1/2+u/3$, we obtain $u=3/2$.

### The best constant order

For constant order $r$ and i.i.d. demands, inventory after $m$ active arrivals from empty has the law of the maximum of the first $m$ partial sums of $r-D_j$, including the empty sum. This follows by unrolling the recursion and reversing the demand string. Thus expected ending stock converges monotonically to
$$
H(r)=\mathbb E\sup_{n\ge0}\left(nr-\sum_{j=1}^n D_j\right).
$$
If this is infinite, average holding cost diverges. Otherwise the inventory balance gives average cost $hH(r)+p(\mathbb E D-r)$.

At $r=2$ the walk has increments $1,0,-4$ with probabilities $1/6,1/2,1/3$. It drifts down and can cross upward only one level at a time. Let $\tau$ be first passage to one, with defective generating function $F(s)=\mathbb E[s^\tau\mathbf{1}_{\{\tau<\infty\}}]$. Conditioning on the first step and using the independent successive upward passages after a downward step gives
$$
F(s)=s\left(\tfrac16+\tfrac12 F(s)+\tfrac13 F(s)^5\right).
$$
The hitting probability $\rho=F(1)$ is below one, since otherwise all levels would be reached almost surely, contradicting the negative drift. Factoring the equation at one gives the root in Theorem 1. The probability of reaching level $m$ equals $\rho^m$, so $H(2)=\rho/(1-\rho)$.

We verify optimality over all real orders without presuming an integer optimum. Let $T$ be the first time of the walk's ultimate maximum, including time zero. The expected duration of the successive successful passages is
$$
\mathbb E T=\sum_{j\ge1}\rho^{j-1}F'(1)
=\frac{\rho}{(1-\rho)(1/2-5\rho^4/3)} .
$$
Indeed the $j$th passage can begin if the first $j-1$ succeeded and contributes its duration only if it succeeds. Differentiation from below is justified by the power series and the strictly positive limiting denominator. Direct substitution in the root equation brackets $1/3<\rho<38/113$, giving $1<\mathbb E T<61/31$.

Let $Z$ count the consecutive zero increments immediately after first reaching the ultimate maximum. Conditional on reaching a given level and never rising above it, the probability of at least $j$ immediate zeros is $(1/2)^j$. This follows by applying independence at the first hit of the specified level and canceling the probability $1-\rho$ of no further rise. Summing over possible ultimate levels gives $\mathbb E Z=1$. Both $T$ and $T+Z$ attain the maximum at order two. Evaluating the supremum for order $r$ at either of these same random times yields
$$
H(r)\ge H(2)+(r-2)\mathbb E T,\qquad
H(r)\ge H(2)+(r-2)\mathbb E(T+Z).
$$
Use the first inequality for $r<2$ and the second for $r>2$. Since $\mathbb E T<61/31<\mathbb E(T+Z)$, both alternatives cost strictly more. Finally the upper bracket for $\rho$ bounds the cost at two by $13031/150$, giving the claimed strict gap. Numerical root isolation gives $\rho\approx0.33619669316$ and a relative gap of approximately $2.07146\%$.

## A family behind the example

The certificate extends beyond the worked instance. Let $X$ take values $0,1,M$ with positive probabilities $a,b,c$ summing to one. Keep $D=1+X$. Put
$$
u_*=\frac{1-b}{c},\qquad V_*=\frac{u_*+b}{1-c},
\qquad B=1-bc+abc(1-c),\qquad \theta=\frac{abc^3}{B}.
$$
Choose $M\ge V_*$ and normalize $h=c+\theta$, $p=1-h$. Both costs are positive. Indeed, $abc^3<(1-c)(1-bc)$ follows from $a<1-c$ and $bc^3<1-bc$ since $bc^3+bc\le2bc\le1/2$.

**Proposition 2.** The unique optimal PIL target is $1+u_*$. Its cost is
$$
p(b+cM)-b+\frac{abc(1-bc)}{B}. \tag{3}
$$
For every such probability triple, sufficiently large integer $M$ gives strict improvement by the constant order two.

**Proof.** In the shifted recursion use $z(v)=(v-M)^+$, so
$$
g(v)=(1-c)v-b+b d(v)+a n(v)+c z(v).
$$
The marker update uses $M$ in place of five. Give it initial mean $r_0=a/(1-b)$. Put
$$
K=\frac{b(1-bc)}B,\qquad \ell=\frac{c(1-c)}{1-bc},\qquad
\Phi=K[d(v)+\ell i(v-u)].
$$
Define $R=\mathbb E d(T_X)-ci(1-T_M)$, $A=\theta+K\ell ac$ and $Q=K(c-\ell b)(1-b-cu)$. Subtract (3) and $A(v-u)+Q(i-r_0)$ from $C_0(v)+\mathbb E\Phi'-\Phi$. Expanding as for (2) gives
$$
\begin{aligned}
& KR+\{a+K[\ell a(1-a)+a(c-\ell b)i]\}n(v)\\
&\quad +K[cb+\ell b(1-b)]i\,d(v)\\
&\quad +\{c-K[\ell ac+c(1-c+\ell b)i]\}z(v).
\end{aligned}
$$
Here $R\ge0$, $c-\ell b>0$, and the smallest coefficient of $z$ is $c(1-b)/B$. Thus (3) is a lower bound.

At $u=u_*$ the intervals $[0,u_*]$ and $[u_*,V_*]$ again correspond to markers zero and one. For $0\le v\le1$ the maps are $u_*+(1-a)v,u_*-av,u_*-av$, with $u_*-a>1$. For $1\le v\le V_*$ they are
$$
u_*+b+cv,\quad u_*+c(v-u_*),\quad
u_*+b-(1-c)v .
$$
These verify invariance and zero residual. The uniqueness argument above applies with contraction factor $1-a$ for $T_0$, and the final equation becomes $b+cu=1$.

For constant order two, ending inventory is the maximum of a walk with increments $1,0,1-M$. For integer $M$ sufficiently large the drift is negative. By the same passage argument the tail is geometric with parameter $\rho_M$ determined by $a=c\sum_{j=1}^{M-1}\rho_M^j$. This root decreases to $a/(a+c)<1$ by monotone convergence of the geometric sum, or by testing any fixed number between that limit and one. Write $\zeta=\rho_M^M/(1-\rho_M)$ for expected overflow $\mathbb E(v-M)^+$ under the limiting law, where $v$ is one plus ending inventory from the previous period. Inventory balance gives $\mathbb E v=u_*+\zeta$. Constant-order cost is then $p(b+cM)-b+\theta u_*+h\zeta$. Subtracting this from (3) yields $\theta(1-c)/c^2-h\zeta$, which is eventually positive. This proves the claim.

### Perturbing the atoms

In Theorem 1 replace $D$ by $1+X+Y$ with $0\le Y\le\varepsilon$, drawing i.i.d. pairs $(X,Y)$. The perturbation may depend on $X$. Use the same marker from the underlying labels. At fixed $v$ the holding term $(v-X-Y)^+$ changes by a number in $[-\varepsilon,0]$. The PIL map subtracts its own expectation, so the next shifted stock changes by at most $\varepsilon$ for each outcome. The potential in (2) is 45-Lipschitz for either marker, and expected immediate cost can drop by at most $31\varepsilon$. Thus every target costs at least $266/3-76\varepsilon$ by the same telescoping argument. Constant order two has weakly smaller inventory under the increased demand. Its average lost-sales cost increases by at most $61\varepsilon$ by inventory balance. At $\varepsilon=1/200$ the strict gap remains above $1.25\%$ even relative to the perturbed comparator. Uniform noise on $[0,1/200]$ gives a bounded absolutely continuous example. The perturbation bound concerns separation, leaving the new optimal targets unspecified.

## A continuous family indexed by lead time

**Theorem 3.** For every positive integer $L$, there are bounded i.i.d. demand laws and positive costs with $h+p=1$ for which every target costs at least $2^{-19}/L^2$ more per period than constant order one. The laws may be taken absolutely continuous and strictly positive almost surely.

**Construction.** For this section set $D=X+Y$ without the earlier unit shift. Choose
$$
\begin{aligned}
& b=c=\frac1{4L},\quad a=1-b-c,\quad
 M=8L(24+2\lceil\log_2 L\rceil),\\
& (\Pr(X=0),\Pr(X=1),\Pr(X=M))=(a,b,c),\quad
 0\le Y\le\varepsilon=2^{-23}/L^2,\\
& \theta=2^{-18}/L^3,\quad h=c+\theta,\quad p=1-h .
\end{aligned}
$$
Draw independent pairs across periods. For continuous demand one can use independent uniform $Y$ on $[\varepsilon/2,\varepsilon]$. The constants prioritize a transparent bound.

### A necessary cost for any target

For demand $X$ alone, expected cost at availability $w\ge0$ is exactly
$$
B_0+\theta w+b(1-w)^++c(w-M)^+,\qquad B_0=p\mathbb E X-b .
$$
Using $X+Y$ lowers it by at most $h\varepsilon$. For $U>5L$ the mean-availability term alone contributes at least $5L\theta$ above $B_0-h\varepsilon$ after initialization. Suppose $U\le5L$.

Conditional on no high demand in the next $L$ periods, expected cumulative demand is at most $L[b/(1-c)+\varepsilon]$. On this event $J_{t+L}$ is at least $P_t$ minus cumulative demand. On the complementary event it is nonnegative. Hence
$$
P_t\le \frac{U}{(1-c)^L}+L\{b/(1-c)+\varepsilon\}
\le(7+\varepsilon)L<M ,
$$
where $(1-c)^L\ge1-Lc=3/4$. In particular a demand with label $M$ clears the stock.

Fix any starting history. Follow a hypothetical block of $K=8L$ low labels, drawing the perturbations from their conditional low-label law. Sales on this path are at most $\varepsilon$ per period. Conservation of stock implies
$$
\sum_{i=1}^K q_{t+i}\le
P_{t+K}+\sum_{j=t}^{t+K-1} S_j\le(7+9\varepsilon)L.
$$
Indeed the left side is a subset of the opening position plus the new orders placed over the block. Thus $\sum_{i=1}^K(1-q_{t+i})^+\ge(1-9\varepsilon)L$.

For each $i$ consider the actual event that the first $i-1$ labels are low and label $i$ is high. Because $L\ge1$, the order arriving just after the high demand was already specified before that demand. Its conditional law equals the corresponding order on the hypothetical low path. The high demand clears the stock, so $W_{t+i}=q_{t+i}$ on that event. We obtain
$$
\begin{aligned}
\frac bK\sum_{i=1}^K\mathbb E(1-W_{t+i})^+
&\ge \frac{bc a^K}{8}(1-9\varepsilon)\\
&\ge \frac{1-9\varepsilon}{2^{15}L^2}\ge5L\theta .
\end{aligned}
$$
Here $a^K\ge2^{-8}$ since $a^L\ge1-L(1-a)=1/2$. The bound is uniform in the starting history. Concatenating blocks gives a PIL lower bound $B_0+5L\theta-h\varepsilon$ for all targets.

### Constant order comparison

For demand $X$ and order one the ending inventory walk is again $1,0,1-M$. Put $r=1-1/(8L)$. Then $r^{8L}<1/2$, whence $r^M\le2^{-24}/L^2$. In particular
$$
c\sum_{j=1}^{M-1}r^j
=(2-1/(4L))(1-r^{M-1})>a .
$$
Thus the geometric root $\rho_M$ is smaller than $r$. The expected overflow in availability is at most $r^M/(1-r)\le2^{-21}/L$. The limiting mean availability equals $(1-b)/c$ plus expected overflow by inventory balance. The constant order therefore costs at most
$$
B_0+\theta(4L-1)+h\,2^{-21}/L+p\varepsilon
$$
under $X+Y$, where the last term again follows by monotonicity of inventory and conservation of flow. Subtracting from the PIL bound and using $h\le1/(2L)$ leaves at least
$$
(2^{-18}-2^{-22}-2^{-23})/L^2>2^{-19}/L^2 .
$$
This proves Theorem 3. The vanishing separation and the dependence of the inputs on $L$ are essential to interpreting this statement.

## A fixed distribution with matching bounds for every lead time

**Theorem 4.** Fix $h=25$, $p=1$ and
$$
\Pr(D=1)=\Pr(D=2)=1/40,\qquad \Pr(D=66)=19/20.
$$
Let $m_L(b)$ be the expected ending inventory after $L$ constant arrivals of two starting with inventory $b$. Write $H=H(2)$ for stationary mean inventory at order two and set
$$
\mathcal D_L=H-m_L(0),\qquad U_L=2+m_L(0).
$$
The unique best constant order is two. For every integer $L\ge1$,
$$
\frac{20^{-L}}{200}\ \le\ \frac{\mathcal D_L}{5}
\ \le\ \inf_{U\ge0} C_{\mathrm{PIL}}(U,L)-C_{\mathrm{COP}}(2,L)
\ \le\ C_{\mathrm{PIL}}(U_L,L)-C_{\mathrm{COP}}(2,L)
\ \le\ \mathcal D_L . \tag{4}
$$
The same instance thus gives strict separation at all positive leads, with upper and lower bounds of the same order. The scale of the gap is the difference between stationary and finite-horizon mean inventory under constant ordering.

### A discrepancy for every fixed target

Extend the independent demands to negative times and include that past in the pre-demand history $\mathcal F_t$. Let $X_t=2-D_t$, $a=1/40$, $\beta=\Pr(X_t\ge0)=1/20$. The constant system in stationarity has inventory
$$
B_t=\max_{n\ge0}\sum_{s=t-n}^{t-1} X_s,\qquad
B_{t+1}=(B_t+X_t)^+,\qquad \mathbb E B_t=H .
$$
The maximum is finite by negative drift. Since $\mathbb E 37^{X_t}<1$, stopping the exponential supermartingale at first passage or a bounded time and taking the increasing limit gives $\Pr(B_t\ge r)\le37^{-r}$ for positive integers $r$. In particular $a\le H\le1/36$, with the lower bound from $X_{t-1}=1$. Coupling makes $m_L$ nondecreasing. The difference between two initial stocks persists unchanged if all $L$ increments are nonnegative. Consequently
$$
\mathcal D_L=\mathbb E[m_L(B_{t-L})-m_L(0)]\ge H\beta^L\ge a\beta^L.
$$

For $t\ge L$ the conditional means of $W_t$ under projection and $2+B_t$ under constant ordering, given $\mathcal F_{t-L}$, are respectively $U$ and $2+m_L(B_{t-L})$. The latter has minimum $U_L$, attained with probability at least $36/37$. Its minimum is therefore a median and minimizes expected absolute deviation over constant centers. Conditional Jensen gives
$$
\mathbb E|W_t-2-B_t|
\ge\mathbb E|U-2-m_L(B_{t-L})|
\ge\mathbb E[2+m_L(B_{t-L})-U_L]=\mathcal D_L. \tag{5}
$$

### Accounting for lower orders when carryover is large

Compare the policies on the same demand path. Write
$$
\Delta=q_t-2,\qquad A=J_t-B_t,\qquad M=A^-,\qquad P=A^+,
$$
where $x^-=\max(0,-x)$. Suppress current subscripts and use primes for next-period stocks. For integer $b\ge0$ set $u(b)=(1+b)/37$. We claim
$$
\mathbb E[\mathbf{1}_{\{B'>0\}}(1+u(B'))\mid \mathcal F_t]\le u(B). \tag{6}
$$
For $B=0$ multiplying both sides by $40\cdot37$ gives $39\le40$. For $1\le B\le64$ the same check is $77+2B\le40+40B$. At $B=64$ a high demand still clears the inventory. At $B\ge65$ every outcome leaves positive inventory, and (6) follows from $\mathbb E D-2>37$.

Pathwise,
$$
M'\le \mathbf{1}_{\{B'>0\}}(M+\Delta^-),\qquad
A'\ge \mathbf{1}_{\{X_t\ge0\}}\Delta^+-\mathbf{1}_{\{B'>0\}}(M+\Delta^-).
$$
Indeed if $B'>0$ then $A'\ge A+\Delta$. If $B'=0$ and $X_t\ge0$ then $B=X_t=0$, so $A'\ge\Delta^+$. This also checks the equality case $D_t=2$ at the reflecting boundary.

Multiplying the first inequality by $1+u(B')$, or subtracting $u(B')M'$ from the second, and applying (6), gives
$$
\begin{aligned}
\mathbb E[M'+u(B')M'\mid\mathcal F_t]&\le u(B)(M+\Delta^-),\\
\mathbb E[A'-u(B')M'\mid\mathcal F_t]&\ge\beta\Delta^+-u(B)(M+\Delta^-).
\end{aligned}
$$
Take expected time averages along any converging subsequence, extracting further subsequences as needed. Denote these limits by bars and write $R_\pm=\overline{\Delta^\pm}$, $R=R_++R_-$. All required moments are bounded by the stock bound after (1) and the geometric tail of $B$. The terms $u(B)M$ telescope, leaving
$$
\overline M\le\overline{u(B)\Delta^-},\qquad
\overline A\ge \beta R_+-\overline{u(B)\Delta^-}. \tag{7}
$$
This calculation also proves uniqueness for constant orders. At any constant rate $r$ of finite cost, expected inventory converges as in Theorem 1. The lower bound on $\overline A$ still holds, since $M\le B$ and the initial $L$ inactive periods wash out. As $\mathbb E u(B)\le1/36$, inventory balance gives
$$
C_{\mathrm{COP}}(r,L)-C_{\mathrm{COP}}(2,L)\ge
(25\beta-1)(r-2)^++(1-25/36)(2-r)^+\ge |r-2|/4 .
$$

For projection policies the order may depend on old inventory. For $t\ge L$ and $b=B_{t-L}$ we have
$$
\mathbb E[B_t\mid\mathcal F_{t-L}]=m_L(b)
\le m_L(0)+ b\,g^L z^b,\qquad z=11/10,\quad g=3/50 .
$$
Indeed the two coupled stocks differ by at most $b$, and a positive difference requires $b+\sum_{s=t-L}^{t-1}X_s>0$ by the suffix representation. The conditional probability is bounded using $\mathbb E z^{X_t}<g$. Only the last $L$ demands have been taken independent of the history deciding $q_t$.

If $b\le2L$ then $m_L(b)\le1/8$. For $L=1$ this follows from $m_1(b)=a+\beta b$ on this range. For $L\ge2$ use $m_L(0)\le1/36$ and $2L(g z^2)^L\le4(gz^2)^2$. Thus for all $b$,
$$
m_L(b)\le 1/8+b g^L z^b \mathbf{1}_{\{b>2L\}} .
$$
Now $\Delta_t^-$ is $\mathcal F_{t-L}$-measurable and at most two. With $s=3/100>z/37$, the geometric tail yields
$$
\overline{u(B)\Delta^-}\le K R_-+\eta_L,\qquad
K=\frac{9}{296},\quad
\eta_L=\frac{2g^L}{37}\sum_{b\ge2L+1} b s^b<10^{-5}\beta^L\le\frac{\mathcal D_L}{2500}. \tag{8}
$$
For the strict inequality use $\sum_{b\ge n}bs^b\le n s^n/(1-s)^2$ at $n=2L+1$. After division by $\beta^L$ this upper bound is largest at $L=1$, as the ratio is at most $(5/3)gs^2/\beta<1$. No independence of the order and the old stock has been used.

### Lower and upper costs

Let $25G$ be the limiting cost difference on the chosen subsequence. Inventory balance, (7) and (8) give
$$
G=\overline A-(R_+-R_-)/25
\ge (\beta-1/25)R_++(1/25-K)R_- -\eta_L\ge R/105-\eta_L .
$$
From (5), the triangle inequality and $|A|=A+2M$,
$$
\mathcal D_L\le R+\overline A+2\overline M
\le G+\tfrac{26}{25}R+2\eta_L\le111G+112\eta_L .
$$
Here $2K\le2/25$, $26\cdot105/25<110$ and $G+\eta_L\ge0$. Thus $25G\ge 25(1-112/2500)\mathcal D_L/111>\mathcal D_L/5$.

For the upper bound choose $U=U_L\le 2+1/36$. For $t\ge L$,
$$
\Delta_t=U_L-2-m_L(B_{t-L})-\mathbb E[A_t\mid\mathcal F_{t-L}],
\qquad \Delta_t^+\le\mathbb E[M_t\mid\mathcal F_{t-L}] .
$$
In particular $R_+\le\overline M$. To bound the persistence of excess inventory use $v(x)=(x+66-\mathbb E D)/(\mathbb E D-U_L)$. As $q_t\le U_L$ and $D_t\le66$,
$$
P'\le\mathbf{1}_{\{J'>0\}}(P+\Delta^+),\qquad
\mathbf{1}_{\{J'>0\}}(1+v(J'))\le
\frac{J+66-D_t}{\mathbb E D-U_L} .
$$
The rightmost expression has conditional expectation $v(J)$ given $\mathcal F_t$. Multiplying the first inequality by $1+v(J')$ and telescoping as in (7) gives $\overline P\le\overline{v(J)\Delta^+}$. On $\Delta_t^+>0$, the conditional mean of $J_t$ given $\mathcal F_{t-L}$ is $U_L-q_t\le1/36$. Therefore
$$
\overline P\le
\frac{1/36+66-\mathbb E D}{\mathbb E D-2-1/36}R_+
\le 0.054 R_+ ,
$$
where $\mathbb E D=2511/40$. Thus $\overline A=\overline P-\overline M\le0$. As mean availability differs from $2+H$ by $-\mathcal D_L$, we have $\overline A+R_+-R_-=-\mathcal D_L$. It follows that $25G=26\overline A+\mathcal D_L\le \mathcal D_L$. All bounds apply along every limiting subsequence. This proves (4) without any stationarity assumption on the projection policy.

### The rate on the fixed instance

The comparison identifies the asymptotic **order** of the optimized cost difference. Its leading constant remains open. Put
$$
\zeta=2432^{1/65},\qquad
\gamma=\frac{1+(65/64)\zeta}{40},\qquad
\sigma^2=\frac{65\zeta}{40\gamma}.
$$
Here $\gamma$ is about $0.0536263$. Then
$$
\mathcal D_L\sim
\frac{\zeta}{(\zeta-1)^2\sqrt{2\pi\sigma^2}(1-\gamma)}
\,\frac{\gamma^{L+1}}{(L+1)^{3/2}} .
$$
Thus the difference between the two infimum costs has order $\gamma^L L^{-3/2}$.

The formula for $\mathcal D_L$ is a queue relaxation result of Janssen and van Leeuwaarden [6, Theorem 2.3, equation (25)]. Their service time is $66-D$ here, the deterministic interarrival time is 64, and the relevant remainder is their $R_1(L+1)$. We include a direct check in this notation. The step from queue relaxation to a signed comparison of the two optimized policies is (4).

Write $S_n$ for the sum of $n$ independent increments distributed as $X_t$. The expectation form of Spitzer's identity, used in [3, Lemma 3] with attribution there to Kingman [7], gives
$$
\mathcal D_L=\sum_{n>L}\frac{\mathbb E S_n^+}{n}.
$$
Indeed, the expected increase in the running maximum on step $n$ equals $\mathbb E S_n^+/n$. To see this for a fixed string of $n$ increments, sum the last record increments over all $n$ cyclic rotations. With total $s\le0$ each is zero. With $s>0$, repeat the string in both directions and track the running maximum over the entire past. Its maximizing point prior to each step can be taken among the preceding $n$ points, since translating an older one by $n$ raises it by $s$. The increases over one period are exactly the record increments of the rotations. Their sum is $s$. Averaging over i.i.d. increments gives the identity. The forward maximum through $L$ steps has the law of inventory after $L$ arrivals from empty by reversal.

Tilt the increment law to $\Pr_*(X=x)=\zeta^x\Pr(X=x)/\gamma$. Since $\zeta^{65}=64\cdot38$, it is centered with variance $\sigma^2$. It has support $-64,0,1$. For each fixed integer $j$,
$$
\sqrt n\,\Pr_*(S_n=j)\longrightarrow (2\pi\sigma^2)^{-1/2},
\qquad
\sup_{n\ge1,\,j\in\mathbb Z}\sqrt n\,\Pr_*(S_n=j)<\infty .
$$
These lattice estimates follow directly by Fourier inversion. The characteristic function has modulus strictly below one away from zero in $[-\pi,\pi]$ because the support contains zero and one. Near zero it equals $1-\sigma^2 t^2/2+O(|t|^3)$ and its modulus is at most $e^{-c t^2}$ for some $c>0$. Rescale the integral by $\sqrt n$ and use the Gaussian majorant, uniformly in the modulus-one factor from $j$. For fixed $j$ that factor tends to one.

Finally
$$
\mathbb E S_n^+
=\gamma^n\sum_{j\ge1}j \zeta^{-j}\Pr_*(S_n=j).
$$
Dominated convergence gives the factor $\sum_{j\ge1}j \zeta^{-j}=\zeta/(\zeta-1)^2$. Summing the resulting tail with the geometric majorant $\gamma^k$ from $n=L+1+k$ proves the formula. The slower decay than $20^{-L}$ arises because a sufficiently long favorable run can outweigh a high demand. Through $n=65$ a single high demand precludes a positive sum and $\mathbb E S_n^+/n=a\beta^{n-1}$. The first extra contribution occurs at $n=66$.

## The value of adaptive ordering

We retain the same initialization and decision timing. Use natural logarithms throughout the adaptive analysis. Reset the notation for the walk and its variance. Order sizes may be arbitrary nonnegative reals. Write $\mathrm{OPT}(L)$ for the infimum of limsup expected average cost over all causal orders committed $L$ periods in advance. The lower bound below uses only actual carry-in inventory and the controller’s previous orders. No observation of rejected demand is needed.

### Theorem 5. The adaptive gap at a rare inventory threshold

Fix an order $r\ge1$ such that $X=r-D$ is bounded and integer valued, $\max X=1$, $\Pr(X=1)>0$ and $\mathbb E X=-c<0$. Set $m=-\min X$, $\sigma^2=\operatorname{Var} X$, $\beta=\Pr(X\ge0)$. Let $B_{j+1}^b=(B_j^b+X_j)^+$, $B_0^b=b$, and let $B$ have the stationary law of this chain. Let $\rho$ be the chance of ever reaching one from zero for the unreflected walk. Then $0<\rho<1$ and $\Pr(B\ge b)=\rho^b$ for integer $b\ge0$, by the upward passage argument for Theorem 1.

Define
$$
u(b)=\mathbb E\sum_{j\ge1}\mathbf{1}_{\{B_1^b>0,\ldots,B_j^b>0\}},
\quad
\bar u=\mathbb E u(B),
\quad f_L(b)=\mathbb E u(B_L^b).
$$
Assume
$$
\bar u<p/h<\beta . \tag{A}
$$
The unique best constant order is $r$. It is strictly suboptimal at every positive lead. With $b_L=\min\{b\in\mathbb Z_{\ge0}: f_L(b)>p/h\}$, $A=c(p/h-\bar u)$ and $s_L=\sqrt{\log L/L}$, as $L\to\infty$,
$$
C_{\mathrm{COP}}(r,L)-\mathrm{OPT}(L)=\Theta(\rho^{b_L}s_L), \tag{B}
$$
$$
b_L=cL-\sigma\sqrt{L\left[\log L-2\log\log L+\log\frac{\sigma^2}{2\pi A^2}+o(1)\right]}. \tag{C}
$$
In particular the $L$th root of the gap tends to $\rho^c$. The threshold in (B) uses the exact definition. Substituting (C) into (B) inside $\Theta$ would lose control of the multiplicative factor.

For the fixed law in Theorem 4, $r=2$, $m=64$, $\rho\in(1/39,1/37)$ solves $39\rho=1+38\rho^{65}$ and $c=2431/40$. The supersolution $(1+b)/37$ in (6) bounds $u$ above by iteration, so $\bar u\le1/36<1/25<1/20=\beta$. The result applies to this strictly positive demand law, with optimal constant order two and strictly positive advantage from adaptation at every lead.

The parameter $\gamma$ from Xin and Goldberg [3] is $\inf_{z\ge1}\mathbb E z^X$. The exponential rate $\rho^c$ is strictly smaller. The first-passage equation $\rho=\mathbb E\rho^{1-X}$ gives $\mathbb E\rho^{-X}=1$. The strictly convex function $\log\mathbb E e^{\theta X}$ equals zero at $\theta=0,\log(1/\rho)$ and has derivative $-c$ at zero. Its minimum occurs strictly between these points, above the tangent $-c\theta$ and hence above $c\log\rho$. For the law of Theorem 4, $\gamma$ equals the base in the projection gap asymptotic. The optimized projection costs more than the best constant order by a gap that decays exponentially more slowly than the gain from adaptation. Its gap to $\mathrm{OPT}$ has the same order as its gap to the best constant policy.

### A bound over arbitrary orders

Put $S_n=X_0+\cdots+X_{n-1}$ and use integer $b\ge0$. With $\tau_b=\inf\{j\ge1:b+S_j\le0\}$, $u(b)=\mathbb E\tau_b-1$. The stopped position at $n\wedge \tau_b$ is at least $-m$, so Wald's identity gives $\mathbb E \tau_b\le(b+m)/c$. Applying it at $\tau_b$ gives $u(b)=b/c+O(1)$ since $b+S_{\tau_b}\in[-m,0]$. Coupling trajectories until $\tau_b$ gives
$$
0\le u(b+1)-u(b)\le1+u(1),\qquad
u(b+m+1)\ge1+u(b).
$$
For the first bound the larger stock at that first nonpositive time is at most one. For the second, even the worst first step leaves more than $b$. Moreover
$$
u(b)=\mathbb E[\mathbf{1}_{\{B_1^b>0\}}(1+u(B_1^b))].
$$
In particular $f_L$ is nondecreasing and unbounded for each fixed $L$.

Run a stationary copy $B_t$ on a two-sided i.i.d. demand stream. Add the independent past before time zero to the available history. Use the same stock differences as before, now writing $\Delta_t=q_t-r$, $A_t=J_t-B_t$, $M_t=A_t^-$. The two pathwise inequalities following (6) hold unchanged. They give
$$
\mathbb E[A_{t+1}\mid\mathcal F_t]
\ge\beta\Delta_t^+-u(B_t)\Delta_t^-+
\mathbb E[u(B_{t+1})M_{t+1}\mid\mathcal F_t]-u(B_t)M_t .
$$
No upper bound on the orders is needed. The telescoping potential is bounded in expectation by $\mathbb E[u(B)B]$ since $M_t\le B_t$. If some period has infinite expected cost, the policy can be omitted. Otherwise all finite-horizon expectations exist, since $q_t\le J_{t+1}+\max D$.

Let $C_n^\pi$ denote expected average cost through slots $0,\ldots,n-1$. Summing by inventory balance adds a nonnegative term $p\,\mathbb E J_n/n$ since $J_0=0$. Thus
$$
C_n^\pi-C_{\mathrm{COP}}(r,L)
\ge\frac1n\sum_{t=0}^{n-1}
\mathbb E[(h\beta-p)\Delta_t^++(p-hu(B_t))\Delta_t^-]
-\frac{h}{n}\mathbb E[u(B)B]. \tag{D}
$$
For any other constant order, (A) makes the limiting right-hand side strictly positive. For $t\ge L$ the order is $\mathcal F_{t-L}$-measurable. Replacing $u(B_t)$ by $f_L(B_{t-L})$ inside the expectation is exact. Use $\Delta_t^-\le r$ and let the horizon tend to infinity to get
$$
0\le C_{\mathrm{COP}}(r,L)-\mathrm{OPT}(L)
\le hr\,\mathbb E(f_L(B)-p/h)^+ . \tag{E}
$$
At the first $L$ slots the order is zero and the mean contribution to (D) is nonnegative.

### Locating the threshold

We use the classical Berry–Esseen bound for sums of i.i.d. real variables with finite third absolute moment. It bounds the distribution function error for $(S_L+cL)/(\sigma\sqrt L)$ by $O(L^{-1/2})$ uniformly. The following details handle the growing tail levels needed here.

Write $x=(cL-b)/(\sigma\sqrt L)$. For any fixed $d\in\mathbb R$ choose an integer $b$ with $x>0$ and
$$
x^2=\log L-2\log\log L+d+o(1).
$$
Rounding $b$ changes the left side by $o(1)$. If $Y=(S_L+cL)/(\sigma\sqrt L)$ then
$$
\mathbb E(b+S_L)^+
=\sigma\sqrt L\int_x^\infty \Pr(Y>t)\,dt
\longrightarrow \frac{\sigma e^{-d/2}}{\sqrt{2\pi}} . \tag{F}
$$
To justify the approximation, replace the tail by the standard normal tail on $[x,x+x^{-1/2}]$. The integrated Berry–Esseen error after scaling is $O(x^{-1/2})$. Beyond this interval use the bound
$$
\Pr(Y>t)\le \exp(x^2/2+O(x^3/\sqrt L)-xt),
$$
which follows by expanding the log moment generating function of the bounded centered increment. After scaling the remaining integral is $O(xe^{-\sqrt x})$, and the normal tail has the same bound. The full normal integral is asymptotic to $e^{-x^2/2}/(\sqrt{2\pi}x^2)$ by writing it as the integral of $(t-x)$ against the normal density on $[x,\infty)$ and substituting $t=x+y/x$. This proves (F).

By the suffix formula $B_L^b=\max(B_L^0,b+S_L)$ on a common path. The law of $B_L^0$ is dominated by the geometric law of $B$ and converges to it. Thus, in this range of $x$,
$$
f_L(b)=\bar u+\frac1c\mathbb E(b+S_L)^++o(1).
$$
Indeed the difference from using $u(B_L^0)+(b+S_L)^+/c$ vanishes unless $b+S_L>0$, and there it is bounded by $C(1+B_L^0)$ since $u(y)=y/c+O(1)$. The event probability tends to zero and second moments are uniformly bounded. Now (F) with $d$ on either side of $\log(\sigma^2/(2\pi A^2))$ and monotonicity of $f_L$ prove (C).

For $|k|\le C\log L$ and any fixed $C$, the normal tail estimate and Berry–Esseen also give
$$
\Pr(b_L+S_L\ge k)=\Theta(s_L)
$$
uniformly, since the squared normalized threshold changes by $o(1)$ under this shift and $L^{-1/2}=o(s_L)$. For the normal tail use $\Pr(Z>x)\sim e^{-x^2/2}/(\sqrt{2\pi}x)$, by the same substitution. Thus
$$
f_L(b_L+m+1)\ge p/h+\kappa s_L
$$
for some $\kappa>0$ and all large $L$. In fact the increase from $b_L$ is at least one on the event $b_L+S_L\ge B_L^0$ in the coupled expectation, by the bound on the increment of $u$ over $m+1$ levels. This event has probability at least $\Pr(b_L+S_L\ge C\log L)-\Pr(B_L^0>C\log L)$, which is bounded below by a positive multiple of $s_L$ for large fixed $C$.

For the upper bound in (B), $f_L(b+1)-f_L(b)\le(1+u(1))\Pr(b+S_L\ge0)$ by the same suffix formula and integrality. Since $f_L(b_L-1)\le p/h$, the excess $f_L(b_L+k)-p/h$ is $O((1+k)s_L)$ for $0\le k\le C\log L$ and $O(1+k)$ thereafter. Sum against the geometric masses in (E), taking $C$ large, to obtain $O(\rho^{b_L}s_L)$.

### An adaptive policy achieving the order

Let $b=b_L+m+1$. At a decision slot $t\ge L$ place a reduced order $r-1$ if $J_t\ge b$ and no reduction was ordered in the preceding $2L$ slots. All other orders placed from time zero are $r$. Let $I_t$ indicate this decision. Couple to the order-$r$ policy from empty, whose stock we denote by $\widetilde B_t$. The difference $Y_t=\widetilde B_t-J_t$ is a nonnegative integer. The two systems start empty, the first $L$ arrivals are zero, and thereafter both systems have integer increments with the reduced system receiving at most as much supply.

At a reduction time $t$, every arrival from $t$ through $t+L-1$ is $r$. Consider an order-$r$ continuation starting at the actual $J_t$, driven by the future demands. The shadow inventory $\widetilde B$ dominates this continuation. At $t+L$ the actual arrivals drop by one and in each of the next $L$ ending slots the shadow exceeds the actual stock by at least one as long as the continuation's inventory has stayed strictly positive since the reduction arrived. Integrality is used here. Conditional on $\mathcal F_t$ and the reduction, the expected savings in stock summed over $t+L+1,\ldots,t+2L$ are at least the truncated $f_L(b)$, with only its first $L$ survival indicators counted. This uses monotonicity and $J_t\ge b$.

The truncation loses $O(e^{-\delta L})$ for some $\delta>0$. Choose $z>1$ close enough to one that $\psi=\mathbb E z^X<1$, $\rho z^2<1$ and $z^c\psi^2<1$, possible by the negative derivative at one. Using the suffix formula at $L$, the $k$th omitted survival probability is at most
$$
\Pr(B_L^b+S_{L+k}-S_L>0)
\le (\mathbb E z^B)\psi^k + z^b\psi^{L+k}.
$$
Summing over $k>L$ proves the bound since $b\le cL$ for all sufficiently large $L$ by (C). The intervals of stock savings from distinct reductions are disjoint.

For each fixed $L$, take any joint subsequential limits $D_*,R_*$ of the expected time averages of $Y_t,I_t$. These averages are bounded by $\mathbb E B$ and one. The limiting cost improvement of the policy on the corresponding subsequence is $hD_*-pR_*$ by inventory balance. Endpoint terms vanish because both stocks are dominated in distribution by $B$. The preceding block argument gives
$$
D_*\ge (p/h+\tfrac12\kappa s_L)R_* .
$$
The last $2L$ decision times may be discarded before passing to the limit.

It remains to control how often a reduction is possible. Let $F=\rho^b$. The shadow spends expected long-run fraction $F$ of its time at or above $b$, by convergence from empty. As $I_t=1$ requires such a slot, $R_*\le F$. If the shadow is high while actual inventory is below $b$, then $Y_t\ge1$. Every slot with actual inventory at least $b$ after initialization lies within the $2L+1$ slots beginning at some reduction decision. Conditional on one such decision at $t$,
$$
\Pr(J_{t+j}\ge b\mid\mathcal F_t)
\le F+z^{J_t-b}\psi^j,\qquad 0\le j\le 2L .
$$
This follows by domination by the order-$r$ continuation, the suffix formula and Markov's inequality. By $\rho z^2<1$ we have
$$
\mathbb E[\mathbf{1}_{\{J_t\ge b\}}z^{2(J_t-b)}]\le
\mathbb E[\mathbf{1}_{\{B\ge b\}}z^{2(B-b)}]=\frac{1-\rho}{1-\rho z^2}F .
$$
Sum the conditional bound and apply Cauchy–Schwarz to the average of $I_t z^{J_t-b}$. It follows that
$$
F\le D_*+(2L+1)F R_*+C_1\sqrt{F R_*}
\le D_*+C_2\sqrt{F R_*}
$$
for constants independent of all large $L$, since $R_*\le F$ and $LF\to0$.

Set $\xi=(1-p/h)/2>0$. If $D_*\ge(1-\xi)F$ then $hD_*-pR_*\ge(h-p)F/2$. Otherwise $R_*\ge(\xi/C_2)^2F$ and the savings on the disjoint intervals give $hD_*-pR_*\ge h\kappa s_L R_*/2$. Thus every limiting subsequence yields improvement at least a positive constant times $s_L F$. This proves the lower bound in (B).

Strict improvement for every fixed $L$ follows by taking $b=m(L+1)+1$ in the same policy. Even the worst $L+1$ increments leave positive stock under the order-$r$ continuation. Thus $D_*\ge R_*$. Counting high actual slots simply by the full $2L+1$ decision windows gives $F\le D_*+(2L+1)R_*$. Hence $hD_*-pR_*\ge(h-p)F/(2L+2)>0$.

### A second, small instance for checking the argument

For $r=2,h=4,p=1$, let $D=1,2,3$ with probabilities $1/12,1/4,2/3$. Thus $m=1$, $c=7/12$, $\beta=1/3$ and $\rho=1/8$. A walk started at positive integer $b$ first reaches a nonpositive value exactly at zero. Wald's identity therefore gives $u(b)=12b/7-1$ for $b\ge1$. One step gives $u(0)=1/7$. Averaging over the geometric law gives
$$
\bar u=\frac{12}{7}\frac{1/8}{1-1/8}-1+\frac78\frac87=\frac{12}{49}<\frac14<\frac13.
$$
The adaptive-gap base here is $(1/8)^{7/12}=2^{-7/4}$, whereas $\gamma=1/4+2/\sqrt{18}$. This example shows that the distinction between the two rates also occurs for small stock levels and demand with positive probability at each integer from one through three. It is an illustration of the adaptive comparison. No projected-inventory result is claimed for this second law.

An exact computation uses these formulas. For the 1,2,66 demand law, it encloses $u$ between 128 iterations of the killed-chain recursion started from zero or from the earlier supersolution. The reflected-chain forecast then certifies the minimal integer $b_L$ for all 64 leads from 1 through 64. At leads 1, 2, 3, 4, 8, 16, 32 and 64 the exact thresholds are 64, 128, 191, 192, 447, 894, 1790 and 3644. A separate recurrence for nonnegative prefixes verifies 2,112 finite instances of the inequality using $b$ and $b+m+1$. For the 1,2,3 law the exact thresholds are checked through lead 512.

![The exact stock threshold $b_L$ divided by the lead time $L$. The dashed line is the limiting drift magnitude $c$. Panel A covers all leads through 64 for the law of Theorem 4. Panel B covers all leads through 512 for the smaller stock example. The ratio can decrease when the lead grows faster than the threshold.](figures/thresholds.pdf)

In 585 initial conditions over leads 1 through 3, an eight-slot dynamic program minimizes the slack in the finite conditional comparison, including both endpoint potentials. It ranges over all adaptive orders from the five choices $0,1,2,5/2,4$ in each state and charges the conditional coefficient $f_L$ at placement. Every minimum was nonnegative. Eighteen initial conditions gave equality. Replacing $f_L$ by $\bar u$ for new decisions gave negative minima from empty stock with an initial pipeline of twos at all three leads. A separate exact probability recursion follows the adaptive policy with cutoff $b_L+2$ for 20 periods from the first active arrival at each of leads 1 through 6. All six cost differences favored the adaptive policy. The 7,979 time-indexed states check the disjoint savings intervals, high-inventory counts and stock-flow accounting. The asymptotic argument is analytical.

## The adaptive gain throughout the interior of an order kink

The upper endpoint in (A) can be too restrictive. In Theorem 1 the cost ratio $61/31$ exceeds one. We now give the two-sided estimate also in this example and for a wider class of increments. An exact tie means the reference stock just before reflection equals zero. A choice of slope at such ties sets a price on small changes to an order.

For $0\le\theta\le1$ define
$$
a_\theta(z)=\mathbf{1}_{\{z>0\}}+\theta\mathbf{1}_{\{z=0\}},\qquad
w_{\theta,0}=0,\qquad
w_{\theta,j+1}(b)=\mathbb E\left[a_\theta(b+X)
      \big(1+w_{\theta,j}((b+X)^+)\big)\right].
$$
Write $w_\theta$ for the increasing limit and $\bar w_\theta=\mathbb E w_\theta(B)$. Here $w_0=u$. These weights assign a fraction of the marginal stock change at an exact tie.

**Theorem 6.** Use the bounded integer walk of Theorem 5 with maximum increment one, and replace (A) by
$$
\bar w_0<\alpha=p/h<\bar w_1 . \tag{G}
$$
Then $r$ uniquely minimizes the constant-order cost. The optimal adaptive cost is strictly lower at every positive lead. With the same threshold $b_L=\min\{b\in\mathbb Z_{\ge0}:f_L(b)>\alpha\}$, both (B) and (C) hold. In particular,
$$
C_{\mathrm{COP}}(r,L)-\mathrm{OPT}(L)
=\Theta\!\left(\rho^{b_L}\sqrt{\frac{\log L}{L}}\right). \tag{H}
$$
Its $L$th root tends to $\rho^c$. The endpoints in (G) are the left and right derivatives of $H$ at $r$. The condition includes (A) since $\bar w_1\ge\Pr(X\ge0)=\beta$. The result permits $\Pr(X=0)=0$. The estimate allows periodic increment laws. No assertion is made at either endpoint of (G).

### Interpreting the endpoints

The product expansion of $w_{\theta,j}$ sums the expected products of the first $k$ factors $a_\theta$ for $1\le k\le j$, along the reflected chain started at $b$. These functions increase weakly with $b,\theta$ and $j$. For $\theta=1$ the infinite sum is the expected number of steps before the first strictly negative unreflected stock from $b$. This is $O(1+b)$ by the stopping argument for $u$. The geometric stationary law therefore gives a common integrable bound. The expansion and dominated convergence give continuity of $\bar w_\theta$.

At stationarity read the last $k$ updates backward. For $\theta=0$ the product equals one precisely when all $k$ ending stocks are positive. This is equivalent to the shortest maximizing suffix of the current stock having length at least $k$. A zero among those stocks would allow a suffix beginning after that zero, and with all positive stocks a shorter suffix omits positive carry-in. For $\theta=1$ the corresponding criterion is that no update in those $k$ slots used a strictly negative pre-reflection value. This is equivalent to the longest maximizing suffix having length at least $k$. If none was strictly negative, a maximizing suffix at the earlier stock extends by all $k$ slots. A strict reset precludes every suffix that includes that update.

Consequently $\bar w_0,\bar w_1$ are the expected first and last maximizing times of the unreflected walk. They are the one-sided derivatives since $H$ is the expectation of a supremum of affine functions with slopes the times. To justify exchanging limits, choose $\delta>0$ with $\mathbb E X+\delta<0$. Every maximizing time at rates in $[r-\delta,r+\delta]$ is bounded by the last nonnegative time of the walk with increments $X+\delta$. An exponential Markov bound and summation give this time an exponential tail. The strict inequalities in (G) prove uniqueness by convexity. For the law of Theorem 1 the first and last times bracket $T$ and $T+Z$ from that proof, so (G) holds.

### Local estimates near the threshold

The threshold analysis in Theorem 5 uses only $\alpha>\bar u$. For fixed $C$ and $|b-b_L|\le C\log L$ we have $\Pr(b+S_L\ge0)=\Theta(s_L)$. The adjacent increments of $f_L$ are $O(s_L)$ in this range and $f_L(b_L)=\alpha+O(s_L)$. Uniformly on this same range it also gives the following lower bound over a block of $m+1$ increments.
$$
f_L(b+m+1)-f_L(b)\ge\Pr(b+S_L\ge B_L^0)\ge\kappa s_L .
$$
Indeed $B_L^0$ has a geometric upper tail, so one may truncate it at a sufficiently large multiple of $\log L$ in the probability lower bound. For the first inequality couple the walks and use $u(y+m+1)\ge1+u(y)$.

### A slowly changing choice at ties

The proof assigns the same linear coefficient to either sign of a stock discrepancy. A positive tie weight helps control the cost of increasing an order at a typical forecast. Near the threshold for reducing an order it would overstate the saving. Let that weight decrease as the comparison stock approaches $b_L$, then use additional credit at ties to remove the small forecast errors exactly.

Write $s=s_L=\sqrt{\log L/L}$, $f=f_L$, $u=w_0$ and
$$
\omega(y)=w_1(y)-u(y),\quad D_w=\mathbb E \omega(B)=\bar w_1-\bar u,\quad M=1+w_1(0).
$$
Here $D_w$ denotes a fixed derivative difference in this upper bound only. For the unreflected walk starting at $y$ let $\tau_y$ be its first nonpositive time and let $e(y)=\Pr(y+S_{\tau_y}=0)$. By separating at that time,
$$
w_\theta(y)=u(y)+e(y)\theta(1+w_\theta(0)),\qquad \omega(y)=M e(y).
$$
Consequently $0\le\omega\le M$. For $0\le a\le1$ define
$$
\theta(a)=\frac{aM}{1+u(0)+a \omega(0)} .
$$
This increasing Lipschitz function takes zero to zero and one to one, and $w_{\theta(a)}=u+a\omega$. The last assertion follows by substituting at zero and then at each $y$.

Choose $a_{\max}$ strictly between $(\alpha-\bar u)/D_w$ and one. Put $\eta=1-\theta(a_{\max})>0$ and fix a sufficiently small $0<\xi<1$ as specified below. For integer $b\ge0$ put
$$
\ell_L(b)=(1-\xi)\frac{(\alpha-f(b))^+}{D_w}.
$$
For sufficiently large $L$, $\ell_L\le a_{\max}$ since $f(0)\to\bar u$. It is zero for $b\ge b_L$. The increment bound on $f$ in Theorem 5 and $\Pr(b_L+S_L\ge0)=O(s)$ show that $\ell_L$ and $\theta\circ \ell_L$ have adjacent differences $O(s)$ on all nonnegative integers.

Use the two-sided stationary comparison stock $B_t$ and history $\mathcal F_t$ from Theorem 5. For negative dates we use its independent past. At date $t$ choose the predictable tie parameter
$$
\theta_t=\theta(\ell_L(B_{t-L})).
$$
It depends only on the comparison system. On a common demand path,
$|\theta_{t+i}-\theta_t|\le C i s$ for $i\ge0$, because the reflected chain moves at most $m$ per step.

### Finite and infinite support coefficients

For $t<n$ set $Z_t=B_t+X_t$ and
$$
v_n^{(n)}=0,\qquad
v_t^{(n)}=\mathbb E[a_{\theta_t}(Z_t)(1+v_{t+1}^{(n)})\mid\mathcal F_t],
\qquad v_t=\lim_{n\to\infty}v_t^{(n)}.
$$
Here $a_\theta(z)$ is the positive-part slope defined above, distinct from the scalar mixing fraction $\ell_L(b)$. These weights increase with the horizon and are bounded by $w_1(B_t)$. Also $v_t^{(n)}\ge w_{0,n-t}(B_t)$. All are functions of the comparison history, so a controller's private randomization adds no information about future increments.

The next estimate compares the infinite coefficient with the one obtained by keeping the current parameter fixed.
$$
|v_t-w_{\theta_t}(B_t)|\le C s(1+u(B_t)). \tag{H1}
$$
To verify this, expand both expectations as sums of products and telescope the difference of each product one factor at a time. A difference in factor $i$, counting from one, requires a tie at step $i$ and has size at most $C i s$. The earlier factors vanish if the unreflected path went strictly below zero. After this tie the chain is at zero and the conditional sum of later products, including the empty product, is at most $M$. Thus at $B_t=y$ the difference is bounded by
$$
CMs\sum_{i\ge1}i\,\Pr(y+S_1\ge0,\ldots,y+S_i=0).
$$
The sum is $O(1+\mathbb E\tau_y)=O(1+u(y))$. Indeed a contributing path first reaches a nonpositive value exactly at zero. Conditional on that first time, later returns to zero before going negative are bounded in probability at offset $j$ by $\Pr(S_j=0)\le\psi^j$ for some $\psi<1$ by negative drift. Sum $(\tau_y+j)\psi^j$ for $j\ge0$. This proves (H1).

Write $G_L(b)=\mathbb E[v_t\mid B_{t-L}=b]$. Conditioning on the full history $\mathcal F_{t-L}$ gives the same function of $B_{t-L}$, since all comparison states used thereafter are generated from this value and subsequent independent increments. From (H1),
$$
G_L(b)=f(b)+\ell_L(b)\mathbb E \omega(B_L^b)+O\big(s(1+f(b))\big). \tag{H2}
$$
Uniformly for $b\le b_L+C_0$ with any fixed $C_0$,
$$
\mathbb E \omega(B_L^b)=D_w+O(s),\qquad
\Pr(B_L^b=0)\ge 1-\rho-O(s).
$$
Indeed by the common-path suffix formula $B_L^b$ differs from $B_L^0$ only if $b+S_L>0$, an event of probability $O(s)$ in this range. The chain from zero differs from a stationary copy at date $L$ with exponentially small probability by the same argument applied to a geometric initial stock. The function $\omega$ is bounded. Also $f(b)$ is bounded on this range. Therefore
$$
G_L(b)=f(b)+(1-\xi)(\alpha-f(b))^+ +O(s),\qquad b\le b_L+C_0. \tag{H3}
$$

### What a terminal tie can pay for

Let $P$ be the reflected comparison transition, and write $U_e(z)=1+z+\cdots+z^{e-1}$. Define
$$
\mathcal E=\{1-x:x\le0,\ \Pr(X=x)>0\},\qquad d=\gcd\mathcal E.
$$
Here $d$ is the span of the increment lattice. For each $e\in\mathcal E$ the pattern of $e-1$ increments of one followed by $1-e$ has probability $\pi_e>0$. From zero it ends at a tie, with all intervening stocks positive. Different patterns ending in the same slot are disjoint because their last increments differ.

The tangent inequality at $B_t+X_t$ with slope $a_{\theta_t}$ and multiplier $1+v_{t+1}^{(n)}$ gives
$$
\mathbb E[(1+v_{t+1}^{(n)})A_{t+1}\mid\mathcal F_t]
\ge v_t^{(n)}(A_t+\Delta_t)
$$
with nonnegative slack
$$
\mathbb E\left[(1+v_{t+1}^{(n)})\left(A_{t+1}
-a_{\theta_t}(Z_t)(A_t+\Delta_t)\right)\mid\mathcal F_t\right].
$$
The multiplier may depend on the increment and stays inside the conditional expectation. Suppose a pattern of length $e$ ends at $t$, starting at $B_{t-e+1}=0$. Since $A_{t-e+1}\ge0$ and on each positive step reflection only increases the difference,
$$
A_t+\Delta_t\ge\sum_{i=t-e+1}^t\Delta_i .
$$
At the terminal tie the residual even without its multiplier is at least $\eta(\sum_{i=t-e+1}^t\Delta_i)^+$. For $L\ge\max\mathcal E$ the changes are all known at $t-L$, and the conditional pattern probability is $\pi_e P^{L-e+1}(B_{t-L},0)$. Restrict to $t\ge L+\max\mathcal E$ to avoid initial slots. Any deterministic functions
$$
0\le x_e(b)\le H_e(b):=\eta \pi_e P^{L-e+1}(b,0)
$$
therefore provide an extra expected support of $\mathbb E[x_e(B_{t-L})\sum_{i=t-e+1}^t\Delta_i]$ per pattern, simultaneously. This only charges the terminal residual of each pattern.

Summing and conditioning at each placement date $i-L$, the extra coefficient on $\Delta_i$ away from the ends is $\sum_e U_e(P)x_e(B_{i-L})$, because a pattern covering $i$ ends at $i+k$ for $0\le k<e$. Thus the infinite-horizon combined coefficient before subtracting $\alpha$ is
$$
Q=G_L+\sum_e U_e(P)x_e .
$$
Uniformly for $b\le b_L+C_0$ with fixed $C_0$, the capacities satisfy
$$
H_e(b)\ge\eta \pi_e(1-\rho-O(s)).
$$
Indeed the empty-start comparison is dominated by stationarity and the omitted $e-1$ increments are bounded, so the discrepancy probability at $L-e+1$ is still $O(s)$.

We seek $Q=\alpha+\varepsilon_L$ exactly up to a bounded distance below $b_L$, where $\varepsilon_L=e^{-L^2}$, and $Q>\alpha$ above that. First solve the linear equations without the capacity bounds. A periodic lattice requires a special step.

### A projection identity for the lattice span

We claim there is a signed function $Y$ with
$$
U_d(P)Y=\alpha+\varepsilon_L-G_L=:h_L,\qquad
Y(b)=h_L(b)/d+O(s)\quad (b\le b_L+C_0). \tag{H4}
$$
When $d=1$ take $Y=h_L$. Otherwise we prove this separately for the three components $\alpha+\varepsilon_L-\bar u$, $f-\bar u$ and $G_L-f$.

For the constant component divide by $d$. For $f-\bar u$ put
$$
g_n=P^n(I-P)u,\qquad Y_0=\sum_{j\ge0}g_{L+jd}.
$$
For fixed $b$, $P^n u(b)$ tends to $\bar u$ exponentially fast. This follows from the suffix coupling with the stationary start, negative drift, geometric initial stock and linear growth of $u$. Hence the series converges absolutely and $U_d(P)Y_0=f-\bar u$, by telescoping and finite one-step support.

In fact $Y_0(b)=(f(b)-\bar u)/d+O(s)$ on the stated range. The function $(I-P)u(y)=1-(1+u(0))\Pr(y+X\le0)$ is constant for $y>m$. Couple length $n+1$ by prepending one independent increment $X$ to the length-$n$ path. The two terminal stocks are $\max(B_n^0,b+X+S_n)$ and $\max(B_n^0,b+S_n)$ since $B_n^0\ge S_n$. Consequently
$$
|g_{n+1}(b)-g_n(b)|\le C\Pr(-1\le b+S_n\le2m).
$$
The sum of these probabilities over $n\ge L$ is $O(s)$. Starting anywhere within this fixed strip the expected total number of visits is uniformly bounded by negative drift and an exponential tail estimate. Starting outside, first multiply that bound by the chance of ever entering. At time $L$ the probability of being at or above $-C_1\log L$ is $O(s)$ by the threshold estimate, and from farther below the hitting probability is at most $\rho^{\lfloor C_1\log L\rfloor-1}=O(s)$ for fixed large $C_1$. This proves the total variation estimate in the time index. Comparing the first element of every $d$-block with its average proves the assertion for $Y_0$.

For $G_L-f$, split the product expansion at the first nonpositive step after the start. Define $E_{t,k}$ to be the event that $B_{t+1},\ldots,B_{t+k}$ are strictly positive and $B_{t+k}+X_{t+k}=0$. The positive run condition is empty at $k=0$. With $c_i=\theta_i(1+v_{i+1})$, define
$$
Z(b)=\mathbb E\left[\sum_{j\ge0}c_{t+jd}\mathbf{1}_{E_{t,jd}}\ \middle|\ B_{t-L}=b\right].
$$
The events are disjoint, and on each terminal tie $0\le c_i\le M$. Allowing all $k\ge0$ in the sum gives $G_L(b)-f(b)$, since the positive-run products before the first tie already contribute $u(B_t)$.

For $0\le r'<d$ there is a pathwise equality
$$
E_{t,jd+r'}=E_{t+r',jd}.
$$
Only the reverse inclusion needs proof. If a skipped stock $B_i$, $t+1\le i\le t+r'$, were zero, take the last such one. From that stock through the terminal tie the increments would sum to zero in a number of steps between $jd+1$ and $jd+r'$. This is impossible because every increment is $1$ modulo $d$. The terminal factor is the same for the two events. Conditioning at $t+r'-L$ therefore gives $G_L-f=U_d(P)Z$.

Finally $|Z(b+1)-Z(b)|=O(s)$ for $b\le b_L+C_0$. Use common future increments at the two placements. The reflected stocks remain within one unit, and differ at time $t$ with probability $O(s)$ by the suffix coupling. Since the summand over all $j$ is bounded by $M$, this discrepancy contributes $O(s)$. When the stocks agree at $t$, all first-tie events agree. Their parameters on the two histories differ by $O(s)$ uniformly at future dates. At a terminal tie both next stocks are zero. By telescoping the later products the two continuation coefficients then differ by at most $Cs\sum_{k\ge1} k\Pr(S_k\ge0)=O(s)$, using negative drift. This proves the difference bound. Since the $d$-step motion is bounded, $Z=(G_L-f)/d+O(s)$ on the required range for each fixed additive margin $C_0$. Combining the three components gives (H4) with
$$
Y=(\alpha+\varepsilon_L-\bar u)/d-Y_0-Z.
$$

### Enforcing capacity without losing the scale

Put $V_e=U_e/U_d=\sum_{a=0}^{e/d-1}z^{ad}$. There are real polynomials $R_e$ such that
$$
\sum_e V_e R_e=1,\qquad R_e(1)=\frac{d}{e|\mathcal E|}.
$$
Indeed for $a>b$ the identity $U_a-z^{a-b}U_b=U_{a-b}$ constructs $U_d$ as a polynomial combination of the $U_e$ by the ordinary integer Euclidean algorithm. Divide by $U_d$ and fix one index $i$. Adjust each $R_e$ for $e\ne i$ by a constant times $V_i$, subtracting the same constant times $V_e$ from $R_i$. As $V_i(1)>0$, the prescribed values can be attained and the last one follows from the identity at one.

Put $y_e=R_e(P)Y$. Then $\sum_e U_e(P)y_e=h_L$. On $b\le b_L+C_0$ the estimates (H3) and (H4) and bounded motion give
$$
y_e(b)=\frac{\xi(\alpha-f(b))^+}{e|\mathcal E|}+O(s).
$$
Indeed the adjacent differences of $f$ are $O(s)$ here and $f(b)\le\alpha+O(s)$. Each fixed power of $P$ applied to $Y$ therefore gives $\xi(\alpha-f(b))^+/d+O(s)$. Combining those powers multiplies the leading term by $R_e(1)$. All bounds for a fixed additive margin remain valid with that margin increased by a fixed amount.

Choose $\xi$ so small that $\xi\alpha/(e|\mathcal E|)<\eta \pi_e(1-\rho)/2$ for every $e$. This involves only fixed positive constants. Put $e_* =\max\mathcal E$ and set
$$
x_e(b)=\begin{cases}
y_e(b)^+,& b\le b_L+e_*,\\
0,& b>b_L+e_* .
\end{cases}
$$
The bound on $H_e$ and the uniform estimate on the signed coefficients ensure $0\le x_e\le H_e$ for all large $L$. Since $P$ increases a state by at most one per step, for $b\le b_L$ this clipping only increases the combined coefficient, hence $Q(b)\ge\alpha+\varepsilon_L$. For $b>b_L$, $Q(b)\ge G_L(b)\ge f(b)>\alpha$. By the block increment lower bound at the beginning, there is a fixed $K$ for which every $y_e$ is nonnegative for $b\le b_L-K$. Indeed start from $b_L-1$ where $f\le\alpha$ and move left by sufficiently many fixed blocks, then use monotonicity of $f$. Thus
$$
Q(b)=\alpha+\varepsilon_L\quad (b\le b_L-K-e_*).
$$

For $b=b_L+k$ with $-K-e_*\le k\le C\log L$, we have $Q(b)-\alpha=O((1+|k|)s)$. For $G_L$ this uses (H3) up to $b_L$, then (H2) with $\ell_L=0$ and the increment bounds for $f$. Each nonzero additional term is $O(s)$ on the indicated range by the bounded cutoff and bounded motion. For larger $k$, $v_t\le w_1(B_t)\le u(B_t)+M$ and bounded additional coefficients give $Q(b)-\alpha=O(1+k)$ by the global increment estimate for $f$. Summing against the geometric masses and choosing fixed $C$ large enough yields
$$
\mathbb E(Q(B)-\alpha)^+=O(\rho^{b_L}s). \tag{H5}
$$

### Finite horizons and arbitrary orders

For fixed sufficiently large $L$, truncate at the horizon as in the definition of $v_t^{(n)}$. Away from the initial and final $e_*+L$ slots, every extra window is present. For a finite remaining horizon $j=n-t$, the conditional projection of $v_t^{(n)}$ at placement is again a function of $B_{t-L}$ and increases to $G_L$. Since $Q>\alpha$ at the finitely many levels below $b_L$, a single sufficiently large $j_0(L)\ge L+e_*$ makes all their coefficients at least $\alpha$. For levels $b\ge b_L$ the ordinary tangent coefficient alone is bounded below by $P^L w_{0,j}(b_L)$, which increases to $f(b_L)>\alpha$, so enlarge $j_0$ if needed. Thus positive order changes have nonnegative net coefficient in the interior. Negative order changes have magnitude at most $r$ and the finite-horizon coefficient, even with missing windows, never exceeds $Q$ before the price.

The first $L+e_*$ slots have bounded expected contributions for each fixed $L$ and given policy with finite expected costs. The terminal slots require no subsequence argument. Inventory balance gives
$$
\sum_{t=n-j_0}^{n-1}\Delta_t^+\le\sum_{t=n-j_0}^{n-1}q_t\le J_n+j_0\max D .
$$
The positive terminal charge $p\mathbb E J_n$ absorbs all adverse terms $-p\Delta_t^+$ there up to a constant. On telescoping, the initial weight contributes at worst $-h\mathbb E[Bw_1(B)]$ and the final weight vanishes. All finite coefficients are bounded, as required when the policy has no upper order bound. Divide by the horizon and use stationarity, as in Theorem 5. This gives
$$
C_{\mathrm{COP}}(r,L)-\mathrm{OPT}(L)\le hr\,\mathbb E(Q(B)-\alpha)^+ , \tag{I}
$$
which proves the desired upper bound by (H5).

### Matching lower bound throughout the interior

The adaptive one-unit reduction policy of Theorem 5 works without the restriction $\alpha<1$. Use the same threshold $b=b_L+m+1$ and require at least $2L$ intervening decisions between reductions. With $F=\rho^b$, let $D,R$ denote the subsequential limiting mean stock difference and reduction frequency from that proof. The established inequalities before the final case split are
$$
R\le F,\qquad D\ge(\alpha+\kappa s/2)R,\qquad F\le D+C\sqrt{FR}.
$$
All follow there from the threshold and negative-drift estimates, without assuming $\alpha<1$. Choose a fixed $\delta>0$ small enough that $\alpha\delta+C\sqrt{\delta}<1/2$. If $R\ge\delta F$, the gain $h(D-\alpha R)$ is at least $h\kappa s\delta F/2$. Otherwise $D-\alpha R\ge F-C\sqrt{FR}-\alpha R>F/2$. This proves the matching order since $b-b_L$ is fixed. The threshold expansion (C) uses only $\alpha>\bar u$, so it also carries over.

For any fixed positive $L$, choose an integer $K>\alpha$ and use threshold $b=m(L+K)+1$. Reduce an order by one when $t\ge L$, $J_t\ge b$ and the preceding $L+K$ decisions contained no reduction. Otherwise order $r$. Even the worst increments leave the order-$r$ continuation from $b$ positive at the $K$ endings starting with the reduced arrival. The windows are disjoint, so $D\ge KR$. Counting high shadow slots as in Theorem 5 gives $\rho^b\le D+(L+K+1)R$. These inequalities imply improvement at least $(hK-p)\rho^b/(L+2K+1)>0$. This proves strict improvement for every positive lead. $\square$

### Computing a tie weight

The interval and an interior weight can be evaluated using only the first upward passage. With $F$ as in Theorem 1 for the law now being studied, let $a=\Pr(X=1)$ and
$$
R(s)=s\,\mathbb E[\mathbf{1}_{\{X\le0\}}F(s)^{-X}]
     =1-\frac{a s}{F(s)},\qquad 0<s\le1 .
$$
This is the defective generating function for an excursion from zero which returns to zero before becoming positive, with a zero first step counted as a return. The equality follows from $F(s)=s\mathbb E F(s)^{1-X}$.

Write $T_0<T_1<\cdots<T_N$ for the times attaining the ultimate maximum. The same suffix calculation gives
$$
\bar w_\theta=\mathbb E\left[T_0+\sum_{i=1}^N\theta^i(T_i-T_{i-1})\right]
=\frac{F'(1)}{1-\rho}+\frac{\theta R'(1)}{1-\theta R(1)} . \tag{J}
$$
Indeed the backward product gains a factor $\theta$ just after passing each maximizing suffix length, and vanishes past the last one. If the maximum is the level $b$, condition at its first hit and on never reaching $b+1$. The conditional law of the first $i$ complete return excursions, as a defective law, is the product of $i$ copies with generating function $R$. The condition of no further rise contributes the same factor $1-\rho$ after those returns as it did at the first hit. Thus the expected $i$th length, zero if absent, is $R(1)^{i-1}R'(1)$. Summing and using the passage formula of Theorem 1 proves (J). The exponential tail argument above ensures integrability.

For the first example $\bar w_0\approx1.0580$ and $\bar w_1\approx2.1470$. The adaptive gap has exponential base $\rho^{7/6}\approx0.28034$. For the fixed law of Theorem 4 the base is $\rho^{2431/40}\approx2.0093\times10^{-97}$. This is an asymptotic base, distinct from the numerical size of the gap at one lead.

A periodic example has $r=2$ and $D=1,4$ with probabilities $3/7,4/7$. The increments are $1,-2$, so $c=5/7$, $\sigma^2=108/49$ and the lattice span is three. The equation $F(z)=z(3+4F(z)^3)/7$ gives $\rho=1/2$ and $F'(1)=7/8$. Equation (J) gives $\bar w_0=7/4$ and $\bar w_1=5/2$. At $p/h=2$ the adaptive gap has order $2^{-b_L}\sqrt{\log L/L}$, with exponential base $2^{-5/7}$. Here the only pattern length in the proof is three. There is no single-step tie from zero.

### Beyond the bounded integer walk

**Theorem 6a.** Here $\xi$ denotes a new parameter. Let demand be nonnegative and i.i.d. with finite mean $\mu$. Suppose $0<r<\mu$, $\Pr(D<r)>0$ and $H'_-(r)<p/h<H'_+(r)$. For $X=r-D$, let $\xi>0$ solve $\mathbb E e^{\xi X}=1$. The unique best constant order is $r$, the adaptive optimum strictly improves on it for every positive lead and the $L$th root of the gain converges to $e^{-\xi(\mu-r)}$.

The [general-demand proof](GENERAL.md) extracts an exact return from the kink itself. It averages the marginal order coefficients over that return block and cancels them below the drift threshold. The conclusion concerns the exponential base. Equation (H) gives finer information under the stronger hypotheses of Theorem 6. The general result includes an example with unbounded nonlattice demand, no zero increment and $p/h=1/4$.

### Which bounded laws attain the threshold scale?

**Theorem 6b.** Under the hypotheses of Theorem 6a with bounded demand, retain $f_L,b_L,s_L$ of Theorem 5, using the same integer grid to locate the threshold even for real-valued increments. Write $\Gamma_L=C_{\mathrm{COP}}(r,L)-\mathrm{OPT}(L)$ and $T_L=e^{-\xi b_L}s_L$. The threshold expansion (C) holds, and
$$
\log\Gamma_L=-\xi b_L+o(1/s_L),\qquad
\Gamma_L=
\begin{cases}
\Theta(T_L),&\Pr(X\in h_0\mathbb Z)=1\text{ for some }h_0>0,\\
o(T_L),&\text{otherwise}.
\end{cases}
$$
The lattice condition is equivalent to a positive gap between zero and the support of strictly positive stationary stocks. The scale $T_L$ uses the exact threshold.

**Theorem 6c.** In the same setting suppose the law of $X$ is a sum of a measure on $h_0\mathbb Z$ and a measure $\nu$ with
$$
\nu((0,z))\asymp\sup_x\nu((x,x+z))\asymp z^\beta
\qquad(z\downarrow0,\ 0<\beta\le1).
$$
Then $\Gamma_L=\Theta(T_L s_L^{1/\beta})$. For a different nonlattice law with $r=3$, $X=2,-3,-\sqrt2$ with probabilities $1/6,1/3,1/2$ and $p/h=131/200$, the gain has order $T_L/\log L$.

The [proof](BOUNDED.md) reserves half the error in the tangent comparison. A reset followed by a positive excursion ending near zero allows control of a sum of order reductions. Exact returns cover the preceding order changes and isolate the final reduction. Conversely a policy can reduce an order by a small amount when the expected time spent just above zero is sufficiently short. The proof uses this tradeoff to distinguish the rates while permitting arbitrary real orders.

### An all-lead comparison in cost units for Theorem 4

For the fixed law of Theorem 4 we can separate the two gaps without taking limits. For **every** positive integer lead,
$$
\begin{aligned}
0&<C_{\mathrm{COP}}(2,L)-\mathrm{OPT}(L)<10^{-75L},\\
\tfrac1{200}\,20^{-L}
&\le \inf_U C_{\mathrm{PIL}}(U,L)-C_{\mathrm{COP}}(2,L).
\end{aligned} \tag{K}
$$
The second line is (4). To prove the first, use $\bar u\le1/36$ and $b_L$ from (B). We show $b_L\ge48L$, with $b_L\ge64L$ at $L=1,2$. At $L=4$ the threshold computation above gives equality $b_L=48L$.

For any $b$, couple the chains from $b$ and zero. The difference in the $j$th survival indicator after the forecast horizon can be positive only if $b+S_{L+j}>0$. Indeed the larger trajectory must survive and cannot have coalesced with the smaller one through this time. Reflection at or below zero would cause coalescence. With $z=26/25$ and $\psi=\mathbb E z^X$, we have $\psi<13/100$ and $z^{48}\psi<17/20$. Hence for $b\le48L$ and $L\ge16$,
$$
f_L(b)\le\bar u+\sum_{j\ge1}\Pr(b+S_{L+j}>0)
\le1/36+(17/20)^L(13/87)<1/25 .
$$

For the first fifteen leads the following short rational calculation suffices. Set $v(b)=(1+b)/37$ and define operators
$$
\begin{aligned}
(Kv)(b)&=\mathbb E[\mathbf{1}_{\{b+X>0\}}(1+v(b+X))],\\
(Tv)(b)&=\mathbb E[v((b+X)^+)].
\end{aligned}
$$
Since $u\le v$ and $Ku=u$, we have $f_L\le T^L K^2v$. Put $d_L=64L$ for $L=1,2$ and $d_L=48L$ otherwise. The largest of $(T^LK^2v)(d_L-1)$ for $1\le L\le15$ is less than 0.03836. For direct verification, begin with $V_b=1+b$, denominator $a=37$, for $0\le b<740$. For each of two iterations set $Z_b=V_b+a$ and $Z_0=0$. For each subsequent iteration use $Z=V$. In either case replace $V_b$ by $Z_{b+1}+Z_b+38Z_{(b-64)^+}$, omit the last index and multiply $a$ by 40. After $L+2$ iterations compare $25V_{d_L-1}$ with $a$. Thus $b_L\ge d_L$ throughout.

Finally $\rho^{-1}=39-38\rho^{64}>38.9$ by Theorem 4. The inequality $B_L^b\le b+B_L^0$ gives $f_L(b)\le(1+b+1/36)/37$. Sum (E) only over $b\ge d_L$. Conditional on this tail the mean of $B$ is $d_L+H\le d_L+1/36$. Consequently the gain from adaptation is at most
$$
\frac{50}{37}(d_L+2)(38.9)^{-d_L}<10^{-75L}.
$$
For $L\ge3$ use $(38.9)^{48}>10^{76}$ and $50(48L+2)/37<10^L$. Check the first two leads with $d_L=64L$. The example deliberately makes the benefit of adaptation tiny. The bound concerns this specified law and these cost units alone.

## Continuous demand at an interior optimum

**Theorem 7.** Suppose the common nonnegative demand has finite mean and a bounded density which is bounded away from zero almost everywhere near $0<r<\mathbb E D$. Take $p/h=H'(r)$ with $H$ the mean stationary stock under a constant order. Write
$$
\psi(t)=\mathbb E e^{t(r-D)},\qquad \psi(\xi)=1,\quad \xi>0,
\qquad \tau=\arg\min_{t\ge0}\psi(t).
$$
Then $r$ is the unique best constant order. Let $\gamma=\psi(\tau)$ and $\rho_*=\psi(\min(\tau,\xi/2))^2$. Under the timing and cost convention in this paper,
$$
C_{\rm COP}(r,L)-\mathrm{OPT}(L)=\Theta\left(\rho_*^L L^{-a}\right),
\qquad
a=\begin{cases}
3&\tau<\xi/2,\\
3/2&\tau=\xi/2,\\
1/2&\tau>\xi/2 .
\end{cases}
$$
In particular $\rho_*<\gamma$ in each case. The symbols for the bases are local to this statement. For mean-one exponential demand and $p/h=3/2$, the best constant order is $1/2$, the earlier bound uses $\gamma=\sqrt e/2$ and this theorem gives $\rho_*=e/4$ with $a=3$.

The [proof and examples](SMOOTH.md) compare the gain with the second moment of a conditional forecast. A reset of the constant-order stock followed by a near-zero step charges a quadratic cost for moving away from the reference order. Small reductions based only on carry-in stock attain the matching scale. Computing the second moment introduces a pair of independent random walks. Their joint survival calculation gives the three rates above. The 2016 upper bound uses a relative gap. The one-period newsvendor lower bound on optimal cost is strictly positive, and the best constant cost is finite and independent of lead. The relative and absolute gaps thus have the same order. In the exponential example the two cost bounds are $h\ln(5/2)$ and $h$. Rule (S7) uses only stock at placement and belongs to the state-based class in [3].

## Direction and size of the projection effect

Write $s_L=\rho_*^L L^{-a}$ using the transform parameters of Theorem 7. The [projection analysis](VARIATION.md) and [comparison for exponential tails](TAIL.md) use the two-walk calculation in (S9). The density assumptions needed for the adaptive cost bound can be relaxed for some intermediate comparisons.

**Theorem 8.** Suppose $0<r<\mathbb E D<\infty$ and $\Pr(D<r)>0$, with i.i.d. nonnegative demands. Select target $U=r+H(r)$ and write $d_t=q_t-r$. Both the long-run mean of $d_t^2$ and that of $(d_t^-)^2$ have order $s_L$, using upper and lower limits of expected averages. For arbitrary positive fixed costs and a bounded demand density,
$$
|C_{\rm PIL}(U,L)-C_{\rm COP}(r,L)|=O(s_L).
$$
The statement on squared changes includes atoms. Equation (V2) gives the more general cost bound using interval probabilities. Under the full hypotheses of Theorem 7, a separate policy minimizing the cost of a single order change followed by a return to $r$, applied anew at every placement, saves $\Theta(s_L)$ and strictly improves at each lead. This bias minimization is discussed in [1]. It need not coincide with targeting a conditional mean.

**Theorem 9.** There exists a single demand law with a $C^\infty$ density, positive at every positive demand, and fixed costs $h=25,p=1$ for which every integer $L\ge1$ satisfies
$$
\inf_{V\ge0} C_{\rm PIL}(V,L)>C_{\rm COP}(r,L)>{\rm OPT}(L).
$$
Both gaps are of order $s_L$ with $a=3$ at this law's best constant order $r$. The [construction](ALLLEADS.md) smooths the three masses in Theorem 4 within radius $\delta$ and adds a background density with weight $\delta^2$. A single $0<\delta\le10^{-6}$ suffices at every lead. For long leads the proof weights inventory shortfalls by the positive part of the conditional stock forecast. A small absolute perturbation bound alone would be inadequate because the gap vanishes.

**Theorem 10.** Suppose demand is uniform on $[0,1]$ with probability $1/2$ and otherwise is one plus an exponential draw of mean $m$. Use $h=r=1$ and $p=H'(1)$. For $m=1$, the projection with target $7/3$ beats the best constant at every positive lead. For every sufficiently large fixed $m$, all targets lose to the best constant at every positive lead. In each case the magnitude of the optimized difference is $\Theta(s_L)$. These laws have nonincreasing densities on the positive half-line for $m\ge1$, with a downward jump at one if $m>1$. The large-$m$ proof is existential. It does not give a critical tail mean.

The [exact identity (T1)](TAIL.md) expresses the gain of a matched projection as a positive factor times an average of squared order changes plus a correction determined by demand below the constant order. The correction vanishes under exponential demand and can have either sign otherwise. Proving a reversal against the best target also requires controlling departures from the matched target. See (T8)–(T14).

### Smooth laws with two exponential components

**Theorem 11.** Let demand be exponential of mean $1/3$ with probability $1/10$, and exponential of mean 200 otherwise. Take holding cost 9 and lost-sales penalty 1. The best constant order $r_*$ is between 0.9473134304787 and 0.9473134304788. For this fixed law and prices, at every positive integer lead,
$$
 \inf_{V\ge0} C_{\rm PIL}(V,L)>C_{\rm COP}(r_*,L)>{\rm OPT}(L).
$$
Both gaps have order $\Theta(\rho_*^L L^{-3})$. The [proof for this mixture](HYPER.md) derives the bias using a root of the transform equation. The demand density is analytic, strictly decreasing and positive on the entire positive half-line. There is no narrow smoothing parameter. At lead one a numerical search estimates a relative penalty of only $1.71\cdot 10^{-7}$, with the constant order supplying about 0.53 percent of mean demand. The chief interest is the sign and the uniformity in the lead, not a recommendation for operating stock levels.

**Theorem 12.** Suppose instead that demand is the sum of two independent exponential draws with means $a,m$. If $0<4a\le r\le m/4$, then at all positive leads the matched target $r+H(r)$ beats constant order $r$ for any positive holding and lost-sales prices. In particular, at $p/h=H'(r)$ it beats the best constant. The [sum calculation](IFR.md) gives the gain on the scale $s_L$ from Theorem 8. This family has strictly increasing failure rate. The two results concern specific families. The corresponding comparison for general monotone failure rates remains open here.

### Reoptimizing a 2026 working-paper example

**Theorem 13.** Take the three-point law of [5, Section 6] at lead one. The demand values $0,1/2,3$ have probabilities $1/4,1/2,1/4$. Use $h=1$ and $p=5$. The unique best constant order is $37/60$. The unique best projection target is $5/2$, with cost lower by approximately $17.85429\%$ relative to the best constant. The same target is optimal at every penalty-to-holding ratio strictly between $3371/725$ and $27/5$.

At their original targets $1/2,1,2$ the signed differences as percentages of the corresponding matched constant costs are approximately $-2.140,+1.526,-13.074$. The [proof and recalculation](REVISIT.md) give an exact value at two targets and rational bounds at the others. They use a convexity argument, the derivative on both sides of stock ties and the stationary running maximum. The numerical inputs and the earlier observation of both signs belong to [5]. The proposed new result is the comparison after optimization and the exact guarantees. Both Theorems 1 and 13 have best projection target $5/2$. The two laws and their prices differ, and the optimized comparison changes sign.

### Price, lead time and accuracy of the demand model

**Theorem 14.** On the same demand law, keep $h=1$ and vary $p$ over $[2.31,3.53]$. The best constant order remains $1/2$. At each of leads one and two the optimized policy cost difference changes sign exactly twice. Within this interval the prices that favor constant ordering at lead one form a proper subinterval of those favoring it at lead two.

For example, at $p=5/2$ projection saves between $0.7931\%$ and $0.7948\%$ at lead one, yet costs between $0.7907\%$ and $0.8083\%$ more at lead two. At the benchmark penalty $5$ it wins at both leads, saving between $10.4692\%$ and $10.4748\%$ at lead two. The [price comparison](PRICE_TURNS.md) checks the choice over **all real targets** by affine lower supports and a rounded upper bound. It also gives the full interval of penalties for which $5/2$ is optimal at lead one. The [state estimate](POSITION.md) proves a horizon-independent bound on the effect of initialization and a separate error guarantee for choosing a target on one sample path.

**Theorem 15.** Let $Q$ be the independent demand law used for (1), $P$ the true independent law, both with finite positive means. Keep the target fixed at $U$. Write $C_{P\mid Q}(U)$ for the deployment cost, using $Q$ to compute every forecast even when demand comes from $P$. Then
$$
 |C_{P\mid Q}(U)-C_{Q\mid Q}(U)|
 \le \max\{p,h(L+1)\}\, W_1(P,Q) .
$$
The coefficient is sharp even if $U$ minimizes the cost under $Q$. The [forecast analysis](FORECAST.md) separates underprediction from overprediction. With a forecast of $m$ every period, $U=m$ and actual demand of $m-\delta$ every period, the system carries exactly $(L+1)\delta$ in the long run for $0<\delta<m$. A separate example with dependent demand and correct one-date histograms shows why the conditional error can matter.

### A change forced by any fifth observation

[Theorem 16](FIFTH.md) fixes unit holding cost and penalty $5/2$. Give the observations $a,a+d,a+d,a+6d$ equal weights, with $a\ge0$, $d>0$. At lead two, the best constant order saves more than $0.027d$ relative to the best projection policy. Append any fifth observation $y\ge0$ and recompute the equally weighted empirical law, the forecast and both optima. Now projection saves more than $0.0013d$ relative to the best constant order. At lead one, projection wins on both samples. The key is joint convexity in the target and demand values at fixed label probabilities. This allows a finite set of upper and lower inequalities to cover every fifth observation, including arbitrarily large ones.

A [check of Montgomery County sales](SALES.md) found 12 exact matches among 7,422 eligible warehouse item histories in June through September 2026. For nine of the twelve a November quantity differed from every fitted value. The count followed a posted protocol. The universal theorem was developed after the check. Reported sales may be censored, the fitted demand law is illustrative, and no actual cost comparison is inferred.

### From a fitted comparison to costs on new demand

For any fifth value, a strict change at lead two is guaranteed above a critical penalty in the range $2.48$ through $2.75$. [Theorem 17](FIFTH_PRICE.md) locates that critical value strictly between 2.4836 and 2.4848. The observation $a+2d$ is uniquely least favorable to projection throughout $[2.48,2.50]$. On the twelve histories, eleven fitted recommendations switch at 2.48 and all twelve at 2.50. The assumed costs and analysis of penalty sensitivity are exploratory.

Now suppose the true probabilities on $a,a+d,a+6d$ are $1/4,1/2,1/4$ and the penalty is 2.50. Conditional on the starting counts $(1,2,1)$, an event of probability $3/16$, every possible fifth draw makes the refitted policy more costly in service than the original constant order. Even an arbitrary fixed projection target with the new forecast law has this property. For targets within $0.001d$ of optimal projection under the new model, the conditional mean increase exceeds 5% of the original cost. [Theorem 18](FIFTH_SERVICE.md) uses lower certificates under a true law different from the forecasting law. It does not compare the unconditional average risks at sample sizes four and five.

### How many demand values, and how much training?

With only two demand values and lead one, no strict win by the best constant order is possible. [Theorem 19](BINARY.md) matches by stationary mean stock before demand. At any constant rate strictly between minimum and mean demand, the matched projection lowers both mean carry and mean lost sales. Together with Theorem 1 this determines the smallest demand support admitting a strict reversal at that lead. For penalty at least as large as holding cost [Theorem 19b](TARGETS.md) also gives a list of three targets.

For a separate calculation, take independent zero-or-one demand with probability $r$ of one, lead one, unit holding cost and loss penalty $p$. Choose a projection target and forecast from $n$ uncensored observations. Refit both when $n$ changes. Average long-run deployed cost over every training history. At $r=0.75$ increasing $n$ from four to five raises this cost by $6.31\%$ when $p=5.05$ and lowers it by $16.42\%$ when $p=9$. [Theorem 20](SAMPLE.md) and the [second calculation](SAMPLE_AUDIT.md) give intervals and sign checks. With atoms at zero and positive demand bounded away from zero, [Theorems 25 and 26](SIZE.md) also give infinitely many cost increases and decreases in a specified low-demand regime at any fixed lead. The differences decay exponentially.

### Learning when only sales are recorded

The next comparison uses a finite horizon and lets the policy learn on the job. Orders are placed before the current demand. Minimax regret is the worst expected excess cost per period above a manager with knowledge of the true probability, minimized over policies. For zero-or-one demands, [Theorem 21](GRID.md) compares observation of sales with observation of all demands near a stocking threshold. Every fixed order grid gives a strict local asymptotic premium under the stated sampling assumptions. Arbitrarily slow refinement recovers the full-information value. At integer orders [Theorem 22](STOPPING.md) identifies a Gaussian stopping problem.

[Theorems 23 and 24](LOTS.md) show why a smaller step can never hurt on integer demands under the stated assumptions and compute the exact value in a six-period instance. A lead of one and a choice between $r=1/3$ and $r=2/3$ suffice for a flat interval from sevenths to twenty-ninths of a unit, followed by another improvement. The real-order infimum is unattained. See the [test record](GRID_CHECKS.md) and [comparison with prior work](GRID_SOURCES.md).

[Theorem 27](FEEDBACK.md) gives the exact limiting comparison for any fixed number $g$ of subdivisions per unit. It uses a polygon of feasible long-run exposure and information pairs. For lead one [Proposition 27b](ONE_GRID.md) lists exactly $2g$ vertices for $g\ge2$. In a local neighborhood of the decision threshold with a limiting training share below one, the premium for seeing only sales is asymptotic to a positive constant times
$$
 \frac{\log g}{g\sqrt N}
$$
per operating period, where $N$ counts the total training and operating dates. [Theorem 28b](JOINT_GRID.md) treats $g\to\infty$ with $g=o(\sqrt N\log N)$. [Theorem 28](REFINEMENT.md) gives the same coefficient taking the horizon limit first. These statements concern minimax regret under the hypotheses in the supplements. See the [verification record](FEEDBACK_TESTS.md) and [related work](FEEDBACK_SOURCES.md).

### An error bound for the choice of policy

The [sensitivity supplement](ROBUST.md) sharpens the fixed-forecast result. For true and nominal cumulative distribution functions $F,G$ on nonnegative demand, let $\omega$ be the range of $\int_0^y(F-G)(t)\,dt$ over $y\ge0$. It is bounded by the first Wasserstein distance. For independent demands of finite mean, a selected stationary optimizer for the nominal model has excess average cost under the true law at most $(p+h(L+1))\omega$ over the unrestricted optimum there. The same upper bound compares a nominally optimal projection policy kept in service with the best correctly specified projection. [Learning from bounded observations](LEARNING.md) and [control under conditional demand constraints](MINIMAX.md) use this comparison. Each extension assumes the inventory dynamics specified in its statement.

## Independent calculations and failure controls

### A lower bound without the marker

For Theorem 1 there is a second finite calculation. Start the map $T$ at any shifted stock $v$ and fixed shifted target $u$. Minimize expected single-period cost **three transitions later** over this pair. Extending the untruncated map to infeasible starting pairs only weakens a lower bound. For $v<0$ the first map is the same as at zero, and for $v>5$ it is the same as at five. For $u\ge6$ Jensen's inequality gives expected cost at least $C_0(u)\ge C_0(6)$, since the mean after a transition is $u$ and $C_0$ is convex and increasing above five. Thus it suffices to search $[0,5]\times[-1,6]$.

The exact calculation starts with that rectangle. In each demand history the shifted stock is affine on each current polygon. Split at levels $0,1,5$ for every history, then apply the three affine branches on each piece. After three transitions and the final splits, expected cost is affine on each of 254 polygons, hence minimized at one of 227 distinct vertices. Exact rational evaluation gives $2386/27$, already exceeding the comparator's upper bound $13031/150$. The minimum at two transitions is only $260/3$, below the constant-order optimum, so the shorter calculation does not certify separation. Both minima occur at $(v,u)=(0,3/2)$. This check establishes a weaker bound than the exact optimum in Theorem 1 while avoiding the auxiliary marker.

![Minimum expected cost at one later date over starting stocks, near the best target in Theorem 1. The two-step calculation dips below the best constant-order cost. With a third step it stays above that cost. These curves lower-bound the projection cost at each target.](figures/window.pdf)

### Reproducible checks

The included scripts compare vertex values with a second demand-tree calculation and test centroid values and area conservation. The general identity is checked at 5,616 rational state, target and marker combinations over 52 laws, including 364 invariant cases. At the minimizing target the full tree through seven transitions has 6,560 nodes counting both initial markers. Its marker and shortage moments agree with a separate two-moment recursion. Writing $s=\mathbb E[i(v-u)]$ and $d=\mathbb E(1-v)^+$, the update on the invariant intervals is
$$
s'=(1-d/2+s)/6,\qquad d'=2s/9 .
$$
Its fixed point $(9/46,1/23)$ reproduces $266/3$ directly from the stage cost.

The all-lead arithmetic is checked at 134 leads through one million. For leads one to three, 24 exact small settings include both unperturbed demands and upward shifts by $\varepsilon$. The code evaluates 12,624 histories, compares recursive and maximum-of-suffix forecasts on 529 states and checks 72 low-label paths with a high demand inserted at each possible position. The counts measure finite verification. The proofs supply the universal quantifiers.

For the fixed law, the tests cover 55,296 one-step comparisons and 41,024 forecasts up to lead 128. A separate calculation of the actual order at $U_L$ follows ten periods from empty, with six initial stocks for the comparator and leads one through four. It checks 41,041 distinct state and time decisions, including 6,982 increases over order two. These comparisons count reachable configurations, without probability weighting.

The cyclic identity was checked on 59,046 strings, including a second walk capable of jumps of size three. Mean-stock increments agree between a forward recursion and an independent count conditioned on the number of demands of 66 for the first 512 steps. At $n=64,512,8192$ the ratios of $\mathbb E S_n^+/n$ to its leading asymptotic term are about $0.612,1.706,1.00002$. The convergence need not be monotone. The accompanying record-time supplement supplies a separate lower bound, $20^{-L}/300$, using suffix maxima and a covariance inequality.

### Tests of the adaptive comparisons

For a third walk with increments $1,0,-1$ of probabilities $1/20,5/20,14/20$ and $p/h=1/5$, a separate implementation checks 28,800 single-period inequalities with fractional stocks and orders, and 66,429 paired paths covering 323,847 window slots. A floating-point recursion gives $b_{16384}=10443$ on this third law. It is a diagnostic of slow convergence.

For the fixed tie weights of Theorem 6, rational arithmetic checks 18,144 conditional comparisons and the weighted suffix representation on 29,520 paths. One control uses a law with $p_0=\Pr(X=0)>0$. At $B_t=X_t=0$ we have $A_t=J_t\ge0$. For a constant slope $\theta$ the residual there pays at least $(1-\theta)\Delta_t^+$. Thus a comparison at $B_t=0$ permits extra credit $\tau\Delta_t^+$ with $\tau=(1-\theta)p_0$. Also $w_{\theta,j}(1)-w_{\theta,j}(0)\ge\tau$ for $j\ge1$, by monotonicity on each increment and the contribution from $X=0$. For the law of Theorem 1, $\theta=9/10$ gives $\bar w_\theta\approx1.94757$ and $\bar w_\theta+\tau(1-\rho)\approx1.98076$, bracketing $61/31$. The finite check at $L=j=17$ gives $\mathbb E w_{\theta,j}(B_L^0)+\tau(1-\rho)>61/31$.

A second implementation uses history-dependent tie slopes. It checks 2,144 finite recursions against explicit future products and 42,880 conditional comparisons with fractional stocks and orders, of which 16,663 bind. It also verifies 16,368 return windows and 1,740 finite projection identities. The lattice calculation tests 1,585 polynomial identities including 78 with nontrivial span, 28,712 terminal ties, 657,403 comparisons with a prepended increment and 2,844 conditional comparisons for the first-tie identity. The fifteen rational bounds used for (K) agree across backward recursion, forward recursion and a third calculation conditioning on the position of the last large demand. The largest is $3633079/94720000$ at lead three.

The [general-demand supplement](GENERAL.md) gives separate controls on the block coefficients, the expected cost of clipping large orders and the one-sided derivatives for an unbounded example. The [bounded-demand checks](BOUNDED.md) compare reflected and reversed killed recursions on $X=3,5,-1$ with probabilities $1/16,1/16,14/16$ and $p/h=10$. They agree on all 1,024 thresholds, including $b_{1024}=266$. In 7,203 tests of the irrational example's length-41 excursion, omitting the reset causes 264 failures and omitting the earlier return terms causes 480. Finite cases test the arguments and do not establish asymptotic rates.

The [projection checks](VARIATION_TESTS.md) include 536,064 lattice identities, 9,180 conditional histories and 32,896 forecast differences for a law with infinite variance. Theorem 9 uses 61 inequalities checked with rational bounds, 14,406 perturbed reflections and 4,356 weighted placements. Theorem 10 has separate tests of 4,455 conditional moments and 2,880 comparisons with a shifted target. The numerical studies do not estimate the fully adaptive cost directly.

## Limitations and external review

The signed projection comparison concerns two one-parameter policy classes. Theorems 5 through 6c use a strict interior kink with positive inventory growth possible. Theorem 7 treats a differentiable interior optimum with an explicit local lower bound on the density. Theorem 6a allows finite-mean demand. The finer classification in Theorem 6b assumes bounded demand. Theorem 6c gives matching smaller rates for specific nonlattice classes. A general multiplicative formula for nonlattice increments, rates at derivative endpoints and for densities vanishing at the order, and the leading constant of the optimized projection gap remain open here. Time-varying targets, hybrid order floors, ordering charges, backorders, supply uncertainty and rounded projections are outside the model. Theorem 9 uses a particular smoothing with an unbounded background component. Theorem 10 does not guarantee a reversal for every downward density jump. These comparisons do not estimate how often reversals occur in operating data.

The first review task is to reconstruct identity (2) from the ordering convention and check the support argument for uniqueness. For Theorem 4, check the history cutoff in (8), the median in (5), and the two signs of the stock error at the reflecting boundary. For Theorems 5 and 6, check the conditional reduction windows, the lattice projection in (H4) and the terminal stock term for unbounded real orders. In Theorem 6a, check the expected order-clipping comparison and the treatment of overlapping return blocks. For Theorems 6b and 6c check the conditional residual bound (R7), the division by the maximum overlap, and the small-stock estimate (R9). In Theorem 7 check the two-period residual in (S6), the error of using actual stock in (S8) and the centered tilt in (S11). For Theorems 11 and 12 check the transform signs, the conditional estimate (H7) and its analogue for the sum. The two proofs use opposite signs for the exponential correction in the bias. A literature review should also check for prior optimized counterexamples in unpublished or newly revised papers. The numerical search that led to the examples was exploratory. No statistical inference or priority claim rests on that search.

## References

1. Willem van Jaarsveld and Joachim Arts (2024). [Projected Inventory-Level Policies for Lost Sales Inventory Systems: Asymptotic Optimality in Two Regimes](https://arxiv.org/abs/2101.07519). Operations Research 72, 1790–1805. DOI 10.1287/opre.2021.0032.
2. David A. Goldberg, Dmitriy A. Katz-Rogozhnikov, Yingdong Lu, Mayank Sharma and Mark S. Squillante (2016). [Asymptotic Optimality of Constant-Order Policies for Lost Sales Inventory Models with Large Lead Times](https://arxiv.org/abs/1211.4063). Mathematics of Operations Research. DOI 10.1287/moor.2015.0760.
3. Linwei Xin and David A. Goldberg (2016). [Optimality Gap of Constant-Order Policies Decays Exponentially in the Lead Time for Lost Sales Models](https://arxiv.org/abs/1409.1499). Operations Research. DOI 10.1287/opre.2016.1514.
4. Poulad Moradi, Joachim Arts and Melvin Drent (2025, revised December 2026). [A Uniform Bound for Projection and Constant Order Policies in the Lost-Sales Inventory System](https://arxiv.org/abs/2504.10132). Version 5, Theorem 1 and Section 4.
5. Shilin Yuan, Xu Guan and Xianghua Jiang (September 2026). [Exponential Asymptotic Optimality of Projected Inventory-Level Policies for Lost-Sales Systems](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7442398). SSRN working paper 7442398. Theorems 1–2, Corollary 1, Lemma 6 and Section 6.
6. A. J. E. M. Janssen and J. S. H. van Leeuwaarden (2005). [Relaxation time for the discrete D/G/1 queue](https://doi.org/10.1007/s11134-005-0857-y). See Theorem 2.3 and equation (25) of the [2004 report](https://pure.tue.nl/ws/files/2059008/581207.pdf).
7. J. F. C. Kingman (1962). [Some inequalities for the queue GI/G/1](https://doi.org/10.1093/biomet/49.3-4.315), Biometrika 49, 315–324. Cited through [3].
