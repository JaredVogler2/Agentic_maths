# When does Whittle scheduling stabilize two classes of status updates?

## Abstract

A scheduler attempts to refresh a fixed fraction of a population each slot. The users belong to two classes with independent transmission successes and increasing costs of stale information. We prove geometric convergence of the deterministic class allocations under the Whittle rule for **every** pair of success probabilities strictly between zero and one, every positive class split and every capacity fraction strictly between zero and one. The allocation proof permits arbitrary interleavings of the two increasing score lists. A one-sided comparison tracks the less reliable class, whose failed transmissions can lose priority. A second, shorter contraction applies locally or from the start under an explicit condition. We give an example where that short contraction fails in the first block. For all sufficiently large populations, finite mean cost under always attempting each user separately suffices for the long-run expected cost per user to be within $O(N^{-1/2})$ of the average-capacity relaxation and within $O(e^{-cN})$ at an interior cut. This growth condition is necessary for any finite objective. For a fixed population with any number of classes and $M$ attempts, the $k$th largest index has all positive moments below $\min(k,M)$. This range is sharp. It gives finite Whittle cost when $M\ge2$. One attempt can fail even for two identical users. For exponential penalties of base $a_i>1$, the individual conditions $a_i(1-p_i)<1$ suffice even with one attempt. A binomial lower bound makes the square-root order sharp against the relaxation. A synchronized example couples one class count to a binomial law to within $2^{-N/10}$ in total variation at every slot, giving a sharp transition profile as links improve. With perfect links synchronization can sustain a $5/126$ relative gap to a feasible optimum at every replication scale.

## Research question

A plant can poll only a fraction of its devices in each slot. One class might incur a linear cost of stale information and another a quadratic cost. If many devices start synchronized, does priority scheduling approach the allocation predicted by relaxing the polling constraint? A positive answer needs control of the dynamics from arbitrary initial configurations. Local stability leaves room for persistent cycles.

Tripathi and Modiano [1] derive the index for general age costs. Maatouk et al. [2] obtain asymptotic optimality under a recurrence assumption. The closest analysis is Kriouile, Assaad and Maatouk [3] for two reliability classes with unweighted age. Appendix B of their manuscript studies earlier failures of the faster class. Their Assumption 1 and Proposition 7 ensure alternating priorities over the relevant ages. Proposition 12 and Appendix J bound allocation changes using earlier attempts. We build on these ideas. Our proof uses a single upper comparison for the less reliable class and a sign constraint forced by a fixed reference cut. Neither step requires the two lists to alternate.

Gast, Gaujal and Yan [4,5] establish the role of global attraction and nonsingularity for finite-state bandits. Hong et al. [6] give exponential guarantees for a policy using two dynamic sets. Yuan, Hu and Jiang [7] use a continuous-age fluid equation. Niño-Mora [8] derives indices with random arrivals and summarizes earlier conditional optimality results. Avrachenkov, Borkar and Shah [9] assume a global attractor for a Lagrangian policy. The priority rule here is the unmodified Whittle rule with fixed per-slot capacity, countably many ages and synchronous transitions.

The candidate contribution concerns how to prove global allocation convergence and control unbounded costs for this rule. Tripathi and Modiano [1, Section V, equation (10)] already give the geometric summability condition for a single source. We study when that same condition suffices under a shared hard capacity. The index, relaxation and general distinction between square-root and exponential rates have established precedents. Our literature search is selective.

## Model and result

There are $N\gamma_k$ users in class $k\in\{1,2\}$, where $\gamma_k>0$ and $\gamma_1+\gamma_2=1$. In each slot at most $N\alpha$ users are selected, with $0<\alpha<1$. The fractions are fixed as $N$ grows through admissible integer multiples. Each selected class-$k$ user succeeds with probability $p_k\in(0,1)$, independently over users and slots. Age $n$ incurs cost $f_k(n)$ before the decision. At the next slot a successful user's age is one, and every other age increases by one. Actions use current ages and past information, with current transmission outcomes revealed only after selection. The cost functions on positive integers are finite, nonnegative, strictly increasing and unbounded. Start from age one or any fixed finite ages.

Let $J_N(\pi)$ be the limsup, as the horizon tends to infinity, of expected total cost divided by horizon and population. Let $J_N^*$ denote its infimum over feasible policies. Define, suppressing the class label within a formula,
$$
F(n)=\sum_{i=1}^n f(i),\qquad
B(n)=p\sum_{j\ge0}(1-p)^j f(n+j),\qquad
W(n)=p\{n B(n+1)-F(n)\}.
$$
Use $F(0)=0$. Our cost bounds assume
$$
B_k(1)=p_k\sum_{j\ge1}(1-p_k)^{j-1} f_k(j)<\infty\qquad(k=1,2). \tag{U1}
$$
This is the mean cost under the geometric age law for a user attempted in every slot. It implies finiteness of every $B_k(n)$ and includes all polynomial costs. The Whittle rule fills capacity in descending order of $W_k(n)$, with class 1 winning equal scores and any tie rule within a cohort. For linear $f_k(n)=w_k n$,
$$
W_k(n)=w_k n\{1+p_k(n-1)/2\}.
$$
Every list is strictly increasing and unbounded. In fact $B(n+1)>f(n)$, and the successive differences of $n B(n+1)-F(n)$ are positive. Its lower bound $f(n+1)-f(1)$ diverges.

### Constructing the cut

A threshold that waits through ages $1,\ldots,m$ then attempts every slot has class attempt mass
$$
r_k(m)=\frac{\gamma_k}{1+p_k m}.
$$
Start with $m_1=m_2=0$. Remove the lowest remaining priority cohort by incrementing the corresponding $m_k$, breaking ties by removing class 2 first. Stop on the first decrease of $\sum_k r_k(m_k)$ to at most $\alpha$. Both lists eventually advance beyond every fixed age, so this takes finitely many steps.

Write $G$ for the vector before this final increment, $H$ for the vector after, $b$ for its class and $\lambda=W_b(H_b)$ for its price. The pivot cohort is $(b,H_b)$. Ages $>H_k$ are higher in the total order, and ages $\le G_k$ are lower. Set
$$
\mu_{3-b}=r_{3-b}(H_{3-b}),\qquad
\mu_b=\alpha-\mu_{3-b}.
$$
Then $r_k(H_k)\le\mu_k\le r_k(G_k)$, with strict upper inequality in the pivot class. Call the cut **interior** if $\mu_b>r_b(H_b)$. Define the single-user price-adjusted cost and the dual bound
$$
g_k=\frac{p_k F_k(H_k)+B_k(H_k+1)+\lambda}{1+p_k H_k},
\qquad
J_{\mathrm{rel}}=\sum_k\gamma_k g_k-\alpha\lambda .
$$

### Theorem 1. All pairs of noisy links

Let $p=\min_i p_i$, $P=\max_i p_i$, $q=1-P$, $L=\max_i H_i$ and $\rho=1-q^L$. The integer $L$ is positive.

1. In the deterministic fluid recursion obtained by replacing each cohort's successes by their conditional means, class attempt masses converge geometrically to $\mu$ from every initial age distribution. The convergence is uniform over initial distributions. Any fixed finite set of age tails converges geometrically as well. For this allocation conclusion one can replace the Whittle scores by any two strictly increasing unbounded lists and use the corresponding reference cut. For an explicit finite $K\ge L$, a recent positive allocation excess contracts by a factor at most $\rho$ every $K+L$ slots after a $2K$-slot transient.
2. For the Whittle scores and costs satisfying (U1), with independent Bernoulli successes and fixed parameters, the following holds for **all sufficiently large admissible populations**.
$$
0\le J_N^*-J_{\mathrm{rel}}\le J_N(W)-J_{\mathrm{rel}}
\le C N^{-1/2}.
$$
At an interior cut the last upper bound improves to $C e^{-cN}$ with $c>0$. Constants may depend on the fixed model. Time tends to infinity at each fixed $N$ before the population grows.

**Population boundary.** If (U1) fails in either class, every policy has infinite cost at every admissible population. Under (U1), $J_N(W)$ is finite for every fixed $N$ with $N\alpha\ge2$. With a single attempt, even two identical users can have infinite optimal cost. The [cost supplement](TAILS.md) proves these statements and the full cost bound of Theorem 1.

The order $N^{-1/2}$ cannot generally be improved for the gap to the relaxation, even for optimal feasible policies. The gap between Whittle and the hard-capacity optimum could be smaller.

### Theorem 2. A shorter block for a different width

A width $A$ of transformed age tails, defined below, satisfies $A(t+L)\le\rho A(t)$ in the fluid model for all sufficiently late $t$, uniformly in the starting distribution. This shorter block bound holds **from time zero** if both classes satisfy
$$
(1-p_k/P)\{\min(\gamma_k,\alpha)-\mu_k\}\le p_k\mu_k. \tag{1}
$$
This includes equal reliabilities. In general the longer block of Theorem 1 gives a weaker initial rate guarantee, and its transient can be long. The short width can increase across a whole initial block without (1). We give a two-slot example below.

### A nonalternating example

Take unit linear costs, $\gamma=(2/5,3/5)$, $p=(3/4,1/2)$ and $\alpha=1/5$. Then
$$
G=(6,7),\quad H=(6,8),\quad
\mu=(4/55,7/55),\quad \lambda=22,\quad J_{\mathrm{rel}}=161/33 .
$$
The slower link satisfies (1) since $4/165<7/110$. In ascending order, $W_1(6)=17.25$ is followed by $W_2(7)=17.5$ and $W_2(8)=22$ before $W_1(7)=22.75$. This violates strict alternation by the pivot. The cut is interior. The short-block contraction guarantee $1-4^{-8}$ is conservative. It gives no assurance of fast transients at this parameter choice.

## Why the relaxation is valid

For one user add a charge $\lambda$ per attempt. Waiting through $m$ ages and then attempting until success gives a renewal cycle with expected length $m+1/p$, expected attempts $1/p$ and expected age cost $F(m)+B(m+1)/p$. Consecutive choices $m=n-1,n$ have the same charged cost exactly when $\lambda=W(n)$. At our price, $m=H_k$ is minimizing for each class. The pivot class can also use $m=G_b$. Splitting that class between its two renewal rules attains the target long-run masses in the average-capacity relaxation, with randomization allowed.

For completeness the renewal comparison extends to any causal choices. Drop the class label and put $h=H+1$. With $g$ as above, define
$$
V(n)=
\begin{cases}
(n-1)g-F(n-1),& n<h,\\
[B(n)+\lambda-g]/p,&n\ge h.
\end{cases}
$$
The expressions agree at $h$ if the first is extended there. In particular $V(1)=0$. For $h>1$, the price inequalities $W(h-1)\le\lambda\le W(h)$ give $B(h)\le g\le B(h+1)$. The same bounds hold for $h=1$ using $0\le\lambda\le W(1)$. Hence $V$ is increasing. The identity $B(n)=p f(n)+(1-p)B(n+1)$ gives
$$
g+V(n)=f(n)+\min\{V(n+1),\ \lambda+(1-p)V(n+1)\}.
\tag{2}
$$
The difference of active and passive actions is $\lambda-pV(n+1)$. It is nonnegative below $h$ and nonpositive from $h$ on. A pivot action has zero difference. Define $d(n,a)\ge0$ as the excess of the chosen action over the minimum in (2).

To justify a lower bound without any stability assumption on competing policies, cap $f$ at $f(R)$, retain $h,\lambda$, and recompute the same $g_R,V_R$. This bias is bounded for fixed $R$. The prescribed action still gives equality in its own recursion. For large $R$, $V_R$ is nondecreasing since $g_R\to g>f(h-1)$ when $h>1$ and the capped $B_R$ is nondecreasing. The largest possible one-step advantage from changing the action is bounded by the sign errors at $h-1$ and $h$, omitting $h-1$ when $h=1$. These errors vanish by pointwise convergence. Sum the resulting inequality over time and users, telescope the bounded bias, apply the capacity constraint and then let $R$ grow. As the actual cost dominates each capped cost, this proves $J_N^*\ge J_{\mathrm{rel}}$. For Whittle we use the uncapped equality at finite horizons. The nonnegative bias permits a one-sided upper bound even when its expectation grows with time.

## A comparison for the dynamics

Let $T_{k,j}(t)$ be the mass of class $k$ strictly older than $j$, measured as a fraction of the whole population. In particular $T_{k,0}=\gamma_k$. Write $a_k(t)$ for the mass attempted in class $k$. Older users within the same class are served first, so
$$
T_{k,j}(t+1)=T_{k,j-1}(t)-
 p_k\min\{T_{k,j-1}(t),a_k(t)\}+\xi_{k,j}(t),\qquad j\ge1 .
\tag{3}
$$
Here $\xi=0$ for the fluid system. In the finite system it is expected minus actual successful mass among the attempted users in this tail. This recursion also covers a cohort served partially now and passed over in a later slot.

Set $e=a_1-\mu_1=\mu_2-a_2$ and $D(0)=0$, $D(t+1)=D(t)+e(t)$. Omit the slot argument when unambiguous. Since a user below the pivot is never selected while a higher user remains idle,
$$
\begin{aligned}
e&\le \max\{T_{1,H_1}-\mu_1,\ \mu_2-T_{2,G_2}\},\\
e&\ge \min\{T_{1,G_1}-\mu_1,\ \mu_2-T_{2,H_2}\}.
\end{aligned}\tag{4}
$$
For instance, serving more than $T_{1,H_1}$ in class 1 requires serving all class-2 users above $G_2$. This includes the pivot if it belongs to class 2. Interchanging the two classes gives the other direction.

### Reference tails and the actual service boundary

At the constant attempted masses $\mu_i$, recursion (3) with zero noise gives
$$
T^*_{i,j}=\gamma_i-jp_i\mu_i\quad(0\le j\le H_i),\qquad
T^*_{i,H_i+d}=(1-p_i)^d T^*_{i,H_i}\quad(d\ge0).
$$
Indeed the tails immediately preceding the first $H_i$ updates are at least $\mu_i$, and $T^*_{i,H_i}\le\mu_i\le T^*_{i,G_i}$ by the cut inequalities. For the nonpivot class both inequalities are equalities. Filling the pivot as prescribed by $\mu_b$ therefore makes this distribution a fixed point.

In the next argument alone, relabel the classes so that $p_1=p\le p_2=P$. Keep precedence on equal scores attached to the original classes. Equations (3) and (4) hold in either labeling, using the corresponding sign for $e$. Write $X_{i,j}=T_{i,j-1}-T_{i,j}$ for the mass exactly at age $j\ge1$.

At slot $t$ consider the lowest-ranked cohort receiving positive service. This **actual boundary** exists even on infinite support. Each list is strictly increasing and unbounded, so only finitely many ranks lie below any occupied rank. Let $j$ count class-1 ages at or below the boundary and $k$ count class-2 ages strictly below it, including empty cohorts. Then $T_{1,j}(t)\le a_1(t)$ and $T_{2,k}(t)\ge a_2(t)$. For any other state with the same class masses, denoted by tildes,
$$
\widetilde a_1\le
\max\{\widetilde T_{1,j},\ \alpha-\widetilde T_{2,k}\}. \tag{5}
$$
If class 1 receives more than its mass above $j$, every class-2 cohort above $k$ must be exhausted. The unequal conventions at the boundary ensure that each such class-2 cohort outranks the extra class-1 attempts, whichever class supplied the boundary.

### Uniformly bounding the boundary ages

Define
$$
B=\lfloor1/(p\alpha)\rfloor+1,\qquad
\ell(b)=\max\{n: W_i(n)\le\max_h W_h(b)\text{ for some }i\},
$$
$$
R=\ell(B),\qquad K=\max\{L,\ell(R+B)\}.
$$
The maxima are finite, and $K\ge R+B$. In the fluid system, at any $t\ge B$ the total mass older than $R+B$ is strictly less than $\alpha$. Otherwise at every one of the preceding $B$ slots at least $\alpha$ mass was older than $R$, since $T_{i,d+1}(u+1)\le T_{i,d}(u)$. These ages outrank all ages through $B$. Every attempt in the block must therefore be at an age above $B$. Mass reset within that block cannot be selected again in the block. Total successful mass is at most one, contradicting $Bp\alpha>1$.

Consequently some selected mass has age at most $R+B$. The score at the actual boundary is no higher than $\max_i W_i(R+B)$, giving $j,k\le K$ uniformly in the initial age distribution.

## Global convergence without an alternating order

### A one-sided averaging inequality

Write $U_t=\max_{t-K\le v\le t} a_1(v)$. The key fluid estimate is
$$
a_1(t+1)\le q\,a_1(t)+P U_t\qquad(t\ge2K). \tag{6}
$$
Apply (5) at the next slot with the actual boundary $j,k$ from slot $t$.

For the first candidate, take any $t\ge K$ and $1\le j\le K$ as ensured by the boundary estimate. The mass now at age $j$ came from successes at slot $t-j$ and could have decreased since. Thus $X_{1,j}(t)\le p a_1(t-j)\le pU_t$. If $T_{1,j-1}(t)\ge a_1(t)$ then
$$
T_{1,j}(t+1)=T_{1,j}(t)+X_{1,j}(t)-p a_1(t)
\le(1-p)a_1(t)+p U_t.
$$
If the preceding tail is smaller than $a_1(t)$, the new tail is at most $(1-p)a_1(t)$. For $j=0$ the tail is constant and $a_1(t)=\gamma_1$. In all cases the bound in (6) follows for this candidate since $p\le P$ and $a_1(t)\le U_t$.

For the second candidate, initially use just $T_{2,k}(t+1)\ge q a_2(t)$ from (3) and $T_{2,k}(t)\ge a_2(t)$. This holds also at $k=0$. Using $U_t\le\alpha$ for the first candidate gives
$$
a_2(t+1)\ge q a_2(t)\qquad(t\ge K).
$$

Now fix $t\ge2K$ and $k\ge1$ at its actual boundary. The class-2 cohort at age $k$ still has its entire initial mass $P a_2(t-k)$. To see why, follow it from age one at $t-k+1$. If it had positive service at some earlier slot $u$ at age $d$, then $T_{2,d}(u)<a_2(u)$ and hence
$$
T_{2,d+1}(u+1)=q T_{2,d}(u)<q a_2(u)\le a_2(u+1).
$$
Strictness propagates until slot $t$, contradicting $T_{2,k}(t)\ge a_2(t)$. Here $q>0$ is essential. The argument concerns an entire currently idle cohort. It imposes no rule for ordering individuals within a split cohort.

Thus $T_{2,k-1}(t)\ge a_2(t)+P a_2(t-k)$ and
$$
T_{2,k}(t+1)\ge q a_2(t)+P a_2(t-k)\ge q a_2(t)+P(\alpha-U_t).
$$
For $k=0$ use $\alpha-\gamma_2\le a_1(t)$. This proves (6) for the second candidate. No persistence of priority for the less reliable class was assumed.

### Why the excess has to fall

Let $Z_t=\max\{0,e(t-K),\ldots,e(t)\}$. Equation (6) implies $e(t+1)\le q e(t)+P Z_t$, so $Z_t$ is nonincreasing from $2K$ onward. Moreover **every $L+1$ consecutive slots contain a nonpositive excess**. Indeed, if the $L$ slots preceding $u$ have positive excess, class 1 received more than $\mu_1$ throughout and class 2 less than $\mu_2$. The map $x-p_i\min(x,a)$ is increasing in $x$ and nonincreasing in $a$. Unroll (3) from depth zero through $H_1$ and $G_2$. Then $T_{1,H_1}(u)\le T^*_{1,H_1}$ and $T_{2,G_2}(u)\ge T^*_{2,G_2}$. The upper bound in (4) gives $e(u)\le0$.

Fix $b\ge2K$. For any $u$ from $b+L$ through $b+L+K$, take such a slot $v\in[u-L,u]$. As $v\ge b$, iteration from $v$ gives
$$
e(u)\le (1-q^{u-v}) Z_b\le \rho Z_b,\qquad
Z_{b+K+L}\le\rho Z_b. \tag{7}
$$
For the other direction, the last $L$ allocations in class 1 were at most $\mu_1+Z_{t-1}$ and in class 2 at least $\mu_2-Z_{t-1}$. The update map is 1-Lipschitz in its first argument and $p_i$-Lipschitz in its second. Unrolling from depth zero in the lower bound of (4) yields
$$
e(t)\ge-LP Z_{t-1}\qquad(t\ge K+1).
$$
Since $Z_t\le1$, these bounds give uniform geometric convergence of both allocations. Applying (3) at any fixed depth proves the same for the tails. This proves the first assertion of Theorem 1.

### Failed attempts can lose priority even after the transient

Let $\gamma=(2/5,3/5)$, $\alpha=1/5$, $p_1=1/8$ and $p_2=63/64$. Take linear weights $(4,1)$ and start all users at age one at slot zero. The reference vectors are $G=(12,13)$, $H=(13,13)$ and $\mu=(691/4415,192/4415)$. Here $B=41$ and $K=122$. Beyond the initial $2K$ slots, class-1 attempted mass is about $0.1645483833$ at slot 251 and $0.1432162036$ at 252. Exact arithmetic gives
$$
0.00076363<(1-p_1)a_1(251)-a_1(252)<0.00076364 .
$$
Even with favorable ordering inside ties there is insufficient room to retry every class-1 failure. This is why the intact cohort argument was confined to class 2. With $q=1/64$ and $L=13$, the global factor $1-64^{-13}$ gives little information about the speed of this transient.

## A shorter contraction after the transient

Return to the original class labels and the corresponding $e,D$. Put $\varepsilon_0=\min_k p_k\mu_k>0$. We will prove the short bound for any block on which either (1) holds or $|e(t)|\le\varepsilon_0$ at every step.

### Width and one-step bounds

For $d\in\{G_k,H_k\}$ and $0\le j\le d$, define
$$
b_{k,j}^{d}=\mu_k[1+p_k(d-j)],\qquad
R_{k,j}^{d}=D+s_k(T_{k,j}-b_{k,j}^{d})/p_k,\qquad (s_1,s_2)=(1,-1).
$$
Use each of the indicated $j$ values to form the endpoints
$$
\begin{aligned}
M&=\max\{D, R_{1,j}^{H_1}, R_{2,j}^{G_2}\},\\
m&=\min\{D, R_{1,j}^{G_1}, R_{2,j}^{H_2}\},\qquad A=M-m.
\end{aligned}
$$
The width $A$ is bounded uniformly over all states because the common $D$ cancels and all tails lie in $[0,1]$. At $j=0$ the upper candidates are at most $D$ and the lower candidates at least $D$, by the bracketing of $\mu$. Equation (4) yields
$$
P(m-D)\le e\le P(M-D). \tag{8}
$$
Consequently $D'=D+e$ lies between $qD+Pm$ and $qD+PM$.

Consider one deterministic update before adding noise. Put $r=R_{k,j-1}^d$ and $b=b_{k,j-1}^d$ for $j\ge1$. Expanding the two branches in (3) gives the new transformed value
$$
\begin{cases}
\max\{r,(1-p_1)r+p_1D+e-(b-\mu_1)\},&k=1,\\
\min\{r,(1-p_2)r+p_2D+e+(b-\mu_2)\},&k=2 .
\end{cases}\tag{9}
$$
For the class-1 upper candidates $b-\mu_1\ge p_1\mu_1$. Also $e\le E_1=\min(\gamma_1,\alpha)-\mu_1$. Under (1), for $z=M-D\ge0$,
$$
e-p_1z\le\min(E_1,Pz)-p_1z\le(1-p_1/P)E_1\le p_1\mu_1.
$$
If (1) is unavailable but $|e|\le\varepsilon_0$, use $e-p_1z\le |e|\le p_1\mu_1$ directly. Thus (9) is at most $(1-p_1)r+p_1 M$, which is at most $qr+PM$ since $r\le M$. A class-2 upper candidate is at most $r$, also at most $qr+PM$. For the lower set use $-e\le E_2$ and $z=D-m$ in exactly the inequality just proved for a generic $p_k,E_k$. The class-2 minimum is bounded below by $(1-p_2)r+p_2m\ge qr+Pm$. The class-1 maximum is at least $r\ge qr+Pm$. The same local alternative applies here. This is the sole use of (1).

### Block contraction

Let $\eta_t=\max_{k,1\le j\le L}|\xi_{k,j}(t)|/p_k$. Noise moves each candidate by at most $\eta_t$. In one step $m$ can fall and $M$ can rise by at most $\eta_t$ each. Start a block at slot $s$. For $0\le u\le L$ every upper candidate with index $j\le u$, as well as $D$, is bounded at time $s+u$ by
$$
q^u D(s)+(1-q^u) M(s)+\sum_{v=0}^{u-1}\eta_{s+v}.
$$
Induct on $u$. The bound at index zero follows from the bound on $D$. Each other candidate inherits weight at least $q$ on its predecessor at index $j-1$ as proved above. The current upper endpoint in that recursion is at most $M(s)$ plus the noise already accumulated. This proves the induction including the new noise. The lower bound uses $m(s)$ instead of $M(s)$ and subtracts the noise. At $u=L$ all candidates have been reached. Hence
$$
A(s+L)\le (1-q^L)A(s)+2\sum_{v=0}^{L-1}\eta_{s+v}.\tag{10}
$$
For the fluid system, (7) and the lower bound on $e$ give a uniform finite time after which $|e|\le\varepsilon_0$ always holds. Thus (10) proves Theorem 2 with zero innovations. Under (1) it applies at once.

### An initial block where the width increases

Take equal class fractions, linear weights $(1,9/10)$, $p_1=1/4$, $p_2=15/16$ and $\alpha=35/69$. The cut is
$$
G=(2,1),\quad H=(2,2),\quad \mu=(1/3,4/23).
$$
Condition (1) fails in class 1. Put masses $(7,23,60)/180$ and $(68,1)/138$ at consecutive ages starting from one in the two classes. The first two class-1 allocations are $1/2$ and $83/240$. Direct substitution gives
$$
A(0)=8/45,\qquad A(1)=13/60,\qquad A(2)=43/240.
$$
Thus $A(L)/A(0)=129/128>1$. The example rules out simply applying the short-block contraction from time zero in every model.

## Finite populations

### Fixed-tolerance concentration from a fluid restart

For two tail profiles with the same class fractions, set $d=\sup_{i,j}|T_{i,j}-\widetilde T_{i,j}|$. At the actual boundary of the first profile, both candidates on the right side of (5) evaluated on that first profile are at most $a_1$. Replacing its tails by the other profile's changes either candidate by at most $d$. Interchanging the two profiles gives
$$
|a_1-\widetilde a_1|=|a_2-\widetilde a_2|\le d.
$$
The argument works with either class labeling. Start a deterministic fluid trajectory at the current finite-population profile. With $\omega_t=\sup_{i\in\{1,2\},\,j\ge1}|\xi_{i,j}(t)|$, equation (3) bounds the distance at the next step by
$$
d_{t+1}\le(1+P)d_t+\omega_t . \tag{11}
$$

Conditional on the choices, the attempted users in a class can be ordered by decreasing age. The innovation at any depth is a centered sum over a prefix, divided by $N$, up to sign. There are at most $N$ nonempty prefix lengths per class. Hoeffding's inequality and a union bound therefore give $\Pr(\omega_t>x)\le 4N\exp(-2Nx^2)$. The factor $N$ is harmless at **fixed tolerance**.

For any $\varepsilon>0$ and any fixed finite set of depths choose $h$ so that every fluid trajectory at step $h$ has allocation and these tail errors at most $\varepsilon/2$ by Theorem 1's first assertion. For $t\ge h$ restart at slot $t-h$. If all $h$ innovations satisfy
$$
\omega_v\le\frac{\varepsilon}{2\sum_{j=0}^{h-1}(1+P)^j},
$$
(11) and the allocation comparison bound the additional errors by $\varepsilon/2$. Thus at each sufficiently late time the probability that any specified error exceeds $\varepsilon$ is at most $C_\varepsilon e^{-c_\varepsilon N}$. The bound is uniform over initial states. No invariant distribution is needed.

### Mean errors at the square-root scale

Here use only the first $L$ depths. The innovations from (10) satisfy
$$
\Pr(\eta_t>x)\le4L\exp(-2Np^2 x^2),\qquad
\mathbb E\eta_t=O(N^{-1/2}).
$$
The expectation follows by integration. With probability at least $1-Ce^{-cN}$ at every sufficiently late block start, all $L$ steps have $|e|\le\varepsilon_0$ by the preceding comparison. On that event (10) holds, and on the complement the width has a universal finite bound. Taking expectations yields
$$
\mathbb E A(t+L)\le \rho\,\mathbb E A(t)+O(N^{-1/2})+O(e^{-cN}).
$$
Iterate along each residue class modulo $L$. Since $\rho<1$, the long-time upper limit of the expected width is $O(N^{-1/2})$. Equation (8) transfers this bound to the absolute allocation errors. Equation (3) then gives the same for each fixed tail depth, using the binomial estimate for its finitely many additional innovations. All long-time bounds take time large for each fixed $N$ before considering population size. The appendix gives another route by bounding perturbations of the long block itself.

### Uniform control of very old users

Write $u=p_{\min}$. Choose a fixed integer $B_0$ so large that, uniformly in admissible $N$,
$$
\Pr\{\operatorname{Bin}(B_0N\alpha,u)\le N\}\le u/2 .
$$
For example $B_0\alpha u\ge\max\{2,8\ln(2/u)\}$ suffices by the binomial lower-tail estimate $\exp(-B_0N\alpha u/8)$. Choose $a_0$ with both class scores at $a_0$ above all scores at ages up to $B_0$. Fix any user at age at least $a_0$. If it goes unselected for the next $B_0$ slots, all selected users have ages strictly above $B_0$ when selected. Each can then succeed at most once during this block. The total number of successes in a full-capacity block stochastically dominates the displayed binomial by coupling the independent attempt uniforms. Thus the probability of going unselected throughout is at most $u/2$, conditional on the starting history. If selected, the chance of failure on the first such attempt contributes at most $1-u$ to the probability of no reset. The combined chance of no reset throughout the block is at most $1-u/2$.

From age-one initialization, age at least $a_0+jB_0$ requires $j$ consecutive such blocks without a reset, by looking back $jB_0$ slots. This gives a geometric tail uniform in $N$ and time. Fixed other initial ages only require enlarging the starting bound for each $N$. More explicitly, on paths with a reset the same backward bound applies, and for any fixed $N$ the contribution of paths with no reset since initialization to any polynomial moment tends to zero by the block estimate. Thus long-time limsup moments of every fixed order are bounded uniformly in $N$.

### From action errors to cost

Let $U=\sum_k T_{k,H_k}$ and $Z=\sum_k T_{k,G_k}$. The fraction of users left idle above the pivot or selected below it is exactly
$$
(U-\alpha)^++(\alpha-Z)^+ .
$$
At the fixed distribution, $U^*\le\alpha< Z^*$. The first inequality is strict at an interior cut. The finite-tail estimates therefore give a long-time mean error fraction $O(N^{-1/2})$, dropping to an exponentially small probability of any error for an interior cut. Users tied in score with the pivot can have zero loss even if counted as errors.

To handle the size of the Bellman losses, pick a fixed score larger than both $W_k(H_k+1)$. If anyone above that score is idle, then $\sum_k T_{k,H_k+1}\ge\alpha$. Yet
$$
\sum_k T^*_{k,H_k+1}
=\sum_k(1-p_k)T^*_{k,H_k}<\alpha .
$$
This event is exponentially rare. Off the event, every decision with positive loss involves a bounded age. Under the additional assumption of at most polynomial cost growth, the per-user average of $d(n,a)$ has a bounded long-time second moment by the polynomial growth of $V$, Jensen's inequality and the preceding age bound. Cauchy–Schwarz makes the contribution of the rare event exponentially small. In this special case the endpoint bias divided by the horizon vanishes in expectation.

### Cost control at the summability boundary

Here is the argument under (U1) alone. See the [cost supplement](TAILS.md) for the proofs. A user attempted in every slot has age stochastically no larger than under any policy. Its limiting geometric law makes (U1) necessary. For sufficiency, sum (2) over the actual actions. Since capacity is filled, the expected cost per user through horizon $T$ is $J_{\rm rel}$ plus the mean Bellman loss and the initial bias minus the expected final bias, the last two quantities divided by $NT$ after summing over users. Discard the nonpositive final contribution. Only idling can cause positive loss at large ages.

Write $\beta_i=-\ln(1-p_i)$. Force one user's attempts to fail for $t$ slots and count its idle slots $U_t$. The probability of no reset under ordinary service is exactly
$$
(1-p_i)^t \mathbb E_{\rm force}\exp(\beta_i U_t).
$$
The same weighting works with an indicator of the next idle decision. In the forced process every late idle slot requires a full slate of users with high scores. Success resets their ages, limiting how many successes can occur on such slots. A binomial comparison gives $\mathbb E_{\rm force}\exp(2\max_i\beta_i\, U_t)\le C_\varepsilon e^{\varepsilon t}$ for arbitrarily small $\varepsilon>0$ at sufficiently large $N$, even with one other user forced.

For modest scores, the no-reset estimate pays directly for an old user's idle loss. For a score exponential in age $n$, idling also requires $N\alpha$ competitors of ages at least a positive multiple of $n$. Apply the estimate to each competitor while retaining the original forced user. Together these bounds make the expected idle loss at a specified age exponentially small in that age. At the same time, above the fixed score in the preceding paragraph the loss at age $n$ is at most $C e^{\beta_i n}$ and the idle event has exponentially small probability in $N$. Splitting the sum over ages at a small multiple of $N$ gives an exponentially small total contribution from these high scores. The bounded-age error fraction supplies the remaining bound, proving the cost assertion of Theorem 1.

For any fixed population with $M$ attempts and **any number of classes**, the supplement proves a sharp moment inequality. The $k$th largest score has every positive moment below $\min(k,M)$, uniformly over time. Even identical users can fail at the endpoint. For $M\ge2$ this gives finite expected average cost since every idle score has bounded mean. To see why a priority rule helps, subtract one possible increment from each user's log score before taking the sum of the $M$ largest positive excesses over a fixed threshold. The next adjusted sum cannot exceed the current unadjusted sum over the actual selections. This gives a bound on score growth in terms of selected failure probabilities. The constants can grow with the population.

The same argument yields a sensor scheduling consequence for every fixed population. Take exponential penalties $b_i a_i^n$ with $b_i>0$ and $a_i>1$. Under the corresponding Whittle scores and any positive number of attempts per slot, expected slot costs are uniformly bounded exactly when $a_i(1-p_i)<1$ for each individual user. See (F6) of the [supplement](TAILS.md) for a refinement by score growth and for the implication to resetting error covariances under [Chang, Cao and Zheng's priority](https://arxiv.org/abs/2308.07127v2).

### Two examples at the growth boundary

For $p_1=1/2$, $p_2=3/4$ and $f_i(n)=(1-p_i)^{-n}/[(n+2)(n+3)]$, condition (U1) holds by telescoping. Under the always-attempt geometric law every cost moment above one diverges. With equal class fractions and $\alpha=2/3$, the cut $G=(3,0)$, $H=(3,1)$ has $\lambda=2$ and $\mu=(1/5,7/15)$. The gap to $J_{\rm rel}=269/300$ is exponentially small for large $N$.

Now take two users, both with the first cost and reliability, and one attempt. Starting at age one at slot zero, the best expected total cost at slot $t$ is
$$
\frac13+\sum_{n=2}^{t+1}\frac{n-1}{(n+2)(n+3)}
=\ln(t+1)+O(1).
$$
In the preceding $n-1$ slots, zero potential successes leave both users at age at least $n$, and one leaves at least one such user. Serving an oldest user attains every resulting age-tail bound, giving this sum. Thus every policy has infinite long-run cost despite (U1).

## Two boundaries and a direct interior check

### Fluctuations at an exact cut

Take $p_1=p_2=1/2$, equal population fractions, linear weights $(1,6/5)$ and $\alpha=2/3$, with $N$ divisible by six. Waiting one slot after a success in each class exactly exhausts the average capacity. Any price strictly between $6/5$ and $5/2$ selects that same threshold. At price $3/2$, $g_1=10/3$, $g_2=19/5$ and $J_{\mathrm{rel}}=77/30$. The minimum loss for a wrong action in (2) is $1/5$, by checking ages 1 and 2 and using monotonicity beyond 2.

A policy can fill every slot without increasing cost. Simulate its original decisions in a shadow system, use spare capacity for extra attempts and ignore those extra results in the shadow system. Coupled actual ages never exceed shadow ages. For any policy filling capacity the previous slot's successes have law $S\sim\operatorname{Bin}(2N/3,1/2)$. There are $N-S$ users requiring an attempt by the threshold, so at least $|S-N/3|$ users receive the wrong action. The same loss lower bound applies without a stability hypothesis by the capped-bias argument following (2). On capped functions the wrong-action losses are at least $1/5-o(1)$ as the cap grows, uniformly by monotonicity. Therefore
$$
J_N^*-J_{\mathrm{rel}}\ \ge\ \frac{\mathbb E|S-N/3|}{5N}
=\frac{1}{15}\binom{2N/3}{N/3}2^{-2N/3}
=\Theta(N^{-1/2}).
$$
The middle equality follows by pairing symmetric outcomes and telescoping the first centered binomial moment. Stirling's formula gives the last order. At $N=6$ this lower bound is $1/40$.

### Interior cut with a direct error bound

Take $p_k=1/2$, $\gamma=(1/3,2/3)$, linear weights $(2,1)$ and $\alpha=5/6$. Here $G=(0,0)$, $H=(0,1)$ and $\mu=(1/3,1/2)$. Every class-1 user and every class-2 user older than one should be selected. Class-2 age one is the pivot. Each slot attempts at least $N/2$ class-2 users. If at least $N/6$ of them succeed, next slot has enough capacity for every higher user. Thus an independent bound on the probability of any action loss after the first slot is
$$
\Pr\{\operatorname{Bin}(N/2,1/2)<N/6\}.
$$
It is about $0.00664$ at $N=96$ and $1.09\times10^{-6}$ at $N=384$. This is a probability bound. The bound on expected cost in Theorem 1 additionally uses control of large ages.

### Persistent synchronization when success is certain

Set $p_1=p_2=1$, with two class-1 users, three class-2 users, two attempts and linear weights $(11,5)$. From all ages one, the Whittle rule first serves both class-1 users, then two class-2 users. It enters the following repeating sequence of sorted age vectors.

| Class 1 ages | Class 2 ages | Class served | Slot cost |
|---|---|---|---:|
| $2,2$ | $1,1,3$ | 1 | 69 |
| $1,1$ | $2,2,4$ | 2 | 62 |

The decisive comparisons are $33>30$ and $15>11$. Cost per five users is $131/2$. Instead serve one member of each class every slot, alternating in class 1 and rotating in class 2. Steady ages are $1,2$ and $1,2,3$, giving cost $63$. This is optimal. At price $20$ the respective minimizing cycle lengths are two and three, since $w(n+1)/2+20/n$ changes from decreasing to increasing at the first $n$ with $w n(n+1)/2\ge20$. Subtracting $40$ in charges gives the same bound $63$, also obtained from (2) at $p=1$. Replicating every cohort and capacity by any integer preserves both calculations and the $5/126$ relative gap. Arbitrary tie handling within a cohort gives the same age histograms. This example is consistent with a model of two large classes and with the separate two-individual result in [1].

## A sharp transient for a measured class count

Faster communication links can prolong the memory of a synchronized start, even at an interior cut. Here the short fluid contraction factor is attained. The same example gives a formula for the transient of a finite stochastic system. It concerns the number of devices selected from one class at a single slot. Convergence of the whole age vector or of a trajectory would be a different assertion.

**Proposition 3.** Let $N$ be a multiple of ten, $\gamma=(1/5,4/5)$, $\alpha=7/10$, linear weights $(1,2)$ and $3/4\le p_1=p\le p_2\le 1$. Initially all devices have age one, with first slot $t=0$. Write $m=N/5$ and
$$
b_*=\frac1{1+p},\qquad b_t=b_*(1-(-p)^t).
$$
The class-1 attempted fraction of all users in the fluid recursion is $b_t/5$. If $Q_t$ is the number selected from class 1 in the finite system, then
$$
d_{\mathrm{TV}}\big(\mathcal L(Q_t),\operatorname{Bin}(m,b_t)\big)\le 2^{-N/10}
\quad\text{for every }t\ge0. \tag{P1}
$$
Here total variation is the largest probability difference on an event. For $p_2<1$, any stationary distribution of the scheduling process induces a class-count law $\pi_Q$ within the same bound of $\operatorname{Bin}(m,b_*)$. We use a fixed time-homogeneous rule within ties when speaking of stationarity.

*Proof.* The two first-age scores are one and two. The first-class score at age two is $2+p>2$, so every device older than one outranks every fresh device. There are enough class-2 users to keep fresh class-1 users out of service at all times. The number older than one after a slot is $N$ minus the number of successful transmissions. In the fluid calculation the successful mass is at least $(7/10)(3/4)>3/10$, so all older users are served. Thus $b_0=0$ and $b_{t+1}=1-p b_t$. The cut vectors are $G=(1,0)$ and $H=(1,1)$, with strict slack after the last removal. For $p_1=p_2<1$ the absolute allocation error contracts by exactly $p$ each slot. In fact $A=|a_1-\mu_1|/p$ here. The age tail beyond one for class 1 is $a_1$, and the corresponding class-2 tail is at most $4/5-(1/2)p_2<\mu_2$ after slot zero, and zero initially. Thus the only candidate distinct from $D$ that can determine either endpoint is $D+(a_1-\mu_1)/p$. This realizes the short rate $1-(1-p)^L$ at $L=1$.

For a finite population attach independent Bernoulli variables with the appropriate success probabilities to every user at every slot, including unused ones. Couple each class-1 attempt indicator to an auxiliary process. Its initial state is zero, and its next state is zero exactly when its present state is one and its Bernoulli variable is a success. The auxiliary indicators are independent across users and have success parameter $b_t$ at time $t$.

Let $Z_t'$ count discrepancies between the actual and auxiliary class-1 attempt vectors. Given the state and actions at $t$, the expected number of discrepancies between the next class-1 **older-than-one** indicators and the auxiliary attempts at $t+1$ is $pZ_t'$. Every current discrepancy persists to that comparison precisely on the corresponding Bernoulli success. If $F$ attempts fail at $t$, at most $(F-2N/5)^+$ older users can be omitted at $t+1$. This is because the number of older users is $3N/10+F$. With $q=1-p$, use a union bound on specified failure sets to get
$$
\mathbb E (F-2N/5)^+\le
\sum_{j>2N/5}\binom{7N/10}{j}q^j
\le q\,2^{7N/10}q^{2N/5}\le q\,2^{-N/10}.
$$
This bound holds even conditional on the actions. Consequently
$$
\mathbb E Z_{t+1}'\le p\,\mathbb E Z_t'+(1-p)2^{-N/10}.
$$
Starting from identical vectors, the desired estimate follows by iteration and the coupling inequality. At $p=1$ there is never a discrepancy.

For fixed $N$ with both probabilities below one, the moment bound above gives tight state laws in time average from the synchronized start. Any convergent subsequence of these averages gives a stationary law by the one-step telescoping identity on the countable state space. Start instead in any stationary law and initialize the auxiliary indicators independently at parameter $b_*$. Their law stays fixed. The initial expected discrepancy is at most $m$, so letting $t$ grow proves the stationary bound. $\square$

### When the transient becomes hard to detect

Ycart [10, Propositions 3.1 and 3.2] studied the cutoff time for independent finite chains updated in parallel. At a fixed $p<1$ the auxiliary process is an example with second eigenvalue $-p$. The scheduling constraint makes the actual attempts dependent. The uniform coupling in (P1) transfers the following profile to the scheduled count, including sequences of improving reliabilities.

Let $p,p_2$ and $t$ vary with $N$ in this regime, with $p_2<1$. Set $x_N=\sqrt{m/p}\,p^t$. If $x_N\to x$ in $[0,\infty]$, then
$$
d_{\rm TV}(\mathcal L(Q_t),\pi_Q)\ \longrightarrow\
2\Phi(x/2)-1, \tag{P2}
$$
where $\Phi$ is the standard normal distribution function. In particular the distance changes from near one to near zero around
$$
t_*=\frac{\log(m/p)}{2|\log p|},
$$
on the slot scale $1/|\log p|$. The formula (P2) retains the effects of integer sampling.

Indeed it suffices by (P1) to compare the two binomial laws. The absolute difference of their means in stationary standard deviations is $x_N$. For divergent $x_N$, thresholding at the midpoint and using Chebyshev's inequality separates the laws. Otherwise $b_t-b_*$ tends to zero and both parameters stay bounded away from zero and one. Their likelihood ratio is monotone in the count, so total variation is the largest absolute difference of their distribution functions. The binomial normal approximation has uniformly vanishing error here, for example by the Berry–Esseen inequality. The ratio of standard deviations tends to one. Taking the limiting maximum of the absolute difference of the two normal distribution functions gives (P2), with the maximum at the midpoint. At $p=p_2=1$, the count alternates between zero and $m$. The stationary comparison in (P2) excludes this case.

![After a synchronized start at 95% reliability, odd and even slots approach the same allocation from opposite sides. Right, the binomial distance approximates the scheduled count’s distance from stationarity with absolute error at most $2^{1-N/10}$. Labels give the total population. Dots on the right mark the nearest slots to $t_*$.](figures/polls.pdf)

For example, at $N=1{,}000$ and $p=p_2=0.95$ the nearest slot to $t_*$ is 52. At this slot the binomial distance is 0.38517 and the normal profile gives 0.38559. An exponentially small long-run cost gap at an interior cut can coexist with a detectable synchronized start for many slots.

## Computational audit

Except for the normal-profile comparison, the checks use integers or exact fractions before decimal display. A grid of 432 models includes 240 unequal-reliability pairs of classes and 383 interior cuts. Of these models 389 satisfy (1). Three starting histograms and two blocks apiece give 2,334 from-start short-block checks under that condition. Direct service and a separate cutoff sweep agree on 10,446 fluid transitions across all 432 models. Equating renewal lines and checking both Bellman actions covers 7,802 class-age instances.

The second replay calibrates 720 additional cuts, including 315 pivot ties and 202 cases outside (1). Its trajectory tests are separate. They include all 70 interleavings of the first four ages in each list, three reliability orders and two starts. Another 20 trajectories use linear or quadratic Whittle indices. These 440 fluid histories contain 24,248 one-sided update checks and 15,822 long-block checks. Of these histories, 184 fall outside (1). The slow-class example was recomputed by an independent ascending tail sweep.

A four-user enumeration covers 1,200 initial cases and 5,600 labelled outcomes, checking conditional centering and noisy one-step envelopes. A three-user enumeration tests the boundary-age argument on 6,912 histories. The 28 longer finite-population histories include seeded Bernoulli trials and deliberately rounded success counts. There are 3,560 comparisons with a deterministic trajectory restarted every seven slots and 1,424 noisy long-block checks. The rounded counts test the inequalities pathwise. They are outside the random model for the cost theorem. These calculations test formulas and boundary cases, without establishing an asymptotic result by simulation.

For Proposition 3, direct serving matches the closed fluid recursion in 1,344 steps. For ten users we enumerate 12,800 state and time combinations and 72,779 aggregated transitions over five probability pairs. Twelve of the 25 count laws at slots zero through four differ from the auxiliary binomial. The largest distance is $211/16384$, within the bound of $1/2$. We also check 120 overload bounds and compute the binomial distances numerically at four populations through 100,000. A separate computation using both class probabilities checks 85,255 failure-count pairs and 80 additional profiles, including sequences with $p=1-1/m$. The small examples deliberately include overload, where treating the auxiliary law as exact would fail.

The [cost supplement](TAILS.md) adds 1,020 exact Bellman identities and two direct reconstructions of forced-failure probabilities. The reconstructions agree with the actual process on 31,621 six-user and 29,858 four-user state masses. Dropping the correction for idle slots breaks the equality on 48 and 136 dates, respectively. Separate dynamic programs check 66 one-attempt horizons and 34,994 eligible two-attempt suffix inequalities.

## Limits and review priorities

The proof uses opposite allocation errors in two classes, fixed per-slot capacity and fixed class tie precedence. It gives no general guarantee for three classes, varying capacities, correlated outages or dynamically changing priorities. The global block length can be large even for moderate reference thresholds if the score lists grow at very different speeds. Near perfect reliability the contraction factor deteriorates. Constants in the exponential bound can be poor near a cut boundary.

A useful independent audit would check the direction of (5), the intact class-2 cohort used in (6), and the transfer from fixed-tolerance concentration to the short-block mean estimate. In the supplement the two key steps are the use of a second forced user in (U5) and the order of subtraction and maximization in (F2). The square-root obstruction concerns the average-capacity relaxation. A lower bound of the same order relative to the optimal feasible scheduler would require a separate argument.

## Appendix. Direct perturbation of the global block

This gives an alternative finite-depth comparison, independent of the fixed-time fluid restart. Use the labeling $p_1=p\le p_2=P$ again. Let
$$
\delta=(p\alpha-1/B)/4,\quad \nu_t=\max_{i,1\le j\le K}|\xi_{i,j}(t)|,
\quad \Delta_t=\max_{t-2K\le v\le t}\nu_v,
$$
$$
C_0=\max\{\delta^{-1},\,2+3K^2q^{-K}\}.
$$
We claim that for $t\ge2K$,
$$
a_1(t+1)\le q a_1(t)+P U_t+C_0\Delta_t. \tag{12}
$$
When $\Delta_t>\delta$ the error term alone exceeds one. Otherwise, on each $B$-slot block preceding a slot from $t-K$ through $t$, the depth-one innovations imply total successful mass at least $B(p\alpha-2\delta)>1$. The boundary-age proof applies, so all relevant $j,k$ are at most $K$.

At each slot $u$ from $t-K$ through $t$, the class-1 estimate for (6) now costs at most $2\Delta_t$, once at the cohort's birth and once in the current update. The preliminary class-2 inequality loses at most $\Delta_t$. Hence
$$
a_2(u+1)\ge q a_2(u)-2\Delta_t .
$$
For $k\ge1$ at slot $t$, trace the class-2 cohort back to age one. At slot $u\in[t-k+1,t]$ set $d=k-t+u$ and $z_u=T_{2,d}(u)-a_2(u)$. Then $z_t\ge0$, and (3) gives for $u<t$
$$
z_{u+1}\le\max(z_u,q z_u)+3\Delta_t.
$$
It follows that $(-z_u)^+\le q^{-1}((-z_{u+1})^++3\Delta_t)$. Iterating backwards bounds this by $3Kq^{-K}\Delta_t$. The amount attempted at that age is at most $(-z_u)^+$. Thus the cohort can have lost at most $3K^2 q^{-K}\Delta_t$ since birth. Its birth mass differs from $P a_2(t-k)$ by at most $\Delta_t$. Applying (3) once more gives (12), allowing one last innovation. Zero-depth candidates use the constant class masses exactly as before.

For $b\ge2K$ put $V_b=\max_{b-2K\le t<b+K+L}\nu_t$. From (12), $Z_w\le Z_b+(w-b)C_0 V_b$ for $b\le w\le b+K+L$. For any $u\in[b+L,b+L+K]$ the sign argument preceding (7) gives some $v\in[u-L,u]$ with $e(v)\le L V_b$. Indeed the two reference tails now incur at most $L V_b$ error when (3) is unrolled over those slots. Iterating (12) from $v$ gives
$$
e(u)\le(1-q^{u-v}) Z_b+L V_b+(u-b)C_0 V_b .
$$
Taking the maximum over the final window yields
$$
Z_{b+K+L}\le\rho Z_b+[L+(K+L)C_0]V_b.
$$
The lower comparison similarly gives $e(t)\ge-LP Z_{t-1}-L\max_{t-L\le u<t}\nu_u$ for $t\ge K+1$.

Finally $\Pr(V_b>x)\le4K(3K+L)e^{-2Nx^2}$ by a union bound. Integrating and iterating gives a long-time expected error of order $O(N^{-1/2})$. At a fixed tolerance let enough blocks pass that the initial term, bounded by a power of $\rho$, uses at most half the tolerance. Requiring the innovation maximum on each of those recent blocks to be at most the other half times $(1-\rho)/[L+(K+L)C_0]$ bounds the geometric sum by that other half. A union bound over these finitely many blocks recovers exponential concentration. The windows may overlap. The constants can be very conservative.

## References

1. Vishrant Tripathi and Eytan Modiano (2024). [A Whittle Index Approach to Minimizing Functions of Age of Information](https://arxiv.org/abs/1908.10438). See Section V, equation (10) and Theorems 7–8 of the manuscript. DOI 10.1109/TNET.2024.3452006.
2. Ali Maatouk, Saad Kriouile, Mohamad Assaad and Anthony Ephremides (2021). [On the Optimality of the Whittle’s Index Policy for Minimizing the Age of Information](https://arxiv.org/abs/2001.03096). See Assumption 1 of the manuscript. DOI 10.1109/TWC.2020.3032237.
3. Saad Kriouile, Mohamad Assaad and Ali Maatouk (2022). [On the Global Optimality of Whittle’s Index Policy for Minimizing the Age of Information](https://arxiv.org/abs/2102.02528). See Assumption 1 and Proposition 7 of the manuscript. DOI 10.1109/TIT.2021.3121257.
4. Nicolas Gast, Bruno Gaujal and Chen Yan (2023). [Exponential asymptotic optimality of Whittle index policy](https://doi.org/10.1007/s11134-023-09875-x). [Earlier manuscript, Theorem 3.2](https://arxiv.org/abs/2012.09064).
5. Nicolas Gast, Bruno Gaujal and Chen Yan (2024). [Linear Program-Based Policies for Restless Bandits: Necessary and Sufficient Conditions for (Exponentially Fast) Asymptotic Optimality](https://doi.org/10.1287/moor.2022.0101). [Manuscript, Theorem 13](https://arxiv.org/abs/2106.10067).
6. Yige Hong, Qiaomin Xie, Yudong Chen and Weina Wang (2024, revised 2026). [Achieving Exponential Asymptotic Optimality in Average-Reward Restless Bandits without Global Attractor Assumption](https://arxiv.org/abs/2405.17882).
7. Feng Yuan, Zeyu Hu and Zhiyuan Jiang (2024). [Analyzing Age of Information in Multiaccess Networks with Time-Varying Channels: A Fluid Limits Approach](https://ieeexplore.ieee.org/ielx7/5449605/10459127/10459132.pdf). DOI 10.23919/JCN.2024.000003.
8. José Niño-Mora (manuscript posted 2026). [Age of information cost minimization with no buffers, random arrivals and unreliable channels: A PCL-indexability analysis](https://arxiv.org/abs/2601.13130v1). See the discussion of references 23 and 24.
9. Konstantin Avrachenkov, Vivek S. Borkar and Pratik Shah (2025 revision). [Lagrangian Index Policy for Restless Bandits with Average Reward](https://arxiv.org/abs/2412.12641v3). See Section 4.
10. Bernard Ycart (1999). [Cutoff for samples of Markov chains](https://www.numdam.org/item/PS_1999__3__89_0.pdf). ESAIM Probability and Statistics 3, 89–106. DOI 10.1051/ps:1999104.
