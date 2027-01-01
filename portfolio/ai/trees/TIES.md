# All optimal trees and sensitivity to the choice among them

Two questions about the [working paper](paper.md) require more than finding a single maximizing tree. Does a search in marginal order recover the best independence score **among** all training optima? Can another optimal source tree, possibly outside that order, rescue the transfer comparison? We give a compression argument for the first question and a finite certificate search for the second.

## Compression with a secondary objective

At depth $i$ fix the order of the $K$ selectable symbols by decreasing center mass $q_{ij}$, breaking equalities consistently. Place the forbidden symbol last. Write $V(T)$ for either worst-case objective of Theorems 2 and 3. Write $P(T)$ for the expected matched length when the center rows are independent. The search here allows any selectable siblings. A rule that insists on earlier numerical ranks is a different feasibility constraint.

**Proposition 8.** For every feasible tree $T$ there is a tree $S$ in the center order with exactly the same number of nodes at every depth,
$$
V(S)\ge V(T),\qquad P(S)\ge P(T).
$$
The same compression works for all choices of the variation radii. In particular, the ordered search with center-product tie breaking attains the global lexicographic maximum for the two criteria. It need not enumerate every maximizing tree.

*Proof.* Compress coordinate $i$. At any fixed length $t\ge i$, fix every letter of the word except letter $i$. The corresponding fiber of $T$ is a subset of the selectable letters. If there are $h$ letters in it, replace them by the first $h$ in the center order. Leave shorter words unchanged.

Prefix closure survives. For $t>i$ the fiber at the parent contained the fiber at the child, and the two new initial segments still have this inclusion. At $t=i$ every nonempty fiber keeps the same parent. If a previously compressed coordinate is changed to an earlier letter, its new fiber in coordinate $i$ must contain the old one, by exactly the same size comparison. Thus a single pass through the coordinates orders the tree. Each fiber's contribution to $P$ is a nonnegative common factor times its center mass, which cannot decrease.

For $V$ take a normalized maximizing dual certificate $(M,c)$ for $T$. By Theorems 2 and 3 the required words are those satisfying
$$
t-1+\sum_{d\le t}c_{d,r_d}<M.
$$
They are contained in $T$. Sort the penalties on selectable letters at $i$ in increasing order, leaving the forbidden penalty fixed. The required set changes by precisely the same fiber compression. Within each fiber its old membership was a strict sublevel set of this one row of penalties. Its size stays unchanged, and it remains a subset of the compressed tree. A forbidden letter cannot become required since the new penalties only permute selectable letters. The dual objective weakly improves by the single-row exchange in Theorem 3, also valid at radius zero. The result follows by iteration. $\square$

More generally each compression weakly improves expected matched length under any fixed law whose prefix probabilities are nonincreasing along the chosen order in every such fiber. The fiber contributions are sums of those probabilities. Held-out data need not have this property. The proposition does not justify excluding unordered winners from a sensitivity check on held-out performance.

## Classifying every training optimum

We use depth six, two selectable ranks and one forbidden symbol. A child branch can be absent. If present it contains one root and any allowed pair of child branches. With $F_0(z)=1$ and $F_h(z)=1+zF_{h-1}(z)^2$, the polynomial $F_6(z)^2$ counts the pairs of branches below the free root by size. The recursion in [the enumeration script](scripts/all_ties.py) lists both orientations. These counts are prior to any filtering.

| Node budget | 4 | 6 | 8 | 10 | 12 |
|:--|--:|--:|--:|--:|--:|
| Exactly the budget | 42 | 429 | 3,774 | 29,538 | 218,324 |
| At most the budget | 64 | 625 | 5,701 | 45,891 | 345,027 |

For each training half, budget and objective, let $z^*$ be the optimal value from the ordered search. A smaller tree can always be extended up to the budget in this grid, without reducing either criterion. The optimum is common to both size conventions. Membership in its maximizing set need not be.

1. **Eliminate by feasible laws.** The empirical joint distribution on the training half and the independent center law are both feasible. If either gives mean below $z^*$, discard the tree. The inequalities are strict.
2. **Test the first remaining tree.** Solve its minimization problem. If its value is below $z^*$, recover a feasible joint law attaining that value. Apply the same elimination rule to every remaining tree. At zero radius the exit distribution is completed on the unused suffixes. With positive radius the solver already uses full paths.
3. **Certify by containment.** If its value equals $z^*$, obtain its normalized dual and mark every remaining tree containing its required words as optimal. Such a tree has the same lower bound and cannot strictly improve on the maximum. The tested tree itself is marked.
4. **Repeat to exhaustion.** Every iteration resolves at least the tested row. Among primary winners, retain those with maximum center-product score for a second analysis. We also compare this maximum and the actual chosen tree against the ordered optimizer.

For three symbols the total variation distance is the largest absolute cell difference, since the differences sum to zero and at least one sign has at most one nonzero entry. Thus coordinate bounds in the [full-path program](scripts/audit.py) are exact here. This shortcut would fail with four symbols. Feasible laws and dual inequalities are verified with rational arithmetic. Score comparisons use scaled integers with bounds checked before vector operations. Numerical optimization locates candidate certificates. A failure to reconstruct them stops the replay.

The script checks all 64 trees through budget four on each of two small laws, at two radii, by full-path optimization. It also checks individual trees witnessing extrema on held-out panels. There are 6,356,928 classifications per model across the five budgets, eight training halves and two methods. These are repeated computational problems, not independent observations.

## How to interpret an interval

For one template, training direction, method and budget, score every winning source tree on the destination's held-out half. Do the same for local training winners. The upper difference is the best transferred score minus the worst local score. The lower difference uses the opposite pair. These bounds are attainable if ties can be resolved separately in each comparison after seeing the destination. Their means need not be attainable by one common rule or by a policy deployed before testing. A negative upper mean rules out a rescue even with this extra freedom.

For the two Qwen3.5 panels the mean nominal difference is negative even under these favorable choices. The numbers are verified tokens per prompt, averaging the four templates, both splits and five budgets equally. This table allows unused budget and includes all primary optima.

| Source to destination | Low | Selected | High | Strict losses even at high |
|:--|--:|--:|--:|--:|
| 0.8B to 2B | $-1477/1280$ | $-2581/2560$ | $-1207/2560$ | 18 of 40 |
| 2B to 0.8B | $-2763/2560$ | $-2509/2560$ | $-613/1280$ | 17 of 40 |

One training problem permits 194,940 primary winners through budget 12. The high endpoints exceed the corresponding ordered-only comparisons in the main paper. Enforcing exact size gives these same mean endpoints on these two panels, although the numbers of winners differ. The result does not say every single comparison favors a refit. See the [full table](evidence/all_ties.csv) and [summary](evidence/all_ties.txt) for both size conventions, both tie criteria and the other model pairs.
