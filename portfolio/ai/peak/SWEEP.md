# Selecting release counts in two passes

The [fixed selection theorem](PRESELECT.md) uses minimal release curves to preserve a conservative reserve decision. Each candidate curve can be encoded by two numbers. This gives a linear scan once the group summaries have been computed, and also permits a budget of several one-token overruns.

Use the notation and assumptions of [Theorem 16](AGGREGATE.md) with integer $C$. Put $H_j=\sum_{k<j}h_k$. For one overrun, consider the feasible threshold pairs $(l,r)$ of (F1). Their group is indexed by $j$. If any has $l=0$, the conservative decision is always positive. Return an empty set. If no feasible pair exists, the decision is always zero. Otherwise all pairs have $l>0$.

**Proposition.** Given groups in deadline order with summaries $P_j,B_j,A_j,u_j$ and lists $(a_i,v_i)$, the minimum fixed set in Theorem 16c is computable in $O(m)$ time and space. With an integer budget $\Gamma\ge1$ of one-token extensions, the same conclusion with $O(m\log m)$ time holds for the private page formula under the assumptions of Corollary 16a. These times exclude constructing the summaries.

## Two coordinates for a minimal event

For a feasible pair write
$$
 z=\begin{cases}H_{j+1}+r,&r>0,\\ H_j+l,&r=0.\end{cases}
$$
Then $H_j+l\le z\le H_{j+1}+l$. By $0\le l-r\le h_j$, the entire least feasible vector forcing that pair of thresholds is
$$
 y_i=\min\{l,(z-H_i)^+\}.
 \tag{F2}
$$
Indeed it equals $l$ through $j$, hits $r$ at $j+1$ and drops as fast as possible thereafter. Conversely $l=y_1$ and $z=\max_{i:y_i>0}(H_i+y_i)$. To check this maximum use $i=j+1$ if $r>0$, or $i=j$ if $r=0$. Thus two such vectors are ordered componentwise exactly when their points $(l,z)$ are ordered componentwise. Equal points give identical vectors.

For a minimal point, the block containing $j$ is marked if $z<H_{j+1}+l$, and the block containing $j+1$ is marked if $z>H_j+l$. When $h_j=0$ mark their single common block instead. To see this, merge zero gaps in $H$. A block may be decreased only at a strict drop having slack at the preceding gap, if any. Through $j$ the vector is constant. After $j+1$ its positive tail saturates every preceding gap. For $h_j>0$, a strict drop at $j$ is equivalent to $l>r$. A positive entry at $j+1$ with slack below $j$ requires $r>0$ and $l-r<h_j$. The displayed tests are exactly these conditions. When $h_j=0$, the last block of the positive plateau is the common block.

## Removing dominated points

Use strict domination throughout, meaning weakly smaller in both coordinates and strictly smaller in at least one. For an earlier group $k<j$, one has
$$
 z_k\le H_{k+1}+l_k\le H_j+l_k,\qquad z_j\ge H_j+l_j.
$$
Thus the earlier point dominates the current one exactly when $(l_k,z_k)$ is lexicographically smaller than $(l_j,z_j)$. In the other direction, the later point dominates the earlier exactly when $(z_j,l_j)$ is lexicographically smaller than $(z_k,l_k)$. Make a forward pass keeping the minimum earlier key and dropping points dominated by an earlier group. Make a backward pass on the survivors with the minimum later key in reverse coordinate order. A deleted point cannot be minimal, and any point it could eliminate also has an undeleted minimal dominator. Ties must be retained. At the end, domination among surviving points occurs only within groups.

For each nonempty remaining group, one needs only its extreme points to decide all marks.

- Use the minimum $(z,l)$ to test $z<H_{j+1}+l$. If this test fails, this point has $z=H_{j+1}+l$. Every other point in the group has at least that $z$ and therefore at least that $l$. This point dominates every distinct point in the group.
- Use the minimum $(l,z)$ to test $z>H_j+l$. If this fails, $z=H_j+l$, and again every distinct point is dominated.
- With $h_j=0$ mark its common block.

Each extreme point is itself minimal in the group. This proves that the two passes and the final scan produce exactly the blocks of Theorem 16c in linear time. General planar maxima algorithms, for example [Kung, Luccio and Preparata](https://doi.org/10.1145/321906.321910), predate this use. The particular strip bounds in (F2) allow scans in deadline order.

## Several overruns

For a set $D$ in Corollary 16a use
$$
 \begin{aligned}
 l&=\left(C+1-B_j-\sum_{i\in D}v_i
            -\max(A_{j+1},\max_{i\in D}a_i)\right)^+,\\
 r&=\left(C+1-B_j-\sum_{i\in D}v_i
            -A_{j+1}-\sum_{i\in D}a_i\right)^+ .
 \end{aligned}
$$
The untruncated difference is nonnegative and at most $h_j$. Indeed the unselected lengths sum to at least $A_j-\max(A_{j+1},\max_{i\in D}a_i)$. Truncating at zero preserves both bounds. Thus the minimal-vector proof and (F2) apply unchanged. Under the physical charge formula at most two private caps occur within a group. Enumerate each feasible split between the caps, taking the longest paths in each class. This simultaneously minimizes both thresholds among sets of that split. Sorting by length and using prefix sums gives at most $|G_j|+1$ pairs for this group in $O(|G_j|\log(2|G_j|))$ time. Apply the same sweeps.

The decision for multiple overruns is still whether **some** tree compatible with the curve needs extra capacity. There is no lower-endpoint assertion for several overruns. No simultaneous-subset fit condition is imposed.

The [implementation](scripts/count_sweep.py) returns the first index in each required block. Any other representative works as in Theorem 16c.
