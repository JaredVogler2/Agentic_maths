# Several jobs may each need one more tick

This extends the [unrestricted fanout result](UNRESTRICTED.md). The physical private page formula and synchronous launch are unchanged. At most $\Gamma\ge1$ distinct jobs may each extend by one tick. In addition to nominal feasibility, assume **joint feasibility** of any $\Gamma$ or fewer jobs together at their upper lengths, using the same shared-page charges. This is needed when no nominal survivor is present on an overrun row. It also lets us keep any $\min(m,\Gamma)$ jobs.

## Exact price

Fix $\Gamma$, write $N=N_q(m)=\lceil m/(q+1)\rceil$ and define $L_q(0)=L_q(1)=0$. For $m\ge2$ put
$$
 L_q(m)=\max\left(\{\min(N,\Gamma)\}\cup
 \left\{
 \min\big(e+L_{q+1}(m-e),\, N-(e-\Gamma)^+\big)
 :1\le e\le\lfloor m/(q+1)\rfloor
 \right\}\right).                                                 \tag{B1}
$$

**Theorem 15.** The unrestricted worst omission count under this budget is
$$
 \min\{L_q(m),(m-\Gamma)^+\}.
$$
The formula holds for every $B\ge2$ and every minimum prompt length. Its upper bound allows arbitrary static user sets. For $m\ge2$ we also have
$$
 K_q(m)\le L_q(m)\le K_q(m)+\Gamma-1 ,
$$
where $K_q$ is the one-overrun recurrence. In particular, for $q=1$ and $\Gamma=o(m)$ the leading term remains $(1-2/\pi)m$ even when the extension budget tends to infinity.

The last comparison follows by induction directly in (B1). The second entry for index $e$ increases from $N-e+1$ by at most $\Gamma-1$, and the base entry increases from 1 by at most that amount. Also $L_q(m)$ is nondecreasing in $m$ and at most $N$.

### A numerical inequality

We need only the following estimate for $m\ge2$ in the nontrivial case $k=L_q(m)<N$,
$$
 (2q+1)k\ge m+(q+1)\Gamma-1.                                      \tag{B2}
$$
For $\Gamma=1$ this is [inequality (U2)](UNRESTRICTED.md). Suppose $\Gamma\ge2$ and induct on $m$ for all $q$. Put $\delta=(q+1)N-m\ge0$ and $e=N+\Gamma-1-k$. Since $\Gamma\le k<N$, the index lies between $\Gamma$ and $N-1$, so is permitted in (B1). With $n=m-e\ge2$ and $l=L_{q+1}(n)$, we get $k\ge e+l$ since the other entry is $k+1$.

If $l<N_{q+1}(n)$, apply (B2) at $q+1,n$ to get
$$
 (4q+5)k\ge(2q+2)N+m+(3q+4)\Gamma-2q-3 .
$$
Multiply the right side by $2q+1$ and subtract $(4q+5)(m+(q+1)\Gamma-1)$. The difference is
$$
 2(q^2-1)N+(2q^2+2q-1)(\Gamma-2)+(2q+4)\delta\ge0 .
$$

Otherwise $l=\lceil n/(q+2)\rceil$. Then
$$
 (2q+3)k\ge(q+1)(N+\Gamma-1)+m .
$$
This and $k\le N-1$ give $N+\delta\ge(q+1)\Gamma+q+2$. Multiplying the displayed right side by $2q+1$ and subtracting $(2q+3)(m+(q+1)\Gamma-1)$ now gives
$$
 (2q-1)(q+1)N-2(q+1)\Gamma-2q^2-q+2+2\delta .
$$
At $q=1$ the difference is at least 5 by the bound on $N+\delta$. At $q\ge2$, use $\Gamma\le N-1$ to bound it below by $(2q-3)(q+1)N-2q^2+q+4$, positive for $N\ge3$. This proves (B2).

### Upper bound

The cases $m=0,1$ are immediate. For $m\ge2$ we need only show that $k=L_q(m)$ omissions suffice. The latest-job argument in [Proposition 9a](SHARED.md) works unchanged under joint feasibility and gives $N$ omissions. So consider $k<N$. We have $k\ge K_q(m)>m/(q+2)$. Apply the first-cycle construction in [Section 2 of the one-overrun proof](UNRESTRICTED.md) with $L$ in place of $K$. More explicitly, protect the tail of jobs with deadline at least $B+1$ by induction on the number of jobs, after shifting time by $B$. This preserves the joint test. If all jobs belong to the tail simply use the latest-job bound at $q+1$. Otherwise keep the tail omissions and pad to $k$ by latest deadlines.

If an early row fails, let $e$ be its number of completions and $r\le\min(e,\Gamma)$ the number extending in a witness. As before, all $k$ omissions were late at this row. Failure requires at least $q(k+e-r)+1$ gains among at most $m-k-e+r$ jobs. Thus $k+e-r\le N-1$, implying $e\le N-1$ since $k\ge\Gamma$. The second entry at $e$ in (B1) exceeds $k$. Hence $e+L_{q+1}(m-e)\le k$ and we can omit all $e$ finishing jobs in place of the last $e$ padding jobs.

At least $q(k+e)-(q+1)\Gamma+1$ nominal survivors gained a page at the first failure and all are retained after this exchange. Any other failing early row would require at least $q(k-e)+1$ distinct gains by different retained jobs, because the $k-e$ unchanged omissions must have been nominally active. The total would be at least $2qk-(q+1)\Gamma+2>m-k$ by (B2), impossible. This proves the upper bound.

### Lower bound

If $m\le\Gamma$ the result is immediate. Suppose $m>\Gamma$ and $m-\Gamma<N$, equivalently $qm<(q+1)\Gamma$. Use no static pages, residuals $B-1$, deadlines 1 for $N$ jobs and 2 for the rest, and capacity $(q+1)\Gamma$. The nominal and joint checks hold. Since $N\le\Gamma$, all early jobs can extend simultaneously, forcing at least $m-\Gamma$ deletions. Here $L_q(m)=N$.

Now let $qm\ge(q+1)\Gamma$, equivalently $m-\Gamma\ge N$. We construct a chain of prefixes as in [Section 3 of the one-overrun proof](UNRESTRICTED.md) forcing at least $L_q(m)$ omissions, with first nominal row at capacity and every residual equal to $B-1$. The induction uses only populations satisfying this same inequality at their current $q$.

When $L_q(m)=\min(N,\Gamma)$ use the preceding two-deadline example with capacity $qm$. It passes the joint test. If $j$ early jobs are dropped, $\min(N-j,\Gamma)$ of those remaining can extend. This requires at least $\min(N-j,\Gamma)$ late omissions at tick 2 because $\lfloor qm/(q+1)\rfloor=m-N$. The total is at least $\min(N,\Gamma)$.

Otherwise $L_q(m)>\Gamma$, so $m>(q+1)\Gamma$. Choose an index $e$ attaining (B1), ensuring $n=m-e$ satisfies
$$
 (q+1)n\ge(q+2)\Gamma .                                         \tag{B3}
$$
For $q\ge2$ this follows from $e\le m/(q+1)$ and $n\ge q\Gamma+1$. At $q=1$ reduce $e$, if needed, to $m-\lceil3\Gamma/2\rceil$, a positive integer. The second entry can only increase. At the reduced index the first is at least
$$
 m-\lceil3\Gamma/2\rceil+\min\big(\Gamma,\lceil\lceil3\Gamma/2\rceil/3\rceil\big)
 =m-\Gamma\ge N .
$$
Thus the reduced index still works.

Construct the $n$-job tail at private floor $q+1$ by induction. Shift its deadlines by $B$, put the whole chain on each of $e$ new jobs of deadline 1 and append $H=m-(q+1)e$ additional pages shared among the new jobs. As in the one-overrun construction the first row and ticks 2 through $B+1$ fit exactly. At tick 2 any $\Gamma$ jobs cost at most $V+H+(q+1)\Gamma\le V+H+qm$, where $V$ is the tail chain length. All other joint rows follow from nominal feasibility before the shifted start or the tail joint test thereafter.

If all early jobs are omitted the tail requires at least $L_{q+1}(n)$ further omissions. If $j<e$ early jobs are omitted, extend $r=\min(e-j,\Gamma)$ others. Every static page remains active. The late omissions must save at least $H+(q+1)r$ pages, requiring at least $N-e+r$ such omissions. Their total with $j$ is at least $N-e+\min(e,\Gamma)=N-(e-\Gamma)^+$. This proves (B1) is attainable. Adding a common prefix as before enforces any prompt floor. $\square$
