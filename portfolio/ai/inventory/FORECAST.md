# How a forecast error turns into holding cost

A manager simulates a projected inventory policy with a fitted demand model, then continues to use that model to set orders. Can the cost in service be assured by the simulated cost? We give a sharp bound under an error budget for **demand distributions**. Even with a target that is optimal for its fitted model, a unit of sustained overforecast can cost $L+1$ periods of holding. A second result explains why unconditioned demand histograms are insufficient when demand is correlated.

## Setup

Keep the timing and costs of the [working paper](paper.md). Let $Q$ be a fixed forecast law of finite positive mean on nonnegative demands. The policy always forecasts with independent draws from $Q$. Given the state $s_t$ just before demand, let $F_Q(s_t)$ denote the expected carry just before the order placed now arrives, computed over $L$ such draws. At any target $U\ge0$ place
$$
 q_{t+L}=U-F_Q(s_t).
$$
The system starts empty. By (P2) and (P3) of the [state and target argument](POSITION.md), for **every** nonnegative realized demand path the orders are nonnegative and the sum of the state coordinates is at most $U+L\mu_Q$. This uses feasibility under $Q$ and does not require correct forecasts.

Write $C_{P\mid Q}(U)$ for limsup expected average cost under true independent demand law $P$ of finite mean and this policy. Write $C_Q(U)=C_{Q\mid Q}(U)$. Let $X\sim P$, $Y\sim Q$ be the increasing quantile coupling, obtained by the two inverse distribution functions on one uniform draw. Put
$$
 a=\mathbb E(X-Y)^+,\qquad b=\mathbb E(Y-X)^+.
$$
Thus $a$ measures underforecast and $b$ overforecast. They sum to the Wasserstein distance $W_1(P,Q)$ and $a-b=\mu_P-\mu_Q$. The [one-dimensional identity](https://doi.org/10.1137/1118101) follows by integrating the indicator that a level lies between the two draws. At each level the coupling attains the smallest possible crossing probability, the absolute difference of cumulative probabilities.

## Sharp transport bound

**Theorem 15.** For every fixed target,
$$
 -h(L+1)a-pb
 \ \le\ C_{P\mid Q}(U)-C_Q(U)\
 \le\ pa+h(L+1)b . \tag{F1}
$$
The lower inequality also holds using the liminf expected average. In particular the smallest universal constant for an absolute error bound in $W_1$ is
$$
 K_L=\max\{p,h(L+1)\}.
$$
Neither coefficient in the upper inequality can decrease, even restricting to targets optimal for the forecast law.

*Proof.* Use $A_n^Q$ for the sum of forecasts over the first $n$ placements, as in (P1). Increasing demand at one date by $c\ge0$ leaves the forecast at that date unchanged and reduces only the first coordinate of the next state, by at most $c$. By the state inequality (P1), the entire subsequent sum decreases by an amount in $[0,c]$. Take independent coupled pairs across dates and change one date at a time. This gives
$$
 -a\le \frac{\mathbb E_P A_n^Q-\mathbb E_Q A_n^Q}{n}\le b. \tag{F2}
$$
The last of the $n$ demands cannot affect this sum. Independently of this estimate, at every nonnegative state $s$,
$$
 -La\le F_P(s)-F_Q(s)\le Lb. \tag{F3}
$$
Indeed, running $L$ demands with the given scheduled arrivals is nonincreasing and 1-Lipschitz in each demand for terminal stock.

For clarity, start the cost window at time $L$. Actual lost units at date $j$ equal $D_j-q_j+J_{j+1}-J_j$. The conditional mean of $J_{t+L}$ at placement $t$ equals $F_P(s_t)$, regardless of the order just chosen. Thus the mean expected cost over $n$ periods from $L$ is
$$
 \begin{aligned}
 &p(\mu_P-U)+(h+p)\frac{\mathbb E_P A_n^Q}{n}\\
 &\quad +\frac{h}{n}\sum_{t=0}^{n-1}\mathbb E_P\!\left[F_P(s_t)-F_Q(s_t)\right]
 +\frac{h+p}{n}\mathbb E_P[J_{n+L}-J_L].
 \end{aligned}\tag{F4}
$$
Subtract the corresponding expression with true law $Q$. Both boundary terms vanish by the pathwise state bound. The law $Q$ has a limiting expected average by (P4). The mean-demand change contributes $p(a-b)$. Substituting the **signed** bounds (F2) and (F3) now gives (F1). The same asymptotic statement applies to costs from time zero by bounded expected period costs. $\square$

### Equality on both sides of the forecast

Set $Q$ to constant demand $m>0$. Its target $U=m$ replenishes the full demand and achieves zero long-run cost. All scheduled orders are at most $m$. Write $Z_t=J_t+\sum_{i=t}^{t+L-1}q_i$ for the position before ordering. The forecast is $(Z_t-Lm)^+$. This follows by expanding carry as a maximum of suffix excesses, since every proper suffix of scheduled orders contributes nonpositively. Thus
$$
 q_{t+L}=\min(U,U+Lm-Z_t)
$$
for every $U\le m$. With constant actual demand $d\ge U$ the system orders $U$ throughout and has zero carry. For $0\le d<U$, all orders after the initial empty pipeline are at least $d$. Indeed $Z_L=LU$ and subsequently
$$
 Z_{t+1}=\min(Z_t+U,U+Lm)-d .
$$
Inductively the position is at most $U+Lm-d$ from $L$ on, ensuring the next order covers $d$. The recursion reaches this upper level in finite time, and $L$ periods later all arriving orders equal $d$. The limiting carry is $U+Lm-(L+1)d$.

At $U=m$ the exact deployment cost is therefore
$$
 p(d-m)^++h(L+1)(m-d)^+.
$$
It attains the upper bound for both signs of the error. Both demands are allowed to be strictly positive. For example, with $m=1$, $d=0.99$, $h=1$, $L=12$, a zero nominal cost becomes $0.13$ per period. In a Wasserstein ball of radius $\delta\le m$ around this point forecast, the worst deployed cost at this target is **exactly** $K_L\delta$.

There is a boundary to this result. Fix $0<U<m$. As $d$ approaches $U$ strictly from below, cost tends to $hL(m-U)$, while at $d=U$ cost is zero. Even this single policy can have a discontinuity in the actual demand law **away from** the forecast center. The policy at this smaller target is deliberately suboptimal under $Q$. Theorem 15 compares deployment with its **own** forecast center. It cannot simply be applied between two other environments with a fixed, different forecasting rule.

## A target fitted with an estimated distribution

Suppose $P$ also has positive mean and $U_Q$ has modeled excess cost at most $\eta$ under $Q$. Let $U_P$ minimize $C_P$. Both minima exist by (P4).

**Corollary.** The deployment penalty relative to the best correctly modeled fixed projection satisfies
$$
 C_{P\mid Q}(U_Q)-C_P(U_P)
 \le \eta+(h+p)(L+1)W_1(P,Q). \tag{F5}
$$
The benchmark optimizes the projection family. It imposes no ordering on the actual costs of the two policies.

*Proof.* First compare $C_P(U)$ and $C_Q(U)$ for the same target. Under a common actual path, changing the forecasting rule at one placement from $Q$ to $P$ changes its forecast by $e=F_P(s)-F_Q(s)$. The order changes by $-e$. Keep all subsequent rules equal to $Q$ during this comparison. The resulting change in the sum of subsequent forecasts lies between $-e$ and zero, in either order, by (P1). This is why the signed, unclipped extension of (P1) is useful. Hybrid recursions can leave the feasible region of one model. At the changed placement use a prefix already governed by $P$, so (F3) applies. Summing these comparisons and using (F2) gives
$$
 -(L+1)a\le
 \frac{\mathbb E_P A_n^P-\mathbb E_Q A_n^Q}{n}
 \le (L+1)b .
$$
Apply the correct-model cost formula on each side. In particular
$$
 C_Q(U_P)-C_P(U_P)
 \le [h+(h+p)L]a+pb .
$$
Add (F1) at $U_Q$ and the modeled excess bound. This gives $\eta+(h+p)(L+1)a+[p+h(L+1)]b$, which implies (F5). $\square$

For example, fit $Q$ to $n$ independent **uncensored** demand observations on $[0,B]$ by their empirical distribution. With probability at least $1-\alpha$ the Wasserstein distance is at most
$$
 B\sqrt{\log(2/\alpha)/(2n)}
$$
by the [Dvoretzky–Kiefer–Wolfowitz inequality with Massart's constant](https://doi.org/10.1214/aop/1176990746) and integration on the support. This applies simultaneously to the model error in (F1) at any data-selected target and to (F5). If every observation is zero, set $U_Q=0$. At this degenerate law the same derivation uses the path bound $U$ and the zero target has zero modeled cost. No extra sample is needed for target selection, although solving the empirical model accurately can be costly. These bounds do not solve online learning from censored sales or guarantee the best possible statistical rate.

## Temporal dependence

One can retain a guarantee when the true demand is history dependent by budgeting **conditional** discrepancies. Suppose the nonnegative process has uniformly bounded first moments. Given its past, couple $X_t$ to $Y_t\sim Q$ by the conditional quantile construction with fresh independent uniforms. Each $Y_t$ is independent of the joint past and the sequence $Y$ is independent across dates. Write $a_t=\mathbb E(X_t-Y_t)^+$ and $b_t=\mathbb E(Y_t-X_t)^+$, and use $\bar a,\bar b$ for the respective limsup averages. The bound (F1) remains valid with these two upper averages and true cost under this process.

Indeed (F2) holds pathwise before averaging with the actual sums of positive differences. Replace the first forecast in (F3) by true conditional expected carry. Starting at the actual state, compare the next $L$ actual demands with the next $L$ nominal draws and take expectations. This changes the endpoints of (F3) to $-\sum_{j=t}^{t+L-1}a_j$ and $\sum_{j=t}^{t+L-1}b_j$. Each term occurs at most $L$ times in the average. Shifting the mean-demand window in (F4) changes only finitely many boundary expectations of bounded size. Use the signed bounds before taking limsups.

**Failure with correct one-date histograms.** At $L=1$, let $Q$ give equal mass to zero and one and let $U=1/2$. Before-demand stock $x$ stays in $[0,1]$, and the next stock is $1/2+x/2$ at demand zero and $1/2-x/2$ at demand one. True demand is now a stationary symmetric two-state Markov chain with probability $3/4$ of staying in its current state. Its one-date marginals equal $Q$. Let $x_0,x_1$ be the limiting mean stocks conditional on current demand. The reversed transition probabilities are the same as the forward probabilities, so
$$
 x_0=\tfrac12+\tfrac12(3x_0/4-x_1/4),\qquad
 x_1=\tfrac12+\tfrac12(x_0/4-3x_1/4).
$$
This recursion contracts by a factor $1/2$. The solution is $5/7,3/7$. Mean carry and lost units are $5/14,2/7$, as against $1/4,1/4$ under independent draws. The difference is strictly positive for all $h,p>0$, although the unconditional Wasserstein distance is zero.

## Checks and limits

The [exact checks](scripts/forecast.py) compare direct cost accounting with (F4), change demand and forecast inputs separately, and test correlated examples, deterministic equality and the discontinuity. See the [saved counts](evidence/forecast.json). The proof permits real orders and the exact independent-demand forecast at every state. Rounding, censoring, changing parameters after deployment, a moving target or a different ordering rule require additional analysis. The sharp coefficient in (F1) does not establish sharpness of the statistical bound or of (F5).
