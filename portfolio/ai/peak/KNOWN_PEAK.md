# If the recipient knows the exact nominal peak

The [trace experiment](READINGS.md) sets the budget $C$ to the nominal peak of the recorded tree. Its recipient needs only a promise of nominal feasibility. A recipient who also knows the rule for setting $C$ can impose **equality**. This sensitivity check identifies what changes. Keep the fixed lengths and the single-overrun assumptions of [Theorem 16](AGGREGATE.md).

## Endpoints and retrospective certificates

Start with the usual feasible vectors $X$ for any given readings. Put $c_j=C-P_j-A_j$. Knowing the peak adds the condition $X_j=c_j$ for **at least one** $j$. Assume some vector satisfies this condition. The greatest ordinary vector must also attain at least one of the equalities. Thus the largest possible robust peak is unchanged. In particular every retrospective certificate establishing safety is valid under exactly the same readings in either model.

To obtain the smallest possible robust peak, try each possible equality as one extra reading, omit infeasible cases and minimize over the results of Theorem 16. The equality may increase this lower endpoint. A full release curve fixes the nominal peak already, so both full-curve endpoints stay unchanged. Whenever a positive reserve is certifiable, two counts still suffice by [Theorem 16b](DISCLOSURE.md). To minimize the number of counts, test the empty list, then every single position, then adjacent pairs.

Two positive-certificate entries can still be necessary. Use page size two, $q=1$, prompt lengths $3,3,3,3,1$ in tokens, deadlines $1,1,2,2,18$, and $C=10$. The last job alone reaches ten at tick 18 and stays at ten at its cap. The release curve $(3,2,0)$ forces a private charge of eight at tick two with one early extension, and some early extension holds a third static page there. Its robust peak is eleven. The curves $(2,2,0)$ and $(3,1,0)$ are each safe, since no single extension can use more than two static pages at tick two. All three have nominal peak exactly ten. Each alternative agrees with all but one of the original readings. The $m-1$ lower bound for establishing safety in Theorem 16b also survives, since the unchanged final nominal row attains $C$ throughout its construction.

## Minimum fixed selection

Consider the [conservative decision](PRESELECT.md) before seeing the release curve. Call a vector unsafe when its full curve permits some tree exceeding $C$. Let $z^s$ denote the least ordinary vector attaining equality at $s$, when such a vector exists. It is
$$
 z_i^s=\max\big(0,c_s-(H_i-H_s)^+\big).
$$
It exists exactly when the greatest ordinary vector attains $c_s$ at $s$. A vector has exact nominal peak $C$ precisely when it dominates at least one $z^s$.

**Proposition.** Start with the minimal unsafe vectors and marked blocks in Theorem 16c. Keep a marked block $D$ if for some such vector $y$ marking it and some attainable $s$, the vector
$$
 (y-\mathbf 1_D)\vee z^s
 \tag{F3}
$$
is safe. Here $\vee$ denotes componentwise maximum. Recording one position from each kept block is necessary and sufficient under exact nominal peak information. With positive recording costs, the cheapest member of each kept block is optimal.

**Proof.** The ordinary feasible set is closed under componentwise maximum by its difference constraints and upper bounds. The vector (F3) and $y\vee z^s$ both have nominal peak $C$. The latter is unsafe. If (F3) is safe then the two vectors differ only on $D$. This proves necessity.

Suppose a safe vector $x$ and an unsafe vector $u$ both attain peak $C$ and agree on all kept blocks. The vector $x\vee u$ is unsafe. One can move from $x\vee u$ down to $x$ by unit decrements of single blocks while staying feasible and above $x$. Indeed at any current vector $w>x$ in the sense of weak domination with inequality somewhere, start on a block with $w_i>x_i$. If a decrement is blocked by equality with the next block, that next block also exceeds $x$ there. If blocked by a saturated gap to the previous block, the previous block also exceeds $x$ there. These dependencies cannot cycle after merging forced equalities, as in Theorem 16c. Follow them to a decreasable block. Each step stays above $x$ and therefore preserves nominal equality. All kept blocks remain unchanged.

On this path let $w$ be the last unsafe vector before a safe decrement to $w-\mathbf1_D$. Take a minimal unsafe $y\le w$ in the **ordinary** feasible set. It equals $w$ on $D$, since otherwise $y\le w-\mathbf1_D$. The same decrement is feasible at $y$ because both neighboring entries are no larger than at $w$, and each constraint potentially blocking a decrement is an upper bound on such a neighbor. Thus $D$ is marked at $y$. Take any $s$ with $z^s\le x$. Then (F3) is at most $w-\mathbf1_D$ and is safe. This requires keeping $D$, contradicting the unchanged readings. $\square$

In (F3) one can also test the unpruned least vectors from each feasible threshold pair in (F1), whenever the indicated decrement is feasible. A passing test always gives a necessary block by the same two-vector witness. All minimal vectors are still covered.

## Independent calculation

The [independent replay](scripts/exact_counts.py) inserts requests by decreasing duration, giving each only its pages beyond the greatest pairwise prefix match already inserted. For one overrun it tests the match with strictly longer-lived requests. It checks the recorded digests for all six nominal and reserve entries with the eligibility and distinct-deadline flags, all fixed-index decisions and the retrospective certificate histograms.

For the lower bound in (A3), sort $a_i+v_i$ in decreasing order and write $T_k$ for the sum of the first $k$. The inequality on the sum of the minima is equivalent to
$$
 \sum_i(a_i+v_i-K)^+\le u_j-e_j
 \quad\Longleftrightarrow\quad
 kK\ge T_k-u_j+e_j\ \text{for every }k=1,\ldots,|G_j|.
$$
The replay uses these inequalities in place of a search for $K$. For a safety certificate, a proposed list rules out a violating threshold vector $y$ precisely when some reported $s$ has $X_s<y_s$. Otherwise $X\vee y$ is an unsafe completion matching the list. This gives the intervals of Theorem 16b, and the replay computes a longest disjoint chain by dynamic programming.

The [small-instance check](scripts/count_check.py) examines every candidate subset of readings for constructed length and private-charge profiles and evaluates decisions by direct grouping of indistinguishable curves.

## Trace sensitivity

This exploratory calculation reuses the [completion-order design](READINGS.md) and changes only the promise given to the recipient. The exact peak discloses that some nominal row saturates the budget. The recipient does not learn which one.

| Measure | FreeInference | Chutes | Total |
|:---|---:|---:|---:|
| Reconstructed groups | 9,877 | 15,735 | 25,612 |
| Ambiguous given lengths and sufficient budget | 6,573 | 14,634 | 21,207 |
| Ambiguous given lengths and exact nominal peak | 5,710 | 10,490 | 16,200 |
| Ambiguous with all readings under either promise | 158 | 29 | 187 |
| Fixed readings under the sufficient-budget promise | 27,378 | 55,066 | 82,444 |
| Fixed readings under the exact-peak promise | 23,998 | 41,762 | 65,760 |
| Groups needing fewer fixed readings | 998 | 4,268 | 5,266 |

The extra equality certifies 5,007 more positive cases without a single reading. Across the 25,425 decidable groups, minimum retrospective certificate sizes now total 18,197 readings. Four groups still require two readings to establish a positive answer. The full-curve uncertainty and the recorded-tree results are unchanged. Of the 135 primary groups with a common recorded service time, ambiguity given lengths alone and a budget drops from 76 to 31 with the equality. In the additional 341 overlap groups it drops from 209 to 77, and minimum fixed readings from 310 to 99.

These are [derived counts](evidence/sharing/exact_counts.json) with an [enumeration check](evidence/sharing/count_check.json). They reuse the transformed geometry from Yiyu Liu, Minlan Yu and Juncheng Yang, [Harvard Madsys LLM Prefix-Cache Block Traces](https://huggingface.co/datasets/harvardMadsys/2026_prefixcache/tree/ba89a343a048073dda72617bb6087910da6214d0), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [source and transformation record](SOURCES.md). Groups are reconstructed, and these results do not measure production logging costs.
