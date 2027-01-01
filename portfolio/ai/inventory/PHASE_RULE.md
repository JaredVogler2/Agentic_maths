# A sharp discard rule using the training size alone

[Theorem 26](SIZE.md) fixes a single distribution on the number of training observations set aside. What if that distribution can depend on the available count $n$? An independent choice between **at most two** training sizes then works even for irrational thresholds. We give the exact minimum worst-case discard for both eventual nonincrease and eventual strict decrease.

Keep the model and fitting procedure of [Theorem 25](SIZE.md). Before seeing any observations, choose an integer $J_n$ in $0,\ldots,M$ and fit on the first $n-J_n$ observations. Its law may use $n$ and the cost parameter $\alpha$, and no sample values. Write $F_n=\mathbb E[E_{n-J_n}]$. The guarantee is for every $0<r<\alpha$, every conditional positive-demand law and every fixed positive lead in Theorem 25. As in Theorem 26 the onset may depend on the demand law and the lead.

Set
$$
 \eta=\min(\alpha,1-\alpha),\qquad
 \Delta=\begin{cases}1/b,&\alpha=a/b\text{ in lowest terms},\\
                      0,&\alpha\text{ irrational},\end{cases}
 \qquad c=\frac{1-\Delta}{2}.
$$

**Theorem.** The least possible $M$ for eventual nonincrease is
$$
 M_0=\lceil c/\eta\rceil .
 \tag{J1}
$$
The least possible $M$ for eventual strict decrease is
$$
 M_1=M_0+\mathbf1_{\{\alpha<1/2,\ c/\eta\ \text{integer}\}} .
 \tag{J2}
$$
Both bounds are attained by independent draws with at most two possible values at each $n$. With deterministic choices alone the least maximum discard for eventual nonincrease is $b-1$ at a rational threshold, and no finite bound works at an irrational threshold.

| $\alpha$ | One fixed distribution, Theorem 26 | Law depending on $n$, nonincrease | Law depending on $n$, strict decrease |
|:---|---:|---:|---:|
| $2/7$ | 6 | 2 | 2 |
| $1/3$ | 2 | 1 | 2 |
| $2/3$ | 2 | 1 | 1 |
| $2/5$ | 4 | 1 | 2 |
| $37/100$ | 99 | 2 | 2 |
| $\sqrt2-1$ | No finite bound | 2 | 2 |

These are maximum discards. The objective concerns the expected excess over training and the independent randomization. It does not claim a pathwise improvement or an improvement over fitting all observations at each particular $n$.

## 1. A lower bound from two windows

Write $u_n=\{n\alpha\}$. Put $t=-\log\rho>0$ with $\rho$ from Theorem 25. With $H$ from (N5), for any bounded integer shift $d$,
$$
 \frac{E_{k+d}}{E_k}
 =\exp\big(-dH+t(u_{k+d}-u_k)\big)(1+o(1)).
 \tag{J3}
$$
The error tends to zero uniformly over any fixed finite set of shifts for each fixed $r$. Also $H/t\to0$ as $r\uparrow\alpha$.

Suppose $M<M_0$, so $M\eta<c$. There is a fixed $q>M$ and a fixed $\delta>0$ such that infinitely often
$$
 \min_{0\le j\le M}u_{n+q-j}
 \ \ge\ \max_{0\le j\le M}u_{n-j}+\delta.
 \tag{J4}
$$
Indeed, when $\alpha\le1/2$, end the first window at phase $M\eta$ and the second at $1-\Delta$. Going backward through either window subtracts $\eta$ per step. For $\alpha>1/2$, end the windows at $0$ and $1-\Delta-M\eta$ instead, so backward steps add $\eta$. The gap is $2(c-M\eta)>0$. Rational phases recur exactly, and $q$ may be increased by any multiple of the denominator. In the irrational case perturb the proposed endpoint phases into open intervals with no wrap inside either window and retain a strictly positive gap. By density choose a fixed $q>M$ whose rotation maps part of the first interval into the second. Infinitely many starting phases lie in that open part.

Choose $r<\alpha$ close enough that $(q+M)H<t\delta$. By (J3), eventually on (J4) **every** later cost exceeds every earlier one. This defeats even arbitrary varying mixture weights.

For the extra unit in (J2), suppose $\alpha<1/2$ and $c=M_0\eta$. This implies rationality. Starting at any sufficiently late phase zero, the next $2M_0$ steps rise by $\eta=\alpha$ without wrapping, ending at phase $2c=1-\Delta$. Each of the corresponding costs increases strictly by Theorem 25. The two windows of length $M_0+1$ starting at the first and the middle sample size overlap at just their common middle cost. No mixture from the second window can be cheaper than a mixture from the first. Strict decrease is therefore impossible at this bound.

## 2. Interpolating at a fixed phase

Orient the phases by writing
$$
 v_n=\begin{cases}
 u_n,&\alpha\le1/2,\\
 2c-u_n,&\alpha>1/2.
 \end{cases}
$$
They lie between $0$ and $2c$. A step is ordinary if it adds $\eta$, and a reset if it subtracts $1-\eta$. These are the only steps. Every reset goes from strictly above $c$ to strictly below $c$. Indeed the initial value is at least $1-\eta$ and the final value is at most $\eta-\Delta$. The adjacent cost ratios on ordinary steps and resets tend respectively to $A$ and $B$, where
$$
 (A,B)=
 \begin{cases}
 ((1-r)/(1-\alpha),r/\alpha),&\alpha\le1/2,\\
 (r/\alpha,(1-r)/(1-\alpha)),&\alpha>1/2.
 \end{cases}
$$
Thus $A\ne1$ and $(1-\eta)A+\eta B=1$.

For two sample sizes whose phases bracket $c$, interpolate their costs at $c$. This means choosing the sizes with probabilities giving **mean phase** $c$, just the linear interpolation weights. Computing those probabilities requires no costs or observations.

- At a low phase $v_n<c$, interpolate between $n$ and the most recent earlier high phase $v_{n-j}\ge c$.
- At a high phase $v_n\ge c$, let $s$ be the first index of the current run of high phases. Interpolate between $s-1$ and $s$. If $v_s=c$ use $s$ alone. Hold that same lottery until the next reset.

For example, take $\alpha=37/100$, so $c=0.495$. At $n=100$ the current phase is zero and the preceding phase is $0.63$. Use 99 observations with probability $11/14$, otherwise 100. At $n=101$, the current phase is $0.37$ and the most recent high phase is still at 99. Use 99 observations with probability $25/52$, otherwise 101. At $n=102$, the phase is $0.74$. Use 101 observations with probability $49/74$, otherwise 102. The distributions use only the available count and the threshold.

This defines $F_n$ for all sufficiently large $n$ and one can fit on all data during initialization. A low run has length at most $M_0$, since $(j-1)\eta<c$ at its $j$th step. At $n=s+h$ in a high run, $h\eta\le2c-v_s\le c$. If $v_s>c$ then $h+1\le M_0$. If $v_s=c$ then only the size $s$ is needed and $h\le M_0$. These are exactly the stated delay bounds.

## 3. Why the interpolation works

First suppose $v_n<c$. The older high sample size is $n-j$, followed by one reset and $j-1$ ordinary steps. Put $D=v_{n-j}-v_n=1-j\eta>0$. We claim that eventually
$$
 \frac{E_{n+1}-E_n}{\eta}
 <\frac{E_{n-j}-E_n}{D}.
 \tag{J5}
$$
The next step is ordinary. Divide by $E_n$. Strict inequality between the limiting expressions follows from
$$
 B A^{j-1}\left[1+\frac{1-j\eta}{\eta}(A-1)\right]<1.
$$
If the bracket is nonpositive this is immediate. Otherwise the $j+1$ factors consisting of $B$, $j-1$ copies of $A$ and the bracket have mean one by $(1-\eta)A+\eta B=1$. They are not all equal. The strict arithmetic-geometric mean inequality proves the claim. Only finitely many $j$ occur.

Inequality (J5) puts the next ordinary point strictly below the line from the current low point to the previous high point, extended if necessary. If the next point is still low, joining it to that previous high point lowers the interpolated value at $c$. If the next point reaches or passes $c$, joining it to the current low point also lowers the interpolated value. This argument uses an exact comparison of slopes, allowing phases arbitrarily close to $c$.

At high phases ordinary steps keep the interpolation constant. To check a reset at $n$, the preceding step is ordinary since resets are isolated. The costs along any sufficiently late ordinary run are strictly convex as a sequence, because the second difference divided by its first cost tends to $(A-1)^2>0$. The line through the last two costs therefore lies below the interpolated value at $c$, giving
$$
 F_n\ge E_n-(v_n-c)\frac{E_n-E_{n-1}}{\eta},
 \qquad
 F_{n+1}=E_n+(v_n-c)\frac{E_{n+1}-E_n}{1-\eta}.
$$
The upper bound on $(F_{n+1}-F_n)/[(v_n-c)E_n]$ tends to
$$
 \frac{B-1}{1-\eta}+\frac{1-1/A}{\eta}
 =-\frac{(A-1)^2}{A\eta}<0 .
 \tag{J6}
$$
This gives strict decrease at resets. Together these steps establish (J1).

## 4. Removing the plateaus

Leave all low phases alone. At $n=s+h$ in a high run, let $F_s$ denote the original interpolation and set $\epsilon_s=1/(s+M_0+2)$. Modify the high-phase lottery as follows.

- For $A>1$ use $(1-h\epsilon_s)F_s+h\epsilon_s E_{s-1}$.
- For $A<1$ and $v_s>c$ use $(1-h\epsilon_s)F_s+h\epsilon_s E_s$.
- For $A<1$ and $v_s=c$ use $(1-\epsilon_s)E_s+\epsilon_s E_{s+h}$.

The case distinction uses only which side of $1/2$ contains $\alpha$. Each change is a lottery on at most two sizes. The first high value is unchanged. Every subsequent high value decreases strictly once the ordinary steps have their eventual sign. The change at a final high phase is $o(E_n)$ by (J3) and bounded delays. The strict drop at the reset survives since $v_n-c\ge1-\eta-c>0$ there and (J6) is strictly negative. The first case may need size $s-1$ even when $v_s=c$. This costs one extra unit only if $h=M_0$ is possible, which requires $c/\eta$ to be an integer. This proves (J2).

## 5. Deterministic choices

For a deterministic bounded rule let $m_n=n-J_n$. The increments of $m_n$ belong to a fixed finite set. So do the differences $u_{m_{n+1}}-u_{m_n}$. If positive differences occur infinitely often, (J3) with $r$ sufficiently close to $\alpha$ rules out eventual nonincrease. Otherwise the phases eventually remain constant because each strict drop has a minimum positive size. For irrational $\alpha$ this would force $m_n$ to remain fixed, an impossibility. For rational $\alpha=a/b$, the chosen sizes must eventually have the same residue modulo $b$. This requires maximum discard at least $b-1$. Rounding down to a multiple of $b$ attains the bound, by (J3). $\square$

Even periodic randomized rules of fixed finite period cannot give universal eventual nonincrease at an irrational threshold. To see this, fix one residue of the period $p$, write its weights as $w_j$ and put $g(u)=\sum_j w_j\{u-j\alpha\}$. Comparing $n+p$ to $n$ along this residue by (N5), the leading normalized difference as $r\uparrow\alpha$ is $t[g(u+p\alpha)-g(u)]+O(t^2)$, uniformly in phase, with the training-size limit taken first for each fixed $r$. Density in this residue implies the bracket must be nonpositive away from the jumps. It has integral zero, hence vanishes almost everywhere. This is impossible because $g$ has a nonempty finite set of jumps, which cannot be invariant under an irrational rotation.

[Chernick and Liu](https://doi.org/10.1198/000313002317572835) discuss the saw-toothed behavior of power as sample size changes, and [Thulin](https://arxiv.org/abs/1402.6536v1) treats randomization and split samples for binomial interval coverage. Those issues motivate distinguishing a change to the decision rule from a change to the amount of training data. Here the fitted decision procedure stays fixed. The sample-size choice is independent of the observations.

The [arithmetic tests](scripts/phase_rule.py) check the window obstruction, all interpolation stages and the strict modification on complete rational cycles. They include 6,720 comparisons of the leading factors and 428 finite comparisons on the binomial tail itself. Of these finite comparisons, 320 use exact quadratic arithmetic at $\sqrt2-1$ and $2-\sqrt2$ with $r=1/4$. They do not locate the onset for a fitted inventory policy.
