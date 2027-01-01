# Choosing what to log before seeing any prefix sharing

A manager can choose the deadline indices to record **before** seeing the release curve. The goal here is to reproduce a conservative decision that would otherwise use the complete curve. We give an exact minimum, including ties when several indices convey the same information.

Use [Theorem 16](AGGREGATE.md) with known lengths, one extension, a fixed sufficient nominal budget $C$, and no initial readings. The conservative decision requests extra capacity if the **largest** robust peak over trees compatible with the complete release curve exceeds $C$. With tied deadlines, a particular tree can be safe even when the conservative decision requests more capacity. [The retrospective certificate](DISCLOSURE.md) instead allows the choice of indices to depend on the actual record and can also establish that a violation is necessary.

## 1. The finite rule

Write $X_j=S_j-A_j$. The compatible vectors of these integers obey the nominal upper bounds, $X_{J+1}=0$ and
$$
 0\le X_j-X_{j+1}\le h_j,\qquad
 h_j=u_j-(A_j-A_{j+1}).
$$
Merge consecutive indices linked by $h_j=0$ into a single block. Within a block all $X$ values coincide and the corresponding $S$ values differ only by known constants. The block containing the final endpoint needs no reading.

For each job $i\in G_j$ form
$$
 \begin{aligned}
 l&=(C+1-B_j-v_i-\max(A_{j+1},a_i))^+,\\
 r&=(C+1-B_j-v_i-A_{j+1}-a_i)^+ .
 \end{aligned} \tag{F1}
$$
The overrun row for that job **can** exceed the budget exactly when $X_j\ge l$ and $X_{j+1}\ge r$, by (A2). If the greatest feasible vector fails either test, discard the job. Otherwise form the least vector meeting both. Its entries through $j$ equal $l$, entry $j+1$ equals $r$, and each subsequent entry is the positive part of the previous entry minus the intervening $h_k$. Indeed $0\le l-r\le h_j$ because
$$
 \min(A_{j+1},a_i)\le u_j-(A_j-A_{j+1}).
$$
For this inequality, if the longest current path exceeds $A_{j+1}$, that path alone contributes the increase in longest length, leaving at least $\min(A_{j+1},a_i)$ in the sum after subtraction. The least vector satisfies all upper bounds since a feasible vector passing both tests exists.

Remove duplicate vectors and discard any vector componentwise greater than or equal to another distinct one. Denote the remaining list by $\mathcal M$. These are all the minimal feasible vectors at which the conservative decision requests extra capacity.

**Theorem 16c.** In each vector in $\mathcal M$, mark every block that could be decreased by one with all other blocks fixed, preserving feasibility in (A1). Record one position from every block marked at least once. This selection is sufficient for every prefix tree and has minimum cardinality. Any universally sufficient selection must hit every marked block.

*Proof.* Necessity follows by comparing the vector to the one obtained by decreasing the marked block. The first requests a reserve and the second is safe by minimality. Both are feasible and hence realized by prefix trees. A selection missing that block cannot distinguish them.

For sufficiency, fix a vector $y$ in the list and a feasible vector $x$ with $x\ge y$ on every marked block. We prove $x\ge y$ everywhere. View the indices after merging. A positive coordinate of $y$ can fail to be individually decreasable only when it equals the next coordinate, or when its gap below the preceding coordinate is the maximum allowed by the intervening difference bound. In the former case it depends on the next coordinate. In the latter case it depends on the preceding one. In either case if $x$ attains the required lower bound on the neighbor, the same follows at the current coordinate.

Follow such dependencies from a positive unmarked coordinate. A step to the right preserves its value and a step to the left strictly increases the value, since the intervening difference bound is positive after merging. The chain cannot cycle or reach the fixed zero endpoint. It must terminate at a marked coordinate. Following the implications back proves the desired inequality, with zero coordinates automatic. The recipient can thus determine for every $y\in\mathcal M$ whether the hidden vector dominates it, since comparison on marked blocks suffices. The decision is the union of exactly these events. $\square$

This is a polynomial algorithm. Direct comparisons among at most $m$ vectors of length at most $m+1$ take $O(m^3)$ time. If each index has its own positive recording cost, use the least expensive member of each marked block. The same proof gives optimality. The bound of $m-1$ readings from the distinct-deadline construction in [Theorem 16b](DISCLOSURE.md) is also necessary for a universal rule in that example.

## 2. How to use the rule

The inputs are lengths, deadlines, the private charge model and a budget. Marked indices depend on those inputs and therefore may vary from batch to batch. Only then observe the numbers of static pages at the marked deadlines. Fill in the remaining entries using the lower envelope (A4), then apply (A2). The upper envelope would give the same binary decision, by Theorem 16c. If the planner instead needs an exact page count, the rule for this binary threshold need not suffice.

[The implementation](scripts/fixed_counts.py) and [an independent enumeration of all subsets](scripts/fixed_counts_test.py) accompany the [trace results](READINGS.md). The calculation counts readings communicated to the planner. It does not measure the work a cache manager must perform to compute them.
