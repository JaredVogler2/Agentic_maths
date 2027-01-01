# How much memory can a hidden prefix tree require?

A planner may know the number of complete prompt pages for each request but lack the identities of the shared pages. For some decisions an aggregate record suffices. With one possible extra token, we give the **smallest and largest possible robust peaks** under any subset of aggregate readings. Each endpoint is attained by a prefix tree.

The experiment in [the trace audit](READINGS.md) asks how often these bounds settle an admission decision on the block traces. [The certificate result](DISCLOSURE.md) identifies how few entries suffice after inspecting the record. [The fixed selection result](PRESELECT.md) chooses entries before seeing any sharing.

## 1. What the planner knows

Use the synchronous [shared page model](SHARED.md) with unrestricted users per static page. Each request has a path through a prefix tree, with one static page per edge. Common paths are charged only once. Nodes may branch freely, paths may stop at internal nodes, and identical paths are allowed. There is no restriction on the identity of a page except for common ancestry. The **length of every path** is fixed in this analysis.

For job $i$ the known inputs are its number $a_i$ of complete prompt pages, nominal duration $d_i$ and private page count $p_i(t)$ when live at tick $t$, a positive integer that can stay fixed or increase by one at each tick through the cap $d_i+1$. We measure $C$ in integer pages. Each job fits by itself at that cap. All start together and the final token is charged before release. The known budget $C$ accommodates all nominal loads. A compatible tree may have a nominal peak **below** $C$. We are testing the same budget across trees.

Order the distinct nominal deadlines $t_1<\cdots<t_J$ and write $G_j=\{i:d_i=t_j\}$. Define
$$
 \begin{aligned}
 P_j&=\sum_{i:d_i\ge t_j}p_i(t_j),&
 B_j&=\sum_{i:d_i>t_j}p_i(t_j+1),\\
 A_j&=\max_{i:d_i\ge t_j} a_i,&
 u_j&=\sum_{i\in G_j}a_i,\qquad \ell_j=A_j-A_{j+1}.
 \end{aligned}
$$
Take $A_{J+1}=0$. The unknown $S_j$ is the number of distinct static pages held by jobs with deadlines at least $t_j$. Call $(S_1,\ldots,S_J)$ the release curve, with $S_{J+1}=0$. A reading reports an index and its value. Knowing a nominal load at that tick is equivalent since $P_j$ is known.

Write $v_i=p_i(d_i+1)$. The **robust peak** of a fixed tree is the maximum simultaneous charge over all allowed extensions and ticks. No jobs are removed in computing this peak. The omission theorems answer a different question.

## 2. Exact bounds

**Theorem 16.** For the model in Section 1 the following procedure is exact.

1. The compatible release curves are exactly the integer solutions of the recorded equalities and
$$
 \ell_j\le S_j-S_{j+1}\le u_j,\qquad S_j+P_j\le C. \tag{A1}
$$
If nonempty, this set has a componentwise least and greatest curve, both computable by two passes.
2. At a fixed curve, put $e_j=S_j-S_{j+1}$. With one possible extension the largest attainable load for an overrun from group $j$ is
$$
 U_j=B_j+\max_{i\in G_j}\left[
 v_i+\min\{S_{j+1}+a_i,\ S_j-A_j+\max(A_{j+1},a_i)\}\right]. \tag{A2}
$$
The smallest attainable **maximum** over single extensions from the same group is
$$
 L_j=B_j+S_{j+1}+k_j, \tag{A3}
$$
where $k_j$ is the least integer satisfying
$$
 k_j\ge\max_{i\in G_j}\{v_i+(a_i-A_{j+1})^+\},\qquad
 \sum_{i\in G_j}\min(a_i,k_j-v_i)\ge e_j.
$$
3. The largest possible robust peak is the maximum of all $U_j$ and $S_j+P_j$ on the greatest compatible curve. The smallest possible robust peak is the maximum of all $L_j$ and $S_j+P_j$ on the least compatible curve.

In particular when nominal durations are all distinct, the whole curve specifies the robust peak exactly. The nominal **peak alone** need not do so.

## 3. Proof

**Building trees backwards.** Suppose all jobs with strictly later deadlines have already been placed. Their longest path has length $A_{j+1}$. Adding a path of length $a_i$ can create any integer number of new pages from $(a_i-A_{j+1})^+$ to $a_i$. Follow a longest path for the needed common distance, then create a fresh branch if needed. The new longest length is the larger of the old length and $a_i$, irrespective of the chosen increment. The lower bounds for successive insertions telescope to $\ell_j$, and the upper bounds add to $u_j$. Their sums fill the entire integer interval. This construction works for any later subtree with the specified longest length. Nominal load increases weakly between releases, so the deadlines suffice. This proves (A1).

Put $X_j=S_j-A_j$, $H_j=\sum_{k<j}(u_k-\ell_k)$ and $h_j=H_{j+1}-H_j$. Then
$$
 X_{J+1}=0,\qquad 0\le X_j-X_{j+1}\le h_j.
$$
From the nominal budget take initial upper bounds $b_j=C-P_j-A_j$ and lower bounds $a'_j=0$ on $X_j$. At a reported position intersect these with the specified singleton, and at the last endpoint set both to zero. The tight upper and lower coordinates are
$$
 \begin{aligned}
 X_i^+&=\min_s\{b_s+(H_s-H_i)^+\},\\
 X_i^-&=\max_s\{a'_s-(H_i-H_s)^+\}.
 \end{aligned} \tag{A4}
$$
Indeed each propagated bound follows from the consecutive differences. Each whole array satisfies those difference conditions by taking the pointwise minimum or maximum of functions that satisfy them. The bounds are feasible exactly when $X_i^-\le X_i^+$ everywhere. Prefix and suffix extrema compute both arrays in linear time.

**Largest load.** For a candidate overrunning job $i\in G_j$, insert its path first among the jobs of that group. Its static increment above the later group is at most $a_i$. It also cannot exceed $e_j-[A_j-\max(A_{j+1},a_i)]$, since the remaining insertions require at least the increase in longest length. Both bounds can be saturated up to their minimum, by the insertion argument and (A1). After adding later static pages and the live private charges we obtain (A2).

**Smallest maximum.** Let $b_i'$ be the number of pages of job $i$ outside the later subtree. Each is at least $(a_i-A_{j+1})^+$ and their sum is at least $e_j$. To have $v_i+b_i'\le k$ for every $i$ therefore requires both conditions in (A3).

They suffice as well. If $e_j$ is at least the sum of the individual lower bounds, choose the $b_i'$ in their permitted intervals to sum to $e_j$. Attach separate fresh branches to a longest later path. When $e_j$ is smaller than this sum, fully embed all paths of length at most $A_{j+1}$ on that longest path. For every longer path use its first $A_{j+1}$ pages and let the rest form a new tree attached there. These remaining lengths are $(a_i-A_{j+1})^+$. Their union can have any size from their maximum $\ell_j$ to their sum, by the same insertion construction starting with no pages. This realizes the desired $e_j$ with all individual increments at their lower bounds.

These constructions preserve the later subtree. The minima for the different deadline groups can consequently all be attained at once. For a largest peak, attaining the largest single row suffices.

**Monotonicity.** Formula (A2) is nondecreasing in its two static coordinates. In (A3), the least admissible $k_j$ cannot fall as $e_j$ increases, and rises by at most one when $e_j$ rises by one. Before the sum is saturated, increasing $k_j$ by one increases at least one unsaturated summand by one. Thus $S_{j+1}+k_j$ is nondecreasing in both $S_j$ and $S_{j+1}$. Equivalently, between any two ordered feasible pairs, any decrease of $k_j$ is at most the increase of $S_{j+1}$. Together with (A4) these properties prove part 3. $\square$

## 4. More than one extra token across the batch

For a positive integer $\Gamma$, allow at most $\Gamma$ jobs to extend by one tick each, still imposing only nominal and individual feasibility on compatible trees. The additional simultaneous-subset feasibility condition in [Theorem 15](BUDGET.md) is **not** imposed here.

**Corollary 16a.** To maximize a peak at tick $t_j+1$, take a set $D\subseteq G_j$ of $\min(|G_j|,\Gamma)$ extending jobs. Replace the job term in (A2) by
$$
 \sum_{i\in D}v_i+
 \min\left\{S_{j+1}+\sum_{i\in D}a_i,\
 S_j-A_j+\max\left(A_{j+1},\max_{i\in D}a_i\right)\right\}.
$$
Maximize over these sets and take the greatest compatible curve. Together with the nominal peak this is the exact upper endpoint.

*Proof.* All extensions live at this tick must have deadline $t_j$. Other extensions cannot increase the charge here. Insert the paths of $D$ first in their group. The same two interval bounds and the telescoping argument give the expression. Including another eligible extension cannot decrease any realized load. $\square$

Under the physical page formula, $v_i$ takes at most two distinct values within a deadline group. For each possible number selected at the higher charge, take the longest paths in the two classes. The expression is nondecreasing in both their sum and maximum. Sorting once and using prefix sums evaluates every split. The lower endpoint in (A3) is only asserted for one extension.

## 5. What if even the complete prompt lengths are unavailable?

If the private charges are fixed but the static lengths are free, a simpler extremal construction works for one overrun. For a given compatible curve, give each job of deadline $t_j$ the first $S_j$ pages of a common path. Each nonempty subset then uses $S_j$ static pages, where $t_j$ is its earliest deadline. This is the largest possible static charge of that subset, simultaneously for all subsets, even after any deletions.

The nominal peak stays unchanged. Each job still fits individually. If another job is live at its nominal deadline, that job already pays at least one private page, covering the first job's possible one-page private growth at the next tick. If it is the only job left, it already owns all $S_j$ static pages. With only capacity and no curve, the maximum compatible $S_j$ is
$$
 C-\max_{k\le j}\left\{P_k,\ \max_{i\in G_k}v_i\right\}.
$$
The same nested construction realizes these lengths at once. This argument requires unrestricted fanout and freedom to change complete prompt lengths.

It need not preserve joint feasibility for pairs. Take $q=1$, $B\ge2$, deadlines $1,2,2$, remainders $B-1$, one disjoint static page per job and capacity six. All pairs fit at their caps. At tick two when the first job extends the charge for all three is nine. Extending ownership of all three static pages to the early job makes the charge for that job and a late job seven at tick two, violating the pair condition. Such a replacement cannot be used indiscriminately in the simultaneous-budget model.

The [finite tests and trace comparisons](READINGS.md) distinguish the length-preserving calculation from these unrestricted-length constructions.
