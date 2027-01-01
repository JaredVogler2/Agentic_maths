# A sharp linear price when shared prefixes have many users

Use the [shared-page model](SHARED.md) and its physical private charge
$$
 h_i(t)=q-1+\lceil(z_i+t)/B\rceil,\qquad 0\le z_i<B,\quad B\ge2 .
$$
Here $m$ jobs start together, the batch fits at nominal lengths and each job fits individually at its upper length. At most one job can extend by one tick. There is no bound on the number of nominal completion times.

When $q=1$, the worst loss with unrestricted sharing is between
$$
 (1-2/\pi)m \quad\text{and}\quad (1-2/\pi)m+2
$$
for every $m\ge2$. With only two completion times the leading coefficient is $1/4$ by [Theorem 9](SHARED.md). The additional loss comes from successive completions whose shared pages have nested sets of users. On 32 jobs the exact worst case rises from 8 to 12 omissions.

## 1. Finite recurrence

Write $N_q(m)=\lceil m/(q+1)\rceil$. Define $K_q(0)=K_q(1)=0$. For $m\ge2$ set
$$
 K_q(m)=\max\left(\{1\}\cup
 \left\{
 \min\big(e+K_{q+1}(m-e),\,N_q(m)-e+1\big)
 :1\le e\le\lfloor m/(q+1)\rfloor
 \right\}\right).                                                  \tag{U1}
$$
All indices are integers. Every call on the right uses fewer jobs.

**Theorem 12.** With unrestricted sharing, the largest possible minimum omission count equals $K_q(m)$. This holds for every $B\ge2$, even with an arbitrarily high specified prompt floor. In fact, the upper bound holds for arbitrary static user sets. For the lower bound without a prompt floor, at most $\max(1,K_q(m)-1)$ users per static page suffice. Every job in these examples can extend and all residual prompt lengths equal $B-1$.

First record two estimates, for $m\ge2$,
$$
 \frac m{q+2}<K_q(m)\le N_q(m),\qquad
 (2q+1)K_q(m)\ge m+q.                                             \tag{U2}
$$
The upper estimate follows from (U1). For the strict lower estimate use induction on $m$ for all $q$ at once. Put $k=K_q(m)$ and $N=N_q(m)$. If $k=N$ it holds immediately. Otherwise $e=N-k$ lies in the range in (U1). Here $m-e\ge2$ because $m=2$ gives $k=N$, and $e\le m/2$. The second entry of the minimum is $k+1$, so
$$
 k\ge e+K_{q+1}(m-e)>N-k+\frac{m-N+k}{q+3}.
$$
Consequently $(2q+5)k>(q+2)N+m$. This implies $k>m/(q+2)$ since $(q+2)^2>(q+1)(q+3)$. Integrality gives $(q+2)k\ge m+1$. Add $(q-1)k\ge q-1$ for the last assertion in (U2). Also $K_q(m)$ is nondecreasing in $m$ by induction on (U1), since the index range expands and neither entry decreases at any old index.

## 2. Upper bound by one exchange in the first page cycle

We prove the bound by induction on $m$ for all $q$. The cases $m=0,1$ follow from individual feasibility. For $m\ge2$ put $k=K_q(m)$ and let the tail consist of the $n$ jobs of nominal length at least $B+1$.

Treat tick $B+1$ as tick 1 for the tail. The same private formula holds with $q+1$ in place of $q$. Nominal feasibility and the individual upper checks are inherited. If $n=m$, the latest-job bound in [Proposition 9a](SHARED.md) uses at most $\lceil m/(q+2)\rceil\le k$ deletions on the tail, and no earlier overrun is possible. Otherwise apply induction to the tail, deleting a set $S$ with
$$
 h=|S|\le K_{q+1}(n)\le\lceil m/(q+2)\rceil\le k .
$$
This protects all ticks $B+2$ and later. Pad $S$ to $k$ omissions by choosing jobs of latest nominal deadlines outside $S$, breaking ties in a fixed order.

If this fails there is an overfull row at some $t\in\{2,\ldots,B+1\}$. At least one nominal job survived there by individual feasibility. All $k$ omissions were nominally active at $t$, since the tail lasted at least through this tick and the padding used latest deadlines. Write $E$ for the $e$ jobs of deadline $t-1$. None is omitted. Exactly one of them extends in the witness.

Compare the witness with the original nominal row at $t-1$. Every live job was then present. All its static pages were then charged. At least $q(k+e-1)$ private pages were freed by the omissions and the other $e-1$ finishing jobs. To overflow, at least $q(k+e-1)+1$ of the remaining $m-k-e+1$ or fewer jobs had to **gain** a private page at $t$. Therefore
$$
 (q+1)(k+e-1)<m,\qquad k+e\le N_q(m).                              \tag{U3}
$$
At least $q(k+e-1)$ of those gains belonged to nominal survivors. Mark those jobs.

By (U3) the index $e$ occurs in (U1) and the second entry of its minimum is at least $k+1$. The first entry must be at most $k$. In particular
$$
 h\le K_{q+1}(m-e)\le k-e ,
$$
since $n\le m-e$. Omit all of $E$ in place of the last $e$ padding jobs. This keeps $S$, protects $t$, and retains every marked job.

Suppose another early row now fails. Again it must have a nominal survivor. The $k-e$ unchanged omissions were all nominally active there, since the retained padding still consists of jobs of latest deadlines outside $S\cup E$. The same comparison with the preceding nominal row requires at least $q(k-e)+1$ gains there, counting any gain by its one extending job. These gains cannot belong to marked jobs. Each job gains at most one page across ticks 2 through $B+1$, a span of exactly $B$ increments. The final $m-k$ retained jobs would thus include at least
$$
 q(k+e-1)+q(k-e)+1=2qk-q+1>m-k
$$
distinct jobs by (U2). This contradiction proves the upper bound. The exchange never uses laminarity.

## 3. Lower bound by a chain of prefixes

For any $m\ge2$ and any target $1\le r\le K_q(m)$ we construct a batch that needs at least $r$ omissions. Its static pages form a single chain of prefixes with at most $r-1$ users each. Its nominal load at tick 1 equals capacity. All jobs can run one extra tick and have residual length $B-1$. At tick 1 they need $q$ private pages, and throughout ticks 2 through $B+1$ they need $q+1$.

For $r=1$ use no static pages, capacity $qm$, and $N_q(m)$ jobs of deadline 1 with the rest of deadline 2. The second row fits nominally, but extending one early job makes it cost $(q+1)(m-N_q(m)+1)>qm$. The individual caps fit because $q+1\le qm$.

For $r\ge2$ choose an index witnessing a minimum of at least $r$ in (U1), reducing it to $r-1$ if larger. The second entry can only increase. After such a reduction the first is still at least $r$, since at least two jobs remain and $K_{q+1}$ is at least 1 there. Thus we have an integer $e$ with
$$
 1\le e<r,\quad e\le\lfloor m/(q+1)\rfloor,\quad
 e+K_{q+1}(m-e)\ge r,\qquad N_q(m)-e+1\ge r .
$$

Construct the tail of $m-e$ jobs at private floor $q+1$ with target $r-e$ by induction. Shift its deadlines forward by $B$ ticks. Let $V$ be the total number of its distinct static pages. With private floor $q$ in the full batch, its first row now occurs at $B+1$ with the original charges. Its capacity was $(q+1)(m-e)+V$.

Add $e$ jobs of deadline 1 whose prompts include the entire tail chain followed by
$$
 H=m-(q+1)e\ge0
$$
additional complete pages common to these $e$ jobs. Use the tail capacity for the full batch. The new first tick costs $qm+V+H=(q+1)(m-e)+V$. At nominal ticks 2 through $B+1$ only the tail jobs run and they exactly fill capacity. Later ticks inherit feasibility. The new individual caps cost $q+1+V+H\le qm+V+H$. Every old static page gains $e$ users, so every static page now has at most $r-1$ users.

Omitting all $e$ new jobs requires at least $r-e$ further omissions by the tail guarantee. Otherwise extend one remaining new job. At tick 2 it retains **every** static page, even if all tail jobs using some of them were dropped. Omitting $l$ tail jobs saves exactly $(q+1)l$ private pages. The extra job costs $q+1+H$ above the nominal load, so
$$
 l\ge\left\lceil\frac{q+1+H}{q+1}\right\rceil=N_q(m)-e+1\ge r .
$$
This proves the construction. Prepending any common string of complete pages to all jobs and adding its page count to capacity preserves every comparison with a nonempty live set. This gives the prompt-floor assertion when fanout is unrestricted. $\square$

The construction also shows that with fanout capped at $D$ and no prompt floor, at least $\min(D+1,K_q(m))$ omissions can be forced whenever $m\ge2$.

## 4. The coefficient

Put
$$
 s_q=\sum_{j\ge1}\prod_{i=q}^{q+j-1}\frac{i+1}{2i+1},\qquad
 w_q=1-\frac1{s_q}.
$$
The factors lie between $1/2$ and $(q+1)/(2q+1)$, so $1<s_q\le(q+1)/q$ and $0<w_q\le1/(q+1)$. Using $s_q=(q+1)(1+s_{q+1})/(2q+1)$ yields
$$
 w_q=\frac{1+q w_{q+1}}{(q+1)(2-w_{q+1})}.
$$

**Corollary 12a.** Uniformly for $q\ge1$ and $m\ge2$,
$$
 w_qm\le K_q(m)\le w_qm+2 .
$$

*Proof.* Write $v=w_{q+1}$. The lines $e+v(m-e)$ and $m/(q+1)-e$ intersect at
$$
 e_*=\frac{m(1/(q+1)-v)}{2-v},\qquad
 e_*+v(m-e_*)=w_qm .
$$
We have $0<e_*\le m/(2(q+1))$. The conclusion is immediate if $m\le q+1$. Otherwise $\lceil e_*\rceil$ is in the range in (U1). For that choice the two entries are at least $w_qm$ by the inductive lower estimate and the extra unit in the second entry. For any index the inductive upper estimate bounds the two entries by their respective lines plus 2. The lesser line is at most its value at the intersection. This proves both inequalities by induction. $\square$

For $q=1$ the product of the first $j$ factors is $2^j(j+1)\int_0^1 t^j(1-t)^j\,dt$, by integrating the integer powers. Summing a differentiated geometric series gives
$$
 s_1=\int_0^1\left(\frac1{(1-2t(1-t))^2}-1\right)dt
     =4\int_0^1\frac{du}{(1+u^2)^2}-1=\frac\pi2 ,
$$
where $u=2t-1$ and symmetry gives the second integral. This proves $w_1=1-2/\pi$.

The argument uses one extra tick, integer charges, the private page cycle and the original nominal cap. It gives an upper certificate, not an exact optimizer for every individual cohort. Variable initialization times, two simultaneous overruns and shared pages that grow after launch are outside this result.
