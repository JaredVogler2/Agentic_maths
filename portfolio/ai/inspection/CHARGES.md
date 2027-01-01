# Exact controls for the unrestricted inspection bound

The script [charges.py](scripts/charges.py) uses integer counts and fractions to check the simulation, the generating functions and the path inequality in the unrestricted tree argument. It does not optimize a schedule. From the study directory, reproduce the [record](evidence/charges.json) with

    python -B scripts/charges.py

The cases below use a specific witness policy of expected cost $A_0$. The corresponding bounds hold for any correct adaptive policy with its own expected cost. Taking an optimum gives $A_0=A$ in the theorem. The finite checks test the mechanism. The proof supplies the uniform statement.

## The simulation

Each of seven small trees has rational edge probabilities, some near zero or one. A terminal may have its own independent success bit, modeling the truth value of an omitted subtree. The policy chooses a route still compatible with its observed bits, prioritizing the most previously established passes and then longer routes. It requests the last unknown bit on that route. A different simulation visits its ancestors first and stops at the first physical failure. Every answer below a known cut comes from a previously sampled full assignment. The script checks that every success has a physically exposed witness, that the true transcript pays for at least its length, and that the number of physical failures never exceeds the number of requests.

The physical exposure of an edge $e$ is equivalent to the event $Q_e$ in (S1). All its strict ancestors pass and the policy requests at least one test in the branch beginning at $e$. The script verifies this equivalence for every edge on every input. It also compares $Q_e$ on **all** assignments agreeing outside the branch, including the edge itself in the branch. Summing over full assignments also gives the equality between expected physical failures and expected total charge $1-p_e$ for each exposed test. A nine-edge chain starts with eight very likely passes and ends with a rare pass. There the unweighted physical cost is about 8.66 times the cost of the policy requesting the last bit first. This rules out using a uniform factor of two on unweighted simulation cost for arbitrary probabilities.

## A rational majorant for the exponential moment

At $e=(v,i)$ let $s_i$ be the success probability from the child, $t_i=p_i s_i$, $\lambda_v=\sum_jt_j$ and $s_v=1-\prod_j(1-t_j)$. Define
$$
R_e=\prod_{j\ne i}(1-t_j/4)^{-1},\qquad
R(\rho)=\prod_{e\in\rho}R_e.
$$
The manuscript's charge satisfies $h_e=\lambda_v-t_i+s_i-s_v$. Thus along a path $\rho$ starting at $v$ and ending at $w$,
$$
\exp(J(\rho)/4)\le \exp((s_w-s_v)/4)R(\rho)
\le \exp((1-s_v)/4)R(\rho).
$$
Define $U_v=\mathbb E[4^{-K_v}\sum_{\rho}R(\rho)]$, summing over all successful paths starting at $v$. In fact $U_v\le s_v/4$. There is equality at a terminal. At an internal node independence and induction give
$$
4U_v \le \sum_i t_i \prod_{j\ne i}\frac{1-3t_j/4}{1-t_j/4}
\le\sum_i t_i\prod_{j\ne i}(1-t_j/2)
=\mathbb E[N2^{1-N}]\le s_v ,
$$
where $N$ counts child branches with a success. Hence the exponential moment in (S2) is at most $s_v e^{-s_v/4}e^{1/4}/4$. The numerical evaluation uses only the rational majorant.

Two generating polynomials are computed at each vertex. The first is $\mathbb E z^{K_v}$. The second is $\mathbb E[z^{K_v}\sum_\rho R(\rho)]$. The recursion multiplies the independent count laws and marks one successful branch at a time. Separately, direct enumeration determines the successful terminal set in each subtree for every complete bit assignment. The script compares every coefficient of both polynomials. Additional local checks cover 1,715 profiles of up to six child branches and 64 symmetric stars through degree 1,024. In 36 stars, replacing $4^{-K}$ by $2^{-K}$ and the proposed rational bound $s/4$ by $s/2$ breaks that bound.

## A rational long-path check

On a successful path $\pi$, let $g_e=(1-p_e)s_i$ and $K$ be the number of reached successful terminals in the entire truncated tree. Set
$$
z_e=\prod_{f\text{ strictly later on }\pi}(1-g_f/(5K)).
$$
Then $\sum_{e\in\pi}g_e z_e=5K(1-\prod_{e\in\pi}(1-g_e/(5K)))\le5K$ by telescoping. On the suffix $\rho$ strictly after $e$, Bernoulli's inequality gives
$$
z_e^{-K}\le\prod_{f\in\rho}(1+g_f/4)
\le e^{J(\rho)/4}\le (4/3)R(\rho).
$$
Indeed $(1-g/(5K))^K\ge1-g/5$, $(1-g/5)(1+g/4)\ge1$ for $0\le g\le1$, and $e^{1/4}\le4/3$. Since $1\le K_i\le K$, this implies
$$
z_e^{-1}\le 4\left(1+4^{-K_i}\prod_{f\in\rho}(1+g_f/4)\right).
$$
For example, if $z_e^{-1}>4$, divide by four and raise to power $K$ to get an upper bound.

The chosen incoming probabilities in the seven assignment models have rational square roots. Consequently (F3) permits an exact upper envelope $\widehat D=\sum_{e\in\pi}(1-p_e)/\sqrt{p_e}\ge D$. Cauchy–Schwarz yields
$$
\widehat D^2/K\le5\sum_{e=(v,i)\in\pi}\frac{1-p_e}{p_i s_i z_e}.
$$
For $e$ to be selected it must be exposed, pass, and have a successful suffix. Bound the suffix's weight by the sum over all successful choices. Independence at $Q_e$ gives
$$
\mathbb E[\mathbf1_{\{e\in\pi\}}z_e^{-1}]\le
4\Pr(Q_e)p_i(s_i+4U_i/3).
$$
Combining proves $\mathbb E[\widehat D^2/K\,;K>0]\le(80/3)\sum_e(1-p_e)\Pr(Q_e)\le(80/3)A_0$, sufficient for (S3). Each bound is checked before and after aggregation in the seven assignment models. The script also tests telescoping and Cauchy on 125 compressed paths up to length 1,024. Along each selected path the child success probability is $1/2$ and an alternate branch keeps the parent success probability at $1/2$. These cases test deterministic inequalities on 34,060 edge positions. They do not require enumerating exponentially many outcomes. Omitting $K$ in the bound on the telescoping sum fails in 44 cases.

## Weighting failed clusters

For a further control, let $B_v$ count failed outgoing edges of reached vertices on failure from $v$. The generating polynomial $P_v(z)=\mathbb E[\mathbf1_{\{K_v=0\}}z^{B_v}]$ is $(1-s_v)z$ at a terminal with its own bit, and zero at a sure terminal. Elsewhere
$$
P_v(z)=\prod_i\big[(1-p_i)z+p_iP_i(z)\big].
$$
Direct enumeration finds each distinct first failure on the routes and checks every root coefficient. Under the normalized weight the adjusted branch probability is $p_iP_i(z)/[(1-p_i)z+p_iP_i(z)]\le p_i$ since $P_i(z)\le z$ for $0<z\le1$. The program checks every reached-cluster probability at $z=1,1/2,3/4,20/21$. These rational values test the law underlying the weighting in (F2). At $z=m/(m+1)$ the same elementary bounds $1-z^B\le\min(1,B/m)$ and $Bz^B\le\min(B,m)$ hold. Ignoring the second weighting changed 186 of the 340 comparisons.

The record's fields ending in _ppm are ratios multiplied by one million and rounded down. They report $U_{\rm root}/s_{\rm root}$, the ratio of expected physical tests to original requests, and the expected squared path envelope divided by $K$ on successes and averaged over all assignments, relative to the original policy cost.
