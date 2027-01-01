# One extra token can displace a square root of a decoder batch

## Abstract

A batch of $m$ requests fits in memory at its predicted lengths. If any one request can run one token longer, how many admissions must be surrendered to ensure safety? For a synchronous decoder with at least two tokens per page, positive prompts and no sharing, the worst answer is asymptotic to $\sqrt m$, provided each request can fit individually at its upper length. More generally, suppose up to $\Gamma$ requests can extend, any $\Gamma$ can coexist to their caps, and page loads can grow by at most a factor $\kappa$ across a possible overrun interval. For fixed $\kappa>1$, as $m/\Gamma$ grows, the sharp worst-case leading term is
$$
\sqrt{2\Gamma m(1-1/\kappa)}.
$$
Two distinct nominal lengths attain this leading constant. The formula remains asymptotically sharp for varying growth factors whenever $m(1-1/\kappa)/\Gamma$ tends to infinity. We also characterize exactly when a known minimum prompt length guarantees at most one deletion. For 32 requests, 16-token pages and one possible one-token overrun, that threshold is 480 prompt tokens. At 479 a two-deletion example exists. The corresponding two-deletion threshold is 224, and a generalization shows that two prompt floors with the same initial page charge can give opposite guarantees. In a simultaneous-launch stress using 5,946 groups of 2026 agent requests, the smallest observed prompt exceeded the threshold. Moving the final token charge by one tick changed which groups crossed a tight capacity in 1,202 cases, although the total changed only from 4,601 to 4,603. An exact inverse calculation maximizes the number of extra tokens every survivor can receive after one deletion. Deleting the largest prompt was optimal in 5,883 groups, yet a three-job family rules out a constant approximation for that rule.

## Scheduling question and scope

A launch decision is often made before the final output lengths are known. Full-attention keys and values for a request can accumulate through its last generated token. A brief extension can keep a large prompt resident just as a different group crosses a page boundary. This raises a cardinality question that a bound on the extra token count alone does not answer.

We study one cohort launched together. Rejected requests may wait for a subsequent launch. Except in the separate shared-prefix analysis, the model has no new arrivals, pauses, sharing, beam expansion, preemption, recomputation or extra staging blocks. Each request advances one token per tick and releases its state after its last tick. Capacity is an integer budget of interchangeable pages already net of all other memory. The measured quantity is the number of admissions surrendered at launch. No claim about end-to-end throughput or delay follows directly.

### Relationship to existing work

Bertsimas and Sim [1] develop the protection term for a cardinality budget on uncertain coefficients. Monaci and Pferschy [2] derive worst-case prices for a robust knapsack as a function of the uncertainty budget and maximum relative weight increase. The distinction here is that a job contributes **zero** after its nominal release and can return with its *entire* accumulated load. The relative coefficient change in such a row is undefined. The same request participates in many constraints, and the earlier prompt charges limit the total weight that can return.

Kwon et al. [3] describe block allocation for the KV cache. Wang, Ye and Zhou [4, equation (3)] use simultaneous dynamic feasibility under deterministic prefill and decode lengths and study total completion time. Chen, Ye and Zhou [5] schedule with interval predictions. Cheng, Do and Nguyen [6] study reservation, routing and other choices with Wasserstein ambiguity in output lengths. Ao et al. [7] analyze congestion and stability when resident state grows. Our claim concerns the sharp additive count lost in one feasible launch under a simultaneous overrun budget. The top-$\Gamma$ operation and the deterministic memory profile are established ingredients.

The December 2026 vLLM release [8] still uses ceiling division by block size in the single-type cache manager. The same release includes admission caps, speculative slots and hybrid cache groups. The page formula below applies to an isolated full-context pool without those corrections. For a hybrid architecture, treating its full-attention layers this way may be useful if their memory can be budgeted separately. It does not model recurrent-state storage, windowed attention or the allocator as a whole.

## Model and exact checks

Request $i$ has positive integer prompt length $p_i$, nominal decode length $d_i\ge1$ and cap $u_i\ge d_i$. A page holds $B\ge1$ tokens. At tick $t=1,2,\ldots$ a live request uses
$$
g_i(t)=\left\lceil (p_i+t)/B\right\rceil,\qquad c_i=g_i(1).
$$
This convention charges the newly produced token before freeing a completed request. Charging the last token at another tick changes boundary examples. The capacity is $C$. An integer budget $\Gamma\ge1$ permits at most $\Gamma$ distinct requests to extend to any lengths in $[d_i,u_i]$. Early completions only help.

For a proposed set $S$ let $A(t)$ be the sum of $g_i(t)$ over $i\in S$ with $d_i\ge t$. Write $T_\Gamma(H,t)$ for the sum of the largest $\min(\Gamma,|H|)$ loads in $H$ at $t$. The three tests are
$$
\begin{aligned}
\text{nominal}\quad &A(t)\le C,\\
\text{joint caps}\quad &T_\Gamma(\{i\in S:u_i\ge t\},t)\le C,\\
\text{robust}\quad &A(t)+T_\Gamma(\{i\in S:d_i<t\le u_i\},t)\le C.
\end{aligned}
$$
Each test holds at every tick. The last is exact. Any realized extension set contributes at most the displayed increment. A violation at a single tick is witnessed by extending just the maximizing jobs there. The adversary chooses one set for the run, even though different rows can have different witnesses. Between changes of membership the load is nondecreasing. Checking endpoints among $d_i,u_i$ suffices for robustness, and the corresponding single endpoint family suffices for either simpler test.

### Joint caps can be repaired exactly

Any robust selection passes the joint cap test since it can realize any chosen set of at most $\Gamma$ live jobs at a given tick. This distinction is necessary. Take $n$ identical jobs with $p=d=1$, $B=1$, $C=2n$, $u=C-1$ and $\Gamma=2$. The nominal batch fits and each job fits individually. No pair can safely coexist to both caps.

**Proposition 1.** Process jobs by nonincreasing $u_i$. Add each to a running set. If its joint cap row at $u_i$ overflows, permanently delete one largest prompt in the running set. The result has maximum cardinality among joint-cap-feasible subsets. Replacing $u_i$ by $d_i$ and using width $n$ gives the corresponding nominal algorithm.

*Proof.* The processed set is feasible at each step. At times later than the current cap the new job is absent. Earlier, all processed jobs are present in the cap test and have no greater loads. Deleting a largest prompt, when necessary, does at least as well as undoing the insertion.

Inductively take a maximum feasible solution avoiding all previous deletions. On an overflowing row this solution omits some current job. If it contains the job selected for deletion, exchange that job for the omitted one. Up to the current cap the new job has weakly smaller load. Later, all unprocessed jobs are absent and the processed set before deletion was feasible at these later ticks. The exchange preserves optimality and avoids the next deletion. This proves the result, including tied deadlines. $\square$

Start with a nominally feasible $n$-job cohort. Let $\tau$ be the required deletions in Proposition 1, and $m=n-\tau$. The minimum robust deletion count is at least $\tau$. Applying the bounds below to the surviving $m$ gives an upper bound of $\tau$ plus the stated loss, since subsets preserve nominal feasibility. When $m\le\Gamma$ the joint cap test already suffices.

A maximum-cardinality joint-cap repair can lose a robust job. Take $B=16$, $\Gamma=2$, $C=5$ and four $(p,d,u)$ triples
$$
(16,1,18),\quad (15,2,18),\quad (15,1,2),\quad (15,1,2).
$$
The nominal peak is five. At tick 18 the first pair needs six pages. The greedy rule strictly prefers deleting the first job. The remaining three can need six at tick 2, forcing another deletion. Deleting only the second job instead leaves three jobs with robust peak four.

### A worked one-token example

Take $B=16$, $C=184$ and $\Gamma=1$. There are 92 long jobs with $p=15$ and $d=u=2$, and eight short jobs with $d=1,u=2$ and prompts $15+32j$ for $j=0,\ldots,7$. The first tick costs $92+8+56=156$ pages. The second nominally costs $184$. The largest single overrun brings that to $200$. Keeping any $r$ short jobs leaves one with second-tick cost at least $2r$. At least $r$ long jobs must therefore be dropped. Deleting all eight short jobs is feasible, so the exact minimum deletion count is eight.

With identical prompts, deleting the $\Gamma$ longest nominal jobs always suffices. Whenever any nominal job survives a tick, those deleted jobs would all have been active and they free enough to cover $\Gamma$ overruns. Without a nominal survivor the joint cap test suffices. This bound can be attained by $\Gamma$ one-tick and $3\Gamma$ two-tick jobs, all with $p=15$, $B=16$, $u=2$ and $C=6\Gamma$.

## A sharp price for simultaneous admission

Consider a cohort of size $m$ satisfying the nominal and joint cap tests. Let $D$ denote its minimum robust deletion count. Define the cross-growth factor
$$
K_*=\max\left(\{1\}\cup
\left\{\frac{g_j(t)}{g_j(d_i)}:
 d_i<t\le\min(u_i,u_j)\right\}\right),
$$
where the inner maximum ranges over ticks and ordered pairs including $j=i$. One can check the last eligible tick per pair. The denominator measures what job $j$ cost before job $i$ began overrunning. This compares positive loads and stays meaningful at a release.

For fixed $B$, let $W_\kappa(m,\Gamma)$ be the largest $D$ among these instances, allowing integer capacities and lengths to vary subject to $K_*\le\kappa$. Write $\kappa=\infty$ for no restriction.

**Theorem 2.** Uniformly over page sizes, as $m/\Gamma\to\infty$,
$$
\begin{aligned}
W_\infty(m,\Gamma)
  &=\sqrt{2\Gamma m}+O(\Gamma+\log m),\\
W_\kappa(m,\Gamma)
  &=\sqrt{2\Gamma m(1-1/\kappa)}
    +O\!\left(\Gamma(m/\Gamma)^{1/3}\right)
\end{aligned}
$$
for each fixed $1<\kappa<\infty$. At $\kappa=1$ the loss is zero. The upper bounds come from polynomial-time deletions. The lower bounds use two distinct nominal lengths and a common upper length. For an additive limit $u_i-d_i\le\Delta$ with fixed positive integer $\Delta$, the second leading term is sharp with
$$
\kappa=1+\frac{\lceil\Delta/B\rceil}{\lceil2/B\rceil}.
$$
In particular one extra token gives $\sqrt{\Gamma m}$ to leading order when $B\ge2$.

The asymptotic parameter is $m/\Gamma$. Finite upper bounds below can be loose for small batches. Retaining any $\min(m,\Gamma)$ jobs is a simple alternative when a construction is too conservative.

### Two deletion lemmas

Use $C\ge m$, since each job initially costs at least one page. Write
$$
a(t)=1+\lfloor(t-1)/B\rfloor,\qquad
a(t)\le g_i(t)\le a(t)+c_i.
$$
The right inequality allows a page-boundary carry. All $g_i(t)$ have the same weak order by prompt length.

**Lemma 3 (trimming).** Let a list of candidate initial costs, sorted nonincreasingly and ended by a zero sentinel, be $c_{(1)},\dots,c_{(r)},c_{(r+1)}=0$. Suppose its sum is at most $s C$. There exists $0\le h\le r$ such that
$$
h+\Gamma m c_{(h+1)}/C\le\sqrt{2s\Gamma m}.
$$

*Proof.* Call the minimum left side $y$. For each integer $h\ge0$, extending the list by zeros, $c_{(h+1)}\ge C(y-h)_+/(\Gamma m)$ because $y\le r$. The sum of $(y-h)_+$ dominates the integral of this decreasing function over the positive real line, equal to $y^2/2$. The mass bound proves the claim. $\square$

**Lemma 4 (thinning).** After any preliminary deletions, designate the ticks at which further protection is needed. Suppose every possible overrun job there has $c_i\le w$. Set
$$
q=\Gamma w/C+1/m,\quad L=\lfloor1/q\rfloor,\quad
\lambda=1/L,\quad K=\lceil(\Gamma+1)/(1-\lambda)\rceil .
$$
If $q\le1/2$, the following procedure protects all designated ticks with at most $K+4\lceil\log_2 m\rceil + m/L$ more deletions.

1. Delete the $K$ longest nominal jobs, or all jobs if fewer remain.
2. In every nonempty bin $2^j C/m<c_i\le2^{j+1}C/m$, $j\ge0$, reserve and delete up to four longest nominal jobs in that bin.
3. Sort the rest by nonincreasing $d_i$. In each complete consecutive block of $L$ jobs delete one largest prompt.

*Proof.* At any designated tick with no surviving nominal job, joint caps suffice. Otherwise the $K$ first deletions were all active, contributing at least $Ka(t)$. Write $F$ for the active load of the bin deletions. Just before step 3 the nominal load is at most $C-Ka(t)-F$.

The $K$ deletions and the bin deletions are disjoint. The active jobs in step 3 are a prefix of its list. Each fully active complete block loses at least a $\lambda$ fraction of its load. A single partial block may still be active, possibly the final incomplete block. Let $b$ be the maximum initial cost among the active jobs of that partial block, or zero in their absence. Its missing fractional credit is at most $a(t)+b$, since fewer than $L$ jobs can be involved. Thus the new nominal load is at most
$$
(1-\lambda)(C-Ka(t)-F)+a(t)+b .
$$
If $b>C/m$, that job survived step 2. Its bin therefore had four deletions with at least as late nominal deadlines, all currently active and each with initial charge at least $b/2$. Hence $(1-\lambda)F\ge b$ because $\lambda\le1/2$. Otherwise $b\le C/m$. Adding at most $\Gamma(a(t)+w)$ for overruns gives a total at most
$$
(1-\lambda)C+\Gamma w+C/m\le C,
$$
where the coefficient of $a(t)$ is nonpositive by the choice of $K$ and $\lambda\ge q$. There are at most $\lceil\log_2 m\rceil$ bins. $\square$

This treatment of a partial block matters. Its largest prompt may still be live at a tick when the larger prompt deleted from the same block has already completed.

### Unrestricted upper bound

Assume $m\ge16\Gamma$. Apply Lemma 3 to all initial costs with $s=1$. Delete the first $h$ jobs, set $w=c_{(h+1)}$, then use Lemma 4 at every tick. We have $q\le\sqrt{2\Gamma/m}+1/m<1/2$, $K\le2\Gamma+2$ and
$$
\frac{m}{L}\le\frac{mq}{1-q}\le mq+2mq^2
 \le \frac{\Gamma m w}{C}+4\Gamma+3.
$$
For the last step, $2mq^2\le4\Gamma+4\sqrt{2\Gamma/m}+2/m\le4\Gamma+2$. Consequently
$$
D\le\sqrt{2\Gamma m}+6\Gamma+5+4\lceil\log_2 m\rceil .
$$

### Localizing the overrun interval

For the second bound the key step is to limit the **total** initial charge that can threaten a nearly full tick. Use the original nominal load $A$ throughout. Set
$$
x=m/\Gamma,\qquad k=\lceil x^{1/3}\rceil,\qquad
J=\Gamma k,\qquad P=C/(\Gamma k^2).
$$
Delete $J$ largest initial costs. Every remaining cost is at most $C/J$. Among jobs still having $c_i>P$, take jobs by nonincreasing $d_i$ and delete them until their initial costs sum to at least $C/k$ or the list runs out. Call these deletions $R$. At most $J$ are needed, since $JP=C/k$.

If the threshold is never reached, all remaining jobs have $c_i\le P$, so Lemma 4 applies directly. Otherwise put $r=\min_{i\in R}d_i$. Every remaining job with $c_i>P$ has $d_i\le r$.

At this point we will trim a further set, then always perform the $K$ longest deletions of Lemma 4 on the survivors. Consider a tick with some ultimate nominal survivor. All $K$ deletions are active, covering $\Gamma a(t)$. The remaining overrun component is at most $\Gamma C/J=C/k$. At ticks $t\le r$ the disjoint set $R$ is active and covers this component. At every tick with $A(t)\le(1-1/k)C$ the original slack already covers it. As before, ticks with no surviving nominal job are safe.

If any other ticks exist, take the first $v>r$ with $A(v)>(1-1/k)C$. Every remaining job with $c_i>P$ that could overrun at any still-unprotected tick must have
$$
d_i\le r<v\le u_i.
$$
Here $v$ uses the original load, independent of the subsequent trimming. Let $H$ contain all remaining jobs with $c_i>P$ and $d_i<v\le u_i$. This one set covers the large overrun candidates at every still-unprotected tick. If $H$ is nonempty, let $s=\min_{i\in H}d_i$. At tick $s$ the original nominal batch included all of $H$, and separately every job nominally active at $v$. Using a job with deadline $s$ and cap at least $v$ in the definition of $K_*$ gives
$$
\sum_{i\in H} c_i\le C-A(v)/\kappa
 \le C\big(1-(1-1/k)/\kappa\big).
$$
If no such $v$ exists set $H=\varnothing$. The displayed mass bound with its last expression remains valid for an empty set.

Use Lemma 3 only on $H$. Delete the first $h$ jobs from its sorted list, then invoke Lemma 4 with $w=\max(P,c_{(h+1)})$ on the still-unprotected ticks. The same bounds on $q,K$ and $m/L$ apply since $1/k^2\le\sqrt{2/x}$. Even when $H$ is empty, the $K$ deletions protect the early or slack ticks as argued above. In total, writing $E=6\Gamma+5+4\lceil\log_2 m\rceil$,
$$
D\le2J+m/k^2+
\sqrt{2\Gamma m\big(1-(1-1/k)/\kappa\big)}+E.
$$
The extra term inside the square root adds at most $\sqrt{2\Gamma m/k}$ by $\sqrt{a+b}\le\sqrt a+\sqrt b$ for nonnegative $a,b$. All the corrections are $O(\Gamma x^{1/3})$. For $\kappa=1$ an easier argument is exact. At a tick with any actual overrun take the earliest nominal deadline among the live overrunning jobs. All current jobs were nominally present then and none has grown since. The original capacity suffices.

The constructions use sorts, scans and integer arithmetic. The first nearly full tick $v$ can be found by binary search between consecutive nominal releases, since demand is nondecreasing on each such interval. The running time is polynomial in the number of jobs and the bit lengths of their parameters.


### Two-cohort lower bound

Choose integers $1\le a<L$ with $Ba\ge2$. Use $T=B(L-a)+1$, so a prompt of length $Ba-1$ costs $a$ pages initially and $L$ at tick $T$. Put
$$
h=\max\{0,\lfloor\sqrt{2\Gamma m(1-a/L)}\rfloor-2\Gamma\},
\qquad C=(m-h)L .
$$
Use $m-h$ long jobs with this prompt and $d=u=T$. The $h$ short jobs have $d=1$, $u=T$, and prompt lengths $Ba-1+B M_i$ for
$$
M_i=\left\lceil (h-i)L/\Gamma\right\rceil,\qquad i=1,\ldots,h .
$$
Each short job has an extra $M_i$ pages at every live tick. For positive $h$ the cross-growth factor is $L/a$, attained by a long job across the short interval.

The first nominal load is at most
$$
ma + Lh(h-1)/(2\Gamma)+h\le(m-h)L .
$$
For $h>0$ the last inequality follows from $(h+2\Gamma)^2\le2\Gamma m(1-a/L)$. For $h=0$ it is immediate. Later nominal loads are bounded by the final long-job peak $C$. The worst joint cap row occurs at $T$ and costs at most $\Gamma L+hL+\Gamma\le C$ for $m\ge16\Gamma$. Indeed $h\le\sqrt{2\Gamma m}$ implies $2h+2\Gamma\le m$ in this range.

Retain $r$ short jobs. If $r\le\Gamma$ their combined possible terminal load is at least $rL$. If $r>\Gamma$, even the $r$ lightest short jobs have top-$\Gamma$ load at least
$$
\Gamma L+\frac{L}{\Gamma}\sum_{j=r-\Gamma}^{r-1}j
  =L\big(r+(\Gamma-1)/2\big).
$$
At least $r$ long jobs must be omitted. Hence total deletions are at least $h-r+r=h$, and deleting all short jobs attains $h$.

Letting $L/a$ approach a fixed $\kappa>1$ from below, with rational approximations as accurate as needed at each $m$, proves the bounded-growth lower bound. Taking $a=2$ and $L$ tending to infinity sufficiently rapidly gives the unrestricted bound. For an additive token limit $\Delta$ the page count can rise by at most $\lceil\Delta/B\rceil$ from at least $\lceil2/B\rceil$. Set $a=\lceil2/B\rceil$, $L=a+\lceil\Delta/B\rceil$, and change $T$ to $1+\Delta$. The endpoint charges remain the same, attaining that growth ratio. This completes the proof of Theorem 2. $\square$

## Finite repairs with a prompt floor

Assume nominal and joint-cap feasibility except where we explicitly drop the latter. Let $p_i\ge p_0\ge1$ and $0\le u_i-d_i\le\Delta$ for positive integers $p_0,\Delta$. Write
$$
a_0=\lceil(p_0+1)/B\rceil,\qquad r=\lceil\Delta/B\rceil .
$$
For fixed $B,p_0,\Delta$, the sharp leading term from Theorem 2 becomes $\sqrt{2\Gamma m r/(a_0+r)}$. Indeed $K_*\le1+r/a_0$, and the lower family can take $a=a_0$, $L=a_0+r$, $T=1+\Delta$. Its smallest prompt is $Ba_0-1\ge p_0$. The following finite results allow the floor to vary with $m$.

### Exactly when does one deletion always suffice?

**Theorem 5.** Across all such cohorts of $m\ge1$ jobs, every cohort admits a robust selection of at least $m-1$ jobs if and only if
$$
\Gamma\ge m-1\qquad\text{or}\qquad a_0\ge (m-1)r .
$$
If $\Gamma\ge m$, no deletion is ever needed. Otherwise the worst loss is exactly one when the displayed condition holds. When it fails, a cohort with loss exactly two exists. Other cohorts may lose more.

*Proof.* The following sufficient condition uses nominal feasibility alone and allows **every remaining job** to extend simultaneously. Delete the $k$ jobs with latest nominal deadlines if their initial charges sum to at least $(m-k)r$. At any tick $t$ with a live remaining job, take $s=\max(1,t-\Delta)$. Every remaining job that could be live at $t$ has $d_i\ge s$. Each deleted job has a deadline at least this late too. Thus all those jobs were nominally present at $s$. From $s$ to $t$ the remaining jobs can grow by at most $(m-k)r$ pages in total. The deleted charges pay this increase.

Consequently, with $a=\min_i c_i$, nominal feasibility alone gives the second bound in
$$
D\le \min\left\{(m-\Gamma)_+,\ \left\lceil\frac{mr}{a+r}\right\rceil\right\}.
$$
Here $(x)_+=\max(0,x)$. Under joint-cap feasibility the first bound also holds by retaining any $\min(m,\Gamma)$ jobs. Together these prove sufficiency.

For $\Gamma<m$, take identical prompts $Ba_0-1$, a single one-tick job and $m-1$ two-tick jobs, all capped at two. Capacity $\max\{ma_0,(m-1)(a_0+1)\}$ passes both tests. Extending the short job requires $m(a_0+1)$ pages. Deleting it suffices.

For necessity suppose $\Gamma\le m-2$ and $a_0<(m-1)r$. Put
$$
a=(m-1)r-1,\quad L=a+r,\quad p=Ba-1,\quad T=Br+2,\quad C=(m-1)L.
$$
Then $p\ge p_0$. Take the following triples $(p_i,d_i,u_i)$.

| Job | Prompt | Nominal | Cap |
|:--|--:|--:|--:|
| First | $p+B$ | $1$ | $1+\Delta$ |
| Second | $p$ | $T-1$ | $T$ |
| Other $m-2$ jobs | $p$ | $T$ | $T$ |

The initial nominal load is $ma+1=C$. Until $T-1$, subsequent nominal rows cost at most $(m-1)L=C$. The last costs $(m-2)(L+1)\le C$ since $L=mr-1\ge m-2$. No live job ever needs more than $L+1$ pages. This also proves joint-cap feasibility.

At $1+\Delta\le T-1$, extending the first job adds $L+1$ pages to an exactly full nominal row. Any one other deletion frees only $L$. Deleting the first job instead leaves the second free to extend at $T$, requiring $(m-1)(L+1)>C$. These are two separate one-job scenarios, so the counterexample works even for $\Gamma=1$. Dropping both special jobs suffices. $\square$

The argument also settles the version with nominal feasibility alone. In that case the necessary and sufficient condition is just $a_0\ge(m-1)r$. For $m\ge3$ the same example works for every $\Gamma\ge1$, as the restriction on $\Gamma$ was used only to verify joint caps. For $m=2$ and $a_0<r$, take two identical jobs with $p=Ba_0-1$, $d=1$, $u=1+\Delta$ and $C=2a_0$. Even a single remaining job can require $a_0+r>C$ pages. At $m=1$ deleting the sole job always suffices.

For $m=32$, $B=16$, $\Delta=1$ and $\Gamma=1$, a minimum prompt of **480 tokens** guarantees one deletion suffices. At a floor of 479 the example has $C=961$. All 32 single deletions fail.

### Exact thresholds beyond one omission

**Theorem 5a.** Keep the assumptions of Theorem 5 including joint-cap feasibility. Let $k\ge2$, $m\ge2k^2$ and $\Gamma\ge k-1$. Define $S=mr-k(a_0+r)$ and $\delta=\Delta-(r-1)B$. The conditions for the universal existence of a robust subset of size at least $m-k$ are as follows.

- When $\Gamma\ge m-k$, joint caps alone suffice.
- When $k\le\Gamma<m-k$, the exact condition is $S\le0$.
- When $\Gamma=k-1$, it is $S\le0$ or $[S=1\ \land\ (\delta=1\ \lor\ p_0=Ba_0-1)]$.

Outside the guarantee region there exists a cohort needing exactly $k+1$ omissions. This covers every budget for $k=2$ and $m\ge8$.
The [proof and five constructions](THRESHOLD.md) are given separately. The new case $S=1$ follows by examining equality in the page gains at a violation. After the first $k-1$ omissions, one may have to select a job that can actually return and exchange one of the preliminary omissions. A latest-deadline choice alone can fail. At the lower boundary different ticks require mutually incompatible sets of omissions, each tested against its own allowable overrun scenario.

For 32 jobs with $B=16$ and $\Gamma=\Delta=1$, the two-omission threshold is 224. A cohort at 223 fits in 493 pages nominally but defeats all 496 pairs. For nine jobs with $B=16$, $\Gamma=1$ and $\Delta=2$, both floors 46 and 47 charge three pages at the first tick. Only 47 guarantees at most two omissions. This within-page distinction concerns a worst case over all cohorts.

### A second finite algorithm for larger losses

The preceding linear-in-$m$ bound can become loose beyond the one-deletion regime. We can price the first few pages of each return separately from its excess. Define a ratio that measures growth only for jobs still nominally active at the later tick.
$$
\widehat\kappa=\max\left(\{1\}\cup
  \{g_i(t)/g_i(d_j): d_j<t\le\min(u_j,d_i)\}\right),
\qquad \eta=1-1/\widehat\kappa .
$$
Thus $\widehat\kappa\le K_*$. The overrun job itself is excluded by $d_i\ge t$. For each fixed $\kappa>1$, Theorem 2's growth-dependent formula still holds if the restriction is weakened to $\widehat\kappa\le\kappa$. The only use of $K_*$ in that upper proof for $\kappa>1$ compares jobs nominally present at $v$ to themselves at $s$. The two-cohort lower family attains the same ratio using such a job. The endpoint $\widehat\kappa=1$ is different.

**Proposition 6.** For each integer $K\ge\Gamma$, set $w=\lfloor Ka/\Gamma\rfloor$, where $a=\min_i c_i$. A polynomial-time repair satisfies
$$
D\le K+\min\left\{
 \left\lfloor\frac{mr}{r+w}\right\rfloor,
 \left\lfloor\frac{\eta C}{w}\right\rfloor\right\}.
$$

*Proof.* Retain all jobs initially and process them by nonincreasing $d_i$. Let $N(t)$ be the nominal load of all retained jobs, including those awaiting processing. When processing $j$, permit its extension for the first time. Test
$$
N(t)+\sum_{i\in E}(c_i-w+1)_+\le C
$$
for every tick and every set $E$ of at most $\Gamma$ retained, processed jobs eligible to overrun at $t$. Take the largest excesses and use the same endpoints as before. If any test fails, permanently delete $j$. This restores the previous inequalities since $j$'s nominal contribution can only disappear.

Suppose $j$ is the $h$th deletion. At a violating tick $t$, choose a violating $E$ with only positive excesses. Necessarily $j\in E$, and every deleted job has $c_i\ge w$. At $s=d_j<t$ the original nominal batch included the preceding $h-1$ deletions, all of $E$, and the $n$ retained jobs nominally active at $t$, as three disjoint sets. The deadline order gives the first two inclusions. Write $N_s$ for the charge at $s$ of just those $n$ survivors. Then
$$
(h-1)w+N_s+\sum_{i\in E}c_i\le C
 <N(t)+\sum_{i\in E}c_i-|E|(w-1).
$$
The integer growth $N(t)-N_s$ is at least $hw$, since $w\ge1$ and $|E|\ge1$. It is at most $nr\le(m-h)r$ and at most $\eta N(t)\le\eta C$. Apply both inequalities at the last deletion.

After this pass remove the $K$ latest nominal jobs, or all remaining jobs if fewer. At a tick with a nominal survivor, these $K$ jobs were active and free at least $K(a+\lfloor(t-1)/B\rfloor)$ pages. For every actual return,
$$
g_i(t)\le c_i+\lceil(t-1)/B\rceil
 \le (c_i-w+1)_+ +w+\lfloor(t-1)/B\rfloor .
$$
The reserved deletions pay the last two terms for up to $\Gamma$ returns since $Ka\ge\Gamma w$ and $K\ge\Gamma$. The tested inequalities cover the excesses. With no nominal survivor joint caps suffice. $\square$

Taking $K=\Gamma\lceil\sqrt{mr/(\Gamma a)}\rceil$ gives $D\le 2\sqrt{\Gamma mr/a}+\Gamma$. This bound is uniform as $a$ varies. For $m=10^6$, $a=100$, $\Gamma=r=1$, taking $K=99$ gives $D\le199$. The two-cohort family with $L=101$ and a one-token shift gives a loss of 138 for the same floor.

If $\widehat\kappa=1$, Proposition 6 gives $D\le\Gamma$. The loss can still be of order $\Gamma$. At $B=16$, take $\Gamma$ copies each of $(p,d,u)=(2,2,2)$ and $(15,1,2)$, with $C=2\Gamma$. The first type never grows. The returning type grows from one to two pages, giving $K_*=2$. Both feasibility tests pass. Extending all short jobs costs $3\Gamma$ at tick two. Each deletion removes at most two pages. Deleting $\lceil\Gamma/2\rceil$ short jobs therefore attains the minimum. This distinguishes growth of a nominal survivor from growth of the returning job.

### Exact extra tokens after one deletion

An operator can also ask the inverse question. For a fixed nominally feasible cohort of $m\ge2$ jobs, how many extra tokens $h$ can **each** remaining request be allowed to generate if exactly one job is deferred? All survivors may extend at once. Take a nonempty survivor set $S$. The worst case extends every $i\in S$ to $d_i+h$.

**Proposition 7.** The exact maximum $h$ for no deletion and for each possible single deletion can all be computed together in $O(m^2)$ arithmetic and comparison operations.

*Proof.* For each distinct original deadline $t$ consider tick $t+h$. Its active set $I=\{i\in S:d_i\ge t\}$ is independent of $h$. Ignore empty rows. With $n=|I|$, define slack and page remainders by
$$
C-\sum_{i\in I}g_i(t)=qn+\ell,\qquad 0\le\ell<n,\qquad
z_i=Bg_i(t)-p_i-t .
$$
Each $z_i$ is in $\{0,\ldots,B-1\}$. Sort the remainders in increasing order, indexing from one. This row permits exactly
$$
0\le h\le Bq+z_{(\ell+1)} .
$$
Indeed, adding $qB+b$ tokens for $0\le b<B$ increases the row by $qn$ pages plus the number of $z_i<b$. An additional full block would exceed the slack. Taking the minimum across rows is exact by the endpoint test. Checking a deadline belonging only to an omitted job is harmless because it remains a legitimate tick.

One initial sort suffices. Put $a_i=(-p_i)\bmod B$ in nondecreasing order. At a deadline $t$ the desired ordering of $z_i=(a_i-t)\bmod B$ is the cyclic rotation beginning at the first $a_i\ge t\bmod B$, wrapping to the first job if necessary. A linear scan removes inactive jobs and records the current ranks. Tied remainders are interchangeable. Omitting an active job increases slack by its charge, decreases $n$ by one and removes one ranked entry. Compute the new index by division and skip the removed entry if it comes at or before that index. This takes constant time per possible omission given the sorted positions. Inactive omissions leave the row unchanged. An omission leaving an empty row adds no restriction. With at most $m$ rows, the scans and all omission updates use $O(m^2)$ operations in total. $\square$

Neither the largest prompt nor the latest deadline offers a positive constant approximation to the best allowance, even if one takes the better of the two. For any integer $v\ge2$, use the three $(p,d)$ pairs
$$
B(2v+1,1),\qquad B(2v,v+2),\qquad B(1,v+3).
$$
The first and second deadlines both require $C=4v+5$ pages. Omitting the first job, which has the largest prompt, leaves the second row full and permits no extra token. Omitting the third, which finishes last, frees two pages in the first row. The two survivors each grow by $\lceil h/B\rceil$ there, so at most $B$ extra tokens are possible, and the later row permits them. Omitting the middle job frees $2v+1$ pages in the first row, permitting $Bv$ extra tokens. The last job uses only $2v+4$ pages at its extended deadline. Thus the better heuristic obtains exactly $1/v$ of the optimum.

## Uniform asymptotics when growth and prompt lengths vary

The preceding fixed-parameter asymptotics alone give no sharp estimate as the growth factor approaches one. A two-pass deletion rule gives a bound in terms of the effective number of possible returns.

**Theorem 8.** Put $x=m/\Gamma$, $\eta=1-1/\kappa$ and $y=x\eta$, allowing $1<\kappa\le\infty$. For every $m\ge16\Gamma$ and every integer $k\ge1$ with $k^4\ge y$, the largest minimum robust deletion count over nominally feasible and joint-cap-feasible cohorts with $K_*\le\kappa$ satisfies
$$
\begin{aligned}
\Gamma\sqrt{2y}-2\Gamma-1\ \le\ &\sup D\\
\le\ &\Gamma\sqrt{2y+y^2/k^4}+2\Gamma k+9\Gamma+6\\
&+4\left\lceil\log_2\max\{1,\Gamma\sqrt{3y}\}\right\rceil .
\end{aligned}
$$
In particular, taking $k=\lceil y^{3/10}\rceil$, uniformly over the parameters,
$$
\sup D=\Gamma\sqrt{2y}+O\!\left(\Gamma(1+y^{3/10})\right).
$$
The first term is asymptotically exact whenever $y\to\infty$. If $y=O(1)$, the worst loss is $O(\Gamma)$ even if $m/\Gamma$ is arbitrarily large. The case $\kappa=1$ remains exact at zero. All the same bounds hold under an additive overrun $\Delta$ and minimum prompt $p_0$, on taking $y=mr/[\Gamma(a_0+r)]$. In particular the sharp coefficient for growing prompt floors with $a_0/r\to\infty$ and $y\to\infty$ is $\sqrt2$ relative to $\sqrt{\Gamma mr/a_0}$.

### A mass bound at any violating row

At a violating tick $v$ after any deletions, write $S$ for the nominally active survivors and a witnessing set $E$ of at most $\Gamma$ additional overruns, taken together. Let $s$ be the earliest nominal deadline among **all** surviving jobs eligible to overrun at $v$. There is at least one by nominal feasibility. Every job in $S$, including each member of $E$, was nominally active at $s$. By the definition of $K_*$, applied using a job attaining this earliest deadline, the load of $S$ at $s$ was at least $1/\kappa$ times its violating load at $v$. Consequently any distinct jobs outside $S$ nominally active at $s$, even previously deleted jobs, have total initial cost strictly below
$$
Y=\eta C .
$$
For $\kappa=\infty$ this follows from nonemptiness of $S$. The bound uses the actual violating witness. A nearly full nominal row alone does not supply it.

### Two passes at cost thresholds

Set $J=\Gamma k$, $P_2=Y/(\Gamma k^2)$ and $P_1=kP_2$. In either pass with threshold $P$, delete the $J$ latest nominal deadlines among survivors with $c_i>P$, or the whole list if shorter. If there are any jobs above $P$ left, let $d$ denote the earliest nominal deadline among these $J$ deletions. Every survivor above $P$ has $d_i\le d$.

Use $P=P_1$ first. At any remaining violating tick, no survivor above $P_1$ can be eligible to overrun. Otherwise $s\le d$, so all $J$ deletions were nominally present at $s$. Their initial costs sum to more than $JP_1=Y$, a contradiction.

Use $P=P_2$ second. If any job above $P_2$ remains, every tick $t\le d$ for this second pass is safe. Indeed if it was violating before this pass, the cost of each possible return was at most $P_1+1+\lfloor(t-1)/B\rfloor$. The $J$ new deletions were all nominally active and each cost more than $P_2+\lfloor(t-1)/B\rfloor$. For exact real thresholds note that
$$
g_i(t)\ge c_i+\lfloor(t-1)/B\rfloor,\qquad
g_i(t)\le c_i+\lceil(t-1)/B\rceil.
$$
A deleted job costs at least $\lfloor P_2\rfloor+1+\lfloor(t-1)/B\rfloor$. A returning job costs at most $\lfloor kP_2\rfloor+1+\lfloor(t-1)/B\rfloor$, and $\lfloor kP_2\rfloor+1\le k(\lfloor P_2\rfloor+1)$. The $J=\Gamma k$ deletions pay for all returns. Deletion cannot create a violation at a previously safe row.

If any violations remain, let $v>d$ be the first violating endpoint among the $d_i,u_i$. Let $H$ be the surviving jobs with $c_i>P_2$ and $d_i<v\le u_i$. Every job above $P_2$ that could overrun at any still-violating endpoint belongs to $H$, since its deadline is at most $d$ and its cap reaches at least $v$. Choose a witnessing return set $E$ at $v$. By the mass bound, $\sum_{i\in H\setminus E}c_i<Y$. Delete $H\cap E$, using at most $\Gamma$ deletions. If no jobs above the second threshold remain or there are no violations, take $H=E=\varnothing$. Hence every job that could overrun at a remaining violating endpoint either has $c_i\le P_2$ or belongs to $H\setminus E$.

### Trimming with a floor

Let $\beta=\Gamma m/C$. Sort the costs of $H\setminus E$ in nonincreasing order with zero padding. Minimize $h+\beta w$ over prefix deletions $h$, with $w=\max(P_2,c_{(h+1)})$. If the minimum is $M$, then for every integer $0\le h<M-\beta P_2$ one has $\beta c_{(h+1)}\ge M-h$. The sum of these bounds dominates the integral of $M-t$ from $0$ to $M-\beta P_2$, giving
$$
\frac{M^2-(\beta P_2)^2}2\le\beta Y .
$$
This is the version of Lemma 3 with a lower floor. In particular
$$
h+\beta w=M\le\Gamma\sqrt{2y+y^2/k^4}\le\Gamma\sqrt{3y}.
$$
Delete the minimizing prefix. Every possible overrun at a still-violating endpoint now has $c_i\le w$.

### Thinning with fewer bins

Apply Lemma 4 with $q=\Gamma w/C+1/m$, $L=\lfloor1/q\rfloor$ and $K$ as there. We have $q\le\sqrt{3/x}+1/m<1/2$ for $x\ge16$. The following improvement replaces $\log_2 m$ by $\log_2\max\{1,\beta w\}$, at a cost of at most one extra deletion.

After deleting the $K$ longest nominal jobs, delete just one remaining job of latest nominal deadline among those with $c_i>\Gamma w$, if any. At every designated tick through that deadline the $K$ jobs and this new job together pay for all $\Gamma$ returns. At all later ticks no job above this threshold is nominally active. Therefore step 2 of Lemma 4 only needs the bins $C/m<c_i\le\Gamma w$. Its proof uses the maximum initial charge over the **active portion** of the partial block, so all the needed jobs fall in these bins or have $c_i\le C/m$. The number of bins is at most $\lceil\log_2\max\{1,\beta w\}\rceil$.

Finally $K\le2\Gamma+2$ and
$$
m/L\le mq+2mq^2\le\beta w+6\Gamma+3
$$
since $2mq^2\le 6\Gamma+4\sqrt{3/x}+2/m<6\Gamma+2$. Adding the $2J+\Gamma$ initial deletions, the trimming count $h$, the one extra thinning deletion and the bin counts gives the finite upper bound in the theorem. All rows can be checked just at the original endpoints. Any surviving violation must have some surviving endpoint as a witness and a deletion cannot create a violation at a previously safe row.

For the asymptotic estimate the extra term under the radical costs at most $\Gamma y^{3/2}/(\sqrt2 k^4)$ by rationalizing. The choice $k=\lceil y^{3/10}\rceil$ makes this and $2\Gamma k$ of the indicated order. The bin contribution is smaller. The existing two-cohort family with $L/a$ approaching $\kappa$ gives the lower bound, including the additive case by taking $a=a_0$, $L=a+r$ and $T=1+\Delta$. The preceding-token convention uses the analogous first charge.

For nonzero $y$ the chosen integer $k$ satisfies $k^4\ge y$ both below and above one. The construction uses only sorts, comparisons and endpoint scans. For rational bounds all comparisons can use exact rationals. The actual rational $K_*$ is also available from any finite input. $\square$

### If only growth of nominal survivors is bounded

The same theorem holds under $\widehat\kappa\le\kappa$ of Proposition 6 with $10\Gamma$ in place of $9\Gamma$. Here the comparison of nominal survivors uses $\widehat\kappa$, and the lower family satisfies even the stronger bound on $K_*$. Reserve and delete the $\Gamma$ latest nominal jobs before the two passes. Any later violating tick $v$ has a nominal survivor by joint caps, so every reserve job was nominally present at $v$. The reserve charge there is at least $\Gamma(1+\lfloor(v-1)/B\rfloor)$ and thus at least the total increase of the returning jobs $E$ between $s$ and $v$. The nominal survivors together with the reserve cost at $s$ at least $1/\kappa$ times their charges at $v$. Adding the returns' own charges at $s$ shows the original nominal charge of $S$ together with the reserve at $s$ exceeds $C/\kappa$. Therefore the mass bound still applies to every set disjoint from both $S$ and the reserve, as are both relevant sets. All other steps stand. For $\kappa=1$ the reserve alone suffices. This last variant is an analytic observation. The included stress test implements the version with $K_*$.

## Numerical challenges and length-based stresses

### Exact checks

For four-job multisets drawn from $p\in\{1,2,4\}$, $1\le d\le2$, $d\le u\le3$, we tested every combination of $B\in\{1,2,3\}$ and $\Gamma\in\{1,2\}$. An independent routine enumerated every integer length assignment within budget, tick and subset. All 18,360 profiles agreed on nominal, joint cap and robust peaks. At 57,147 profile-capacity combinations, the two greedy optima and an exact robust search matched exhaustive subset optima. At nominal capacity in 4,301 profiles the joint cap optimum exceeded robust size.

The robust search branches on deleting a member of an overloaded row. It prunes with the minimum number of the row's largest charges required to remove its overload. Every feasible subset must satisfy that particular extension scenario. This exact benchmark can take exponential time. The constructive bounds above do not use it. We also challenged the constructions on 560 mixed-size runs and tested all 1,698 surviving-short counts across 84 two-cohort designs. The direct length oracle checked both finite repairs on all 18,360 small profiles. For the latest-deadline rule the tests used nominal capacity alone and permitted every retained job to extend.

For the one-deletion threshold we checked 6,270 examples at every tick, enumerating which variable-length jobs extend to cap. Intermediate lengths only reduce the load. There were 1,140 zero-loss examples, 2,425 with loss one and 2,705 with loss two. For every two-deletion example every one-job deletion failed. Separately, on 1,200 heterogeneous profiles and 60 aligned stresses we checked every tick of the latest-deadline rule and 21,492 clipping runs across all $\Gamma\le K\le m$. The independent pass rebuilt the eligibility sets from scratch and checked every rejection, both bounds on their count and the final robust load. There were 5,247 runs with rejections, including 1,255 with multiple rejections. These are finite tests of the proofs and code.

A separate implementation recomputes 34,344 stress rows, 27,304 comparisons between charging conventions, 196,218 common allowances using the cyclic order, and 3,520 parameter cases for the threshold construction. The moving-growth rule is tested on 1,100 generated batches and 200 two-cohort examples. The checks include violations involving different nominal deadlines, a binding trimming floor and nonempty sets of risky jobs after both passes. They test the finite construction and do not establish the asymptotic bound.

### Workload construction and data use

The primary length stress uses the public FreeInference release [9], final week August 30 through September 5, 2026, revision beginning `f65ece8f88f5`. We read only model label, start time and provider-reported prompt and completion counts. Of 190,544 rows, 162 with zero completions were excluded by $d\ge1$. Within each of eight model labels we sorted the 190,382 remaining rows by start time, breaking ties by row order. We formed 5,946 disjoint groups of 32, leaving 110 final rows across labels. The largest labels, DeepSeek-V4-Flash and GLM-5.3-Flash, supply 3,409 and 1,600 groups. Results are therefore request-weighted within a workload dominated by two labels.

The launches are artificial. Across the 5,946 groups, elapsed time from the first recorded start to the last was at least 16.782 seconds, with median 167.625 seconds rounded to milliseconds. No group started within a ten-second window. The source verification script recomputes these aggregate spans before discarding timestamps. We do not infer that these requests ran together or reached the same device.

A historical comparison uses both 2023 Azure trace samples from Patel et al. [10], revision beginning `77ed9f007086`. In source order 8,819 Code and 19,366 Conversation rows yielded 275 and 605 complete groups, leaving 25 rows. The README gives November 11 while both CSVs show November 16, 2023. Only token counts and file order enter the calculation.

Both datasets are licensed CC BY 4.0. The accompanying source ledger gives full revisions, checksums, transformations and credit. No prompt text, user identifiers or timestamps are distributed. The 2026 workload contains extensive cache reuse [9]. We charge each reported prompt in full to an isolated equivalent pool. A model name here identifies a source of lengths. Actual providers can use compressed, hybrid, shared or windowed state. No claim is made about their allocator behavior.

In the stress calculation each group starts together. Observed output counts set $d_i$ and $C$ is the group's exact nominal peak, representing zero extra headroom. Caps are artificial perturbations $d_i+1$ and $2d_i$. We test $\Gamma=1,4$, with $B=16$ and additional $B=1,64$ checks for Azure. These are deliberately tight stress cases. They use realized lengths as a reference and do not estimate forecasting accuracy. For each exact optimum a second implementation checks the surviving subset and every subset one job larger, when such subsets exist. Monotonicity then proves optimality.

### Sensitivity to slack

At $B=16$ the following counts give groups that exceed nominal capacity. The final column counts groups whose robust peak exceeds $1.01C$.

| Length source | $\Gamma$ | $+1$ | $2d$ | $2d$ above 1% |
|:--|--:|--:|--:|--:|
| FreeInference, 5,946 | 1 | 4,601 | 5,185 | 0 |
| FreeInference, 5,946 | 4 | 5,170 | 5,894 | 0 |
| Azure Code, 275 | 1 | 51 | 55 | 0 |
| Azure Code, 275 | 4 | 195 | 215 | 0 |
| Azure Conversation, 605 | 1 | 497 | 578 | 221 |
| Azure Conversation, 605 | 4 | 530 | 605 | 537 |

All one-token perturbations in these samples stayed within 1% extra headroom. For $\Delta=1$ every job that could still be live at $t>1$ was nominally present at $t-1$, and each can grow by at most one page. Thus $m$ extra pages suffice for any $\Gamma$.

The 190,272 grouped FreeInference requests have minimum prompt 1,490, giving $a\ge94$. Theorem 5 explains why dropping one latest nominal job covers all 31 possible one-page increases among the survivors, for either overrun budget. The smallest initial nominal group charge is 18,556 pages. Even a 32-page allowance is below 1% in every group. The much larger $2d$ stresses in that sample also needed at most one deletion per group, a separate empirical finding. For Azure Conversation at $\Gamma=4$ and $2d$, nine groups required two deletions. No joint cap constraints failed at nominal capacity in these tests.

![Share of groups still exceeding capacity as extra 16-token pages are added to each nominal peak. Solid lines allow one overrun and dashed lines allow four. The axes differ across panels.](figures/headroom.pdf)

### A common allowance in the 2026 sample

We next kept each group's nominal capacity fixed and allowed every survivor to extend by the same number of tokens. This is a separate test with no limit on the number of overruns. For ties the latest-deadline and largest-prompt choices use the earliest row in the ordered group. An omission counts as optimal whenever it achieves the best value, including ties.

| Omission | Minimum allowance | Median | Maximum | Optimal groups |
|:--|--:|--:|--:|--:|
| None | 0 | 0 | 4 | |
| Latest deadline | 114 | 4,952 | 32,784 | 289 |
| Largest prompt | 758 | 13,443 | 32,858 | 5,883 |
| Exact choice | 758 | 13,443 | 32,858 | 5,946 |

The simple charge test in Theorem 5 already certifies $16\lfloor c_j/31\rfloor$ extra tokens per survivor when deleting latest job $j$. This certificate has minimum 112 and median 4,944 here. The exact allowance for this rule has minimum 114. Choosing the largest prompt instead reaches the optimum in 98.9% of groups, although the three-job family rules out a universal approximation guarantee. In 63 groups neither choice attains the optimum. These large allowances reflect the space freed by long prompts under full charging. A shared cache, a provider context limit or delayed fulfillment costs could materially alter the decision. The metric counts allowable tokens, regardless of whether users would generate them.

For every group we tested the selected optimum at the calculated allowance. At one token more, the separate nominal greedy algorithm of Proposition 1 on the uniformly lengthened jobs returned fewer than 31 survivors. Direct enumeration of every tick on 400 small profiles also verified both sides of 2,437 allowance boundaries, covering no omission and all single omissions.

### Which token is resident?

A one-step-ahead decoder may charge only the tokens already fed into the model. We tested
$$
g'_i(t)=\left\lceil(p_i+t-1)/B\right\rceil
$$
and reset each group's capacity to its own nominal peak under this convention. This isolates the effect of the timing rule on a tight-budget test. For $B\ge2$ the one-token square-root law still holds. The upper proof uses the same charge order and growth inequalities with $c_i=g'_i(1)\ge1$. Adding one to each prompt in the lower construction reproduces its original charges. Theorem 5 also holds with $a_0'=\lceil p_0/B\rceil$ since the same proof uses the shifted first charges and replaces each prompt $Ba-1$ in the examples by $Ba$. Thus the 32-job threshold at 16 tokens per page moves from 480 to 481. For $B=1$ the smallest first charge changes from two to one. With the smallest permitted positive prompts the one-token leading term then changes from $\sqrt{2\Gamma m/3}$ to $\sqrt{\Gamma m}$.

At $B=16$ we checked both conventions in 27,304 group, budget and cap combinations. In the one-token tests the direction of change can differ across groups. The two columns marked "only" count groups crossing capacity under just the indicated rule.

| Length source | $\Gamma$ | Current only | Preceding only | Changed |
|:--|--:|--:|--:|--:|
| FreeInference | 1 | 600 | 602 | 1,202 |
| FreeInference | 4 | 674 | 664 | 1,338 |
| Azure Code | 1 | 8 | 9 | 17 |
| Azure Code | 4 | 19 | 40 | 59 |
| Azure Conversation | 1 | 75 | 69 | 144 |
| Azure Conversation | 4 | 83 | 72 | 155 |

For FreeInference at $\Gamma=1$ the total changes from 4,601 to 4,603 even though 20.2% of groups change classification. All one-token tests remain within 1% extra pages. Deleting a latest nominal job still suffices in every FreeInference one-token group. In Azure Conversation under $2d$, groups above 1% change from 221 to 220 at $\Gamma=1$ and from 537 to 542 at $\Gamma=4$.

Page size also matters. For Azure Conversation under one possible extra token with the current-token convention, tight groups crossing capacity change from 567 at $B=1$ to 497 at $B=16$ and 197 at $B=64$. Capacity resets to each nominal peak. These counts do not compare hardware efficiency. The cohorts share workloads, users and model families. The 23,784 current and 10,560 historical stress cases reuse cohorts, as do the charging comparisons. They do not support independent-sample confidence intervals.

## When several requests share a prefix

The preceding results charge every prompt separately. [Theorem 9](SHARED.md) studies a different resource model. Complete prompt pages may be shared, and only the last user releases a page. For two nominal deadlines the least population able to force $k\ge2$ omissions changes from $k^2+1$ with private pages to $4k-3$ when a page can serve at least $k-1$ users. These thresholds use one possible one-tick extension, at least two tokens per page and at least one private page per live job. The result includes all intermediate user limits. With 32 jobs, even a 495-token prompt floor permits a loss of eight.

The [paired comparison](COHORTS.md) uses a 2026 prefix trace from each of two services. Under private and shared charging, the absolute robust peak can only fall with sharing. The reserve above the respective nominal peak can move in either direction. It crossed the zero boundary in 3,670 of 25,612 completion-order batches of 32. No batch needed more than one omission. Among the 135 groups with a common service time, there were no changes in reserve classification. An exploratory overlapping-interval design gave no switches in 341 groups under the main charging convention. The two analyses reuse the same sources. Neither identifies which requests would share an actual decoder.

### Allowing more than two deadlines

For the physical private-page formula and unrestricted sharing, a [finite recurrence](UNRESTRICTED.md) gives the exact worst loss under one possible extension. With one private page initially the loss lies between $(1-2/\pi)m$ and $(1-2/\pi)m+2$ for $m\ge2$, even with an arbitrarily high minimum prompt length. On 32 jobs the worst loss rises to 12 with unrestricted deadlines. A witness needs at most 11 users per page without a prompt floor. The upper bound allows arbitrary static sets. The construction uses a chain of prefixes. [Theorem 15](BUDGET.md) extends the recurrence to several simultaneous overruns, and [Theorem 20](RETENTION.md) computes the required batch size given a target number of guaranteed admissions.

### When the page identities are unavailable

For fixed prompt lengths, nominal deadlines and an adequate budget, [Theorem 16](AGGREGATE.md) gives sharp upper and lower bounds on the robust peak across compatible prefix trees. Counts of remaining static pages at release times tighten these bounds. On the same 25,612 reconstructed batches, the reserve decision was ambiguous in 21,207 cases with budget and lengths alone and 187 with all release counts. A [selection rule](PRESELECT.md) reproduces the conservative full-curve decision on every compatible tree using indices determined only by lengths and budget. It selected [82,444 of 652,741 counts](READINGS.md) in these data. The budget supplied was the actual nominal peak. The work required to produce aggregate counts was not measured.

## Limits and questions for review

The sharp examples rely on synchronized releases, deliberately aligned page boundaries, heterogeneous prompt lengths and an exactly tight nominal peak. A cap on the largest context-to-capacity ratio, admission at staggered times or explicit memory slack can change the extremum. A universal deletion bound is a fallback guarantee. The observed sensitivity argues for first measuring the page deficit and testing a small reserve where one is available.

The main proof questions are whether the late-job deletions protect every early tick and whether the four-per-bin correction pays for every partially active block after integer rounding. For the finite results, check the two separate one-job scenarios in Theorem 5 and the disjointness at the latest rejection in Proposition 6. For the inverse problem, check how omitting a job changes the rank of the first unavailable token. Theorem 5a addresses two deletions and part of the case of larger allowances. Theorem 8 closes the leading-constant gap for growing prompt floors when $y$ diverges. Sharp finite bounds in the transition region of bounded $y$ remain a question. Systems validation should first measure final-token charging, speculative lookahead slots, block reuse and concurrent arrivals. Testing a production forecast would additionally require paired predictions and outcomes. Neither trace supplies that experiment.

## References

1. Dimitris Bertsimas and Melvyn Sim. [The Price of Robustness](https://www.robustopt.com/references/Price%20of%20Robustness.pdf), 2004. Linked author manuscript revised 2002.
2. Michele Monaci and Ulrich Pferschy. [On the Robust Knapsack Problem](https://optimization-online.org/wp-content/uploads/2011/04/3019.pdf), 2013.
3. Woosuk Kwon et al. [Efficient Memory Management for Large Language Model Serving with PagedAttention](https://arxiv.org/pdf/2309.06180), 2023.
4. Meixuan Wang, Yinyu Ye and Zijie Zhou. [LLM Serving Optimization with Variable Prefill and Decode Lengths](https://arxiv.org/pdf/2508.06133), 2025, revised 2026.
5. Zixi Chen, Yinyu Ye and Zijie Zhou. [Adaptively Robust LLM Inference Optimization under Prediction Uncertainty](https://arxiv.org/pdf/2508.14544), 2025.
6. Jiaming Cheng, Duong The Do and Duong Tung Nguyen. [Robust KV Cache Management for LLM Serving under Output Token Length Uncertainty](https://arxiv.org/pdf/2607.16892), 2026.
7. Ruicheng Ao, Jing Dong, Gan Luo and David Simchi-Levi. [Service-Induced Congestion in Memory-Constrained LLM Serving](https://arxiv.org/pdf/2606.15555), 2026.
8. vLLM contributors. [Single-type KV cache manager, release 0.36.0](https://github.com/vllm-project/vllm/blob/v0.36.0/vllm/v1/core/single_type_kv_cache_manager.py#L310-L375) and [hybrid design notes](https://github.com/vllm-project/vllm/blob/v0.36.0/docs/design/hybrid_kv_cache_manager.md), December 2026.
9. William Nixon, Muxin Tian, Yunjia Zheng, Haryadi S. Gunawi and Juncheng Yang. [From Requests to Sessions: A Large-Scale Characterization of Human-Driven Agentic Workloads](https://arxiv.org/pdf/2612.11778), 2026. [FreeInference Agentic Trace](https://huggingface.co/datasets/harvardMadsys/freeinference_agentic_trace/tree/f65ece8f88f53e3d4e86766b565b8bc3f79344b1).
10. Pratyush Patel, Esha Choukse, Chaojie Zhang, Aashaka Shah, Íñigo Goiri, Saeed Maleki and Ricardo Bianchini. [Splitwise: Efficient Generative LLM Inference Using Phase Splitting](https://arxiv.org/pdf/2311.18677), ISCA 2024. [Azure 2023 sample description](https://github.com/Azure/AzurePublicDataset/blob/77ed9f007086c68a9780a2091a1259523fef508d/AzureLLMInferenceDataset2023.md).

