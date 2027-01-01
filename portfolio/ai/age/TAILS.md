# How fast can the age costs grow?

The [main paper](paper.md) studies two fixed positive class fractions, independent successes with probabilities $p_i\in(0,1)$ and $M=N\alpha$ attempts per slot, with $0<\alpha<1$. An admissible population has integer class sizes and integer $M$. Ages start at arbitrary fixed positive integers. A success resets age to one and any other outcome increments it. Costs $f_i(n)$ are finite, nonnegative, strictly increasing and unbounded. The Whittle rule fills all $M$ places, with fixed precedence between classes at equal scores. Decisions can depend on previous observations and current ages. No current transmission mark is known at the decision time.

This supplement proves two statements with different population quantifiers.

1. The cost bounds in Theorem 1 hold for all sufficiently large admissible populations under the necessary single-user summability condition. No higher moment is required.
2. For a fixed population the $k$th highest score has all moments below $\min(k,M)$, a sharp guarantee for any number of classes. Thus for $M\ge2$ the same condition suffices for finite Whittle cost. For $M=1$ it can fail even for two identical users. We give the exact condition in the identical-user case.

Write $q_i=1-p_i$, $\beta_i=-\ln q_i$, $\beta_-=\min_i\beta_i$ and $\beta_+=\max_i\beta_i$. The condition is
$$
B_i(1)=p_i\sum_{j\ge1}q_i^{j-1} f_i(j)<\infty\qquad(i=1,2). \tag{U1}
$$
This is the bounded-cost condition of [Tripathi and Modiano, Section V, equation (10)](https://arxiv.org/abs/1908.10438), up to a positive constant. The question here concerns sufficiency under simultaneous competition for limited service.

## Necessity and Bellman losses

For any user, couple its actual attempts to an always-attempt process starting at age one. Give both the same potential Bernoulli success at each slot. Actual age dominates the auxiliary age on every trajectory. At slot $t$ starting from slot zero, the auxiliary age has the law of $\min(G,t+1)$ where $\Pr(G=j)=p_iq_i^{j-1}$. If (U1) fails, monotone convergence and averaging imply infinite long-run cost under every policy at every admissible population.

Now assume (U1). Then $B_i(n)=p_i\sum_{j\ge0}q_i^j f_i(n+j)$ is finite at every fixed $n$. So are the score
$$
W_i(n)=p_i\left(n B_i(n+1)-\sum_{j=1}^n f_i(j)\right)
$$
and the cut, price and Bellman functions in the paper. Every renewal threshold used there has a finite expected cycle cost. The capped-bias proof of the dual lower bound uses pointwise convergence of these functions, which follows by monotone convergence. In particular $V_i\ge0$ and $V_i(1)=0$.

For the price-adjusted cost $g_i$ and Bellman loss $d_i(n,a)$ in (2), only idling can incur positive loss at ages above $H_i$. At those ages
$$
\begin{aligned}
d_i(n,0)&=(B_i(n+1)-g_i)^+
  \le C\min\{1+W_i(n),e^{\beta_i n}\},\\
W_i(n)&\le C n e^{\beta_i n}.
\end{aligned}\tag{U2}
$$
Indeed $B_i(n+1)\le q_i^{-n}B_i(1)$ and $W_i(n)\ge p_i(B_i(n+1)-f_i(1))$ by retaining one term in the sum of positive differences. The score bound holds at every age.

Write $n_{v,s}$ and $a_{v,s}$ for user $v$'s age and action at slot $s$. Suppress the class label when using $d_v,V_v,f_v$ for that user's functions. Full utilization and summation of the actual Bellman equalities give
$$
\begin{aligned}
\frac{1}{NT}\sum_{s<T}\sum_v\mathbb E f_v(n_{v,s})
&= J_{\rm rel}+\frac{1}{NT}\sum_{s<T}\sum_v\mathbb E d_v(n_{v,s},a_{v,s})\\
&\quad+\frac{1}{NT}\sum_v\big(V_v(n_{v,0})-\mathbb E V_v(n_{v,T})\big).
\end{aligned}
$$
Every finite-horizon expectation exists. For an upper bound, discard the **nonpositive** terminal contribution. The initial contribution tends to zero at each fixed $N$. Thus we only need upper bounds on the average action loss. We do not require uniform integrability of the bias.

## Large populations under the hard capacity limit

In this section constants are independent of all sufficiently large admissible $N$. The only exception is a transient due to initially old users, taken to zero at fixed $N$ before the population grows.

### Exponential moments of idle slots

Start at any history. For the next $t$ slots make a specified user's attempted transmissions fail. We call this user the tag. At most one other specified user is also forced to fail. Every other mark retains its usual law. Count the tag's idle slots by $U_t$. For every $\varepsilon>0$ and all sufficiently large $N$,
$$
\mathbb E_{\rm force} e^{2\beta_+ U_t}\le C_\varepsilon e^{\varepsilon t}. \tag{U3}
$$
The bound is uniform in the starting history, elapsed time and choice of users.

Put $u=\min_i p_i$ and choose an integer $D\ge1$. Take $a_D$ large enough that both scores at age $a_D$ strictly exceed all scores through age $D$. The tag never resets, so it spends at most $a_D$ slots below this threshold. In any later slot with the tag idle, at least $M-1$ attempts are unforced, all at ages above $D$. Any user can succeed on at most $1+t/D$ such slots, because a success resets its age.

Drive the first $M-1$ unforced attempts in each such idle slot by successive entries of a dedicated independent uniform stream. The slot and attempts are determined before those entries are read. If there are at least $m$ such slots, the first $m(M-1)$ entries have at most $N(1+t/D)$ values at or below $u$. This event inclusion uses a stream sampled in advance. Conditioning the stream on reaching the $m$th slot would be unjustified. For $M\ge2$ and $m\ge4(1+t/D)/(\alpha u)$, the binomial mean is at least $2N(1+t/D)$. Therefore
$$
\Pr_{\rm force}(U_t\ge a_D+m)
\le\Pr\{\operatorname{Bin}(m(M-1),u)\le N(1+t/D)\}
\le e^{-mN\alpha u/16}.
$$
Take $N$ large enough that $N\alpha u/16>2\beta_++1$. Sum the tail above the ceiling of $4(1+t/D)/(\alpha u)$, multiplied by the corresponding exponential weights. The remaining contribution is bounded by a constant times $\exp(8\beta_+ t/(\alpha uD))$. Taking $D$ large enough gives (U3).

For an ordinary user of class $i$, possibly with one **other** user forced, the probability of no reset in $t$ slots equals
$$
q_i^t\mathbb E_{\rm force} e^{\beta_i U_t}. \tag{U4}
$$
On the right additionally force the ordinary user, now the tag. One can include on both sides the indicator of any event defined from the observed history, including the next nonanticipating decision. It cannot refer to latent marks replaced by forced failures. To prove (U4), run the forced simulation and separately expose this user's original independent marks on the attempted slots. All $t-U_t$ of those marks must fail. Until a success the simulated history agrees with the ordinary one, including any shared random bits used to resolve ties. Thus (U3) bounds the no-reset probability by $C e^{-(\beta_--\varepsilon)t}$ even with one forced competitor.

### Why large scores rarely incur a loss

Set $a=\beta_-/4$ and $\eta=a/[2(1+\beta_+)]$. Choose $\varepsilon>0$ with $\varepsilon<\beta_-/4$ and $\varepsilon<\eta(\beta_--\varepsilon)$. For each sufficiently large age $n$, class-$i$ user $v$ and slot $s\ge n-1$, we claim
$$
d_i(n,0)\Pr\{n_{v,s}=n,\ a_{v,s}=0\}
\le C e^{-b n}\quad\text{for some }b>0. \tag{U5}
$$
The age event requires no reset in the preceding $t=n-1$ slots. If $W_i(n)\le e^{a n}$, combine (U2) with the no-reset bound after (U4).

Otherwise force the tag to fail throughout these $t$ slots. Its final age is at least $n$. If it is idle at slot $s$, all $M$ selected users have score above $e^{a n}$. By (U2), each must have age at least $\eta n$ for sufficiently large $n$. For any one competitor the chance of reaching that age in this simulation is at most $C e^{-\eta(\beta_--\varepsilon)n}$. Apply (U4) over the last $\lceil\eta n\rceil-1$ slots to the competitor while retaining the forced tag. This is why the proof of (U3) allowed a second forced user. Bounding the expected number of these old competitors and dividing by $M=N\alpha$ gives
$$
\Pr_{\rm force}\{a_{v,s}=0\}\le C e^{-\eta(\beta_--\varepsilon)n}.
$$
No independence between competing ages is needed. Use (U4) with the idle indicator, then Cauchy–Schwarz and (U3). The probability in (U5) is at most
$$
C q_i^t \exp\{(\varepsilon t-\eta(\beta_--\varepsilon)n)/2\}.
$$
Multiplication by $d_i(n,0)\le C e^{\beta_i n}$ leaves exponential decay since $n-t=1$.

The remaining possibility $n>s+1$ requires no reset since initialization, with $n=s+n_{v,0}$. The same proof takes $t=s$ and $n-t=n_{v,0}$. For sufficiently late slots the competitor window still fits. The extra constant may depend on the fixed initial state and population. This term vanishes in the time limit at each fixed $N$.

### Summing over ages

Choose a fixed score higher than both $W_i(H_i+1)$. The fixed-depth concentration in the paper makes the probability that any user above this score is idle at most $C e^{-cN}$ at any sufficiently late slot. For the high-age part of (U5) above that score, each user's expected loss at a specified age admits the two bounds
$$
\min\{C e^{-bn},\ C e^{\beta_+ n-cN}\}.
$$
Split the sum at $cN/(2\beta_+)$. The first part using the second bound and the remaining geometric tail using the first are both exponentially small in $N$. At the remaining bounded ages the mean loss is at most a constant times the mean fraction of errors relative to the pivot. The paper bounds this by $O(N^{-1/2})$ in the long-time limit superior, and by $O(e^{-c'N})$ at an interior cut. The Bellman identity proves both bounds for the Whittle cost gap. This completes the large-population argument.

## Fixed populations and a sharp moment condition

Here the population $N$ is fixed and the number of classes may be arbitrary. Even a different pair $(p_i,f_i)$ for every user is allowed. Assume (U1) for every user with $0<p_i<1$. Use exactly $1\le M\le N$ attempts per slot on the $M$ highest Whittle scores, with any nonanticipating tie breaking. Let
$$
Y_{1,s}\ge Y_{2,s}\ge\cdots\ge Y_{N,s}
$$
be all the scores at slot $s$ in decreasing order, counting repeats. Constants in this section can depend on the population and the initial ages. The two-class fluid result in the main paper uses separate arguments.

**Proposition (sharp uniform moments).** For nonnegative real exponents $a_1,\ldots,a_N$, the following guarantee holds for all instances just described if and only if
$$
A_k:=\sum_{j=1}^k a_j<\min\{k,M\}
\qquad(1\le k\le N).
\tag{F1}
$$
The guarantee is
$$
\sup_{s\ge0}\mathbb E\prod_{j=1}^N(1+Y_{j,s})^{a_j}<\infty.
$$
In particular, the $k$th largest score has every positive moment below $\min\{k,M\}$. The endpoints can fail even for identical users. Many particular instances have lighter tails.

For $M\ge2$ it follows that the Whittle rule has finite long-run expected average cost. When $M<N$, every idle score is at most $Y_{M+1,s}$, with bounded first moment by (F1). For a direct proof use the single-user equation at price zero. Omitting the subscript $i$, put $g=B(1)$ and $V(n)=(B(n)-B(1))/p$. Then
$$
g+V(n)= f(n)+q V(n+1),\qquad V(1)=0.
$$
The right side uses an attempt. Idling adds $pV(n+1)=B(n+1)-B(1)\le W(n)/p$ by the single difference in (U2). Sum the equations with these losses and discard the nonpositive terminal bias as before. This also covers $M=N$ with zero idling losses.

### A deterministic inequality under priority selection

All scores are positive. Put $w_i(n)=\ln W_i(n)$. Consecutive log scores satisfy
$$
w_i(n+1)-w_i(n)\le\beta_i+\ln(1+1/n).
$$
Indeed, omitting subscripts, the score difference is
$p(1+np)(B(n+2)-f(n+1))$
and $W(n)\ge pnq(B(n+2)-f(n+1))$.
Dividing and adding one gives $W(n+1)/W(n)\le(n+1)/(nq)$.

Fix $\kappa>1$ and an integer $D\ge1$. Choose a threshold $b$ above all initial and reset log scores, so that at log scores at least $b$ users are older than $D$ and subsequent increments are at most $\kappa\beta_i$. Call users at or above $b$ high. Let $c$ be the largest first-crossing log score for $b$ among users. A low user reaches at most $c$ in one step.

Abbreviate $w_{i,s}=w_i(n_{i,s})$. Write $\operatorname{Top}_M(z)$ for the sum of the $M$ largest entries of a vector. If $I_s$ is the selected set, put
$$
L_s=\operatorname{Top}_M\left(\big((w_{i,s}-c-\kappa\beta_i)^+\big)_{i=1}^N\right),
\qquad
r_s=\sum_{i\in I_s:\, w_{i,s}\ge b}\beta_i .
$$
Removing a single possible increment before ordering the log scores gives
$$
L_{s+1}
\le\operatorname{Top}_M\left(\big((w_{i,s}-c)^+\big)_{i=1}^N\right)
=\sum_{i\in I_s}(w_{i,s}-c)^+
\le L_s+\kappa r_s .
\tag{F2}
$$
For the first inequality use the increment bound when high and the first-crossing bound otherwise. The equality uses the actual priority order. For the last inequality, split off $\kappa\beta_i$ only at selected scores above $c$, then maximize the remaining sum over all sets of size $M$. Thus (F2) does not need the ordering after the subtraction to agree with the order used for service. Also $L_{s+1}>0$ implies $r_s\ge\beta_-$.

### Exponential control of the adjusted sum

We claim that $\sup_s\mathbb E e^{u L_s}<\infty$ for any $0<u<1$, using suitable constants in $L_s$. Choose $\delta>0$ small and $\kappa>1$ close enough to one that $u\kappa+3\delta\le1$. Take $h>0$ large enough that
$$
q_i+p_i e^{-h}\le e^{-(1-\delta)\beta_i}
$$
for every user. Choose $D$ so large that $hN/D\le\delta\beta_-$ and take $b,c$ as above.

Fix $s$ and a **deterministic** length $1\le t\le s$. Let $R_t=\sum_{j=s-t}^{s-1} r_j$ and let $S_t$ be the number of successful high attempts during these slots. The selections precede the independent marks. Multiplying the conditional one-step bounds gives
$$
\mathbb E\exp\{(1-\delta)R_t-h S_t\}\le1.
\tag{F3}
$$
Also $S_t\le N(1+t/D)$ on every trajectory by the reset rule.

On $L_s>0$, take the suffix beginning at the last time $s-t$ when $L_{s-t}=0$. Such a time exists because $L_0=0$. On the event selecting a given length $t$, (F2) yields $L_s\le\kappa R_t$ and $R_t\ge\beta_- t$. Thus $hS_t\le hN+\delta R_t$ and
$$
u L_s\le (1-\delta)R_t-h S_t + hN-\delta\beta_- t .
$$
Bound the exponential moment on each such event by dropping its indicator **after** this inequality, using (F3) for that deterministic length. The resulting bound
$$
1+e^{hN}\sum_{t\ge1}e^{-\delta\beta_- t}
$$
is uniform in $s$.

Now set $z_j=\ln(1+Y_{j,s})$ and $z_{N+1}=0$. Under (F1) choose $u<1$ strictly larger than every $A_k/\min\{k,M\}$. By summation by parts,
$$
\sum_j a_j z_j=\sum_k A_k(z_k-z_{k+1})
\le u\sum_{j=1}^M z_j
\le u L_s + u M\ln(1+e^{c+\kappa\beta_+}).
$$
For the last step bound each log by its own adjusted positive part plus the fixed constant, and take a maximum over sets of size $M$. Exponentiating proves sufficiency.

### Sharpness

Use identical users, $p=1/2$ and $f(n)=2^n/[(n+2)(n+3)]$. Then $B(n)=2^{n-1}/(n+2)$ by telescoping and
$$
\frac{W(n)}{2^n}=\frac12\left(\frac{n}{n+3}
 -\sum_{i=1}^n\frac{2^{i-n}}{(i+2)(i+3)}\right)\longrightarrow\frac12.
$$
For example split the last sum at $n/2$ and use a geometric series on each piece.

If (F1) fails at $k$, set $m=\min(k,M)$. At slot $s$ and any $1\le t\le s$,
$$
\Pr\{Y_{k,s}\ge W(t+1)\}\ge 2^{-mt}.
$$
For $k\le M$ make all potential attempts on $k$ specified users fail over the last $t$ slots. For $k>M$ require every actual attempt over those slots to fail. In both cases at least $k$ users have age at least $t+1$. The latter probability follows by conditioning one slot at a time on the available history.

The product in the proposition is at least $(1+Y_{k,s})^{A_k}$. Write $v_t=(1+W(t+1))^{A_k}$. Its expected value lower bound from these nested levels includes
$$
\sum_{t=1}^s(v_t-v_{t-1})\,2^{-mt}.
$$
Since $v_t-v_{t-1}$ is asymptotic to a positive constant times $2^{t A_k}$, this diverges even when $A_k=m$. Thus equality in a single prefix constraint can already invalidate the guarantee. This proves necessity. $\square$

## One attempt can change the growth condition

For $M=1$ take identical costs $f$, identical reliability $p$ and age-one initialization in both classes. Put $q=1-p$. At slot $t$ the minimum expected **total** cost, attained simultaneously for every $t$ by serving an oldest user, is
$$
N f(1)+\sum_{n=2}^{t+1}\big(f(n)-f(n-1)\big)
  \mathbb E\big(N-\operatorname{Bin}(n-1,p)\big)^+. \tag{F4}
$$
Use independent potential successes, one per slot, ignoring a mark if no user is chosen. In the preceding $n-1$ slots each potential success can refresh at most one distinct user. All users left unrefreshed have age at least $n$. An oldest-user rule refreshes a different user at each success until everyone has been reached in this window. Thus it attains the bound on every age tail. Summing the differences of $f$ proves (F4). Identical increasing score lists give exactly this oldest-user rule.

For fixed $N$, the expectation in (F4) is of order $n^{N-1}q^{n-1}$ as $n$ grows. The term with $N-1$ successes supplies the leading power in the finite binomial sum. Since
$\sum_{n\ge k}n^{N-1}q^{n-1}$
is bounded above and below by constant multiples of $k^{N-1}q^{k-1}$, interchanging nonnegative sums in the expansion of $f(n)$ gives the criterion
$$
\sum_{n\ge1}n^{N-1}q^{n-1} f(n)<\infty . \tag{F5}
$$
Indeed (F4) increases to a finite limit exactly under (F5), and its time averages have the same limit, finite or infinite. This statement is for identical users and one attempt. It is included to expose the capacity issue directly.

For example take $N=2$, $p=1/2$, equal classes and
$$
f(n)=\frac{2^n}{(n+2)(n+3)}.
$$
The cost is strictly increasing and $B(1)=1/3$. The term multiplying the cost difference in (F4) is $(n+1)/2^{n-1}$. Hence even the best expected total slot cost is
$$
\frac13+\sum_{n=2}^{t+1}\frac{n-1}{(n+2)(n+3)}
=\ln(t+1)+O(1).
$$
Every policy has infinite long-run cost. Keeping these costs and $\alpha=1/2$ while scaling the equal classes gives at least two attempts as soon as $N\ge4$. The fixed-population proposition then gives finite Whittle cost.

## Refined moments and exponential age costs

The guarantee can be sharpened when individual log scores grow more slowly. Set
$$
\chi=\max_i\limsup_{n\to\infty}
 \frac{\ln W_i(n+1)-\ln W_i(n)}{\beta_i}.
$$
The increment bound gives $0\le\chi\le1$. Fix $0\le\chi_0\le1$. Over all instances with $\chi\le\chi_0$ the exact criterion is
$$
\chi_0 A_k<\min(k,M)\qquad(1\le k\le N).
$$
Indeed choose $\kappa>\chi_0$ and $u>\max_k A_k/\min(k,M)$ with $u\kappa<1$. The required eventual increment bound follows by definition. The proof of (F2), (F3) and the exponential estimate uses only this bound and $u\kappa<1$ once the constants are chosen. This also covers all nonnegative powers for $\chi_0=0$. The previous example gives necessity for $\chi_0=1$. If $0<\chi_0<1$, use identical $p=1/2$ and $f(n)=2^{\chi_0 n}$. Direct substitution gives $W(n)\sim C n 2^{\chi_0 n}$ with $C>0$. For a failing prefix $k$, use the same specified failures in the first $s$ slots. The expectation is at least a positive constant times
$s^{A_k}2^{s(\chi_0 A_k-\min(k,M))}$,
which diverges.

**Exponential costs.** Suppose $f_i(n)=b_i a_i^n$ with $a_i>1$, $b_i>0$. For any $M\ge1$ the exact condition for finite Whittle cost is
$$
q_i a_i<1\quad\text{for every user }i.
$$
Necessity for any scheduling rule follows from always attempting the user. For sufficiency,
$$
W_i(n)=b_i p_i a_i^{n+1}
\left(\frac{p_i n}{1-q_i a_i}-\frac{1}{a_i-1}\right)
+\frac{b_i p_i a_i}{a_i-1}.
\tag{F6}
$$
Hence $\chi=\max_i \ln(a_i)/\beta_i<1$. The largest score has bounded $v$th moment for any $1<v<1/\chi$, uniformly in time. Every cost is bounded by a constant times one plus its own score, giving bounded expected slot cost even when only one attempt is available. This special case and the borderline example in (F4) have different log growth.

### Consequence for sensor scheduling

The priority (F6) is equation (29) of [Chang, Cao and Zheng](https://arxiv.org/abs/2308.07127v2). Their Theorem 4 gives an upper bound under an aggregate sufficient inequality. For stability the per-user condition also covers, for example, $M=1$ and $(p_i,a_i)=(1/2,3/2),(2/3,2)$. Here $q_i a_i$ is $3/4$ or $2/3$, whereas $\sum_i(1-1/a_i)/p_i=17/12>1$. This conclusion gives finiteness. It supplies no particular numerical bound from their paper.

For clarity, the implication extends directly to expected error traces under the following covariance model. For each user use a fixed finite positive semidefinite reset covariance $\bar P_i$, a positive definite noise covariance $Q_i$ and an unstable real matrix $A_i$ with spectral radius greater than one. Here $A_i$ is a matrix, separate from the earlier sums of exponents. Take $a_i=\rho(A_i)^2$ and any fixed $b_i>0$ in (F6). At age $n$ the covariance is
$$
A_i^{n-1}\bar P_i(A_i^{n-1})^\top+
\sum_{j=0}^{n-2} A_i^j Q_i(A_i^j)^\top .
$$
Under $q_i a_i<1$ for all users, take $1<v<1/\chi$. The matrix power estimate $\|A_i^j\|\le C_v\rho(A_i)^{vj}$ follows, for example, from Jordan form. Thus the trace is at most $C a_i^{vn}\le C'(1+W_i(n))^v$. The moment bound gives uniformly finite mean traces. This reasoning allows nonnormal matrices.

Conversely the last summand for $n\ge2$ has trace at least
$\lambda_{\min}(Q_i)\rho(A_i)^{2(n-2)}$,
by bounding the Frobenius norm below by the spectral radius. This increasing lower bound, with value zero assigned at age one, gives infinite average expected trace under every policy if some $q_i a_i\ge1$. Thus the individual necessary condition in their Theorem 5 suffices for this reset model and index whenever it holds strictly. The result uses independent marks, fixed per-user success probabilities and a fixed simultaneous capacity. It gives no performance ratio or claim of optimality.

## An interior cut without a spare moment

Take $p_1=1/2,\ p_2=3/4$ and
$$
f_i(n)=\frac{q_i^{-n}}{(n+2)(n+3)} .
$$
These functions are strictly increasing. Telescoping gives $B_i(n)=p_i q_i^{-n}/(n+2)$. Both satisfy (U1), while every moment of the age cost of order strictly greater than one diverges under the always-attempt geometric law. Even the mean of $V_i$ under that law diverges by comparison with the harmonic series.

With equal class fractions and $\alpha=2/3$, the four successive removals in the cut construction have prices $1/6,37/60,101/60,2$. They give
$$
G=(3,0),\quad H=(3,1),\quad \lambda=2,\quad
\mu=(1/5,7/15),\quad g=(73/50,3).
$$
The pivot mass $7/15$ is strictly between $2/7$ and $1/2$, and $J_{\rm rel}=269/300$. The large-population result gives an exponentially small gap to this value despite the missing higher moments.

## Exact checks and deliberate failures

Run the [offline replay](replay.py) from this folder. The following finite checks use integer weights and rational arithmetic. They test identities and implementations. The asymptotic conclusions depend on the proofs.

- [Six labelled users](scripts/tail_controls.py) at the interior cut give 1,020 Bellman identities through age 255, 510 checks of the log-score increment bound, and two direct finite-horizon cost decompositions including the terminal bias. Direct deletion of every trajectory that resets a tagged user agrees with the weighted forced process on 31,621 state masses across 36 runs. Omitting the idle correction in (U4) fails on 48 dates. See the [six-user record](evidence/tail_controls.json).
- [Four users](scripts/tail_law.py) have success probabilities $3/7,5/7$, three attempts and a label order within each class reversed after an odd number of successes. The second implementation checks 29,858 masses on ages and parity over 336 dates, including 252 dates with an additional forced user. The uncorrected likelihood fails on 136 dates. Of 240 nontrivial binomial comparisons, 120 have positive idle tails. See the [four-user record](evidence/tail_law.json).
- [Capacity checks](scripts/tail_capacity.py) compare (F4) with a finite-horizon dynamic program allowing all individual attempts and the idle action. It covers 66 horizons across two, three and four identical users and two link probabilities. A separate recursion tests the suffix consequence of (F2) with two users from each class in the interior example, changing capacity to two attempts. It tracks the minimum total weight of the final uninterrupted run of high selections among all histories ending at the same state. At a second log score $x$, (F2) requires an accumulated rate at least $2(x-c)/\kappa-2\beta_+$ on this run. The calculation uses base-two logs throughout. With a score threshold of 14 and $\kappa=3/2$, the two-score bound is tested through slot 16, including 34,994 state and date pairs with $x-c>6$ in base two. For 7,039 state and date pairs before the last slot a designated high fast user is idle while a slow user is selected. Counting only the fast user's own high attempts can understate its log-score growth. The small threshold tests the deterministic step, separate from the larger threshold required by (F3)'s tail argument. See the [capacity record](evidence/tail_capacity.json).
- [Order-statistic checks](scripts/ordered.py) test all 271,755 legal priority sets in a four-user algebraic example with three allowed bounds on log increments. Using the unadjusted sum instead fails in 49,840 cases, even charging every selected rate. The synthetic increments in this check need only respect their upper bounds. Separately, 58,564 comparisons use actual Whittle scores, three distinct failure probabilities and four capacities. The adjustment changes the maximizing sum in 1,331 cases. The identical-user test compares 1,056 finite-horizon tail probabilities with the bound used for sharpness, attaining equality in 264. See [results](evidence/ordered.json).
- The [second order-statistic check](scripts/moment_checks.py) uses different probabilities, a parity-dependent tie rule and 234 exact deterministic suffix expectations at a test threshold. Omitting the success penalty breaks 204. At four users there are 26,767 deterministic comparisons, including 974 ties and 39,650 additional mark patterns in a smaller age range. A direct substitution checks (F6) 2,880 times. The small thresholds test individual proof inequalities. See the [results](evidence/moment_checks.json).
