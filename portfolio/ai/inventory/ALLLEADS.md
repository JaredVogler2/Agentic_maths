# A single smooth demand law for all positive lead times

Can the strict comparison in Theorem 4 persist at **every** lead after eliminating the demand atoms? This supplement to the [inventory paper](paper.md) gives a constructive example. The density is smooth everywhere and positive on the whole positive half-line. It is sharply concentrated in three narrow regions. The theorem concerns the sign and asymptotic scale of a policy comparison. The example is deliberately extreme.

## Statement and construction

Let $\widehat D$ take values $1,2,66$ with probabilities $1/40,1/40,19/20$. Let $Z$ have density proportional to $\exp(-z^{16}/(1-z^2))$ on $-1<z<1$, zero elsewhere. Let $V$ have density proportional to $\exp(-v-1/v)$ for $v>0$, zero elsewhere. All draws are independent. Fix **one** $0<\delta\le10^{-6}$, with no dependence on the lead. Generate a demand by
$$
D=\begin{cases}
\widehat D+\delta Z,&\text{with probability }1-\delta^2,\\
V,&\text{with probability }\delta^2 .
\end{cases}
\tag{A1}
$$
Use fresh independent draws each period. Both component densities and the mixture are $C^\infty$ on the real line. The second component makes the density positive for every positive demand. Its normalizing integral is at least $e^{-3}$ by restricting to $[1,2]$, so $\mathbb E V\le e^3$. By symmetry and unimodality, $\mathbb E|Z|\le1/2$. Under the indicated coupling $\mathbb E|D-\widehat D|\le\delta/2+(66+e^3)\delta^2\le0.51\delta$.

**Theorem 9.** With $h=25$, $p=1$ and empty initial conditions as in the main paper, there is a unique best constant order $r$ with $|r-2|<\delta/4$. For every positive integer lead $L$,
$$
\inf_{U\ge0} C_{\rm PIL}(U,L)> C_{\rm COP}(r,L)>{\rm OPT}(L).
$$
For each fixed law (A1), both differences are of order
$$
\psi(\tau)^{2L} L^{-3},
\qquad
\psi(z)=\mathbb E e^{z(r-D)},\qquad
\tau=\arg\min_{z\ge0}\psi(z).
$$
Here the infimum covers every real projection target. The projection adjusts the order to hit a single target for **expected** available inventory at arrival. Full adaptation permits general causal orders.

The precision in (A1) is a conservative sufficient choice, with no claim of a largest possible width. The width can exceed ordinary double-precision spacing at all three centers. The long-lead cost differences can still be much too small for simulation. Section A below handles lead one. Section B uses a bound uniform in the width for all longer leads.

### Locating the best constant

Write $H$ for mean stationary stock at a constant order as in [Theorem 7](SMOOTH.md). For $2-\delta/4\le z\le 2+\delta/4$ we have
$$
\mathbb E e^{0.1(z-D)}<0.06,\qquad
\mathbb E e^{3.5(z-D)}<1,\qquad
\mathbb E e^{4(z-D)}>1 .
\tag{A2}
$$
Bounding the small mixing probability by $\delta$, for the first two use the upper bound at argument $t$
$$
e^{3t\delta/2}\left((e^t+1)/40+(19/20)e^{-64t}\right)+\delta e^{t(2+\delta/2)} .
$$
For the last use $(1-\delta)e^{4(1-3\delta/2)}/40$. The derivative at $t=1$ of the transform of $z-D$ is positive, since its contribution from the demand-one component is greater than $0.06$ and losses from all other components total less than $0.01$. Indeed, $x e^x\ge-1/e$ everywhere, and on the demand-66 component $x=z-D<-63$ gives $|xe^x|\le63e^{-63}$.

By the running-maximum formula, denoting independent demands by $D_i$,
$$
H'(z)=\sum_{n\ge1}\Pr(nz>D_1+\cdots+D_n).
$$
Differentiation and continuity on this interval follow by the density and the summable bound $0.06^n$, valid also on a small enlargement. Unimodality and symmetry give $\Pr(Z<-1/4)\le3/8$ and $\Pr(Z<1/4)\ge5/8$. Therefore
$$
\begin{aligned}
H'(2-\delta/4)&\le 1.375/40+\delta+0.06^2/0.94<1/25,\\
H'(2+\delta/4)&\ge(1-\delta)1.625/40>1/25 .
\end{aligned}
$$
The first term is strictly increasing. Thus $H'(r)=1/25$ at an interior $r$, giving the claimed unique minimizer. If $\xi$ is the positive root of $\psi(\xi)=1$, then $3.5<\xi<4$ and $\tau<1<\xi/2$. Theorem 7 gives the second strict comparison and its rate for all sufficiently large leads. Strictness extends to shorter leads. One can implement any longer-lead policy by deciding early and placing those orders later, which preserves arrivals. The constant policy cost is independent of lead in the long run. It remains to compare the best projection with the constant policy.

## A. Lead one by comparison on common demands

Fix any target $U$. Couple the actual projection trajectory with the stationary system of **discrete** demands $\widehat D$ and order two. Denote its stock by $\widehat B_t$. Conditional expectations are given the joint pre-demand history. Future draws are independent of it. The conditional expected available inventory for the actual projection at date $t$ remains $U$ when conditioned at $t-L$. Projection feasibility and the stock bound after (1) of the main paper use only finite mean and nonnegative demands. Thus equation (5) with the discrete reference is unchanged, with discrete discrepancy $\mathcal D_L\ge (1/40)20^{-L}$.

Use the proof of Theorem 4 with $A_t=J_t-\widehat B_t$, $M_t=A_t^-$, $\Delta_t=q_t-2$, $u_0(b)=(1+b)/37$, and $\beta=1/20$. The symbol $M_t$ is local to this section. Put $\epsilon=0.51\delta$. The change of demand adds $\widehat D_t-D_t$ inside the reflected update of the actual system. This changes the next stock by at most $|\widehat D_t-D_t|$. In the two inequalities giving (7) the extra one-period error has expected magnitude at most
$$
\mathbb E[(1+u_0(\widehat B_{t+1}))|\widehat D_t-D_t|]
\le \left(1+\frac{2+\mathbb E\widehat B_t}{37}\right)\epsilon<2\epsilon .
$$
Here $\widehat B_{t+1}\le\widehat B_t+1$ and the coupled current demands are independent of $\widehat B_t$. In particular along any convergent subsequence of expected time averages,
$$
\overline M\le\overline{u_0(\widehat B)\Delta^-}+2\epsilon,\qquad
\overline A\ge\beta R_+-\overline{u_0(\widehat B)\Delta^-}-2\epsilon,
$$
with $R_\pm=\overline{\Delta^\pm}$ and $R=R_++R_-$. All averages can be extracted together by the stock bounds. Equation (8) still applies since the orders are chosen at placement and $\Delta^-\le2$.

Put $G=\overline A-(R_+-R_-)/25$. Exactly as in the lower bound following (8),
$$
\begin{aligned}
G&\ge R/105-\eta_L-2\epsilon,\\
\mathcal D_L&\le G+(26/25) R+2\eta_L+4\epsilon\\
&\le111G+112\eta_L+224\epsilon,\qquad
\eta_L\le\mathcal D_L/2500 .
\end{aligned}
$$
For the last step use $R\le105(G+\eta_L+2\epsilon)$ and the nonnegativity of the right side. Consequently $G\ge\mathcal D_L/125-3\epsilon$.

To compare with the constant order of two on the actual demands, the only remaining change is to subtract $H(2)-\mathbb E\widehat B$, since the demand means cancel in cost differences on the same law. This mean stock change is at most $3\epsilon$ in absolute value. In the running-maximum expectation formula, the difference of the two positive parts at step $n$ is at most the sum of the $n$ absolute demand changes times the indicator that at least one sum of increments is positive. Bound that indicator by the sum of the two exponentials at argument $0.1$. For each changed summand its own exponential factor is at most $e^{0.2}$, the other $n-1$ factors contribute at most $0.06^{n-1}$ in expectation, and the factor $1/n$ cancels the count. Sum the geometric series, using $2e^{0.2}/0.94<3$.

Thus for $L=1$, by inventory balance and optimality of $r$ among constants,
$$
\frac{C_{\rm PIL}(U,L)-C_{\rm COP}(r,L)}{25}
\ge\frac{\mathcal D_L}{125}-6\epsilon
\ge\frac{\mathcal D_L}{250}>0.
\tag{A3}
$$
This estimate is uniform over targets. At much larger leads the absolute smoothing error could exceed the discrete gap, so we next use the actual smooth reference throughout.

## B. Long leads by a uniform residual bound

Use the notation and two-copy transform $M_L$ of [Theorem 7](SMOOTH.md) for the actual smoothed law. In addition to $g_L=P^Lu-\alpha$ with $\alpha=1/25$, use
$$
G_L(b)=\mathbb E B_L^b-H(r),\quad Q_L=\mathbb E[(G_L(B)^+)^2]
$$
for the stationary constant-order stock $B$, independent of the future increments $X=r-D$. We prove for $L\ge2$ that
$$
G_*=\frac{C_{\rm PIL}(U,L)-C_{\rm COP}(r,L)}{25}\ge10^{-6}Q_L.
\tag{A4}
$$
We give explicit slack because constants for a general density in Theorem 7 can diverge as the peaks narrow.

### Two different forecasts

Write $F_L(b)=\Pr(D_L^{\max}<b)$ as in (S3). The difference in the stock forecasts from $b$ and zero is
$$
T_L(b)=\mathbb E(B_L^b-B_L^0)=\mathbb E(b-D_L^{\max})^+.
$$
Then $G_L(B)=T_L(B)-m$, $m=\mathbb E T_L(B)$. By (A2) and a union bound, $\pi_0=\Pr(B=0)\ge1-0.06/0.94>0.935$. Therefore
$$
\pi_0 m\le\mathbb E G_L(B)^-=\mathbb E G_L(B)^+\le\sqrt{1-\pi_0}\sqrt{Q_L}.
$$
Since $G_L(B)^-\le m$, expanding the square gives
$$
\mathbb E T_L(B)^2\le \left(1+\frac{2(1-\pi_0)}{\pi_0^2}\right)Q_L<1.15 Q_L.
$$
A demand-one component has probability at least $1/41$ and increases stock by at least $0.99$. In particular $\Pr(B\ge0.99)\ge1/41$. Such a run for $L$ periods gives $T_L(b)\ge b\,41^{-L}$. Also insert a **single** such step before the comparison. By stationarity and monotonicity,
$$
\mathbb E T_L(B)^2\ge\frac{1}{41}\mathbb E T_L(B+0.99)^2
\ge\frac{0.99^2}{41}\mathbb E F_L(B)^2 .
$$
By (S2), $\Pr(B>b)\le e^{-3.5b}$, so $Q_L\le\mathbb E T_L(B)^2\le\mathbb E B^2<0.164$. Altogether,
$$
Q_L\ge41^{-2L}/50,\qquad e^{-20.4L}\le3\cdot10^{-10}Q_L \quad (L\ge2).
\tag{A5}
$$
In the last step use $41^2 e^{-20.4}<2.4\cdot10^{-6}$ and $50(2.4\cdot10^{-6})^2<3\cdot10^{-10}$. Integrating the stock tail also gives $\mathbb E e^{0.1B}\le 3.5/3.4$ and $\mathbb E[e^{0.1B}\mathbf1_{\{B>6L\}}]\le 2e^{-20.4L}$.

We claim
$$
\mathbb E g_L(B)^2\le60Q_L.
\tag{A6}
$$
For $d>0$, stopping at the first nonpositive step of the smaller walk gives
$$
0\le u(y+d)-u(y)\le 1+u(d)\le (d+65)/60 .
$$
To see the last inequality cap demand at $66+\delta$. This only increases survival. The new mean demand exceeds $r+60$ by (A1), and downward jumps are bounded by 65. Stop the capped walk from $d$ on first reaching the nonpositive half-line or after $n$ steps. Its expected final position is at least $-65$ and at most $d$ minus 60 times expected stopped duration. Let $n$ increase.

The coupled stock distance is $(b-D_L^{\max})^+$. Thus
$$
0\le\Delta_L(b)=P^Lu(b)-P^Lu(0)
\le (65 F_L(b)+T_L(b))/60.
$$
Subtract its stationary mean, take the $L^2$ norm and use the preceding bounds. The resulting squared constant is at most $1.15(65\sqrt{41}/0.99+1)^2/60^2<60$, giving (A6).

On a discrepancy from the empty chain we have $B_L^b=b+S_L>0$. Since $u(y)\le e^{0.1y}0.06/0.94$, we get $\Delta_L(b)\le0.064 e^{0.1b}(0.06)^L$. With $0.06e^{0.6}<0.11$, both $\Delta_L(b)$ on $b\le6L$ and its mean over all stocks are bounded by $0.064(0.11)^L$. Use the larger of these two nonnegative quantities to bound the absolute value of their difference. We get
$$
|g_L(b)|\le0.064(0.11)^L<0.00095\quad(b\le6L),
\qquad |g_L(b)|\le3e^{0.1b}\quad(b\ge0).
\tag{A7}
$$

### A small cost forces a small order change

Suppose $G_*\le10^{-6}Q_L$. We have $\mu=\mathbb E D<64$, $C_{\rm COP}(r,L)/25\le1/2+64/25<4$, and $C_{\rm PIL}(U,L)/25\ge U-\mu$ by the mean availability identity. Thus $U<70$. Write $d_t=q_t-r$, so $|d_t|\le80$. For a nonnegative process let $\langle Y\rangle$ denote its limsup expected time average with the horizon taken first. Put $\phi(y)=\min(y^2/\delta,|y|)$ and $\Phi=\langle\phi(d)\rangle$.

Apply (S5) with the two-period payment in (S6). Conditional on placement with $b=B_{t-L}\le6L$, the event $B_{t-1}=0$ and $X_{t-1}<0$ has probability at least $0.86$. For $L=2$, the demand-66 component at $t-2$ clears comparison stock in this band, so the event has probability at least $0.949^2$. For $L\ge3$ comparison with the empty chain loses at most $e^{0.6L}(0.06)^{L-1}$ in the zero probability, and $\Pr(X<0)>0.949$. On $|x|\le\delta/2$ the density of $X$ is at least $0.012/\delta$. The bump argument has magnitude at most $3/4$ there, its normalizing integral is at most two and its unnormalized height exceeds $0.97$.

Given that reset, take $X_t$ on the side of zero opposite in sign to $d_t$ within distance $w=\min(|d_t|,\delta)/2$ of zero. If $d_t\ne0$, then $R_{t-1}+R_t\ge |d_t|-|X_t|$ by the two cases of (S6). Integration gives
$$
\delta^{-1}\int_0^w(|d_t|-x)\,dx\ge(3/8)\phi(d_t).
$$
The zero case is automatic. Multiplying these bounds and dividing by two for the overlap between pairs gives an expected credit of at least $0.0019\phi(d_t)$ in the time sum, excluding the first comparison date.

Set $c_1=0.00095$. Using (A7), in this band
$$
g_L(b)d_t+2c_1\phi(d_t)\ge c_1\phi(d_t)-\frac{\delta}{4c_1}g_L(b)^2 .
$$
Use the small absolute bound on $g_L$ for $|d_t|\ge\delta$ and complete a square otherwise. The cost of extending the resulting positive term to all stocks and paying for the negative linear term outside the band is at most $500e^{-20.4L}$ per date by the upper tail estimate and $|d_t|\le80$. Thus (A5) and (A6) give
$$
G_*\ge c_1\Phi-\left(\frac{60\delta}{4c_1}+1500\cdot10^{-10}\right)Q_L,
\qquad
\Phi\le17Q_L.
\tag{A8}
$$
All inequalities before the limit are bounds on expected averages. Passing to the upper limit in the first inequality is valid because the right side has only one varying nonnegative average and uniform error bounds.

### Weighting the target discrepancy

Let $Z_t=(B_t-J_t)^+$, $a=U-r-H(r)$ and $I_t=\mathbf1_{\{B_t+X_t>0\}}$. From mean availability and inventory balance, using the position bound after (1) to handle the terminal stock,
$$
G_*=\limsup_{n\to\infty}\left(a-(1+\alpha)n^{-1}\sum_{t=L}^{n-1}\mathbb E d_t\right).
$$
Thus $a\le G_*+(1+\alpha)(\sqrt{\delta\Phi}+\Phi)$ since $|d|\le\sqrt{\delta\phi(d)}+\phi(d)$.

Write $Q=Q_L$, $Y_t=G_L(B_{t-L})^+$ and $b=B_{t-L}$. Stationarity gives $\mathbb E Y_t^2=Q$. Also $Y_t\le T_L(b)\le b$. Since $\max_{j\le L}(-S_j)\ge -S_L$,
$$
T_L(b)\le \mathbb E(b+S_L)^+
\le \frac{10}{e}e^{0.1 b}(0.06)^L .
$$
Here $x^+\le (10/e)e^{0.1x}$ for all $x$. In particular $Y_t<0.045$ in the band. A second bound $T_L(b)\le b\,e^{0.1 b}(0.06)^L$ follows from survival and its necessary positive endpoint. Consequently $\mathbb E Y_t\le (3.5/3.4^2)(0.06)^L<0.0011$ by exponential tail domination. Hence
$$
a^+\mathbb E Y_t
\le 10^{-6}Q\cdot0.0011
 +1.04\left(\sqrt{\delta\Phi}\sqrt Q+0.0011\Phi\right)
<0.024Q .
$$

Put $z_i=d_i^-$, and write $s_i=z_i\mathbf1_{\{z_i\le\delta\}}$, $\ell_i=z_i-s_i$. Thus $s_i^2\le\delta\phi(d_i)$ and $\ell_i\le\phi(d_i)$. Both parts are bounded by $2.01$. For $v_i$ equal to $s_i^2$ or $\ell_i$ with $i\ge L$, condition at $i-L$ where the order is known. By the suffix formula, $\mathbb E[e^{0.1B_i}\mid\mathcal F_{i-L}]\le 3.5/3.4+e^{0.1B_{i-L}}(0.06)^L$. Split at $B_{i-L}=6L$ as in (S8) to obtain
$$
\mathbb E[v_i e^{0.1 B_i}]\le1.05\mathbb E v_i+2C_v e^{-20.4 L},
\qquad C_{s^2}=2.01^2,\quad C_\ell=2.01 .
$$
Here $3.5/3.4+0.11^2<1.05$.

Unroll the shortfall recursion $Z_{i+1}\le I_i(Z_i+z_i)$. Excluding an initial term of vanishing average and mean square for each fixed lead, write the resulting upper bound as $Z_t^s+Z_t^\ell$, with
$$
Z_t^s=\sum_{i=L}^{t-1}s_i\prod_{j=i}^{t-1}I_j,\qquad
Z_t^\ell=\sum_{i=L}^{t-1}\ell_i\prod_{j=i}^{t-1}I_j .
$$
The recursion follows from the Lipschitz property of reflection and $Z_{i+1}=0$ when $I_i=0$. An uninterrupted string of indicators from $i$ through $t-1$ requires positive final unreflected stock and has conditional probability at most $e^{0.1B_i}(0.06)^{t-i}$ given $\mathcal F_i$. For the initial term use $Z_L\le B_L$ and $\mathbb E[B^2 e^{0.1B}]<\infty$. For the small part use square-root moments and $\sum_{j\ge1}0.06^{j/2}<1/3$. For the large part use first moments and $\sum_{j\ge1}0.06^j<0.064$. This gives
$$
\begin{aligned}
\langle (Z^s)^2\rangle&\le(1.05\delta\Phi+2(2.01)^2 e^{-20.4L})/9,\\
\langle Z^\ell\rangle&\le0.064(1.05\Phi+2(2.01)e^{-20.4L}).
\end{aligned}
$$

The target is attained conditionally, so
$$
a=d_t+G_L(B_{t-L})+\mathbb E[J_t-B_t\mid\mathcal F_{t-L}],\qquad t\ge L .
$$
Multiply the resulting bound $Y_t\le a^++z_t+\mathbb E[Z_t\mid\mathcal F_{t-L}]$ by $Y_t$, take expectations and average. On the band, use Cauchy–Schwarz for the small contributions and $Y_t<0.045$ for the large ones. These terms in the upper limit are bounded by
$$
\begin{aligned}
\sqrt Q(\sqrt{\delta\Phi}+\sqrt{\langle(Z^s)^2\rangle})&<0.006Q,\\
0.045(\Phi+\langle Z^\ell\rangle)&<0.82Q .
\end{aligned}
$$
The initial term vanishes by Cauchy–Schwarz. Off the band use $Y_t\le b$, $z_t\le2.01$, and $\mathbb E[Z_t\mid\mathcal F_{t-L}]\le\mathbb E[B_t\mid B_{t-L}=b]\le b+H(r)\le b+1/3.5$. The omitted product is bounded in expectation by
$$
\mathbb E[B(B+2.5)\mathbf1_{\{B>6L\}}]
\le128 e^{-20.4 L}<10^{-6}Q ,
$$
since $(b^2+2.5b)e^{-0.1b}\le400e^{-2}+25e^{-1}<64$. In total $Q<(0.024+0.006+0.82+10^{-6})Q$, impossible by (A5). This proves (A4). Both (A3) and (A4) are uniform in $U$. For fixed $\delta$, the [matched projection estimate](VARIATION.md) gives $Q_L\asymp M_L$ and the target $r+H(r)$ gives an upper bound of order $M_L$ on the optimized gap. Equation (S9) with $\tau<\xi/2$ yields the stated order.

## Checks and interpretation

The [exact audit](scripts/allleads.py) evaluates the numerical inequalities behind both lead ranges with fractions. It bounds exponentials by a positive Taylor sum and geometric tail, using reciprocals for negative arguments. It separately checks the reflected inequalities under perturbation, including changes small enough to disappear under ordinary rounding. A three-atom proxy separately checks the weighted conditional inequality at 4,356 placements through five placement dates, over leads two and three, two forecast centers, three initial comparison stocks and three targets. The shortfall recursion is checked at 13,068 updates. Omitting the conditional shortfall term breaks 691 inequalities. The [record](evidence/allleads.json) includes the test counts. These are checks of individual bounds. They do not simulate policy rankings at tiny gaps.

The construction is an existence result for one fully supported density. It excludes a universal dominance assertion even in this regularity class. It does not establish failure for unimodal, log-concave or empirically fitted demand. The comparison for exponential demand in the preceding supplement illustrates why the direction matters.
