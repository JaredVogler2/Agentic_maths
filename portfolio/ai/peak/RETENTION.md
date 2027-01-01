# How many nominal jobs guarantee that a target number can stay?

Use the unrestricted sharing and one-tick joint budget in [Theorem 15](BUDGET.md). Let $T_q(n,\Gamma)$ be the least nominal population guaranteeing that at least $n$ jobs can be retained in **every** eligible batch of that size. This is an inverse worst-case count. It does not recommend adding jobs to an existing fixed-capacity batch.

## A short integer recurrence

**Theorem 20.** If $n\le\Gamma$ then $T_q(n,\Gamma)=n$. Otherwise let $J$ be the least integer $j\ge q$ with $\Gamma j(j+1)\ge n$. Compute
$$
 h_J=\lceil n/J\rceil,\qquad
 h_j=\left\lceil\frac{n+(j+1)(\Gamma-1+h_{j+1})}{2j+1}\right\rceil
 \quad(j=J-1,\ldots,q).
$$
Then
$$
 T_q(n,\Gamma)=n+h_q .
$$
Only $O(1+\sqrt{n/\Gamma})$ integer operations and a constant number of integer registers are needed. The forward worst omission count follows by binary search for the greatest $n$ with $T_q(n,\Gamma)\le m$. This forward calculation uses $O((1+\sqrt{m/\Gamma})\log(2+m))$ integer operations.

For example the thresholds for retaining 100 jobs at $q=1$ are as follows.

| Budget $\Gamma$ | 1 | 2 | 4 | 8 | 16 | 25 | 50 | 99 | 100 |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Least eligible population | 158 | 160 | 162 | 168 | 177 | 183 | 200 | 200 | 100 |

The last drop is required by the joint test. When any 100 jobs already fit together at their upper lengths, keeping 100 is guaranteed.

### Proof

With $\Gamma$ fixed, use $L_q(m)$ and $N=N_q(m)$ from (B1). Increasing $m$ by one increases $L_q(m)$ by at most one and never decreases it. For every old index this follows from (B1) by induction. For a new index $e=m/(q+1)$ at an exact multiple, compare its two entries with those at $e-1$ for the preceding population. The first increases by one and the second does not increase since $N_q(m-1)=N_q(m)$. A new index 1 has $N=1$ and is immediate. Thus the guaranteed number retained is nondecreasing, and $e+L_{q+1}(m-e)$ is nondecreasing in $e$.

Assume $m\ge n>\Gamma$ and put $k=m-n$. The clipping by $m-\Gamma$ cannot itself reduce the worst loss to $k$. We require $L_q(m)\le k$.

* If $k\ge N$ the requirement holds.
* If $k<N$ and $k<\Gamma$ it fails.
* Otherwise $\Gamma\le k<N$. The last allowed index in (B1) at which the second entry exceeds $k$ is $e=N+\Gamma-1-k$. This lies between $\Gamma$ and $N-1$. By monotonicity of the first entry we need only check $e+L_{q+1}(m-e)\le k$. Equivalently the tail population $m-e=2m-N-\Gamma+1-n$ must guarantee $n$ survivors at private floor $q+1$.

Write $h_q=T_q(n,\Gamma)-n$. Since $2m-N=\lfloor(2q+1)m/(q+1)\rfloor$, these cases give
$$
 h_q=\min\left\{\lceil n/q\rceil,\,
 \max\left(\Gamma,\left\lceil
 \frac{n+(q+1)(\Gamma-1+h_{q+1})}{2q+1}\right\rceil\right)\right\}.    \tag{I1}
$$
The guarantee always exists by the latest-job rule.

Set $b_j=\lceil n/j\rceil$. For $j\ge J$, $b_j-b_{j+1}\le\Gamma$ by the definition of $J$. In this range $h_j=b_j$, by descending induction from $j\ge n$ where $b_j=1$. Indeed $\Gamma-1+b_{j+1}\ge b_j-1$ and $n>j(b_j-1)$, so the inner ceiling in (I1) is at least $b_j$.

For $q\le j<J$ we have $b_j-b_{j+1}\ge\Gamma$ since $n/j-n/(j+1)>\Gamma$. Thus $\Gamma-1+h_{j+1}\le b_j-1$. The inner ceiling is at most $b_j$. It is at least $\Gamma$ since $n>j\Gamma$ and $h_{j+1}\ge1$, the latter following from the positive worst loss when $m=n>\Gamma$. This removes the minimum and maximum in (I1) and proves the recurrence. $\square$

## Breakpoints as the simultaneous budget grows

For $n>\Gamma$, put $H_J=n/J$ and
$$
 H_j=\frac{n+(j+1)(\Gamma+H_{j+1})}{2j+1},\qquad j=J-1,\ldots,q .
$$
**Corollary 20a.** We have
$$
 n+H_q-2<T_q(n,\Gamma)<n+H_q+1 .
$$
Consequently the normalized threshold is within $2/n$ of a piecewise affine function of $\Gamma/n$. Its intervals change at the values $1/[j(j+1)]$ for $j\ge q$. For example, at $q=1$ the approximation to $T_1/n$ is 2 for $1/2\le\Gamma/n<1$ and $5/3+2\Gamma/(3n)$ for $1/6\le\Gamma/n\le1/2$.

*Proof.* Put $\lambda_j=(j+1)/(2j+1)\le2/3$. The terminal difference $h_J-H_J$ lies in $[0,1)$. Each preceding difference is
$$
 h_j-H_j=\lambda_j(h_{j+1}-H_{j+1}-1)+\theta_j,\qquad
 0\le\theta_j<1
$$
from rounding the ceiling. The open interval $(-2,1)$ is invariant under this operation. On any interval of $\Gamma/n$ with $J$ constant, the indicated recursion for $H_q/n$ is affine. At a boundary $\Gamma=n/(j(j+1))$ the value $H_j=n/j$ agrees with the extra recursive step starting at $H_{j+1}=n/(j+1)$. $\square$

The [standalone calculator](scripts/shared_retention.py) uses exact integer arithmetic. Its [checks](evidence/sharing/retention.json) compare thresholds and forward losses with the original recurrence and a rational calculation of the unrounded expression.
