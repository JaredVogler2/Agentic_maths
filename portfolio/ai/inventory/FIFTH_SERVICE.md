# When one more observation raises the cost in service

The [fifth-observation switch](FIFTH.md) is a comparison **inside the refitted model**. It leaves a practical question. What happens if we actually use that model to order? Here is an example in which the switch raises the long-run cost for every possible next observation. The adverse effect persists even when a manager may retune the target with knowledge of the true law, provided the forecast inside the projection policy stays fixed at the refitted law.

## A conditional learning comparison

Demands are independent over time, with the same true law for the training observations, the fifth observation and every subsequent period. The true law has probabilities $1/4,1/2,1/4$ on $a,a+d,a+6d$ for $a\ge0$ and $d>0$. Assume uncensored observations. Use lead time two, unit holding cost, a penalty of $2.50$ per lost unit and the [continuous-order model](paper.md). Train on four or five observations, each with the same weight. On each training set optimize the constant order (COP) and the projected inventory target (PIL) for independent future demands from the fitted empirical law. Freeze the fitted model at deployment. Compare long-run costs from empty on independent demand from the true law.

**Theorem 18.** Condition on seeing counts $(1,2,1)$ in the first four draws. This event has probability $3/16$. The four-observation fit recovers the true law exactly and selects COP with order $a+d$. After any fifth observation, the five-observation fit selects PIL. Write $z=(y-a)/d$ for the normalized fifth value. The table gives strict lower bounds on the **true per-period cost increase over the original COP**, in units of $d$.

| $z$ | Conditional probability | Any fixed PIL target with the new forecast | Every target whose fitted cost is within $0.001d$ of optimal PIL |
|--:|--:|--:|--:|
| 0 | $1/4$ | 0.040 | 0.120 |
| 1 | $1/2$ | 0.029 | 0.029 |
| 6 | $1/4$ | 0.011 | 0.540 |

The last column includes every optimizer of the refitted model. Even with the indicated optimization error, each such target still beats every constant order **under that fitted model** by Theorem 16. Its conditional expected cost increase in service exceeds $0.1795d$, or **more than 5% of the original cost**. The same target also costs more in service than the optimal four-observation PIL target, for every fifth draw. All lower bounds hold for liminf expected average costs. The target may be chosen separately for each sample history.

The conditioning is important. The original estimate is exactly right on the specified event. For the nearby probabilities $(0.246,0.506,0.248)$ it is wrong, yet Section 4 still gives an increase for every fifth draw and a conditional mean increase above 4%. This does not order the unconditional expected costs at sample sizes four and five. In particular, the result does not say that an extra observation is generally harmful. For related finite-sample effects, [Besbes and Mouchtaki, Section 3.2.2](https://arxiv.org/abs/2107.02742v3) show that adding data can increase out-of-sample regret in the single-period newsvendor. Here each possible fifth draw worsens the conditional comparison, including after retuning the projected target while holding its forecasting law fixed.

## 1. Reducing to three misspecified policies

By [Lemma 16b](FIFTH.md), normalize to $a=0,d=1$. The translation argument also applies when the actual and forecast laws differ. Couple the actual paths by the shift and the forecast windows by that same shift. Starting empty, each order increases by $a$ and the carries agree, so the initial cost difference vanishes in the average. Scaling all quantities multiplies cost by $d$. Any unnormalized target below $a$ orders the target each period, has zero carry and costs more than $5d$ under the true law. This already suffices for all three rows.

Write $P$ for the law that samples uniformly from $(0,1,1,6)$ and $Q_z$ for the law that appends $z$ with equal weight on the five labels. The counts event has probability $12(1/4)^2(1/2)^2=3/16$. The policy choices follow from [Theorem 14](PRICE_TURNS.md) and [Theorem 16](FIFTH.md). At the four-observation optimum, the normalized constant cost $K$ satisfies
$$
 K\le2(0.517626080810)+2.50=3.535252161620.
$$
The optimized PIL cost for $P$ is less than $K+0.028574$. Both comparisons use the factor two from the normalization of the [three-point benchmark](PRICE_TURNS.md).

At placement let $s=(x,v)$ give current stock and the pending order. Let $Q=Q_z$ and let $R$ be either $P$ or $Q$. Write
$$
 F_R(x,v)=\sum_{i,j}R_iR_j L_{ij}(x,v),
 \qquad L_{ij}(x,v)=\max(0,v-j,x+v-i-j).
$$
The transition at target $U$ under first demand $i$ is
$$
 T_i(s,U)=((x-i)^++v,\ U-F_Q(s)).
$$
Write $C_{R\mid Q}(U)$ for the liminf expected average cost of this rule with actual law $R$. With $p=5/2$, [equation (F4)](FORECAST.md) gives
$$
 C_{R\mid Q}(U)=p(\mu_R-U)+
 \liminf_{n\to\infty}\frac1n\sum_{t=0}^{n-1}
 \mathbb E_R\big[F_R(s_t)+p F_Q(s_t)\big]. \tag{S1}
$$
For $R=Q$ the limit exists. The actual mean carry forecast $F_R$ and the forecast $F_Q$ used to order have distinct roles.

## 2. A lower certificate when the two laws differ

We adapt the [affine lower certificate](PRICE_TURNS.md) to (S1). A difficulty is that the continuation coefficient on $F_Q$ can be negative. Grouping forecast terms by demand pairs resolves it.

For finitely many indices $k$ let
$$
 \phi_k(x,v,U)=A_k x+B_k v+C_k+E_k U,\qquad \Phi=\max_k\phi_k.
$$
Choose nonnegative weights $w_{kil}$ with $\sum_l w_{kil}=R_i$ at each $k,i$. The next plane is evaluated at the **unrounded** successor. For each $k$ consider
$$
 F_R+pF_Q+\sum_{i,l}w_{kil}\phi_l(T_i(s,U),U)-\phi_k(s,U). \tag{S2}
$$
With $\eta_k=\sum_{i,l}w_{kil} B_l$, the coefficient of $L_{ij}$ is
$$
 R_iR_j+(p-\eta_k)Q_iQ_j. \tag{S3}
$$
Outside these terms, the only nonlinear parts are $(x-i)^+$ with nonnegative coefficients, since each $A_l\ge0$. The checks below ensure (S3) is nonnegative except possibly for terms that are **affine on the domain**.

- For $R=Q$ we check $\eta_k\le 1+p$.
- For $R=P,z=1$ we check $\eta_k-p<25/36$, the minimum ratio $P_iP_j/(Q_iQ_j)$.
- For $R=P,z=0$ or 6 we check $\eta_k-p<25/32$, a lower bound on the ratio except at $(z,z)$. The term $L_{00}=x+v$ is affine on nonnegative states.
- At $R=P,z=6$ first restrict to $U\le6$. Since $x+v\le U+2\mu_Q=U+5.6$ and $v\le U$, we have $L_{66}=0$. We remove this term **before** bounding the remaining affine expression on the larger simplex.

For $z=6,U>6$ the omitted region is easy. The law $Q_6$ stochastically dominates $P$, so $F_P(s)\ge F_{Q_6}(s)$. Conditional on a placement, mean stock before demand two periods later is $U+F_P(s)-F_{Q_6}(s)\ge U$. Expected holding cost alone is at least $U-2>4$. This handles arbitrary targets there. Section 3 excludes this region for near-optimal targets.

For each term with nonnegative coefficient take a supporting affine function. At a reference state $(x_k,v_k)$ set $b_i=1$ if $i=0$ or $x_k>i$, and zero otherwise. For $(x-i)^+$ take $b_i(x-i)$. For $L_{ij}$ take $b_i(x-i)+v-j$ if $j=0$ or $b_i(x_k-i)+v_k>j$, and zero otherwise. These are lower bounds everywhere on nonnegative states even if a reference coordinate is signed. The affine exception $L_{00}$ uses its exact value. Let the result in (S2) be $c_k+a_k x+b'_k v+e_k U$ and put $m_k=\min(0,a_k,b'_k)$. By [the position bound](POSITION.md), every true state satisfies $x+v\le U+2\mu_Q$. Thus a common lower bound on (S2) is
$$
 \min_k(c_k+2\mu_Qm_k)+U\min_k(e_k+m_k).
$$
Take a maximizing current plane at each state. The expected next maximum dominates the selected next planes. Telescoping and boundedness at fixed $U$ give the claimed lower line on adding $p(\mu_R-U)$.

## 3. Exact comparisons

We use 16 ticks per demand unit. The tick $u$ in the table is an anchor used to propose the planes. The lower line $\alpha+\beta U$ applies to **every** target in its stated domain. Displayed coefficients are rounded to describe the calculation. The [rational file](evidence/fifth_service.json) supplies exact values.

| Actual law | $z$ | $u$ | $\alpha$ | $\beta$ |
|:--|--:|--:|--:|--:|
| $P$ | 0 | 27 | 3.784325 | -0.123141 |
| $P$ | 0 | 28 | 3.531523 | 0.025782 |
| $P$ | 1 | 22 | 3.631043 | -0.049060 |
| $P$ | 1 | 23 | 3.480804 | 0.061919 |
| $P$ | 6 | 21 | 3.730329 | -0.139698 |
| $P$ | 6 | 22 | 3.497744 | 0.037657 |
| $P$ | 0 | 22 | 4.245001 | -0.424671 |
| $P$ | 6 | 52 | 2.342132 | 0.487586 |
| $Q_0$ | 0 | 22 | 3.156433 | 0.037592 |
| $Q_6$ | 6 | 58 | 4.456066 | -0.021343 |
| $Q_6$ | 6 | 61 | 4.272457 | 0.028210 |

For each of the first three pairs minimize the maximum of the two lines by intersecting them. Subtracting $3.535252161620$ gives more than $0.04003$, $0.02937$ and $0.01187$ respectively. Together with the $U>6$ bound this proves the arbitrary-target column.

For the tuned column let $U$ have fitted cost within $0.001$ of the fitted optimum.

- At $z=0$ the feasible target $10/8$ in [Theorem 16](FIFTH.md) gives fitted cost below $3.206634$. The positive-slope line from $Q_0$ at $U=1.38$ exceeds $3.207634$. Hence $U<1.38$. The negative-slope line at tick 22 for actual $P$ gives true cost greater than $K+0.12$.
- At $z=1$ the arbitrary-target bound suffices.
- At $z=6$ the fitted cost at $58/16$ is below $4.378861$ by the rounded upper certificate. The negative-slope $Q_6$ line at $3.56$ exceeds $4.379861$. The positive-slope $Q_6$ line at 6 exceeds the same amount. Thus $3.56<U<6$. The line at tick 52 for actual $P$ gives true cost greater than $K+0.54$.

Averaging the three strict bounds gives more than $(0.120+2\cdot0.029+0.540)/4=0.1795$, which exceeds $K/20$. Also $0.029>0.028574$. This proves both comparisons. $\square$

## 4. What if the four observations do not identify the true law?

Let the true law on $(0,1,6)$ now have probabilities $r=(r_0,r_1,r_6)$, the same in training and in service. Use normalized units. Condition on the same counts event, which has probability $12r_0 r_1^2r_6$. The fitted laws and the fitted choices remain unchanged. Compare each refit to **keeping the original order one**, whether or not it is optimal for the true law.

**Corollary.** Suppose $r_0\le r_6$ and put
$$
 e=\max\{0,\ 1/4-r_0,\ \mu_r-2\},\qquad \mu_r=1-r_0+5r_6 .
$$
For $e\le0.025$ the conditional mean cost increase for the near-optimal refit exceeds
$$
 0.1795-6.102e\ \ge\ 0.02695 .
$$
For $e\le0.005$ every possible fifth draw raises true cost and the conditional mean increase exceeds 4% of the original cost. In this region $r_0,r_6$ lie between $0.225$ and $0.25625$, so the conditioning event has positive probability. The region includes distributions with $r_0<r_6$. For example $(0.246,0.506,0.248)$ has $e=0.004$.

*Proof.* First, the mean holding cost of the original constant order cannot exceed its value under $P$. Its random-walk increments are $+1,0,-5$. Deleting zero steps leaves the infinite supremum unchanged, and the embedded probability of $+1$ is $r_0/(r_0+r_6)\le1/2$. Couple this walk with that under $P$ by the same uniforms. All partial sums are then at most their counterparts under $P$. The mean demand is above one, so this is a stable rate. The additive term $p(\mu_r-1)$ in the original cost changes by the same $p(\mu_r-2)$ as the leading term of (S1).

Next, for $y\ge0$ the expectation of $(y-D)^+$ under $r$ minus that under $P$ is at least $-e$. The difference is piecewise linear, with values $0,r_0-1/4,2-\mu_r$ at $0,1,6$, and constant thereafter. Thus for any piecewise-linear convex nonincreasing function of demand, flat for large demand and with absolute slopes at most $b$, the same difference is at least $-be$. Indeed, the function is a constant plus nonnegative multiples of those hinges totaling at most $b$. This is [the comparison (A6)](ROBUST.md). Replacing the two draws one at a time gives $F_r\ge F_P-2e$.

For every true-law graph used in the tuned column, the checked first-coordinate slopes obey $0\le A_l\le7/2$. Thus $\Phi(T_i(s,U),U)$ is convex and nonincreasing in the first demand $i$, with absolute slopes at most $7/2$. This follows by composing the nondecreasing maximum of affine functions in the first state coordinate with the convex function $(x-i)^++v$. It is constant for $i\ge x$. Replacing the demand law in the expected **next maximum** therefore loses at most $7e/2$. The old expectation under $P$ still dominates the selected next planes in (S2). The genuine state domain, forecast rule and nominal target bounds are unchanged.

Consequently the last column of Theorem 18 remains valid after subtracting $5.5e$ from each entry. Average with fifth-draw probabilities $r$. Using $r_6\ge r_0\ge1/4-e$ gives a strict lower bound
$$
 0.029+0.091r_0+0.511r_6-5.5e
 \ \ge\ 0.1795-6.102e .
$$
For $e\le0.005$, $0.029-5.5e>0$ and the original cost is at most $3.535252161620+2.50e$. The stated percentage follows. $\square$

## 5. Verification and scope

At each anchor use the graph from empty obtained by randomizing the order onto its adjacent ticks with mean preserved. The demand marginal uses $R$ and the order uses $Q$. For (S2) use the resulting joint weights of first demand and next node. The graph is a way to generate choices, with no claim that rounding bounds cost under misspecification. Starting with zero planes, take 40 passes of the affine update in (S2) before subtracting the current plane. Round coefficients to multiples of $2^{-40}$ in tick coordinates. Verification then recomputes the exact residual, independent of convergence. For the separate correctly fitted upper bounds we use (P7) and the rounded bias inequality of [Theorem 16](FIFTH.md). The constants and anchor constraints were chosen after exploration.

Run from the study directory with Python 3.12 and assertions enabled.

~~~sh
python -B scripts/fifth_service.py
python -B scripts/fifth_service_retest.py
~~~

The [first script](scripts/fifth_service.py) recomputes the 11 lower supports and fitted upper bounds over 9,998 graph states in total. The [retest](scripts/fifth_service_retest.py) shares the proposed planes, bias vectors and node lists. It rebuilds transitions and demand-pair coefficients, checks residuals along the three vertex rays, and compares (S1) with direct cost accounting including the boundary term on finite paths. The original cost and one feasible target use the separate checks for [Theorem 14](PRICE_TURNS.md) and [Theorem 16](FIFTH.md).

This is an exploratory mathematical example. The [reported county sales](SALES.md) do not establish the true demand law, a training event of the stated probability, or an increase in actual purchasing costs.
