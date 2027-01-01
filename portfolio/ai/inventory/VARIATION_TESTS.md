# Checks for the projection and one-step estimates

All demand laws below are constructed. The exact checks concern finite identities in [Theorem 8](VARIATION.md). The numerical comparisons are diagnostics for the analysis and give no certified finite-lead error bound for either policy. From this study's directory use Python 3.10 or later with assertions enabled. These five scripts use only the standard library and print JSON. The last script takes longer because it repeats the simulation on fresh seeds.

~~~sh
python3 -B scripts/variation.py
python3 -B scripts/variation_tail.py
python3 -B scripts/variation_bias.py
python3 -B scripts/variation_exp.py
python3 -B scripts/variation_paths.py
~~~

## Atoms and all three powers

The [lattice calculation](scripts/variation.py) uses $X=u$ with probability $v/D_0$ and $X=-d$ otherwise. Take $r=u$. All three laws have $\xi=\ln 2$. The sign of $2^{u+d}(uv)^2-(d(D_0-v))^2$ determines whether $\tau$ lies below, at or above $\xi/2$, respectively for a positive, zero or negative sign.

For integer $j\ge0$, calculate
$$
f_n(j)=\Pr(D_n^{\max}\le j),\qquad b_n(j)=\mathbb E B_n^j.
$$
Conditioning on the first increment gives two separate recursions. An attempted negative stock kills the walk for $f_n$ and resets it to zero for $b_n$. The suffix formula predicts $b_n(j+1)-b_n(j)=f_n(j)$. The script checks 536,064 such identities through lead 512 with integer numerators and denominator $D_0^n$.

The stationary mass at $j$ is $2^{-j}/2$ for the first two laws. For the third it is $(2/5)2^{-j}+(4/15)(-1/3)^j$. Substitution in the balance recurrence verifies these formulas. The signed second term is part of a positive probability mass function. Compute $M_n$ by summing $2^{-j}(f_n(j)^2-f_n(j-1)^2)$, with $f_n(-1)=0$. Compute the centered second moments using the stationary masses and exact geometric sums in the region $j\ge dn+2$, where $b_n(j)=j+n\mathbb E X$. All the moment and centering checks use rational arithmetic. Displayed ratios and the scaling by $\rho^n n^{-a}$ are rounded.

| $(u,d,v,D_0)$ | Power $a$ | $\mathbb E G_L(B)^2/M_L$ at $L=512$ | $\mathbb E[(G_L(B)^+)^2]/M_L$ |
| :-- | --: | --: | --: |
| $(1,2,3,7)$ | 3 | 5.70252 | 5.69270 |
| $(1,1,1,3)$ | 1.5 | 5.69227 | 5.68444 |
| $(2,1,1,7)$ | 0.5 | 4.58731 | 4.58681 |

The [record](evidence/variation.json) includes earlier leads. The first and third examples lie near the boundary between powers. Their rescaled $M_L$ values change appreciably over the tested range. The table checks the comparison with the two-walk transform. Step 3 of the continuous-demand proof determines the polynomial powers.

For the same three laws, the script exhausts all histories at the first eight placements, leads one through four and comparison stocks initially $0,1/2,3$. For every history it integrates all future demands through the projected arrival, plus the demand at arrival for (V6). All 9,180 cases satisfy projection feasibility, the position bound, the shortfall comparison, (V6) and (V11) exactly. Dropping $K_t$ breaks 9,178 square identities. Dropping $G_L$ breaks all 9,180. Dropping the conditional shortfall from the lower-bound argument fails in 4,455 cases. Taking the absolute value after averaging instead of evaluating the conditional absolute discrepancy gives a different value 1,479 times.

## Demand without a second moment

The [tail calculation](scripts/variation_tail.py) uses $r=1$ and
$$
\Pr(D=0)=1/3,\qquad \Pr(D=2^k)=2/4^k\quad(k\ge1).
$$
The mean is two and every positive demand size contributes two to the second moment. Since the walk can rise only by one, $\Pr(B\ge j)=q^j$ for integer $j\ge0$, by successive first passages, with $q=e^{-\xi}$ the root in $(1/4,1/2)$ of $q=\mathbb E q^D$. Indeed the probability of ever reaching one solves this equation by first-step conditioning. It is less than one by negative drift and the exponential tail bound.

In the notation above, $M_n=(1-q)\sum_{j\ge0}q^j f_n(j)^2$ by summation over the integer displacement. The script uses exact rational bisection for the root, bounding the series beyond $k=8$ by its remaining mass times $q^{512}$. Stationary masses are rounded outward on a dyadic mesh. For initial stocks through 256 and leads through 128, sizes beyond 256 exceed any possible available stock, so their full mass enters the reset branch. For the stationary sum beyond 256 the omitted nonnegative terms are bounded by $(j+1)^2 2^{-j}$, since $\mathbb E B_n^j\le j+H(r)$ and $H(r)<1$. The tail ratio is below $3/4$.

The [record](evidence/variation_tail.json) gives 32,896 exact forecast difference checks and encloses both ratios at powers of two in intervals with integer endpoints in units of $10^{-10}$. At lead 128 the squared forecast divided by $M_L$ lies between $3.3850477665$ and $3.3850477666$. The analogous positive-part ratio lies between $3.3508882092$ and $3.3508882093$. These quantities test (V3) outside a finite-second-moment model.

## A nonquadratic bias

The [bias check](scripts/variation_bias.py) takes demand exponential with rate 1 or 4, drawing the rate independently each period with weights $w_1=0.4$, $w_4=0.6$. Take $s=3$, $r=\ln(2.2)/3$, $c=0.55-r$, $K=1/c$, $C=11K/12$ and $S=-K/6$. The survival function summed over durations satisfies
$$
1+u(y)=Ky+C+S e^{-sy},\qquad y\ge0 .
$$
To verify this formula substitute the right side into the recursion $T(y)=1+\mathbb E[\mathbf1_{\{D<y+r\}}T(y+r-D)]$. The terms in $e^{-\lambda(y+r)}$ cancel for both rates because $C=K/\lambda-S\lambda/(\lambda-s)$. The remaining exponential coefficient works since $\sum_\lambda w_\lambda\lambda/(\lambda-s)=e^{sr}$. The term left after iterating $n$ times is bounded by $O(1+y+nr)$ times the probability of surviving $n$ steps, which decays exponentially at fixed $y$. This verifies uniqueness among solutions of at most linear growth.

Let $a_\lambda=\mathbb E e^{-\lambda(B+r)}$, $L_B(t)=\mathbb E e^{-tB}$ and $R(t)=\sum_\lambda w_\lambda\lambda/(\lambda-t)$. Integrating the reflected update gives, away from the two poles,
$$
(1-e^{-tr}R(t))L_B(t)=\sum_\lambda w_\lambda a_\lambda\, t/(t-\lambda).
$$
Here $R$ is a rational function obtained from integrating over **truncated** demands. It is not used as a finite exponential moment at $t=3$. The left coefficient vanishes at $s$, so $a_4=a_1/3$. First-moment balance gives $\sum_\lambda w_\lambda a_\lambda/\lambda=c$. Differentiating the display at $s$ gives $L_B(s)$. Second-moment balance gives $2cH(r)=\mathbb E(r-D)^2-2\sum_\lambda w_\lambda a_\lambda/\lambda^2$. Then $\alpha_0=KH(r)+C-1+S L_B(s)$.

A separate calculation takes partial sums of the running-maximum formulas for $H$ and $H'$. On a rate-four Poisson clock, each demand takes either one tick or a geometric number of ticks with success probability $1/4$. Given $j$ ticks needed for $n$ demands, the time $T$ to completion is Erlang with shape $j$ and rate four. If $N$ is Poisson with mean $4t$,
$$
\mathbb E(t-T)^+=t\Pr(N\ge j)-(j/4)\Pr(N\ge j+1).
$$
Evaluate at $t=nr$. The script stops at 420 demands and 1,250 ticks. The [record](evidence/variation_bias.json) includes a Chernoff bound for discarded mathematical terms obtained with $\psi(2)$ for the demand count and a Poisson upper tail at mean $4(420)r$ for the tick count. It excludes arithmetic rounding. Both methods give $H(r)\approx0.22368233227$ and $\alpha_0\approx2.58925174763$.

For lead one take $J=(y-D)^+$ and compare the two decisions on 129 grid points $0\le y\le4$. Direct numerical integration checks the formula for $\mathcal A'$ and the two forecast moments $\mathbb E J,\mathbb E e^{-sJ}$. At the initial empty placement $J=0$ the projection orders about $0.48650145$, while (V12) orders about $0.46719312$. The gradient at the projected order is $S(e^{-sH(r)}-L_B(s))>0$ by strict Jensen. This distinguishes the rules already at a feasible placement. The remaining grid points test the functions without assuming that every input occurs under the policy.

## Exponential demand at long leads

The [decimal calculation](scripts/variation_exp.py) for mean-one exponential demand evaluates both $M_L$ and $\mathbb E g_L(B)^2$. The latter equals $\mathbb E G_L(B)^2/(1-r)^2$. Both quantities refer to forecasts.

For initial level $b>0$, the first time $T$ with $b+S_T\le0$ has probabilities
$$
p_1(b)=e^{-b-r},\qquad
p_j(b)=e^{-b-jr}(b+r)(b+jr)^{j-2}/(j-1)!\quad(j\ge2).
$$
One can verify these by integration in $p_j(b)=\int_0^{b+r}e^{-x}p_{j-1}(b+r-x)\,dx$. Thus $F_L(b)=1-e^{-b}H_L(b)$ for an explicit polynomial $H_L$. The suffix formula gives derivative $F_L(b)$ for $\mathbb E B_L^b$. The difference between this expectation and $b-L(1-r)$ vanishes as $b\to\infty$ since the expected correction is bounded by $\mathbb E(D_L^{\max}-b)^+$. Hence
$$
\mathbb E B_L^b=b-L(1-r)+e^{-b}P_L(b),\qquad P_L-P_L'=H_L .
$$
Use the stationary transform $\mathbb E e^{-tB}=(1-r)t/(t-1+e^{-rt})$, obtained from the reflected one-step update. Taylor coefficients around $t=1,2$ supply the exponentially weighted moments of $B$ needed to integrate the squared forecast. Integrate $F_L^2$ against $\xi e^{-\xi b}$ separately to obtain $M_L$. Results in the [record](evidence/variation_exp.json) use 145 decimal digits. A repeat with 172 digits gave identical displayed entries.

An analytical limit provides a further check. Put $\gamma=r e^{1-r}$, $\tau=1/r-1$ and $C=\gamma/[(1-\gamma)\sqrt{2\pi}\,r^2]$. For $b>0$,
$$
L^{3/2}\gamma^{-L}F_L(b)\longrightarrow C(b+r)e^{\tau b}.
$$
Indeed apply Stirling's formula to $p_j$ and sum over $j>L$, using $(1+b/(jr))^{j-2}\le e^{b/r}$ for a uniform bound by a constant times $(b+r)e^{\tau b}\gamma^j j^{-3/2}$. Here $\xi>2\tau$ since $\ln((1+x)/(1-x))>2x$ for $x=1-r$. Thus dominated convergence applies to the square integrals, including the integral of $F_L$ defining $\Delta$. For $a_0=\xi-2\tau$ the limits after multiplication by $L^3\gamma^{-2L}$ are
$$
\begin{aligned}
M_L&\ \longmapsto\ \xi C^2\left(\frac2{a_0^3}+\frac{2r}{a_0^2}+\frac{r^2}{a_0}\right),\\
\mathbb E g_L(B)^2&\ \longmapsto\
\left(\frac C{1-r}\right)^2
\operatorname{Var}\!\left(\int_0^B(x+r)e^{\tau x}\,dx\right).
\end{aligned}
$$
For $r=1/2$ these limits are about $2694.54$ and $4311.03$. At $L=512$ the corresponding rescaled values are still only $1900.82$ and $2994.39$. For $r=3/4$ the first rescaled value at $512$ is about $157464$ against a limit near $1754791$. Even very long finite leads can give misleading estimates of an asymptotic constant.

## Demand paths and a negative control

The [path check](scripts/variation_paths.py) uses exponential demand of mean one, $r=1/2$, $h=1$ and $p=3/2$. It first checks the two-slot residual payment in (S6). Given a reset at the preceding slot and carry-in $J_t=y$, the conditional payment is $y+e^{-r}(e^{-y-d}-1+y+d)$ at order change $d$. This expression is increasing in $y\ge0$ for $r+d\ge0$. At $y=0$, Taylor's formula gives a lower bound $e^{-4}d^2/2$ for $r+d\le4$. On 2,145 pairs the exact expression agrees with a numerical integral within $10^{-7}$. Omitting the preceding payment breaks the inequality in 14 cases.

The [seeded simulations](evidence/variation_paths.json) compare three estimates of the gain over the constant order. Each trajectory uses common demands across policies. They all start with empty inventory and empty pipelines, discarding 128 slots. Forecasts of the constant-order gradient come from iterating a backward exponential-polynomial recurrence, checked against forward updates of exponentially weighted moments. Those forward updates also evaluate the PIL forecast under the current pipeline.

- The direct estimate uses realized paired costs.
- For PIL the conditional estimate is $(q-r)^2/[2(1-r)]$ at placement. For (S7) with $\epsilon=1/8$, multiply the reduction chosen at placement by $g_L(B)$ there, and subtract the conditional residual at the current arrival. For available stock difference $V=B+r-J-q$ this residual including the full survival multiplier is $e^{-B-r}((V-1)e^V+1)/(1-r)$ by integrating over $0<B+r-D<V$. Here $B$ denotes the comparison stock on the finite path.
- The arrival estimate uses the quadratic bias, giving $((r-q)(J-H(r))-(r-q)^2/2)/(1-r)$ at each arrival.

These comparisons use long-run identities, so exact agreement is not expected over a finite path. The first calculation used 12 seeds with 16,000 retained periods each. For (S7) at lead eight the difference between direct and conditional estimates reached 2.42 standard errors, and the arrival and conditional difference reached 3.02. A second calculation used 36 disjoint seeds with 32,768 retained periods each. All paired differences in the second calculation were within 1.90 standard errors of zero. Standard errors use the sample standard deviation across seed-level differences divided by the square root of the seed count. They serve as diagnostics. The same seed is reused across leads, and there are multiple comparisons.

| Lead | (S7) conditional gain | Direct gain | PIL conditional gain | Direct gain | Reversed sign control, conditional |
| --: | --: | --: | --: | --: | --: |
| 1 | 0.008889 | 0.009107 | 0.023402 | 0.024217 | -0.007196 |
| 2 | 0.005024 | 0.005139 | 0.010568 | 0.011215 | -0.003056 |
| 4 | 0.001773 | 0.001726 | 0.002923 | 0.003022 | -0.000707 |
| 8 | 0.000250 | 0.000239 | — | — | -0.000058 |

The table uses the second calculation. The negative control replaces $g_L$ by $-g_L$ when choosing reductions in (S7). PIL paths were evaluated through lead four. No empirical or operational demand data enter these results.
