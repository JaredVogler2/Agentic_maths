# Matching a human vote distribution without knowing the individual choices

A human panel compares three outputs in pairs. We have the histogram of its complete three-vote patterns and, separately, the votes of several automated judges on each case. Can the machine panel reproduce that histogram using one judge throughout each case? Among assignments that match it exactly, how much **case-level agreement** can we guarantee, even if every human pattern is assigned to the wrong case in our data?

On the November 2026 JudgmentBench panel, the best guaranteed number of complete matches is $10602/157\approx67.53$ out of 510 in expectation. A single fixed assignment guarantees zero. Ten assignments with different probabilities suffice to attain the maximum. Nine cannot, subject to a finite enumeration checked two ways. Three already guarantee 62 matches. The original May panel, with the same answers and human votes but only two automated judges, can reproduce the pooled histogram and guarantees zero even with randomization.

These results concern a deliberately severe loss of information. They give no estimate of what a randomly chosen lawyer will decide. With the observed links restored, one of our optimal lotteries averages about 119 complete matches while a particular fixed assignment gets 129. Maximizing a guarantee and predicting individual human choices are different goals.

## The experiment

Use the [source and assignment checks](JUDGMENT.md) and the comparative arm of [JudgmentBench](https://huggingface.co/datasets/judgmentbench/JudgmentBench/tree/e4ae23e37c50065d4740b35bf7643616b709e436). Each of the 510 evaluator-task cases has a triple of outputs from one generator under three prompt profiles, denoted $I,G,E$. There are 1,530 binary decisions by 51 lawyers on 30 tasks. Encode one result by
$$
 y={\bf1}\{G>I\}+2{\bf1}\{E>G\}+4{\bf1}\{I>E\}.
$$
Thus 3 represents a strict preference for the higher profile throughout. Patterns 0 and 7 are cycles. We retain them. There is no assumption that the nominally higher profile is legally better.

| Pattern | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| Human cases | 28 | 62 | 64 | 198 | 44 | 53 | 26 | 35 |

A plan assigns exactly one judge per case, using all three of that judge's recorded votes. Multiple judges offering the same pattern are interchangeable on that case. The selector knows every machine offer and the pooled human histogram. Crucially, it does not know the human pattern at any case. It must match **all eight counts on each realized plan**. This task differs from both recovering the task-specific likelihoods in the [earlier analysis](JUDGMENT.md) and selecting judges before calling them. We charge no cost for the previously collected opinions.

### A game with unknown pairing

Let $S_i$ be the set of patterns offered on case $i$, $b_j$ the human quota for pattern $j$, and $N=\sum_j b_j$. A feasible plan $f$ satisfies $f(i)\in S_i$ and uses every label $j$ exactly $b_j$ times. A human assignment $g$ has the same quotas without the offer restrictions. It can permute patterns even between tasks. For a lottery $P$ on plans, the human assignment may depend on $P$, **before** its particular draw. Define
$$
 V=\max_P\min_g\ \mathbb E_{f\sim P}\sum_i {\bf1}\{f(i)=g(i)\}.
$$

The unknown links include assignments that may be implausible given the original outputs or individuals. Releasing task, case or annotator constraints would define other games. If the adversary could instead observe the selected plan, the value for this histogram would be zero on every feasible panel. In fact it can avoid a fixed plan precisely when $\max_j b_j\le N/2$. This is the matching condition on the complement of that plan. A single label needs $b_j$ slots among $N-b_j$. Two or more distinct labels together can use all slots.

Here and below we use two standard flow facts. Fractional rows of sum one, column sums $b_j$ and zeros on forbidden edges can be realized by a lottery on feasible plans. For rational entries clear denominators by $K$. The support admits an integral assignment because the scaled row fractions divided by $K$ already provide a feasible flow. Remove one copy of each chosen edge and repeat for $K-1$. Real-valued feasibility follows from the integral vertices of a transportation polytope. Second, for a set $B$ of labels write $N(B)=\{i:S_i\cap B\ne\varnothing\}$ and $b(B)=\sum_{j\in B}b_j$. Feasibility is equivalent to $|N(B)|\ge b(B)$ for every $B$. Both facts follow from integral max flow and the cut criterion.

## A lower bound from one pattern and a test for equality

**Proposition B1.** Fix any label $j_*$ of quota $m>0$ in a feasible panel. Let $A$ be its offering cases. For every set $B$ excluding $j_*$ define
$$
 T_B=A^c\cup N(B),\quad t_B=|T_B|,\quad d_B=|N(B)|-b(B).
$$
Include the extra option $T$ equal to all cases with $(t,d)=(N,m)$. The value of the game counting **only** matches on $j_*$ is
$$
 V_*=\max_{0\le z\le1}\ \min_{(t,d)}\{d+(m-t)z\}. \tag{B1}
$$
For a uniform lottery on $K$ plans, permitting repetitions, restrict $z$ to multiples of $1/K$ in this expression.

*Proof.* Let $x_i$ be the probability of using $j_*$ at case $i$. The minimum focal agreement is the sum of the $m$ smallest $x_i$. This equals
$$
 \max_{0\le z\le1}\left\{\sum_i\min(x_i,z)-(N-m)z\right\},
$$
by taking $z$ at the $m$-th smallest entry. With $z$ fixed, maximize the total counted mass, reserving $w_i\le z$ of focal mass on each $i\in A$.

Send every nonfocal quota to the cases offering that label, and one additional supply of size $W\le m$ to the focal cases with edge capacities $z$. Each case takes at most one. By the cut inequalities the largest $W$ is
$$
 \min\big\{m,\min_B[d_B+z|A\setminus N(B)|]\big\}.
$$
Indeed a cut involving the additional supply and labels $B$ has available capacity $|N(B)|+z|A\setminus N(B)|$. Cuts without it are already satisfied. Conversely any plan mixture permits such a reservation with $w_i=\min(x_i,z)$.

A maximizing reservation extends to a full assignment. Subtract $w_i$ from each row capacity and $W$ from the focal quota. For nonfocal sets the first flow proves feasibility. For sets containing $j_*$, all reservations lie in their neighborhood so both sides of the original inequality decrease by $W$. Filling the residual quotas now proves (B1). If $Kz$ is integral, both flows can be chosen in multiples of $1/K$, and the decomposition above yields the uniform lottery. In reverse, a uniform lottery has probabilities in the same grid, so its $m$-th order statistic is also on that grid. $\square$

**Upper certificate.** Pick two options with sizes $a\le m\le b$, $a<b$, costs $c,d$ and corresponding sets $T_a,T_b$. Put $w=(b-m)/(b-a)$. Give the human focal label probabilities
$$
 y_i=w{\bf1}\{i\in T_a\}+(1-w){\bf1}\{i\in T_b\}.
$$
They sum to $m$. Try to assign all remaining human labels with row capacities $1-y_i$, allowing only labels **outside** $S_i$. If this flow exists, every plan has expected matches at most $wc+(1-w)d$. Indeed at most $d_B$ focal predictions can be in $T_B$, as the $b(B)$ labels drain that much capacity from $N(B)$. The other human assignments cannot match. Decompose the fractional human table into pure assignments to bound the game's minimum.

If the two displayed lines in (B1) meet on the lower envelope at $z=(d-c)/(b-a)$, the bound equals $V_*$. A direct assignment avoiding every offer gives a separate zero certificate. These are sufficient tests. With all patterns available everywhere and several positive quotas, agreement on the other labels can also matter. The certificates here need no universal assertion about one label.

## Comparing all 255 panels

The [May archive](https://huggingface.co/datasets/judgmentbench/JudgmentBench/tree/945ff52f4c63c17006dc30ec35fefbddf3ccf58d) contains GPT-5.4 and GPT-5.4-mini. November retains their files and adds six other judges. The [panel table](evidence/jb_panel_game.json) numbers judges by bits in this order, least significant first.

1. Claude Opus 4.8
2. Claude Sonnet 5
3. Gemini 3.1 Pro
4. Gemini 3.6 Flash
5. GLM 5.2
6. GPT-5.4
7. GPT-5.4-mini
8. Qwen 3.7 Max

We screen all nonempty subsets after seeing the panel, with no claim of prospective selection. Of 255, **97 are infeasible**, including each single judge. Of the 158 remaining, only mask 96, the original pair, gives zero. For all 157 positive panels, (B1) with $j_*=3$ and the complementary flow give matching lower and upper bounds.

| Judges | Feasible panels | Best mask | Best guaranteed complete matches out of 510 |
|:--:|--:|--:|--:|
| 2 | 7 | 48 | $1399/87$ |
| 3 | 22 | 112 | $1794/41$ |
| 4 | 44 | 105 | $3157/54$ |
| 5 | 49 | 233 | $5808/91$ |
| 6 | 27 | 249 | $6154/93$ |
| 7 | 8 | 251 | $31464/469$ |
| 8 | 1 | 255 | $10602/157$ |

Each maximizing panel in the table is unique. For example, mask 112 includes GLM 5.2 and both GPT judges. Its best four-judge successor by size, mask 105, omits GLM 5.2. Adding one judge to the best triple cannot yield the best quartet.

A stronger release can fail the feasibility test. Requiring the exact histogram **in each task** is feasible on just 16 of 30 tasks even with all eight judges. The sum of matching deficiencies is 41. This counts slots that would need free pattern choices to attain every task histogram, with the freedom to pick the slots. It does not count any particular set of linked human overrides.

### The full panel by hand

Pattern 3 is offered in 498 cases, forced in 27 and optional in 471. The human count is 198. A plan uses 171 optional slots. In (B1) the empty set and the set of all seven other labels give lines $186z$ and $171-285z$. They meet at $z=57/157$. The two finite witnesses below prove sharpness.

- Assign pattern 3 with probability $57/157$ on each optional case, always on the 27 forced cases and never on the other 12. The 198 least probabilities sum to $186(57/157)$. The remaining assignments are feasible.
- Place the human pattern 3 on all 12 unavailable cases and with probability $62/157$ on each optional case, leaving the forced cases with zero. Fill every other pattern on edges outside the offers. Any feasible plan now has expected agreement $171(62/157)$.

The [assignment file](evidence/jb_lotteries.json) realizes each witness by 157 equiprobable entries, allowing repetitions. The two sets have respectively 45 and 42 distinct schedules. See [the equal-weight analysis](UNIFORM.md) for alternatives with 157 distinct schedules on both sides. Characters index the 510 cases sorted by ascending integer offer mask. Every schedule hits all eight quotas exactly. All support and quota tests are repeated on loading the regenerated data.

## How many plans are necessary?

**Proposition B2.** In this full panel, lotteries over at most one, two or three plans have optimal guarantees $0,57/2,62$ respectively. Every unrestricted optimum puts probability $57/157$ on pattern 3 at **every** optional case. A uniform lottery needs at least 157 entries. With unequal probabilities, the minimum support size is ten.

### One, two or three

The upper bounds must control matches on the seven remaining labels too. After any placement of 198 human 3s, we have 312 remaining slots. For any subset $B$ of the other labels, a slot is unusable for every member of $B$ only if the plans collectively predict every member there. An upper bound on these unusable slots is the number of offer sets containing $B$. For singletons $j$ we can also bound it by $3b_j$. Subtracting the smaller applicable bound and $b(B)$ from 312 gives minimum slacks of 56, 70, 104, 86, 52, 25 and 0 as $|B|$ ranges from 1 to 7. These [enumerated cut checks](judgment/blocks.py) prove that all seven remaining labels can avoid all the plans at once. We may put 12 human 3s where unavailable and the other 186 on the optional cases.

A single plan leaves 300 optional cases untouched. For two plans let $d$ count the optional 3s in common. Then $129+d$ optional cases are untouched. For $d\ge57$ the guarantee is zero. Otherwise fill the $57-d$ remaining places using the less probable plan's exclusive 3s, of which it has $171-d$. The expected score is at most $(57-d)/2$. Two equally weighted plans with disjoint optional 3s attain $57/2$.

For three plans let $e$ count untouched optional cases. The excess of 3 placements above unique coverage is $513-(471-e)=42+e$. For each plan at most that many of its 171 placements can be shared. If $e\le67$, each plan has at least 62 exclusive placements. Put 62 human 3s on each of those three disjoint sets. If $67<e<186$, take the untouched cases and draw $186-e$ uniformly from the rest. Each plan gets an average of $171(186-e)/(471-e)\le62$ matches, so some placement holds the weighted average to at most 62. For $e\ge186$ the score can be zero. Three equally weighted plans covering all optional cases attain the bound of 62. The [witnesses](evidence/jb_lotteries.json) include these two- and three-plan constructions.

### Every optimal lottery has the same focal marginals

In the upper certificate for the full panel, every nonempty proper subset of the remaining seven labels has slack at least $3987/157$ in the flow using only unoffered labels. Every optional case lacks at least one of those seven labels, so their full-set capacity is unchanged by moving a sufficiently small amount of human 3 mass from any optional case to any other. The proper cuts remain feasible. If some optional prediction probabilities differed, moving human mass from a higher to a lower probability would give a strictly smaller upper bound for this lottery. This contradicts optimality. Thus all 471 probabilities equal $171/471=57/157$. Conversely such probabilities guarantee the value by the 198 smallest entries argument. Since 57 and 157 are coprime, a uniform lottery must have size divisible by 157.

### Unequal weights and the obstruction at nine

Form the $471\times k$ binary incidence matrix of optional 3s in any optimal lottery with $k$ plans of positive mass. Each column sums to 171. Its column space contains the all-ones vector. Choose $r$ independent columns spanning that space and select $r$ rows giving a nonsingular minor $B$. The unique $t$ satisfying $Bt=\mathbf1$ also yields the all-ones vector on all 471 rows of those columns. Summing gives $\mathbf1^\top t=157/57$. By Cramer's rule, $57$ divides $|\det B|$. Writing $J$ for the all-ones matrix, the determinant lemma and Hadamard's inequality give
$$
 |\det(J-2B)|=2^r |\det B|\,|1-157/114|
 =43\cdot 2^{r-1}|\det B|/57\ \le\ r^{r/2}.
$$
This rules out $r=1,\ldots,8$, and for $r=9$ gives $|\det B|=57$.

If $k\le9$, we must have $k=r=9$. Now $B\lambda=(57/157)\mathbf1$ for the weights $\lambda$, so each weight is a positive integer multiple of $1/157$. Every column occurs in some row, hence its numerator is at most 57. Sort these nine numerators. They sum to 157. For any such partition, list the subsets whose sum is 57. Only their incidence vectors can occur as rows. Since $\det B$ is odd, these vectors must span all nine dimensions over the two-element field.

The following finite calculation finishes the lower bound. Two implementations enumerate every partition in opposite orders. The first uses counting by partial sums and binary elimination. The second uses packed polynomial coefficients and a meet-in-the-middle construction of allowed rows. For a direct slow check, recursively choose nondecreasing integers in $[1,57]$ with the remaining mass and slot count, scan all 512 subsets of each partition and row-reduce the compatible subsets modulo two.

| Partitions | At least nine compatible rows | Rank 5 | Rank 6 | Rank 7 | Rank 8 | Rank 9 |
|--:|--:|--:|--:|--:|--:|--:|
| 35,553,743 | 2,487,882 | 589,093 | 1,218,691 | 623,614 | 56,484 | 0 |

These are counts of candidate weights. None passes the necessary rank test. The ten plans under key 10 of the assignment file, taken with weights
$$
 (1,1,1,6,11,17,23,26,31,40)/157,
$$
have the required focal probabilities and satisfy all other quotas in every column. This proves the upper bound and completes the computer-assisted result. $\square$

### Restoring the actual links

The public aggregates suffice for every game calculation. We also rescored the frozen menus on the linked source. Within an offer mask, order ties by task and participant labels. This is a deterministic convention, with no attempt to tune agreement. The original votes had already been studied. This is a retrospective check. Reordering equal offer sets can change these scores.

| Number of plans | Worst expected complete matches | Linked complete matches | Linked individual votes out of 1,530 |
|--:|--:|--:|--:|
| 1 | 0 | 129 | 898 |
| 2 | 28.5 | 123.5 | 881 |
| 3 | 62 | $367/3$ | $2686/3$ |
| 10 | $10602/157$ | $18727/157$ | $139218/157$ |
| 157 | $10602/157$ | $18605/157$ | $139124/157$ |

In particular, the exhibited fixed plan does better on these observed links than either optimal lottery. The guarantee protects against unknown pairing. A deployment study should consider how much information really is lost and test against held-out answers, human panels and linkage information.

## Scope and checks

The base ingredients are classical. See the [matching notes](https://math.mit.edu/~goemans/18433S15/matching-notes.pdf) and [Ford and Fulkerson](https://doi.org/10.4153/CJM-1956-045-5). [Balsubramani and Freund](https://proceedings.mlr.press/v40/Balsubramani15.pdf) study worst-case prediction with unlabeled examples and constraints on classifier performance. Here a known multiclass frequency table is coupled to restricted offers and **each draw** has hard quotas. [Steindl et al.](https://arxiv.org/abs/2609.01073) study distribution alignment and [Zhu et al.](https://arxiv.org/abs/2608.19802) address stopping and routing. We have all votes already. Our specific claims concern the one-label reduction, its upper certificate, and the support requirement for this panel. We make no priority claim over the literature on discrete distributions, balanced sampling or games.

Run these commands from the study directory. The first two use the Python standard library and are included in the main replay. The third is a separate numerical linear program using SciPy, tested with 1.17. The last two are an independent enumeration with a C++17 compiler. Both enumerations must print the [same counts](evidence/jb_nine.txt). The linear program found the same 97 infeasible panels and reproduced all 158 feasible values to within $10^{-10}$.

~~~sh
python -B judgment/blocks.py
python -B judgment/nine.py
python -B judgment/block_retest.py
g++ -std=c++17 -O3 judgment/nine.cpp -o nine-check
./nine-check
~~~

For the linked check, use the [source procedure](JUDGMENT.md) to reproduce [aggregate agreement](evidence/jb_linked_check.json). The source converter checks it against the recorded ballots. No participant keys or generated answers are required in the offline package.
