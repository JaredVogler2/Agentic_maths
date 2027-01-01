# Joint scaling across all fanouts and prompt floors

The [sharp leading term](GROUP_BUDGET.md) applies when $m/\{\Gamma[D(q+1)+P]\}$ diverges. What happens if the floor itself is large, the budget approaches the batch size, or the fanout grows with the batch?

Use the same physical model with $B\ge2$, nominal feasibility, joint upper feasibility for every set of at most $\Gamma$ jobs, and at most one extra tick per extending job. The static-page floor is $P\ge0$ and the maximum users per static page is $D\ge1$. Write
$$
 A=q+1+P/D,\qquad y=m/A,\qquad N=\lceil m/(q+1)\rceil,\qquad u=m-\Gamma .
$$

**Theorem 21.** If $m\le\Gamma$ the worst loss is zero. Otherwise it is, up to absolute positive factors,
$$
 \boxed{\min\left\{u,\ N,\ D+\min\{y,\sqrt{\Gamma D y}\}\right\}.}       \tag{J1}
$$
The constants do not depend on any displayed parameter. The lower bound needs only two nominal deadlines. For the upper bound the number of deadlines is arbitrary.

Thus in the region where neither $u$ nor $N$ binds, the square-root expression gives way to a term linear in $m/A$ when $m/A$ drops below $\Gamma D$. At still larger floors the additive $D$ matters. [Exact results for very large floors](FLOOR.md) give more information for one overrun. The counts here are worst-case orders, with no claim of a sharp constant in every transition region.

### Upper bound

Joint feasibility and the latest-job rule give the first two bounds. If $P\le D(q+1)$, then $N\le2y+1$. If $P>D(q+1)$, omit $\lceil m/P\rceil$ entire groups of latest nominal deadlines using the group partition of Theorem 10, or all groups if fewer. Whenever any nominal survivor remains at a release, each selected group had a live member on the preceding tick. Together they recover at least $m$ static pages from that preceding nominal schedule, covering every possible private gain. This costs at most $D+2y$ jobs. Thus the order $D+y$ holds throughout. For $y\ge\Gamma D$, Theorem 18 bounds the loss by a constant times $\sqrt{\Gamma Dy}$.

### Lower bounds with a common release tick

Write $W$ for the worst loss. We first ensure joint feasibility even if $\Gamma$ is close to $m$. Set
$$
 Q=q+\lceil\Gamma/u\rceil,\qquad
 A'=Q+1+P/D,\qquad y'=m/A'.
$$
Then $Qm\ge(Q+1)\Gamma$, and
$$
 m/(Q+1)\ge\tfrac12\min(m/(q+1),u),\qquad y'\ge\tfrac12\min(y,u)
$$
because $Q-q\le m/u$.

Use residuals $B-1$, an early deadline $v=1+(Q-q)B$ and a late deadline $v+1$. Private charges reach $Q$ at $v$ and are $Q+1$ at $v+1,v+2$. All jobs may extend. Capacity covering the nominal charge at $v$ automatically covers the joint upper checks, since it covers all static pages plus $Qm$ private pages. At least one omission is always attainable. Use one early and $m-1$ late jobs with private, disjoint static prefixes of $P$ pages each. Their full overrun at $v+1$ exceeds both nominal peaks.

First we show
$$
 W=\Omega(\min(u,N,D)).
$$
Choose $r=\lfloor\min(D/2,m/[3(Q+1)])\rfloor$. For $r\ge2$ partition the jobs into groups of size $r$, adding any final remainder to the last group. All sizes lie between $r$ and $D$. Give every group its own static prefix of $P$ pages. Place $r$ early jobs across two groups, with 1 in the first and $r-1$ in the second, adding a common branch of $(Q+1)(r-1)-Q$ pages for the early users of each. All other jobs are late. As in [the floor construction](FLOOR.md), the second nominal peak covers the first because $m\ge3(Q+1)r$. Fewer than $r$ deletions cannot empty a group or remove every late user from both mixed groups. A single early extension can restore all group prefixes while costing more than all the late private savings. Thus $W\ge r$. Rounding and $r<2$ are covered by $W\ge1$. The estimate on $m/(Q+1)$ above proves the claimed order.

Next put $E=\min(\Gamma D,y'/2)$ and $e=D\lfloor E/D\rfloor$. When $e>0$ use $e$ early jobs in full groups of size $D$. Give each group its own static prefix of
$$
 H=P+(Q+1)D
$$
pages. Give late jobs their own groups with $P$ common pages per group, of size $D$ except possibly the last. The second nominal peak covers the first since
$$
 (Q+1)e+He/D\le2A'e\le m.
$$
Fewer than $e$ omissions leave at least one early group. If $j$ early jobs are omitted, at least $g=e/D-\lfloor j/D\rfloor$ early groups survive. Extend one job in each of $g\le\Gamma$ such groups. The late omissions number at most $Dg-1$, saving at most $(Q+1)(Dg-1)+Pg<gH$. Thus $W\ge e$. For $E\ge D$ this gives $W\ge E/2$. For $E<D$ the previous lower bound gives the order of $E$ since $E\le\min(u,N)$. In both cases
$$
 W=\Omega(\min(u,y,\Gamma D)).
$$

When $y\le64\Gamma D$, $\min(y,\sqrt{\Gamma Dy})\le8\min(y,\Gamma D)$. The two lower estimates together imply (J1). For $y>64\Gamma D$ the two-deadline lower bound $\lfloor\sqrt{2\Gamma Dy}-4\Gamma D\rfloor$ in [Theorem 18](GROUP_BUDGET.md) already has the required order. $\square$
