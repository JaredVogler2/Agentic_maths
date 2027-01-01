# An independent lower bound from record times

This companion to [the paper](paper.md) gives a second derivation of strict separation for the fixed law. It uses record times in the constant policy's inventory process. The main paper gives tighter bounds using two stock potentials. Equations (4) to (8) here are local to this supplement. The setup and projection convention are those of the paper through its equation (1). See [the numerical checks](scripts/fixed.py).

**Independent lower bound for the instance of Theorem 4.** Fix $h=25$, $p=1$ and a demand distribution independent of $L$,
$$
\Pr(D=1)=\Pr(D=2)=1/40,\qquad \Pr(D=66)=19/20.
$$
For every integer $L\ge1$ and every fixed projection target $U\ge0$,
$$
C_{\rm PIL}(U,L)-C_{\rm COP}(2,L)\ \ge\ \frac{20^{-L}}{300}. \tag{4}
$$
Thus the infimum cost among constant policies is also strictly lower than the infimum over fixed projection targets. The guarantee shrinks exponentially. It fixes the sign for one instance without suggesting a large percentage saving at long leads.

Two properties pull in opposite directions. Deviating from order two costs money around a jump of the demand distribution. Ordering less when an old backlog is large can sometimes compensate. The first step below bounds the latter benefit, including its dependence on history. The second shows that the projection rule must retain some discrepancy from the constant policy because its forecast of available stock is fixed.

### A comparison on the same demand path

Extend the i.i.d. demands to all integer times. For the policy under comparison set $q_t=0$ before initialization, and put
$$
\Delta_t=q_t-2,\quad X_t=2-D_t,\quad
S_n(t)=\sum_{i=0}^{n-1}X_{t-i},\quad S_0(t)=0 .
$$
Write $x^+=\max(0,x)$ and $x^-=\max(0,-x)$. The stationary ending inventory of constant order two and the earliest maximizing suffix length are
$$
J^0_{t+1}=\max_{n\ge0} S_n(t),\qquad
T_t=\min\{n:S_n(t)=J^0_{t+1}\}.
$$
Negative drift makes the maximum finite almost surely. This stationary cost agrees with the long-run cost from empty by the earlier random-walk argument. The tilted moment $\mathbb E 37^{X_t}<1$ gives
$\Pr(J^0_t\ge r)\le37^{-r}$ for integers $r\ge1$, by stopping the nonnegative supermartingale at first passage or a bounded time and then taking the increasing limit.

The actual ending stock is the maximum of the same suffix sums with $\Delta$ added to each increment, including the empty sum. Evaluating at $T_t$ gives a pathwise inequality,
$$
J_{t+1}-J^0_{t+1}\ \ge\
{\bf1}_{\{X_t\ge0\}}\Delta_t^+-D_t',\qquad
D_t'=\sum_{i\ge0}{\bf1}_{\{T_t>i\}}\Delta_{t-i}^- . \tag{5}
$$
For $T_t>0$ keep the current positive deviation when $X_t\ge0$ and discard other positive terms. When $T_t=0$ and $X_t\ge0$ we must have $X_t=0$, so the one-step suffix gives the displayed positive term. In particular $(J^0_{t+1}-J_{t+1})^+\le D_t'$.

### How much can an old backlog help?

Let $a=1/40$, $\beta=\Pr(X_t\ge0)=1/20$, $z=11/10$ and $g=3/50$. We use $\mathbb E z^{X_t}<g$. Fix $i\ge0$, put $j=t-i$, $m=i+L+1$. The increments in the first $m$ suffix positions, from $t$ back through $j-L$, are independent of the information $\mathcal F_{j-L}$ used to place $q_j$. If $i<T_t\le m$, a strict record occurs at some length $k$ between $i+1$ and $m$. The last step of this record must be $+1$ and the previous partial sum must be nonnegative, by integrality. A union bound and the exponential moment bound give conditional probability at most
$$
a\sum_{k=i+1}^{m}g^{k-1}\le\frac{a g^i}{1-g}.
$$
If $T_t>m$, then $S_m(t)+J^0_{j-L}>0$. Conditional on the entire history through time $j-L-1$, the probability is at most $g^m z^{J^0_{j-L}}$. This history includes the auxiliary negative-time demands if needed. No independence between the old backlog and the order is presumed.

Use $z^{2L}$ on backlogs up to $2L$. For larger ones use $\Delta_j^-\le2$ and the stationary tail. Since $z/37<3/100$, summing over $i$ gives
$$
\begin{aligned}
\mathbb E D_t' &\le \sum_{i\ge0} b_i \mathbb E\Delta_{t-i}^-+\eta_L,\\
b_i&=\frac{a g^i}{1-g}+g^{i+L+1}z^{2L},\\
\eta_L&=\frac{2g^{L+1}}{1-g}\frac{(3/100)^{2L+1}}{1-3/100}.
\end{aligned} \tag{6}
$$
In particular
$$
\sum_i b_i=\frac{a}{(1-g)^2}+\frac{g^{L+1}z^{2L}}{1-g}<1/30,
\qquad
\eta_L<10^{-5}\beta^L .
$$
The two upper bounds are most demanding at $L=1$ since $gz^2<1$ and $g(3/100)^2<\beta$.

### A discrepancy that no fixed target can avoid

Let $W_t^0=2+J_t^0$ and $Y={\bf1}_{\{X_{t-L-1}=1\}}$. For $t\ge L$ the projection rule satisfies $\mathbb E[W_t\mid\mathcal F_{t-L}]=U$. Thus $\operatorname{Cov}(Y,W_t)=0$. In the constant system, couple the two conditional laws given $Y=1$ and $Y=0$ by using identical increments at all other indices. The low demand under $Y=1$ leaves at least one more unit than either alternative immediately after that demand. The difference remains nonnegative thereafter and stays at least one if the next $L$ increments are all nonnegative. Therefore
$$
\operatorname{Cov}(Y,W_t^0)\ge a(1-a)\beta^L,\qquad
\mathbb E|W_t-W_t^0|\ge a\beta^L . \tag{7}
$$
The latter inequality follows by multiplying the availability difference by $Y-a$, whose absolute value is at most $1-a$. The extension before initialization can be included in the history because the policy ignores it.

To combine the estimates, take any subsequence of time horizons along which all the following expected time averages converge, extracting further subsequences when needed. Such averages are bounded for each fixed $L,U$. Write $R_+,R_-$ for the averages of $\Delta_t^+,\Delta_t^-$, $R=R_++R_-$, and $G$ for the limiting cost difference divided by 25. A fixed time shift leaves a limiting average unchanged, and the series in (6) is summable with $\Delta_t^-\le2$. Thus the average of $\mathbb E D_t'$ is at most $R_-/30+\eta_L$. Inventory balance makes $G$ equal to the limiting mean stock difference minus $(R_+-R_-)/25$. The first term in (5) has expectation $\beta\mathbb E\Delta_t^+$ by independence. Hence
$$
G\ge(\beta-1/25) R_++(1/25-1/30) R_- -\eta_L
\ge R/150-\eta_L . \tag{8}
$$

On the other hand $(W_t^0-W_t)^+\le\Delta_t^-+D_{t-1}'$. Applying $|x|=x+2x^-$ to (7) and taking time averages gives
$$
\begin{aligned}
a\beta^L
&\le G+\tfrac{26}{25}(R_+-R_-)+2(1+1/30)R_-+2\eta_L\\
&\le G+\tfrac{26}{25}R+2\eta_L
\le 157G+158\eta_L .
\end{aligned}
$$
Consequently $25G\ge 25(a-158\cdot10^{-5})\beta^L/157>\beta^L/300$. This holds along every limiting subsequence, which proves (4). The argument used the fixed conditional mean, the lead time and the bounds on stocks and orders. It required no stationarity assumption on the projection policy.

## Verification

For the fixed-law proof we checked (5) directly for all 59,049 five-step pairs of demand and order strings with orders in $\{0,2,3\}$. Another enumeration used 88,569 suffixes of lengths two through ten, covering 45 lead and offset pairs. For each pair we formed the exact probability of an earliest maximum beyond the offset as a step function of the old backlog. It changed with the backlog in all 45 cases. All 1,530 jump locations passed the bounds leading to (6). An independent forward recurrence also checked 5,445 suffix and initial-stock combinations. Finally 354,276 pathwise comparisons supported (7) for leads one through nine and six initial stocks. The constants in (8) and the reduction of the bounds to $L=1$ are checked with rational arithmetic.
