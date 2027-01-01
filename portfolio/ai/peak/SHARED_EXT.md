# Arbitrary deadlines and a floor on complete prompt pages

Use [the shared-page model](SHARED.md), with at most one one-tick extension, page fanout bounded by $D$ and at least $q$ private pages per live job. Assume every prompt has at least $P\ge0$ complete static pages. For the physical page formula with $B\ge2$, a minimum prompt length $p_0$ in tokens gives $P=\lfloor p_0/B\rfloor$. The examples use a remainder of $B-1$, so they satisfy this token floor even when $p_0$ lies just below a boundary.

Define
$$
 A=q+1+P/D,\qquad X=\frac{m}{DA},\qquad
 Z=\sqrt{\frac{2Dm}{A}}=D\sqrt{2X}.
$$

**Theorem 10.** For the physical page formula at arbitrary nominal completion times the largest possible minimum omission count is
$$
 Z+O\!\left(D(1+X^{1/3})\right).                              \tag{S1}
$$
The constant is absolute. The leading term is sharp whenever $X\to\infty$, even as $B,D,q,P$ vary. Two nominal deadlines suffice for the lower bound. With at most two deadlines the error can be reduced to $O(D)$. That upper bound applies to the broader private charges of Section 1 of the shared-page proof.

The floor contributes $P/D$ to the denominator. When $P=0$ this recovers the leading constant of Theorem 9 without restricting the number of release times. For unshared full pages ($D=1$) it recovers the one-token coefficient with an initial charge of $q+P$ pages. Formula (S1) need not be close at large fanout or large prompt floors relative to $m$. The final section below gives a different finite guarantee in that regime.

## 1. A bound at a single release

For any fixed tick $t$ let $E$ consist of the $a$ jobs with nominal deadline $t-1$, and $L$ of the $b$ jobs nominally active at $t$. Ignore jobs already absent at $t-1$. A mixed row has both sets nonempty.

Use the nominal schedule before any deletions. Define $s$ as slack at $t$, $G$ as the number of jobs in $L$ gaining one private page from $t-1$ to $t$, and $\gamma=G/b$. For $i\in E$ let $f_i$ count its static pages used by no member of $L$. Let $h_i(t)$ be its private charge and $u_i=f_i+h_i(t)$ its added load upon return. Put $u_i=0$ for a job that cannot extend. Let $W$ count private pages of $E$ at $t-1$ and distinct static pages active at $t-1$ but absent at $t$. Then
$$
 W\le G+s,\qquad u_i\le W-q(a-1)+1.
 \tag{S2}
$$

Partition the entire batch by its maximal nonempty static-page user sets, adding singletons for jobs without static pages. Laminarity makes this a partition into groups of size at most $D$. Distinct groups use disjoint static pages. At this tick restrict the groups to the members in $L$.

Suppose $k$ is the minimum number of omissions needed to protect just this row. Assume $k\ge2$, so $a,b\ge k$ by the argument for Theorem 9. For each $j=0,\ldots,k-1$, try deleting the $j$ largest $u_i$ and $l=k-1-j$ jobs from $L$. Select the latter jobs from groups sorted by decreasing fraction of rising jobs. Take entire groups until the next group would exceed the budget, then choose rising members of that last group first.

At least $\gamma l$ rising jobs are deleted, by the prefix average in the sorted list. At least $\lfloor l/D\rfloor$ full groups of nominally active jobs are deleted since a partial group contributes at most $D-1$ jobs. Each such group frees at least $P$ static pages. The overrun job can restore pages in at most one of these groups. Comparing to the full row with that job included, the savings from the $l$ deletions are therefore at least
$$
 (q+\gamma)l+P(\lfloor l/D\rfloor-1)_+
 \ge Rl-2P,\qquad R=q+\gamma+P/D .
$$
Because the attempt must fail, the descending order statistics satisfy
$$
 u_{(j+1)}\ge s+R(k-1-j)-2P+1.
$$

Every original group with early jobs contributes at least the largest $(u_i-1)_+$ among its early jobs to $W$. Taking one such charge per group and using the rank argument from Theorem 9 gives
$$
 G+s\ge W\ge\sum_{\ell D<k}
 [s+R(k-1-\ell D)-2P]^+ .
$$
If any term without $s$ is positive then the first term absorbs the entire slack. Otherwise the next lower bound is trivial. Integrate the decreasing positive part to obtain
$$
 G\ge\frac R{2D}(k-1-2P/R)_+^2.
$$
Since $G/R=b\gamma/(q+\gamma+P/D)\le m/A$ and $P/R\le D$, we have
$$
 k\le Z+1+2D.                                             \tag{S3}
$$
One can construct a suitable deletion set by testing the same choices of early and late counts up to this bound. If all trials at a given count fail, the same inequalities hold with $k$ equal to that count plus one, unless one side can simply be removed in full. For two deadlines there is only one possible mixed row, proving the first upper estimate.

## 2. Protecting other releases

Now use the physical private charges
$$
 h_i(t)=q-1+\lceil(z_i+t)/B\rceil,\qquad 0\le z_i<B .
$$
All jobs have private charges in $\{a(t),a(t)+1\}$ at a given tick, with $a(t)=q+\lfloor(t-1)/B\rfloor$. This comparability is the only extra property of these charges needed here.

For each possible overrun use its original release row $t=d_i+1$ to set
$$
 x_i=(f_i-s)_+ .
$$
If no overrun is possible set $x_i=0$. Each job has just one such row. Its pressure above full nominal capacity is bounded by
$$
 u_i-s\le \min\{m,h_i(t)+x_i\},
$$
since (S2) gives $u_i-s\le G+1-q(a-1)\le m$. Moreover, at a single release choose at most one extending job per group with $x_i>0$. The sum of these selected $x_i$ is at most $m$. Indeed their $f_i$ count disjoint pages and subtracting the slack once suffices in (S2).

Fix an integer $J\ge2$. The following passes delete from the original partition. They use the original slack and charges throughout. An already protected row stays protected under further deletions.

**First pass.** Set $P_1=m/J$. Mark groups with a surviving job of $x_i>P_1$, assigning each the latest nominal deadline of such a job in that group. Delete the $J$ groups with latest assigned deadlines, or all if fewer. If any such group remains, let $d$ be the earliest assigned deadline among the deleted groups. At every $t\le d$ the $J$ selected jobs are nominally present. Their disjoint static pages save more than $JP_1=m$ even against an overrun, because their entire groups are absent. Thus all such ticks are safe. Any surviving job above this threshold that could still cause trouble must have deadline exactly $d$. At this one release at most $J$ groups have such jobs by the bound on the sum of their selected $x_i$. Delete those groups as well. The total cost is at most $2DJ$.

**Second pass.** Repeat the latest-group selection among the survivors with $P_2=m/J^2$. If any group with a job above $P_2$ remains after this selection, let $d$ be the new cutoff. Through tick $d$, at every previously unprotected row the surviving overrun pressures are at most $a(t)+1+P_1$. The new deletions save more than $JP_2=P_1$ static pages and at least $Ja(t)\ge a(t)+1$ private pages from their selected jobs. Again, only tick $d+1$ could remain unprotected by this pass among rows with an overrun above $P_2$. Use (S3) for that single row, taking the union of its prescribed omissions with those already made. This costs at most $DJ+Z+1+2D$ more.

**Remaining rows.** Their potentially offending jobs have $x_i\le P_2$. Either of these two rules suffices, taking the full remaining population if necessary.

* Delete $\lceil P_2/q\rceil+2$ jobs of latest nominal deadlines.
* When $P>0$, delete $\lceil P_2/P\rceil+2$ groups of latest surviving nominal deadlines, ranking each by its latest surviving member.

At any mixed row with a nominal survivor all the deleted jobs in the first rule or all the specified latest members in the second were nominally active. Their private savings are at least $a(t)$ each. The group rule also recovers at least $P$ per group in disjoint static pages. Thus either rule covers $a(t)+1+P_2$. Rows with no nominal survivors are safe by individual feasibility.

The cheaper rule uses at most
$$
 \frac{P_2}{\max(q,P/D)}+3D\le\frac{3m}{AJ^2}+3D
$$
omissions. Summing the bounds and taking $J=\max(2,\lceil X^{1/3}\rceil)$ proves the upper estimate in (S1). The procedure uses sorting, comparisons and scans of the release rows. It does not step through all ticks.

## 3. Floor-preserving lower examples

Take $k\ge1$ early jobs and $b=m-k$ late jobs with nominal lengths 1 and 2 respectively. All may run one extra tick. Use residual prompt lengths $B-1$, with initial private charge $q$ and second- and third-tick private charge $q+1$. Partition each type separately into groups of size $D$ except possibly the last group. Each late group has a separate common prefix of length $P$ complete pages. Early group $\ell$, starting with group zero, has a separate common prefix of length
$$
 r_\ell=k-1-\ell D,\qquad
 H_\ell=\max\{P,(q+1)r_\ell+P\lceil r_\ell/D\rceil-q\},
 \qquad 0\le\ell D<k.
$$
Here $r_\ell$ indexes a count, and $H_\ell$ is the length in pages. A zero length means there is no such prefix. Set $C=(q+1)b+P\lceil b/D\rceil$. The sufficient condition
$$
 m\ge(q+1)k+\sum_{\ell D<k}H_\ell                             \tag{S4}
$$
gives nominal and individual feasibility. The first row costs $qm+\sum H_\ell+P\lceil b/D\rceil$, and the second nominal row exactly uses $C$.

If $j$ early jobs and $l=k-1-j$ late jobs are dropped, the latter can remove all users of at most $\lceil l/D\rceil$ late groups. At least one of the first $j+1$ early jobs remains, with static charge at least $H_{\lfloor j/D\rfloor}$. Its overrun costs more than $(q+1)l+P\lceil l/D\rceil$, defeating the attempt. Omitting all early jobs succeeds.

Since $H_\ell\le Ar_\ell+P$, the right side in (S4) is at most
$$
 A\{k^2/(2D)+3k+D\}\le A(k+3D)^2/(2D).
$$
For the first inequality sum the triangle with its first rectangle as a possible excess and use $P\le AD$. Thus every positive integer $k\le Z-3D$ is attainable. This proves both lower estimates of Theorem 10. $\square$

## 4. Large floors and finite counterexamples

**Proposition 11.** If $P+q\ge m-1$, at most $D$ omissions always suffice, for any deadlines and the general private charges. This is sharp for $D\ge2$ and every $m$ divisible by $D$ with
$$
 m\ge(q+1)D+2\big((q+1)(D-1)-q\big).
$$
The lower examples work for arbitrarily large $P$.

Choose a job of latest nominal deadline and omit its whole group, of size $r\le D$. When any nominal survivor remains at tick $t$, that job was active at tick $t-1$. The deletion has removed at least $P$ static pages and $q$ private pages there. Every survivor at $t$ was nominally active at $t-1$, and their private charges can have grown by at most $m-r\le P+q$ in total. Hence all mixed rows fit. This argument also works for $P=0$ with a singleton for an uncovered job.

For sharpness, partition the jobs into groups of exactly $D$ and give each group its own common prefix of $P$ pages. Place the $D$ early jobs in the first two groups, with at least one early and one late member in each of those groups. All other jobs are late. Give the early jobs in each of the two groups a further shared prefix, specific to that group, of $H=(q+1)(D-1)-q$ pages. Use the private charges and deadlines of Section 3.

Capacity $C=Pm/D+(q+1)(m-D)$ suffices for the nominal peaks and individual caps by the assumed inequality. With fewer than $D$ deletions at most one group can lose all its late members. Indeed a pure late group has size $D$, and the two mixed groups together contain $D$ late members. If one mixed group loses all its late members, choose an early survivor in that group to extend. Otherwise choose any early survivor. In either case every common prefix of length $P$ is still needed. The extra $H+q+1$ pages exceed all private savings from the late deletions. Omitting all $D$ early jobs works. $\square$

For $m=32$, $B=16$, $q=1$ and a 480-token floor, the guarantee of one deletion without sharing becomes a sharp guarantee of two with fanout two. Only pairs of requests ever share a static page in the example.

Finally, two nominal deadlines do **not** give the exact finite worst case at arbitrary deadlines, even for $D=q=1$. For any $B\ge2$, take four jobs with
$$
 (p_i,d_i)=(2B-1,1),\ (B-1,B+1),\ (B-1,B+2),\ (B-1,B+2),
$$
one-tick options and $C=6$. The first nominal load is 5, ticks 2 through $B+1$ cost 6 and tick $B+2$ costs 6. The first job's extension at tick 2 needs three more pages. Dropping any one later job frees only two there. Dropping just the first job leaves the second job's extension at tick $B+2$ unprotected. Dropping both earlier jobs works. Theorem 9 requires five jobs to force two omissions with only two deadlines.
