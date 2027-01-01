# Finite-cache algorithms and checks

These tests use the definitions in [CACHE.md](CACHE.md), [EQUAL_CACHE.md](EQUAL_CACHE.md), [JOINT.md](JOINT.md), [SWITCHES.md](SWITCHES.md) and [HARDNESS.md](HARDNESS.md). The proof of Theorem H includes an exhaustive five-leaf integer comparison. The other tests aim to expose mistakes. They do not establish the general bounds.

## 1. Exact algorithms for the archived batches

Let $S$ be the served requests, $U$ their complement and $i\in U$ the next request. Write $F(S)$ for the length of the union of their paths. The first-use latency charge is
$$
 |U|\big(F(S\cup\{i\})-F(S)\big),\qquad
 F(S\cup\{i\})-F(S)=h_i-\max_{j\in S}L_{ij}.
$$
Use zero for the empty maximum. The token requirement at this step for work $W$ is
$$
 F(S\cup\{i\})+F(U)-F([n]).
$$
This is the length of the intersection of the two unions. It includes the active path exactly once. For slots, take the inclusion-minimal descendant sets of positive edges meeting both $S$ and $U$. These disjoint sets identify the maximal built prefixes needed again. Count them and add one if none contains $i$. This is (C1) with parts on the active path counted just once.

A subset program scans the served sets in reverse inclusion order, adding the charge to the optimal value for the next set. It computes $O_\infty$ and the least slot and token peaks among orders attaining $O_\infty$, minimizing each separately. For each fixed slot limit from one through four it also finds the least token peak among first-use optima fitting that limit, or reports impossibility. This last test is essential because the two minima need not be attained by the same order. To compute $D$ for a given budget simply forbid transitions exceeding it.

A recorded request that is duplicated or ends at an internal node has a separate zero-length terminal marker. This still uses the active handle. Equivalently add a distinct terminal of common length $\epsilon>0$ to each request and also add $\epsilon$ to each specified total token budget. All orders then gain the same work and latency increments, with unchanged storage comparisons after the shift. Cap percentages in this experiment are taken on the original lengths, before that interpretation.

### Unrestricted latency in slots

Store $(S,C)$ with $C\subseteq S$ indexing up to $k$ full prior paths, including the last path. The new charge is $|U|(h_i-\max_{j\in C}L_{ij})$. At full occupancy choose one representative to vacate when installing $i$. Its shared prefix can still be used, since the new path can take its place by cutting away the old suffix. At lower occupancy just add $i$.

This search loses nothing. A retained truncated prefix is dominated by its full representative, with the same number of slots. At a transition any retained old off-path prefix belongs to a prior representative, so at most $k-1$ such representatives need survive. Empty handles can retain harmless extra representatives until replaced. The program uses a ternary state index for unserved, served and absent, or retained. The number of indices is at most $3^n$.

### Unrestricted latency with a token cap

For a fixed order let a token have consecutive uses at positions $a<b$. Keeping it from one to the other consumes one spare unit at every position $a<t<b$ and saves $n-b+1$ in latency. Consecutive positions require no spare space. Each interior capacity is the total cap minus that request's full height.

First ignore prefix closure. Process the interior positions in time order, removing intervals with the latest future use whenever spare capacity is exceeded. The following exchange proves optimality. Maintain an optimum excluding every previously removed interval. If it keeps the newly removed interval, it must omit some other active candidate. Replace the removed one by that candidate. Earlier capacities still fit because all surviving candidates jointly fit every earlier position. Later capacities fit since the replacement ends no later. Its saving is at least as large. This proves the induction.

The relaxation is attainable. Break equal next-use ties by keeping ancestors first. A retained off-path token has every ancestor on the active path or in an off-path interval with no later next use. These ancestors are therefore kept whenever needed, by induction from the empty cache. The test is a farthest-next-use calculation, in the tradition of [Bélády](https://doi.org/10.1147/sj.52.0078) and [paging sets](https://doi.org/10.1007/3-540-59175-3_95). No priority claim is made for this rule.

The C++ implementation keeps counts by next-use position. Assign the active path's tokens to future buckets in order, increasing the assigned prefix only on a new record common depth. Compacting units into counts is exact because each bucket has one ending date. The same exchange with divisible amounts gives the continuous analogue. Search orders recursively. The best possible prefix cost ignoring later retention, plus the first-use suffix optimum, lower-bounds every continuation. At short depths the prefix's first-use cost alone suffices for a weaker bound. A minimum-work solution is a feasible initial incumbent. The search can still be exponential or factorial and is intended for small batches.

An independent Python check accepts intervals by increasing end time if they fit throughout their interior. Suppose an optimum respecting all previous decisions omits such a candidate. If adding it exceeds a capacity, take the first interior position where that happens. An unfixed selected interval covers this position because the previously accepted intervals leave room. Its end is no earlier, so replacing it resolves every conflict through the candidate's end without decreasing savings. This proves the second rule. Prefix closure follows by the preceding attainable upper bound.

### Unrestricted latency under both limits

At two slots the C++ state stores the served set, the full last path and one older prefix with its exact length. The latter can be omitted if already covered by the last path. On transition either the last path or the older prefix can supply a new spare handle. For a candidate of length $z$ on path $j$ keep as much as possible, through depth
$$
 \min(z,B-h_i+L_{ij})
$$
for total budget $B$. Any shorter choice is dominated. Use the first-use cost to bound the remaining work from below.

The separate Python implementation stores the depth available for each future path. It considers subsets of currently maximal off-path prefixes coverable by the spare handles. Any other useful rooted state can be extended to such a union before enforcing the token cap. For each chosen union remove end tokens in all possible ways until it fits, using a direct cut for a single path. Any state strictly contained in a feasible one is dominated. The number of newly dropped useful units is a lower bound on future repeats in addition to the outstanding first-use cost. The tiny direct search in [cache_check.py](cache_check.py) instead enumerates all prefix-closed subsets of individually labeled tokens.

## 2. Measurements on 2026 prompt shapes

These are finite offline calculations using exactly the transformed data and batch definitions of [Section 6 of the paper](paper.md). The source is Yiyu Liu, Minlan Yu and Juncheng Yang's [Harvard Madsys LLM Prefix-Cache Block Traces](https://huggingface.co/datasets/harvardMadsys/2026_prefixcache/tree/ba89a343a048073dda72617bb6087910da6214d0), adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [SOURCES.md](SOURCES.md) for hashes, preprocessing and rights. The only further transformations here are offline cost calculations, counts, digests and selected rows of optimal values. No request identifiers, texts, or timestamps are added.

The primary comparison uses all 105,420 disjoint completion-order groups of eight from FreeInference and Chutes. A unit here is one archived prefix block, normally 16 tokens, including a partial last block as a unit. $H$ is specific to each group. Round each total budget down to a whole block. **The percentages here vary storage. The main paper also varies allowed work, a different experiment.**

| Resource | $D>O$ | $O>O_\infty$ | Aggregate excess, % | $D>O$ among 4,535 overlapping groups with distinct known sessions |
|:--|--:|--:|--:|--:|
| One slot | 21,880 | 28,243 | 0.729907 | 418 |
| Two slots | 4,263 | 6,102 | 0.006164 | 16 |
| Three slots | 124 | 225 | 0.000039 | 0 |
| $H$ blocks | 2,610 | 3,064 | 0.065714 | 4 |
| $1.01H$ blocks | 1,844 | 2,271 | 0.021463 | 2 |
| $1.25H$ blocks | 32 | 69 | 0.000309 | 0 |
| $2H$ blocks | 0 | 0 | 0 | 0 |
| Two slots and $H$ blocks | 6,013 | 7,906 | 0.071294 | 20 |
| Two slots and $1.01H$ blocks | 5,294 | 7,160 | 0.027315 | 18 |
| Two slots and $1.25H$ blocks | 4,281 | 6,140 | 0.006472 | 16 |

Aggregate excess is $100(\sum D/\sum O-1)$, across all groups in the row. In this set one, two, three and four slots were respectively the **least** needed to attain $O_\infty$ on 77,177, 22,141, 5,877 and 225 groups. At a cap of $1.5H$ blocks all eight-request groups attained $O_\infty$. In the separate 4,393 completion-order groups of twelve, one group exceeded $1.5H$. A cap of $2H$ sufficed there too.

Three checks matter for interpreting the averages.

* **More space and a larger price.** Raising the token-only cap from $H$ to $1.01H$ increased $D/O$ in 386 primary groups, with 17 moving from equality to a strict penalty. Raising it again to $1.25H$ produced 21 increases, of which 13 crossed from equality. FreeInference row 8,467 has $H=8271$. Its $(D,O)$ changes from $(45769,45769)$ to $(45769,45690)$. The one-to-two-slot comparison gave five increases but no new penalties on this clock.
* **Two limits together.** In two primary groups, the two-slot and $H$-block limits each gave $D=O$ in isolation but applying both gave $D>O$. For example FreeInference row 10,138 has $H=18$, $O_\infty=492$, and separate optima $493$ and $494$. Its combined pair is $(495,494)$. This is the weaker phenomenon from Section 3 of [JOINT.md](JOINT.md). The stronger incompatibility of independently ideal budgets in Theorem G did **not** appear. In every one of the 219,626 rows across both sources, sizes and orderings there was an order attaining both least resources among first-use optima.
* **Different grouping.** Repeating the grouping in arrival order gives 21,769, 4,215 and 157 eight-request groups with $D>O$ for one, two and three slots respectively. The first storage increment from $H$ to $1.01H$ gave 369 ratio increases and 16 new penalties. One arrival-order group acquired a new penalty going to two slots. In arrival-ordered FreeInference row 12,543 the one-, two- and three-slot pairs are $(8554,8554)$, $(8503,8501)$ and $(8495,8495)$.

Rows above are one-based in the corresponding mixed-size compressed geometry file. Both clocks and group sizes reuse observations. Completion order can incorporate future information. Even the overlap check cannot establish a common device, a common model or independent requests available for reordering. These comparisons use no decoded tokens, hardware times, online batching or provider eviction choices. They are descriptive checks of shapes and objectives. In particular the small observed magnitudes and the worst-case growth estimates answer different questions.

## 3. Reproduction and falsification

From this study directory use Python 3.10 or later with assertions enabled.

~~~sh
python3 cache_replay.py
python3 cache_replay.py --sample
python3 cache_replay.py --full
~~~

The first command uses only the standard library and generated trees. The second adds an independent Python-only retest of selected geometry rows. The third includes both and rebuilds the C++17 solver using g++ for all 219,626 rows. No Internet connection is needed. The separate [primary data replay](REPLAY.md) is available if the supplied geometries themselves need checking.

* [cache_check.py](cache_check.py) compares 12,208 orders on 70 small generated trees with full prefix-closed searches for 196 slot and 219 token optima and 876 fixed-order token calculations. It also checks the five-leaf slot example and one-family token example.
* [cache_boundaries.py](cache_boundaries.py) exercises 280 generated trees, the first strict losses and the five-request block of Theorem E, with sizes 13, 25 and 37. It checks 998 subtree bounds, 763 integer assignments, 130 common-rate inequalities, 25,363 subsets in the gap lemma and 30 short-sector inequalities. The forward subset search and canonical block pooling give separate checks. The 13-leaf construction has $H=90000$ and every ideal order peaks at $229100$. One unit below that peak the cheapest work-minimum order loses more than the cost of rebuilding the missing unit in the exhibited order.
* [cache_shape.py](cache_shape.py) enumerates all nonisomorphic rooted unit-edge trees with two to five leaves of depth at most four and all with six to eight leaves at depth exactly four. Unary vertices are allowed. Choosing multisets of possible child trees recursively yields 4,165 trees. It checks the greatest peaks across tied optima, the block algorithm, and the comparison underlying (J3) on every applicable order in this range.
* [cache_plan.py](cache_plan.py) tests 216 choices for each of the two slot constructions, 240 token plans, and 1,080 simultaneous plans. It checks (C14) on a ten-leaf instance near two distinct rises, including the four endpoints.
* [cache_joint.py](cache_joint.py) compares the future-prefix state search against full token subsets on 192 small joint problems. It verifies both joint optima on 120 choices in the minimum-size constructions at two through four slots. It checks all 120 orders of the five-request core of Theorem H and constructs feasible scaled plans with 9, 10 and 50 auxiliary pairs.
* [cache_switch.py](cache_switch.py) checks 616 subset levels, and optimizes all orders at 100 exact budgets, covering 30 strict intervals across the smaller instances.
* [cache_hard.py](cache_hard.py) checks 5,776 subsets on 64 instances of the complexity reduction. It additionally optimizes unrestricted and minimum-work costs over all permutations on 27 cases of up to 16 requests. Tests include binary refinements, the optional longer last leaf and several fixed memory fractions. The reduction uses large integers, so there is no token-by-token expansion in this check.
* [cache_trace.py](cache_trace.py) verifies the original one-slot costs row by row. It runs [cache_oracle.cpp](cache_oracle.cpp) and checks monotonicity of both costs, first-use lower bounds and the consistency of the two-resource minima. It saves a digest of the cost rows in each geometry file. [cache_retest.py](cache_retest.py) cross-checks 102 eight-leaf and 39 twelve-leaf rows by independent implementations. Selection includes first maximizing ratios and first increases for each source, clock, size and comparison, first qualifying overlap rows, all slot ratio increases, all new token-only penalties at successive tested increments, and all joint-only penalties. The sample targets failures and boundaries. It is not a random sample.

Each script's report is stored under the same stem in [evidence](evidence/). The compact [selected rows](evidence/cache_sample.json) contain 30 integers in the following order.

1. First-use optimum, least slots and least total storage among ideal orders.
2. Four $D$ values in slot order 1 through 4, then four in token-cap order $H,1.01H,1.25H,2H$.
3. Three $O$ values in slot order 1 through 3, then four in the same cap order.
4. Four least ideal token peaks at slot limits 1 through 4, with $-1$ for impossible.
5. Four joint $D$ and four joint $O$ values, at two slots in the same cap order.
