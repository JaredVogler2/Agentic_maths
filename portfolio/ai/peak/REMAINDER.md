# A bounded remainder for fixed page charges

The [two-pass argument](GROUP_BUDGET.md) gives the leading term with an absolute error of order $\Gamma D(1+X^{1/3})$. This refinement uses a backward scan of releases. Use the same physical private charges, integer $B\ge2$, up to $\Gamma$ simultaneous one-tick overruns and joint feasibility. Put
$$
 A=q+1+P/D,\qquad c=\Gamma DA,\qquad X=m/c,\qquad K=\sqrt{2X}.
$$

**Theorem 19.** Under these assumptions the worst omission count is
$$
 \Gamma DK+O\big(\Gamma D[1+\log(1+\min\{A,K\})]\big).
$$
The implicit constant is absolute. In particular the error is $O(\Gamma D)$ when $A$ is bounded. At $\Gamma=D=q=1$ and $P=0$ this gives $\sqrt m+O(1)$ for arbitrary deadlines. The constants in this proof are intended for asymptotics.

## 1. Charges saved before a release

The lower bound $\Gamma DK-O(\Gamma D)$ follows from [the two-deadline construction](GROUP_BUDGET.md). The claim for $K<128$ also follows from Theorem 18. Suppose $K\ge128$.

Consider a mixed row $t$ in the original batch. Use the previous notation $G$ for the number of nominally live jobs gaining a page there, $b$ for the number of nominally live jobs and $s$ for the original nominal slack. Write
$$
 a=q+\lfloor(t-2)/B\rfloor,\qquad
 \gamma=G/b,\qquad A_t=a+\gamma+P/D,\qquad \rho=A_t/A .
$$
Here $a$ is a lower bound on the private charge at $t-1$. Each charge at $t$ is at most $a+1$, including at a page-cycle boundary. Each rising job costs at least $a+1$ at $t$. Also $\rho\ge1/2$.

Partition jobs into the original groups of size at most $D$ as in Theorem 10. For group $i$ let $V_i$ be its number of static pages lost in the transition from the preceding nominal row. We have $\sum_i V_i\le G+s$ by (S2). Spend up to $s$ units reducing the $V_i$ to nonnegative $U_i$ with $\sum_i U_i\le G$. This is always possible, in any order of groups. Put
$$
 v_i=(U_i-P)^+/c.
$$
If the extending jobs occupy groups in a set $I$, the additional load above capacity is at most
$$
 \Gamma(a+1+P)+c\sum_{i\in I}v_i.
$$
Indeed the extra static pages number at most $\sum_{i\in I}V_i$. The reductions on this subset total at most $s$, and $|I|\le\Gamma$. Also $\sum_i v_i\le G/c$.

Scan mixed rows in decreasing order of $t$. Whenever a whole group with positive value $v_i$ is omitted at such a row, count $cv_i$ static pages towards **every earlier row**. Its $V_i\ge P+cv_i$ pages were present at $t-1$ and every earlier tick. Their whole group has been removed. Thus crediting $cv_i$ leaves $P$ static pages available if counted in a separate calculation. A group can enter this account only once.

## 2. A backward scan and one exceptional row

Put $Y=64$. Let $T$ be the accumulated credit divided by $c$, initially zero. At each row order the remaining groups by decreasing $v_i$ and partition that list into consecutive blocks of $\Gamma$ groups, padding with zeros. Blocks are formed anew at every row. Use the sum of the $v_i$ as the value of each block. A block is large if its value exceeds $Y+T$. Normally omit all $r$ large blocks on that row and increase $T$ by their values. The groups touched by any remaining extension set have total value no larger than that of the largest remaining block.

After the scan, omissions costing at most $(3Y+3)\Gamma D$ further jobs protect every normally processed row. The remaining pressure at such a row is at most $\Gamma(a+1+P)+cY$ after the credit available when that row was processed.

* If $P<Dq$, then $c\le3\Gamma Dq$. Omit $(3Y+3)\Gamma D$ jobs of latest deadline among the survivors, or all if fewer.
* If $P\ge Dq$, then $c\le3\Gamma P$. Omit $(3Y+3)\Gamma$ entire surviving groups of latest deadline, or all if fewer. Rank a group by its latest surviving member.

Whenever a nominal survivor remains, the selected jobs or latest members were all nominally active. Each pays at least $a$ privately, and the group rule saves at least $P$ per group in static pages. These savings cover the stated amount. The groups credited earlier have already been excluded. A row without nominal survivors is safe by joint feasibility.

Two bounds control any consecutive stretch of normal steps starting at credit $T_0$. Write $M=m/c=K^2/2$. Each step with $r>0$ has $r(Y+T)<M$, and multiplies $Y+T$ by at least $1+r$. Immediately before the last nonempty step $Y+T<M$, and that step adds at most $M$. Since $\prod(1+r)\ge1+\sum r$, the total blocks omitted on the stretch are at most
$$
 \frac{\min\{2M,\ \sum_t G_t/c\}}{Y+T_0}.                       \tag{R1}
$$
The second bound also follows by summing the value of each block when selected.

Use the normal procedure until the first row with $r\ge K/4$, if any. If no such row exists, fewer than $K$ blocks suffice before the terminal omissions. Indeed at the first time the total number reaches $K/4$ it is less than $K/2$, and $T\ge YK/4$. The remaining count by (R1) is at most $4K/Y$.

At the first exceptional row let $n$ be the count of blocks already omitted. Then
$$
 Yn\le T<2K,\qquad n<K/32 ,
$$
since $r(Y+T)<M$. Order the remaining block values at this row as $\rho y_1\ge\rho y_2\ge\cdots$ and pad with zeros. Write
$$
 \sum_i y_i\le \frac{G}{c\rho}=M(1-\delta),\qquad
 \delta=1-\frac{G}{m\rho}\ge0 .
$$
The sign follows from $G\le m\gamma$ and $\gamma A\le A_t$.

Omit the first $j$ whole blocks, stopping if none remain. To protect this exceptional row use also at most
$$
 \Gamma D\left[6+(y_{j+1}-T/\rho)^+\right]                              \tag{R2}
$$
nominally active jobs. To verify this, the additional prescription selects from the **original** active jobs by decreasing group fraction of rising members as in Theorem 10. Selecting $l$ jobs saves at least $A_t l-(\Gamma+1)P$ against any extension set. This amount is additive to $cT$ because each credited group set aside $P$ static pages for this calculation and credited no private pages. Thus
$$
 l=\left\lceil\frac{\Gamma(a+1)+(2\Gamma+1)P+c(\rho y_{j+1}-T)^+}{A_t}\right\rceil
$$
suffices, or use every active job if fewer. The estimate (R2) follows from $a+1\le2A_t$, $P\le DA_t$ and rounding.

Set these additional omissions aside until the end. Resume the ordinary scan on all earlier rows, with credit
$$
 T_j=T+\rho\sum_{i\le j} y_i
$$
from the selected blocks. This still leaves a partition into entire groups. By (R1) the earlier rows cost at most $\alpha K^2/(Y+T_j)$ blocks, where
$$
 \alpha=\min\{1,\sum_{u<t}G_u/(2m)\}\le\min\{1,(A+1)\delta\}.        \tag{R3}
$$
For $t\le B+1$ the rises through the exceptional row total at most $m$, as each job gains at most one private page in the first cycle. Putting $g=G/m\le\gamma$ gives
$$
 \delta\ge 1-\frac{gA}{A-1+g}\ge(1-g)/2\ge\alpha .
$$
For $t>B+1$ we have $a\ge q+1$, so $G/(m\rho)\le\gamma A/(A+\gamma)\le A/(A+1)$. This proves (R3).

## 3. Choosing the split at the exceptional row

Let $h=\lceil K/4\rceil$. If $y_{h+1}\le K/4$, take $j=h$. At least $h$ blocks are large at this row, so $T_h\ge hY$. Counting in units of $\Gamma D$ jobs, the cost before terminal omissions is at most
$$
 K/32+h+6+K/4+4K/Y\le K .
$$

Otherwise $T_j\ge K\min(j,h)/8$ because $\rho\ge1/2$. The earlier rows therefore use at most $8\alpha K/j+32$ blocks for every $j\ge1$. Put
$$
 L=128(1+\log\min\{K,A+1\}).
$$
We show that some integer $32\le j\le\lfloor K-n\rfloor$ satisfies
$$
 n+j+(y_{j+1}-T/\rho)^++8\alpha K/j\le K+L .                     \tag{R4}
$$
Suppose all fail. Put $u=K-n$. On $32\le j\le u$, the expression $u-j+L-8\alpha K/j$ is positive by concavity and the two endpoints. Hence every such integer satisfies
$$
 y_{j+1}>u-j+L-8\alpha K/j+T/\rho .
$$
There are at least $K/2$ indices. The sum of $u-j$ is at least $u^2/2-32u\ge M-Kn-32K$ by integration. The reciprocal sum is at most $\log K$. If $\rho\le2$, the terms $T/\rho\ge32n$ more than cover $Kn$. Otherwise $\delta\ge1/2$ and $Kn\le\delta K^2/4$. In either case comparison with $\sum y_i\le(1-\delta)M$ gives
$$
 \delta K/4+L/2<32+8\alpha\log K .
$$
But (R3) and $\log x\le x/32+\log32$ give
$$
 8\alpha\log K\le8\log\min\{K,A+1\}+\delta K/4+8\log32 ,
$$
contradicting the definition of $L$. This proves (R4).

Adding (R2), the normal steps, and the final omissions, the total uses at most $\Gamma D(K+L+6+32+3Y+3)$ jobs. Taking unions of all prescribed omissions preserves every already protected row. The asserted estimate follows. $\square$
