# Which counts should be logged even before a budget is available?

The [fixed-index rule](PRESELECT.md) is allowed to depend on the budget $C$. In the [trace experiment](READINGS.md) that number reflects the recorded sharing pattern. Here a planner must commit to a set of readings using only request lengths, nominal durations and private charges. The budget is supplied **after** the indices have been chosen. It can be any integer accommodating the nominal batch and the individual caps.

The target remains the **conservative** decision with one possible overrun. A positive answer means that at least one tree with the full release curve can exceed $C$. We obtain both the decision and the exact conservative reserve amount for all such budgets from the same minimal set.

## Replacing the unknown budget by an endpoint

Use the notation of [Theorem 16](AGGREGATE.md). Let
$$
 I=\max_i(a_i+v_i), \quad N_j=P_j+A_j\ (j\le J), \quad N_{J+1}=I,\qquad
 H_j=\sum_{k<j} h_k.
$$
Write $Y_j=C-X_j$. The vectors for all feasible curve and budget pairs are exactly
$$
  Y_i\ge N_i,\qquad 0\le Y_{j+1}-Y_j\le h_j.
  \tag{G1}
$$
Indeed $Y_{J+1}=C$ determines the budget, and $X_j=Y_{J+1}-Y_j$ recovers the curve after adding the known $A_j$. Thus the endpoint is always observed for free at decision time. A reported release count is equivalent to observing its $Y$ coordinate once $C$ is supplied.

For job $i\in G_j$, put
$$
 K=B_j+v_i+\max(A_{j+1},a_i)-1,\qquad
 M=B_j+v_i+A_{j+1}+a_i-1,\qquad Z=M-H_{j+1}.
$$
The overrun can violate the budget exactly when $Y_j\le K$ and $Y_{j+1}\le M$. The greatest vector meeting these tests and the consecutive difference constraints is
$$
 w_s=\max(K,Z+H_s).
 \tag{G2}
$$
In fact $M-K=\min(A_{j+1},a_i)\in[0,h_j]$. Thus $w_s$ is $K$ through $j$, equals $M$ at $j+1$, and then grows by the maximum allowed increment. No vector meeting the tests can exceed it anywhere.

Discard $w$ if it fails a lower bound in (G1). Otherwise keep its pair $(K,Z)$ as a candidate. Remove duplicates and discard any pair dominated by a distinct pair that is at least as large in both coordinates. Domination is equivalent to the corresponding ordering of the vectors by (G2), since $w_1=K$ and $w_{J+1}=Z+H_{J+1}$. Call the remaining set $\mathcal W$. Its vectors are precisely the maximal feasible vectors permitting some violation. Every feasible vector permitting a violation is componentwise at most some member of $\mathcal W$.

## The rule and its optimality

Merge coordinates linked by zero $h_j$, including the endpoint. Mark a block if it can be increased by one in any $w\in\mathcal W$ with every other block held fixed and (G1) maintained. Omit the endpoint block. Record one position from every other marked block.

**Proposition.** The rule has minimum cardinality among fixed selections recovering the conservative binary decision for every feasible tree and budget pair. Each marked block other than the endpoint block is mandatory. The same rule recovers the exact conservative reserve in pages.

**Proof.** If a marked block is omitted, the maximal vector and its one-block increase have the same budget and give identical observations. The maximal vector permits a violation and its increased neighbor does not. Both are realized by Theorem 16. Hence the block is required.

For sufficiency fix a maximal vector $w$. To check $Y\le w$ it suffices to compare at the marked blocks and endpoint. Indeed, at an unmarked block an increase can fail only because the next value is equal or because the preceding gap is saturated. In the first case the bound at the next block implies the desired bound. In the second the bound at the preceding block does so. These dependencies cannot cycle. Moving right keeps the value of $w$ fixed while moving left strictly decreases it, since the remaining gap bounds are positive. Every dependency chain must reach a marked block or the endpoint. The recipient can therefore decide whether $Y\le w$ for some $w\in\mathcal W$, which is exactly the conservative binary decision.

Now fix a feasible curve and the supplied $C$. The decision applies to every larger candidate budget $c$ with the same readings. A particular $w$ certifies the possibility of exceeding $c$ exactly when
$$
 c\le T_w:=\min\big(\{w_{J+1}\}\cup\{w_i+X_i:i\text{ recorded}\}\big).
$$
The conservative peak of a given full curve is independent of the budget once nominal and individual feasibility hold. Thus the exact conservative reserve is
$$
 \max\big(\{0\}\cup\{1+T_w-C:w\in\mathcal W\}\big).
$$
Any set that recovers the reserve also decides whether it is positive. This proves optimality for both objectives. $\square$

With positive reading costs use the cheapest member of each required block. The result does not require a forecast or probability model for $C$. It assumes the nominal budget and individual-cap guarantees. If the recipient additionally knows that $C$ equals the nominal peak, this is a valid rule, but optimality under that narrower promise is a separate question.

## Implementation

With the group summaries given, feasibility in (G1) requires $K\ge\max_{s\le j} N_s$ and $Z\ge\max_{s\ge j+1}(N_s-H_s)$. Prefix and suffix maxima evaluate these in constant time per candidate after preprocessing. Sort by decreasing $K$, breaking ties by decreasing $Z$. Keep each strict new high in $Z$. Only the two adjacent blocks of a candidate need inspection. For $h_j>0$, mark the block of $j$ when $K<M$, and that of $j+1$ when $M-K<h_j$. Earlier blocks are prevented by the constant plateau and later blocks by saturated gaps. With $h_j=0$, mark the common block. Always omit the endpoint block. Total selection cost after group summaries is $O(m\log m)$ time and $O(m)$ space.

The [implementation](scripts/before_budget.py) chooses the indices before using the prefix geometry or computing $C$. The [small test](scripts/budget_check.py) enumerates every curve allowed by (A1) and every subset of readings. For each class of indistinguishable curves write $R_x$ for the conservative peak of curve $x$ and $D_x$ for the larger of its nominal and individual maxima. A common budget distinguishes two curves if and only if some $x$ in the class has $R_x>D_x$ and $R_x>\min_y R_y$. Indeed a witnessing common budget is then $\max(D_x,\min_y R_y)$. This allows an independent check of universal sufficiency without guessing an upper cutoff on budgets.

## What is the price of choosing earlier?

The [trace design](READINGS.md) lets the planner see a sufficient budget computed from recorded sharing. We also chose positions before using that sharing information or computing the budget. For each recorded budget the decoder recovered the exact full-curve upper reserve in every group.

| Measure | FreeInference | Chutes | Total |
|:---|---:|---:|---:|
| Reconstructed groups | 9,877 | 15,735 | 25,612 |
| Available counts | 190,220 | 462,521 | 652,741 |
| Minimum fixed counts given the budget | 27,378 | 55,066 | 82,444 |
| Minimum fixed counts chosen before the budget | 28,262 | 58,616 | 86,878 |
| Groups needing more readings when chosen earlier | 760 | 2,032 | 2,792 |

Choosing earlier adds 4,434 counts across these batches. The selected share rises from 12.63% to 13.31%. In the additional 341 groups constructed from overlapping service intervals, the count rises from 310 to 347 out of 5,662. These totals use the ordinary feasibility promise throughout. The cost counts requested values and does not account for how costly they are to generate or transmit.

These [exploratory summaries](evidence/sharing/before_budget.json) and the [small check](evidence/sharing/budget_check.json) use the same accounting conventions. The trace analysis reuses transformed geometry from Yiyu Liu, Minlan Yu and Juncheng Yang, [Harvard Madsys LLM Prefix-Cache Block Traces](https://huggingface.co/datasets/harvardMadsys/2026_prefixcache/tree/ba89a343a048073dda72617bb6087910da6214d0), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [source and transformation record](SOURCES.md). This is a sensitivity analysis on reconstructed groups.
