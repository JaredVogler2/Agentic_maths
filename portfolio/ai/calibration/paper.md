# Identical leaderboards, different votes

## Abstract

Can a panel of language-model judges reproduce every human score and still disagree on thousands of comparisons? Using two collections of Arena judgments released in 2026, we select one recorded automated vote per battle, treating weak preferences as ties. On 18,158 shared battles two judges suffice to match all 55 human point totals. On 18,927 shared battles three are necessary. One such trio permits every integer from 8,300 to 13,736 disagreements at an exact match. Keeping every human point total preserves the entire Bradley–Terry likelihood. On the first panel even two selections that agree on all pair histograms and match each candidate’s human counts of wins, ties and losses can differ by 10,636 disagreements. We then restrict selection to a single randomized, reversal-symmetric rule based on the seven shared judges’ votes. The smallest possible worst relative distance between expected and human point totals across both panels is 0.589917% after rounding. The Arena votes concern earlier answers. On a separate 2026 release with 1,530 comparisons of Claude Opus 4.6 outputs, automated selections match both human recovery means and all pooled pair counts while preserving up to 24 of 30 task likelihoods. At 24 the exact disagreement counts are 300 to 918 in steps of two. Reproducing every task likelihood as well requires 17 direct human votes outside the panel. When only the histogram of complete human vote triples is known, matching it in every draw with one judge per case allows a different guarantee. In the November panel ten weighted plans attain the sharp guarantee of about 67.53 complete matches out of 510. Six attain over 99.7% of it. Ten equally likely plans guarantee at most 58.4. These studies use archived votes and allow retrospective analysis. A prospective predictor requires separate evaluation.

## What a leaderboard can certify

Consider three battles, one per pair among three candidates. Humans prefer the first over the second, the second over the third and the third over the first. A judge reversing every choice still awards each candidate exactly one win. Any Bradley–Terry fit using those three equally weighted battles is unchanged. A cyclic toy example leaves a practical question unanswered. Can the same effect occur under the severe restriction that one must choose, on each battle, a verdict recorded by a small group of judges and scored under the same convention throughout?

We first test this on two finite collections of public annotations from Kargi and Salinas [1]. An automated panel may be used in several ways. One could weight its members once, choose weights afresh for every pair of competing models, or choose a single verdict separately for every prompt. Each successive decision uses finer information. The following discrepancies measure the best attainable match at different levels. One point is the full credit in one battle. Distance is half the sum of absolute differences between model point totals.

| Choice allowed | Arena 100K | Arena 140K |
|:--|--:|--:|
| Best one judge | 644 | 1,172.5 |
| Best fixed convex blend | 644 | 1,055.2254 |
| Best blend per candidate pair | 53 | 332.5 |
| One recoded judge vote per battle | 0 | 0 |
| Fewest judges needed in that last row | 2 | 3 |

Here weak automated preferences count as ties. The last row is a number of judges. All distances above it are in points. The third row permits fractional votes. The fourth row imposes discrete votes yet uses finer control. Comparing these rows isolates the importance of choosing at the individual battle level. A fractional version of the fourth row also gives zero.

The striking result concerns the range of individual disagreement **conditional on an identical fitted leaderboard**. The selected pair is Llama-3.3-70B and Qwen3.5-27B. The selected trio adds DeepSeek-V3.2. Each is a minimum-size group on its own panel under that rule. A disagreement includes a tie against a decisive label. Extremes over one specified group need not be the extremes over other groups of that size.

![Minimum and maximum disagreement among selectors matching every human point total. The dotted segments span attainable intervals. Every integer count between the endpoints is feasible.](figures/discord.pdf)

We do not train a selector. The feasibility calculations may use the human totals and, when optimizing disagreement, the actual human labels. They give limits on what can be inferred from an exact match. For example, even a perfect match in the selected trio implies at least 43.85% disagreement on the individual ballots. The useful operational test is to report both the aggregate fit and the attainable ballot-level agreement.

## Evidence and estimand

The primary data are the October 2026 Soft-Elo annotation release [1,2]. The two panel names refer to their source corpora. We take the intersection of eligible battle IDs across all released judges within each corpus. This produces 18,158 battles with eight judges and 18,927 battles with seven. Each battle has one human preference in the release. We recovered both intersections from the per-judge flags and independently checked them against the released ID lists. Joining after reversing the orientation where needed gives the same candidate identities, source ID and human label in every matched record. There are 1,198 and 1,201 distinct unordered candidate pairs.

These are annotations made available in 2026 on earlier Arena candidate responses. The 100K data include models from 2024. The 140K data include models from 2025. The judges include newer releases such as Gemma 4 and Qwen3.5. The panels provide two tests of the method across different graphs and judge sets, with overlap in judges. They are unsuitable for a current ranking of deployed systems. Human labels record choices and can themselves be noisy. We condition on the released judgments. Neither a population sample nor random assignment of judges is assumed.

We use one unit per battle. A win, tie and loss give the first model $1,1/2,0$ points. The second model gets the complement. Opposite to our point notation, a raw preference of zero means an A win in the source. We map weak automated preferences of $0.25$ and $0.75$ to ties for the primary analysis, following the release loader's documented rule. We separately retain those fractional marks and separately round them toward the preferred side. The source paper uses a narrower tie band in its agreement analysis [1, Appendix A.9]. None of these analyses estimates its temperature-calibrated method.

### Likelihood equivalence

Write $N_{uv}$ for the number of battles on an unordered pair, $x_i$ for the point total of model $i$ and $\theta_i$ for its log strength. Counting a tie as two half wins, the Bradley–Terry log likelihood [11] up to constants independent of the parameters is
$$
\ell(\theta;x)=\theta^\top x-
 \sum_{u<v}N_{uv}\log(e^{\theta_u}+e^{\theta_v}).
\tag{1}
$$
This follows by collecting coefficients of each log strength. For a fixed schedule of battles, two vectors give the same function exactly when their point totals coincide. The statement also holds on the centered parameter space because the sums of the two vectors coincide. Adding a common penalty preserves equality. At finite interior optima the converse for equal fitted strengths follows from the score equations.

A connected comparison graph gives strict concavity on centered strengths by the weighted graph Laplacian Hessian. A strongly connected directed graph of positive wins ensures existence. Indeed, across any proper cut some win goes from the lower-strength side to the higher-strength side. Along any diverging sequence of centered strengths there is an adjacent gap in their sorted order diverging along a subsequence. A win against that gap forces the log likelihood downward without bound. Both human graphs pass this connectivity test, including ties in both directions. Some individual automated judges in the 140K panel have a separated candidate. We compute their finite point discrepancies directly. Equality to the human totals guarantees the same finite fit as for the human data.

Equal ordering alone is a weaker claim. The identity (1) also explains the scope. Reweighting battles after observing the selector, adding context features, refitting different subsets or estimating an explicit tie parameter may distinguish outcomes with identical point vectors.

## A cut test for score compatibility

Suppose for now that the credit assigned to the first model on each battle lies in an interval. For a human completion a covered cell can be fixed at a point and an uncovered one can range over $[0,1]$. A fixed judge also gives point intervals. A convex blend chosen separately for each unordered pair gives the interval between the smallest and largest **aggregate** judge points on the first endpoint of that pair. Choosing independently per battle instead gives the sum of individual minima and the sum of individual maxima. Both reductions are exact because the attainable fractional intervals have no holes.

Let $\mathcal J$ and $\mathcal H$ denote the two resulting sets of attainable point vectors. For $S$ a subset of models write $x(S)=\sum_{i\in S}x_i$. Define
$$
g(S)=\min_{j\in\mathcal J} j(S)-\max_{h\in\mathcal H} h(S).
$$
For totals on the same schedule, internal battles cancel. One only has to inspect edges with one endpoint in $S$.

**Proposition 1.** The smallest half-$\ell_1$ distance between the two sets is $\max_S g(S)$, with the empty set admitted. A single maximum flow finds both a minimizing pair and a maximizing set.

**Proof.** Fix any feasible base allocation on both sides with difference $d=j^0-h^0$. An allowed change that decreases the difference at $u$ and increases it at $v$ is a directed transfer from $u$ to $v$. For instance, increasing human points for $u$ on a battle against $v$ transfers this discrepancy to $v$. Add arcs in both directions with the available amounts as capacities. Opposite flows on the same variable can be canceled, preserving feasibility. Combining parallel arcs is harmless because each change can be split across their capacities. Then
$$
g(S)=d(S)-c(S,\bar S).
\tag{2}
$$
Join a source to each vertex of positive $d_i$ with capacity $d_i$ and each negative vertex to a sink with capacity $-d_i$. Let $P=\sum_i(d_i)^+$. The cut with model set $S$ on the source side costs $P-g(S)$. A maximum flow of value $v$ removes $v$ units of positive discrepancy using feasible changes. It leaves $P-v$ units, equal to half the absolute mass since the total is zero. Any feasible difference has positive mass at least $g(S)$ for every $S$. The max-flow min-cut theorem proves the formula. $\square$

A **single fixed blend** across battles couples the changes across pairs. Let $g_j(S)$ denote (2) for pure judge $j$ with the same human intervals. With weights $\lambda$ in the probability simplex the problem becomes
$$
\min_\lambda\max_{S}\sum_j\lambda_j g_j(S).
\tag{3}
$$
A weight vector and one flow prove an upper bound. For any probability distribution $\pi$ on cuts, $\min_j\sum_S\pi_S g_j(S)$ is a lower bound. This follows by averaging the cut inequalities and minimizing a linear function on the simplex. The search alternates a restricted linear program with separating cuts from Proposition 1. The supplied rational witnesses have coincident bounds. They avoid enumerating $2^{55}$ candidate sets and do not require accepting a numerical optimization status as proof.

### How much can changing the selection rule matter?

If $k$ judges allow exact reproduction by a choice on each battle, a fixed uniform mixture always has distance at most $N(1-1/k)$ for $N$ battles. Each battle in the uniform mixture contains the selected vote with weight at least $1/k$. Apply the triangle inequality to the sum of its differences from the selected votes. The same bound holds for a fractional selection by convexity.

This bound is sharp even when a pair-specific mixture is allowed. Use a single model pair with $k$ battles. The human always votes for the same winner. Judge $j$ agrees only on battle $j$. Any fixed or pair-specific mix gives exactly one point to that winner. The per-battle choice gives $k$. The example concerns points and does not need a finite unpenalized fit.

Selecting the smallest set of available judges is computationally different. In the general decision problem, an instance of Set Cover [3] has one model per element plus a common opponent. For each element create one battle against that opponent, with the human point going to the element. Each set is a judge voting for precisely the elements it contains. Exact point matching requires an available supporting judge on every element, which is exactly a cover. The construction preserves cardinality, uses strict votes and has a star comparison graph. The problem is in NP because a chosen panel and vote assignment can be checked directly. Our small public panels admit finite subset checks.

### Exact static mixtures and a tolerance calculation

On 100K the optimal fixed mixture concentrates on Qwen3-32B. A set of 29 models certifies 644 points for every fixed blend. On 140K an optimal blend puts $118/173$ on Llama-3.3-70B and $55/173$ on Qwen3.5-27B. A mixture of two cuts of sizes 32 and 33 with weights $14/173$ and $159/173$ certifies $182554/173$ points. The gaps are 3.55% and 5.58% of all points.

To examine sensitivity without favoring particular model pairs, retain the fraction $q$ of each observed human point allocation. Allocate the remaining $1-q$ freely within that battle. This is a uniform **fractional contamination model**. Sampling a fraction of whole ballots would yield different constraints. For any cut the gap now has the form
$$
g_j(S;q)=g_j(S;1)-(1-q)A(S),
$$
where $A(S)$ is the total human credit given to the outside endpoint on crossing battles. All judges have the same nonnegative slope. The table gives the best fixed-blend distances on this path.

| Retained fraction | 100K | 140K |
|--:|--:|--:|
| 0.50 | 0 | 0 |
| 0.75 | 8.500 | 198.337 |
| 0.90 | 253.250 | 689.395 |
| 1.00 | 644.000 | 1,055.225 |

For exact matching the largest feasible fractions are $6538/9165$ and $2558/4163$, approximately 71.34% and 61.45%. Permitting error up to 1% of all points raises these to 87.81% and 74.72%. The 1% threshold is an illustrative tolerance. At each boundary a blend and a flow attain the allowed discrepancy. An averaging measure on cuts has the same lower bound there and a strictly positive mean slope. It rules out every larger $q$. Smaller $q$ enlarge the feasible set. This proves the bounds for a continuum of perturbations.

We varied the weak-vote rule. Keeping raw quarter points gave best fixed distances 692.25 and 1,055.24 points. Turning the weak votes into wins yielded 741 and 1,055.25. In both cases the pair-specific distance stayed positive and individual fractional selection attained zero. As a separate screen we repeatedly removed candidates with fewer than 100 comparisons in the retained graph. This removes no candidates on 100K and one candidate with one battle on 140K. Under the primary rule the latter fixed distance becomes $182495/173$ and the pair-specific distance remains 332.5. The exact matching boundary for the fixed blend on 140K rises to about 63.29%. Thus an individual threshold can depend on a sparsely compared model even where the absolute discrepancy is stable.

## Discrete vote choices and exact disagreement

For this section use the primary rule. Measure credit in half points, so a verdict is $0,1$ or $2$ for the first endpoint. For a fixed panel, let $Y_b$ be the set of available verdicts on battle $b$, and let $h_b$ be the human verdict. The raw identity of the judge chosen has no additional constraint. Let $H_e=\sum_{b\in e}h_b$ for unordered candidate pair $e=(u,v)$ in lexicographic orientation. For each pair and attainable half-point sum $r$, compute the smallest and largest numbers of disagreements $L_e(r)$ and $U_e(r)$.

Both functions follow from a finite recursion. Start at total zero with cost zero. For each new battle, each current total $t$ and every $y\in Y_b$, update the entry for $t+y$ by adding $\mathbf 1\{y\ne h_b\}$ to the previous value and taking the minimum or maximum over all predecessors. Keep all attainable sums. Induction on the number of battles proves exactness. This takes $O(\sum_e N_e^2)$ elementary operations with rolling storage linear in the largest pair count, aside from the saved tables.

An assignment preserving the scores is exactly a choice of one attainable $r_e$ per pair with
$$
\sum_{e=(u,v)}(r_e-H_e)(\mathbf e_u-\mathbf e_v)=0,
\tag{4}
$$
where $\mathbf e_u$ is a coordinate vector. Necessity follows from the individual point changes. For sufficiency, every chosen entry has a realizing sequence of actual judgments. Concatenate these sequences across disjoint pairs. Each minimum or maximum for fixed sums is simultaneously attainable. This also gives a direct reconstruction procedure by storing one predecessor per entry.

For feasibility alone, each pair's attainable set is an interval of integers or an interval in steps of two. A single battle has this property. Adding an interval containing two consecutive integers fills the holes in any sum of double steps. The code independently checks the result by bit-set convolution.

### Proving minimum panel sizes

For 100K all eight single judges have positive distance. We exhibit a balanced assignment from the selected pair by giving 1,198 pair totals. For 140K we test all 21 pairs of judges by allowing **fractional** choices on every battle. Even this relaxation has distance at least 104 points. Thus no pair of judges can work. The selected trio has a witness with 1,201 attainable totals satisfying (4). The exact witnesses are in the selection files in the archive. Individual adjudications can be recovered using the recursion above.

**Sensitivity of the minimum size.** The selected Qwen3.5 and Llama judges on 100K have 3,233 and 25 weak votes respectively. The two-judge answer changes if these votes are preserved or rounded to wins. For this check only, rescale (4) to quarter points. For a fixed set of candidates $S$, sum over crossing battles the lesser of the two automated credits to the member of $S$, less the human credit to that member. This lower bounds the excess in $S$ under any selector using that judge pair. Minimize this bound over all judge pairs. The following minima are in ordinary points.

| Panel | Pairs ruled out | Keep quarter votes | Round toward a win |
|:--|--:|--:|--:|
| 100K | 28 | 14.5 | 41.5 |
| 140K | 21 | 104.5 | 105 |

In lexicographically sorted zero-based candidate indices, $S$ excludes exactly $7,24,43,44,51$ on 100K and $3,4,5,6,34,37,38,51$ on 140K. Positive values suffice for impossibility. Add Qwen3-32B to the 100K pair and keep the same trio on 140K. Both trios can meet every score under both rules. The four archived witnesses are integer vectors of pair sums. For each pair, multiply the polynomials $\sum_{y\in Y_b}z^y$ over its battles, using quarter points. A positive coefficient at the proposed sum verifies attainability even with gaps in the support. The offline check tracks just the nonzero coefficients and verifies (4). Thus all four minima are three. All following disagreement counts use the original tie convention.

### A certificate for the endpoints

For a minimum take $C_e=L_e$. For a maximum take $C_e=-U_e$ and minimize. Pick any integer vector $p$ of model prices. Define the reduced cost and bound
$$
R_e(r)=2C_e(r)-(p_u-p_v)(r-H_e),\qquad
B=\sum_e\min_r R_e(r).
\tag{5}
$$
Every feasible sum of costs is at least $\lceil B/2\rceil$, since the price terms cancel by (4). A vector of attainable totals gives an upper bound. This makes an independently checkable certificate whenever the bounds coincide.

There are two useful refinements. Write $Z_e$ for the set minimizing $R_e$. Draw an undirected edge whenever $Z_e$ contains both an even and an odd sum. Choose any minimizer at every pair, and add the resulting signed discrepancies in (4) over each component of this graph. The parity of this sum is independent of the chosen minimizers. Internal discrepancies cancel, and crossing edges have fixed parity at the minimum. If $o$ components are odd, balancing all components requires at least $o/2$ crossing pairs to use a nonminimizer. Each such pair costs at least one extra unit in (5). The bound improves to $\lceil(B+o/2)/2\rceil$.

Another elementary refinement tests whether the minimizers alone could balance every vertex. At a vertex, sign all incident sets $Z_e-H_e$ according to orientation. Delete a value if its negative lies outside the interval from the sum of the other current minima to the sum of their maxima. Apply each deletion to that pair at both endpoints. Repeating to exhaustion is sound because a feasible assignment would supply a witness for each retained value it uses. If any set becomes empty or any vertex cannot reach zero, at least one pair must pay an extra unit. This alternative gives $\lceil(B+1)/2\rceil$. Use the stronger of the two corrections. A contradiction is sufficient. Surviving this filter by itself proves nothing about feasibility.

| Panel | Available judges | Min. errors | Max. errors | $B$ for min. | $B$ for negated max. |
|:--|:--|--:|--:|--:|--:|
| 100K | Selected pair | 7,732 | 12,131 | 15,463 | $-24,262$ |
| 100K | All eight | 3,694 | 15,859 | 7,387 | $-31,718$ |
| 140K | Selected trio | 8,300 | 13,736 | 16,598 | $-27,472$ |
| 140K | All seven | 5,905 | 15,832 | 11,809 | $-31,664$ |

The third row is instructive. Equation (5) alone allows 8,299 errors. The interval deletion test makes this impossible, raising the lower bound to 8,300. For every row and both endpoints the supplied totals satisfy (4) and attain the stated bound. This verifies each optimum without trusting a mixed-integer solver. The parity refinement detects two odd components at each of the other three minima, where ordinary rounding already suffices.

For a short direct proof of the extra error, take candidate indices 4, 6 and 38 on 140K with the selected trio's lower-bound prices. If every pair paid its minimum reduced cost, the signed differences $r-H_e$ for pairs $(4,6),(4,38),(6,38)$ would satisfy
$$
x\in\{-1,1,3\},\quad y\in\{-8,-7,-6,-5,-4,-3\},\quad z\in\{-2,0,2\}.
$$
The sums of the maximum possible signed differences from **other** incident edges at the three vertices are respectively $6,4,-10$. At vertex 38, $-y-z\ge10$ forces $y=-8,z=-2$. At vertex 4, $x+y+6\ge0$ requires $x\ge2$. At vertex 6, $-x+z+4\ge0$ requires $x\le2$. The missing value 2 is a contradiction. The code checks the three sets and the three outside bounds directly from (5).

The discrepancy is larger than a count of cases where the panel lacks any matching answer. With all eight judges, 3,083 human labels are unavailable on 100K. With all seven, 4,535 are unavailable on 140K. The selected pair and trio lack 6,462 and 6,173 respectively. Preserving every score therefore forces at least 1,270 additional disagreements in the selected pair and 2,127 in the selected trio. A reader interpreting an identical ranking as high case-by-case agreement would miss both sources of error.

### Does every intermediate disagreement count occur?

Yes, for all four cases in the table. Fix just one of the supplied vectors $(r_e)$ attaining an endpoint. Keeping that entire vector fixed, choose independently on each pair between assignments attaining $L_e(r_e)$ and $U_e(r_e)$. Every choice preserves each **pair's** aggregate judge credit as well as all human model totals. The judge totals for a pair need not equal that pair's human totals.

Write the positive differences $U_e(r_e)-L_e(r_e)$ in increasing order $a_1,\ldots,a_j$. For each of the eight vectors the check verifies $a_i\le1+\sum_{k<i}a_k$ at every position. Thus their subset sums fill the integers from zero to their sum. Indeed adding $a_i$ to the previous interval produces a second interval with no intervening integer. Starting from $\sum_e L_e(r_e)$ gives these inclusive ranges.

| Panel | Judges | Fixed minimum witness | Fixed maximum witness |
|:--|:--|--:|--:|
| 100K | Selected pair | 7,732–11,221 | 8,571–12,131 |
| 100K | All eight | 3,694–14,806 | 5,551–15,859 |
| 140K | Selected trio | 8,300–12,842 | 9,113–13,736 |
| 140K | All seven | 5,905–14,633 | 7,187–15,832 |

The intervals in each row overlap. Thus there are no holes between the proved extremes. On 100K the first all-judge witness alone permits disagreement to move from 20.34% to 81.54% with every pair total unchanged. The conclusion is specific to the checked witnesses. Ties, wins and losses within a pair can have different frequencies even though points are the same.

## What if the leaderboard models ties explicitly?

An audit could put each candidate's wins, ties and losses beside its fitted strength, then also inspect the three counts on each unordered pair. Can two selectors have identical entries on every such pair yet sharply different rates of disagreement with humans?

We use all available judges on each panel and continue to treat weak preferences as ties. Require both selectors to match every human point total $x_i$ and the total number $T$ of tied battles. This also matches the full likelihood of Davidson’s tie model [12]. With positive tie weight $\nu$, the log likelihood on the fixed schedule is
$$
\theta^\top x + T\log\nu -
\sum_{i<j}N_{ij}\log\!\left(e^{\theta_i}+e^{\theta_j}+\nu e^{(\theta_i+\theta_j)/2}\right).
$$
Indeed a tie contributes half of each log strength plus $\log\nu$ to the numerator on the log scale.

Among these selectors first minimize $\Delta=\sum_i|t_i-t_i^H|$, where $t_i$ counts the candidate's tied battles and $H$ denotes human judgments. Then take two minimizers that report the **same win, tie and loss counts as each other on each candidate pair**. Maximize the difference between their numbers of individual disagreements. The common pair histograms can differ from the human pair histograms.

| Panel | Human ties $T$ | Minimum $\Delta$ | Disagreements with one fixed set of pair histograms | Maximum width |
|:--|--:|--:|--:|--:|
| 100K | 7,100 | 0 | 4,476–15,112 | 10,636 |
| 140K | 5,165 | 60 | 6,920–14,111 | 7,191 |

On 100K every candidate's win, tie and loss totals match the human counts. Holding even the pair histograms fixed permits disagreement to range from **24.65% to 83.23%**. On 140K, o3-2025-04-16 loses 195 human battles and at most 180 under any selector. With fixed points, 15 fewer losses require at least 30 more ties. Since $T$ is unchanged, other candidates must absorb a net reduction of at least 30 ties. This proves $\Delta\ge60$. Equality requires exactly 30 extra ties for that candidate and no increase for any other one. The supplied histograms attain both minima.

**Proof of maximum width.** On pair $e=(i,j)$ write $y=(l,t,w)$ for the first candidate's losses, ties and wins. For every attainable $y$ keep the smallest and largest disagreement counts. The recursion starts with the empty histogram and extends each state by one available verdict, adding its indicator of disagreement. Write $g_e(y)$ for the difference of the extrema. Conditional on one histogram per pair, the maximum total difference is $\sum_e g_e(y_e)$ by independent choice across pairs. The displayed intervals include every integer, by applying the subset-sum check above to these widths.

Assign prices $p_i$ to doubled points, $q_i$ to candidate tie counts and $r$ to total ties. Write $b_i=t_i^H$ except for the extra 30 ties on 140K. Require $q_i\ge0$ only on candidates with the inequality $t_i\le b_i$ in place of equality. The value of a histogram is
$$
c_e(y)=p_i(2w+t)+p_j(2l+t)+(q_i+q_j+r)t .
$$
For any common histograms achieving the minimum $\Delta$, their combined width is at most
$$
\sum_i(2p_i x_i+q_i b_i)+rT+
\sum_e\max_y\{g_e(y)-c_e(y)\}.
$$
Subtract the prices inside each pair's optimization and use the constraints to bound the combined value of the selected histograms. The archived histogram certificate uses prices in quarters and attains both bounds exactly. The checker verifies the aggregate calculations offline. With source data it recomputes every local extremum, price maximum and human tie count. The optimal quantity here is the **width** when the two selectors share their pair histograms. Either endpoint alone can depend on which histograms are fixed.

## Can the same rule travel across panels?

The per-battle selector has considerable freedom. Consider a committee that sees only the seven named automated votes shared by both panels. It must treat identical vote patterns alike. Swapping the candidates must reverse the output. The rule sees no candidate names, human labels, prompts, battle identifiers or panel label at decision time. It can use the identities of the judges. We allow any random selection from the recorded verdicts and measure distance between **expected** and human point vectors. This differs from requiring every realized drawing of verdicts to match the scores.

Using weak preferences as ties, seven judges are necessary and sufficient to match the 100K scores in this class. A price certificate excludes each of the 28 six-judge subsets of the eight available, with discrepancies of at least 56.25 points. Any smaller rule could be implemented by ignoring additional judges, so those subsets also fail. The seven common judges suffice. On 140K even the entire panel of seven falls short.

| Constraint on the same seven-judge rule | Smallest 140K distance | Fraction of 140K points |
|:--|--:|--:|
| Optimize on 140K alone | 85.0466 | 0.45% |
| Also match 100K exactly | 194.9341 | 1.03% |

Thus **no rule within three points of the human totals on 100K can meet a 1% tolerance on 140K**, as shown below. This conclusion allows the rule designer to see both collections when choosing a rule. It is a retrospective transfer constraint. It does not rely on which learning algorithm is used. The two collections have different candidate sets and different battle distributions. The result does not distinguish the causes of the discrepancy.

### An exact certificate

Represent a judge's vote by $-1,0,1$ for loss, tie and win from the first candidate's perspective. Reverse any battle for which the first nonzero vote is positive, reversing the human label too. An all-tie pattern forces zero. For each other resulting pattern $v$ use one variable $z_v$ for its expected output. Randomization gives exactly the interval $[\min v,\max v]$, by mixing the two extreme recorded votes. Using the same variable for all occurrences enforces both consistency and reversal symmetry.

For panel $i$ let $M_i$ have one row per candidate and one column per pattern. Each oriented battle adds one at its first candidate and subtracts one at its second in its pattern's column. Form $h_i$ from the human votes by the same signed incidence, including the human contributions on all-tie patterns. Then
$$
d_i=M_i z-h_i,\qquad D_i=\tfrac14\|d_i\|_1.
$$
The factor $1/4$ converts vote margins to points and then to half the absolute discrepancy. For any real candidate prices $p_i$, put $a=\sum_i M_i^\top p_i$. Every admissible rule satisfies
$$
\sum_i p_i^\top d_i\ \ge\
B=\sum_v\min\{a_v\min v,\ a_v\max v\}-\sum_i p_i^\top h_i .
$$
This follows by minimizing one coefficient at a time over its interval. If the 100K discrepancy is zero, its prices are unrestricted. With the other prices in $[-1,1]$, $B/4$ lower bounds the 140K distance. For each table row the supplied rational rule and prices give coincident upper and lower bounds. The unconstrained row uses no 100K prices. The joint calculation spans 966 patterns after orientation.

For the second row the half-range of the 100K prices is below $9/5$. Subtracting the price midrange has no effect because each $d_i$ sums to zero. Consequently every common rule satisfies
$$
D_{140}+\tfrac95 D_{100}\ \ge\ 194.9341 .
$$
At $D_{100}\le3$ this forces $D_{140}>189.27$, one percent of 18,927. A separate minimization gives a sharp minimum of 188.2852 points, rounded, for $D_{100}+D_{140}$ without either panel required to match.

### How much tolerance would suffice on both panels?

Fix the same shared judges and vote convention. Instead of matching one panel perfectly, minimize the larger of $D_{100}/18158$ and $D_{140}/18927$. The sharp common tolerance is **0.589917%**, rounded. At that solution the respective point distances are 107.1172 and 111.6536. Thus a common 0.5% tolerance fails, while a common 0.6% tolerance is feasible. Both thresholds are illustrations selected after the analysis.

To check the result, set $N_i$ to the number of battles on panel $i$. For prices with positive denominator the preceding inequality gives
$$
\max_i D_i/N_i \ \ge\ \frac{B}{4\sum_i N_i\|p_i\|_\infty}.
$$
Indeed each $p_i^\top d_i\le4\|p_i\|_\infty D_i$. The archived prices and shared rule attain equality, with both relative distances equal. The price vector is unrestricted because its magnitude is included in the denominator. This is a sharp feasibility result for the two observed schedules, even for an optimizer given all the human labels. Using the same randomization on future ballots requires a rule for unseen patterns and a fresh validation set.

### What information helps?

If the rule sees only counts of wins, ties and losses, we also identify patterns under permutations of judges. A count pattern invariant under reversal must have output zero. The separate minimum distances for the seven common judges rise to 370.2101 and 460.9136 points. Conversely, if weak votes are visible to the rule before being turned into ties for scoring, the 140K minimum falls to 83.3505 points. Retaining quarter points throughout gives 83.0105 and rounding weak preferences toward wins gives 84.8374. These variations still require reversal symmetry. Letting candidate identities, question content, or presentation order affect the rule changes the problem.

The prices and rules in the certificate can be checked using only the distributed tables. The rule class was developed during exploration. All seven judges and the common eligibility sets were already part of the study. These calculations use the existing battles and do not add new evaluation runs.

## What changes with a 2026 generator?

JudgmentBench [15] compares outputs generated with Claude Opus 4.6 under three prompt profiles, intermediate, good and excellent. The three profiles are treatments of one model. The expanded panel was released in November 2026. It pairs each of the 1,530 human choices from the original comparative arm with eight recorded machine choices. Each of the 30 legal tasks has 11 to 23 complete blocks of three comparisons. Some generated outputs recur. Every calculation here uses a fixed assignment and allows a new choice of judge on each ballot.

Yang et al. [15, Appendix A.3] report two equally task-weighted statistics. One averages Spearman correlation of the fitted Bradley–Terry order with the prompted order. The other averages the fraction of comparisons favoring the higher prompted level. We recover the human values 0.908 and 0.669 at the source precision, as well as all eight automated higher-profile rates in their Table 10. These rates measure recovery of the prompted order. For example, the reported 0.890 for Claude Opus 4.8 coexists with 1,004 matches to the lawyer in 1,530 decisions.

**Machine votes alone can reproduce both exact human means**, every pooled profile-pair count and the entire human likelihood on 24 tasks. No such selection can match 25 task likelihoods. At 24, the exact possibilities are **every even disagreement count from 300 to 918**. Thus agreement on both aggregate metrics coexists with 60% disagreement on the underlying ballots. The two endpoints have explicit assignments. An exhaustive sum calculation rules out more extreme counts, tracking changes to two profile scores, the rational and irrational parts of the rank statistic and two weighted counts of higher-profile votes.

To see the obstruction, let $u,v,w$ be changes in wins at the heads of the cyclically directed profile pairs $I\to G,G\to E,E\to I$ in one task. The score change is $(w-u,u-v,v-w)$ and the higher-profile count changes by $u+v-w$. Matching a task likelihood requires $u=v=w$. In four tasks the three feasible intervals have empty intersection. In a fifth task the common value must lie between $-4$ and $-1$. That task alone has a comparison count divisible by 19. Clearing denominators in the exact mean and reducing modulo 19 rules out all four values. Together the five tasks lose at least 11 points for the intermediate profile, forcing a sixth change to restore pooled totals.

Now allow a direct human vote when every recorded judge disagrees. For each target minimize the number of such overrides before varying the disagreement count. With all 30 task likelihoods fixed, the rank statistic is automatically preserved. The additional mean in the table is the average higher-profile share across tasks.

| Target | Overrides | Disagreements |
|:--|--:|--:|
| Only pooled profile point totals | 0 | 264–1,063 |
| All task likelihoods | 16 | 259–911 |
| All likelihoods and mean rounded to 0.669 | 16 | 261–880 |
| All likelihoods and exact mean | 17 | 267–875 |

Every integer in each interval is attained. At 16 overrides the smallest absolute error of the higher-profile mean is $1/481{,}880{,}599{,}200$. The seventeenth override is an exact-arithmetic effect. The larger distinction is between levels of aggregation. Preserving the score of each actual generated output separately requires 136 overrides. Since all computations can inspect every human ballot, these are restrictions on which recorded labels can be used. They do not establish savings in human review.

The [JudgmentBench supplement](JUDGMENT.md) gives the witnesses, sharp ranges, panel exclusions, source checks and proofs. It also specializes established minimum-cost flow duality to express the exact cost of overrides under a point tolerance for strict ballots as an optimization over nested cuts. With varying task sizes, adding an exact task-average higher-profile rate makes selection NP-complete even with two judges that individually preserve every task likelihood. The construction encodes three-dimensional matching [3] through unit changes on three-profile cycles. Rounding the task contributions instead gives an additive approximation with a bounded sum table. These extensions use strict choices. The Arena and MT-Bench tie conventions remain separate.

### Can a selector match human frequencies without the human links?

Group each evaluator’s three decisions on a task. Keep the histogram of the eight possible human vote patterns, including cycles, and hide all links from those patterns to the 510 cases. Require the selector to use a single judge’s complete triple per case and match the histogram in each plan. The adversary knows the lottery over plans and may rearrange the human patterns before the draw. The [unknown-pairing supplement](BLIND.md) gives a cut formula for one pattern, a sufficient condition for equality in the full game and exact checks on all 255 judge subsets.

The original two-judge panel can achieve the quota but cannot guarantee a single match in expectation. In the November panel one fixed plan still guarantees zero. Two plans guarantee up to 28.5 complete matches and three up to 62. The optimal value is $10602/157$, about 67.53, attained by ten weighted plans. A determinant bound and two independent finite enumerations rule out nine. This calculation assumes no task-level linkage. Requiring the histogram to match in each task separately is infeasible on 14 of 30 tasks.

[Exact support bounds](SUPPORT.md) give $62$ guaranteed matches with four plans, $513/8$ with five, $741/11$ with six through eight and $4929/73$ with nine. There are plateaus followed by strict gains. With [equal probabilities](UNIFORM.md) the optimum at ten entries falls to 58.4, still above the best guarantee of 57 when matches count only on the most frequent human pattern. Improving the full guarantee requires attention to a second label. The latter analysis gives a formula for every positive list length and allows repetitions. All of these are expected counts against the worst fixed reassignment of the 510 human triples.

Restoring the actual links illustrates a tradeoff. One particular fixed plan has 129 complete matches, exceeding the roughly 119 expected from the ten-plan lottery on these links. Robust agreement under arbitrary reassignments need not improve observed accuracy. Neither analysis measures future accuracy or accounts for the cost of obtaining a panel of automated votes.

## Historical test with incomplete human coverage

The original MT-Bench preference release [4] presents a different problem. It has all 2,400 automated comparisons of six models on 80 questions and two turns. The 3,355 human judgments cover only 1,814 of those comparison cells. The other 586 are unobserved. Each covered cell gets its mean human point allocation with the same overall weight as every other cell. Each uncovered cell may allocate its point arbitrarily, even fractionally. We matched both stored answer conversations, including message contents and roles, after orienting the candidates consistently for all 3,355 human rows. Human and automated labels are observational records. We make no independence assumption about repeated annotators, turns or user preferences.

The automated panel uses the GPT-4 pair judgments, counting 220 ties and 380 calls marked inconsistent as half a win each. This convention places the inconsistent and regular ties in the same category for scoring. We vary it explicitly below. The model codes in this section are A for Alpaca-13B, C for Claude v1, D for GPT-3.5 Turbo, G for GPT-4, L for LLaMA-13B, and V for Vicuna-13B-v1.2.

![Separate ranges of human totals in MT-Bench. Endpoints are marginal. Meeting every individual interval test would still leave joint subset inequalities to check.](figures/ranges.pdf)

For G, there are 578 covered comparisons giving $25429/60$ points and 222 absent comparisons. The maximum human total is $38749/60=645.8167$, short of 686 by $2411/60$. The larger gap is joint. The pair CG has excess $353/8=44.125$, which equals the exact minimum distance by Proposition 1. Substituting the automated votes only for the missing cells preserves the **order** G, C, D, V, A, L. No human completion preserves the scores.

Even letting every covered cell range between the most and least favorable individual human verdicts on that cell leaves a gap of half a point. Removing the G comparisons entirely gives a minimum gap of $281/30$ points. The first and second turns analyzed separately give $217/12$ and $733/24$. Dropping one entire question at a time leaves positive gaps from $2371/60$ to $389/8$ points. The facts are compatible with more than one explanation and do not establish causal favoritism by a judge.

### How many whole questions must go?

For question $a$ let $g_a(S)$ be its contribution to (2) on the original panel. For a retained set of questions the scores can coincide exactly if all 62 nonempty proper cuts have nonpositive retained sum. Each of these conditions remains necessary in any nonnegative combination. Write
$$
t_a=3g_a(\{G\})+2g_a(\{C,D,G,V\}).
$$
The 80 values sum to 190.2. The 20 largest are positive and sum to $11371/60$. Even removing all 20 leaves $41/60>0$. Removing the following 21 question IDs leaves all 62 gaps nonpositive, and the flow constructs a completion.

> 82, 83, 84, 85, 89, 90, 97, 100, 104, 105, 121, 123, 125, 126, 131, 148, 150, 152, 155, 157, 159.

Thus 21 is exact for joint removal of both turns and all 15 model pairs from **both** panels. This is a sensitivity test. Deleting these questions would change the benchmark population.

The general problem of minimizing whole-question deletions is NP-hard. In a Set Cover instance with no isolated elements, use a pivot model and one model per element. Include a complete round robin for every set. On the question for a set the automated order puts its members first, then the pivot, then remaining elements. The human order moves the pivot to the front without changing any element comparison. Element $i$ has one excess automated point on every occurrence. For each element of degree $d_i$ add $d_i-1$ reserve questions. On each such question fix every human point equal to the automated one except the pivot versus $i$, on which the pivot wins for the judge and the human vote is absent. Make them adjacent for a strict ordering in either direction. Surviving reserve questions can each offset at most one excess point of $i$. Thus some original question containing each element must be removed, even if reserve questions can also be removed. Conversely, removing a cover leaves sufficient reserves for every element and balances the pivot automatically. This is a polynomial construction with one turn. Duplicating the turn preserves the argument.

### How many inconsistent calls would have to change?

Keep the full panel. On selected inconsistent calls allow the automated score to range from zero to one for the first candidate. Each change can move at most half a point across a cut. Consider the nested sets
$$
S_1=\{G\},\quad S_2=\{C,G\},\quad S_3=\{C,D,G,V\}.
$$
Their excesses are $2411/60$, $353/8$ and $1393/40$. They require at least 81, 89 and 70 edited crossings, respectively. Each edited pair crosses a consecutive run of these nested cuts. A pair counted $d>0$ times has $d-1$ adjacent double counts. Only 50 inconsistent calls cross both first and second cuts, and only 39 cross both second and third cuts. Hence at least $81+89+70-50-39=151$ calls must be changed.

Here is a witness, expressed as transfers from the first model to the second on the indicated number of inconsistent calls. Each transfers half a point.

| Direction | Calls | Direction | Calls |
|:--|--:|:--|--:|
| C to A | 18 | G to D | 24 |
| G to A | 6 | D to L | 9 |
| C to D | 9 | G to L | 3 |
| G to C | 31 | G to V | 17 |
| C to L | 12 | V to L | 22 |

Every transfer respects the available count. All 62 cut inequalities hold after these changes. The 151-call bound therefore also holds if changed calls must be decisive. We make no claim that the two original order-specific verdicts are known for an inconsistent call, or that the proposed counterfactual verdict is correct.

## Relation to prior work

Kargi and Salinas [1, Section E.2] compare categorical modes, average vote shares and calibrated probabilities on shared battles. They assess predictions for held-out models, including errors and rank correlations. We use the numerical annotations to determine the best scores and exact disagreement endpoints under specified selection constraints, conditional on the realized panel. No held-out accuracy is inferred. Work on routing judges [5] studies which judgments to request. Geometric audits [6] study correlations and common directions in the judges' scores. Neither operation is required for the finite feasibility question.

Huang et al. [7] study sensitivity of Bradley–Terry **rankings** to the removal of preference data, including MT-Bench. Oyarhoseini et al. [8] study general perturbations of leaderboard statistics. Our historical sensitivity target is equality of the entire score vector to some completion of the paired human records. Whole questions, including every opponent and both turns, are the deletion units here. The objective and unit explain why our numbers should not be compared as competing robustness estimates.

Zhu, Xie and Rao [13] study the sample size and accuracy of unrestricted joint vote tables, including tests on Arena100K. Afrin and Shihab [14] investigate how well a scalar calibration map travels across tasks. Pattern-based decisions and cross-domain validation therefore have direct precedents. Here a rule must select from observed votes, respect candidate reversal and face both finite schedules. Our target is the best attainable fit in expected candidate totals, including its minimax tolerance across the two panels.

Jha [16] reports identical six-model rankings from different human pools despite substantial disagreement on individual choices, including on MT-Bench. This provides a direct precedent for the qualitative warning. The present tests require recorded machine votes to reproduce point totals and likelihoods, quantify what is possible on each schedule and, for JudgmentBench [15], distinguish exact equality of two aggregate means from preservation within every task. The latter analysis uses the original comparative votes. We do not reassess the source paper’s advantage of comparative over rubric judgments.

Classical work on tournament scores and partial tournaments [9,10] supplies important precedents. Formula (1) and cut feasibility are established ideas. We view the questions about minimum panel size, constrained ballot errors, the joint finite witnesses and the transfer across selection regimes as the contributions to evaluate. The search for prior results was targeted and does not settle priority.

## Verification and limitations

The two Arena panels are a retrospective extension of a finding first obtained on MT-Bench. We selected the two all-judge intersections and the blend comparison before tabulating their distances. The panel-size, disagreement, tie-histogram and transfer analyses were developed during exploration. The work has no external preregistration. These statements concern fixed records. Reusing the release does not independently validate the original ratings, source sampling, model configurations or prompt distributions. The common eligible subset may be easier than the excluded rows. A complete audit of the same fields on different panels could give different results.

The checks cover 32 blend optimizations and 16 fractional boundaries, including two weak-vote variants and minimum-degree screens. A separate comparison to exhaustive cut enumeration covers 896 generated networks. For the disagreement recursion, direct enumeration checks all $21^3=9,261$ ordered triples of three human labels and seven nonempty verdict sets. The historical implementation checks an additional 4,096 small panels and 256 generated panels, all deletion and edit constraints and all leave-one-question-out results. Exact arithmetic verifies the primary discrete endpoints and all four alternative panel-size certificates. A numerical optimizer located candidate solutions. The evidence includes the price vectors, attainable sums, and cut mixtures needed to check them without that solver.

Checks of the common tolerance reconstruct the prices and the rule from exact rational values. A separate implementation accumulates margins from the original records in their source orientations. The offline histogram check takes the supplied local price maxima and disagreement extrema as inputs and proves the aggregate calculation. Rebuilding those local quantities from the observed votes requires the original files. We also retested them with an integer bit-set encoding of the three counts.

The JudgmentBench analysis was added after the Arena and MT-Bench work to test the question on outputs from a 2026 generator. We selected this release for its paired evaluator assignments, dated model provenance and open comparative judgments. Neither the prompted profile order nor the lawyer preferences establish correctness. The source emphasizes associations with answer length and includes separate follow-up experiments [15, Appendix A.2]. We use the original completed comparisons only. The novelty of these additional results and their portability to other professions require independent review.

The most important external test is to freeze a routing policy using only information available before a human judgment. Evaluate the policy on new tasks, keeping separate records of point error, vote disagreement, coverage and inference cost. The results here justify retaining the last three measurements even when fitted ratings look persuasive. No cost advantage or deployment recommendation follows from the oracle calculation.

## Appendix. A probability-scale check for MT-Bench

The point distance is simple to audit. A reader may instead want the least possible difference between fitted win probabilities. For the historical case define $p_e$ as the first model's probability from the automated Bradley–Terry fit, $x_e$ its fitted probability for a human completion, and $K$ as the minimum over completions of
$$
\sum_e N_e\,\mathrm{KL}(\mathrm{Bern}(x_e)\,\|\,\mathrm{Bern}(p_e)).
$$
Use natural logs. We obtain $12.5702321<K<12.5702322$ nats summed over all 2,400 cells, or about 0.00524 nats per cell. This is a directed divergence on matched fitted edge probabilities. Its magnitude should be interpreted separately from a change of model rank.

**Primal bound.** Let $s(x)$ be the point vector with $N_ex_e$ and $N_e(1-x_e)$ points on each edge. We may minimize over arbitrary probabilities $x$ with $s(x)\in\mathcal H$. To see this, fix feasible scores $h$. In this panel all completed pair totals have positive points in both directions. Hence the human fit $x^*$ exists for every such $h$. At $x^*$ the gradient of the objective on edge $uv$ is
$$
N_e\{\operatorname{logit}(x^*_e)-\operatorname{logit}(p_e)\}
=N_e[(\theta^H_u-\theta^J_u)-(\theta^H_v-\theta^J_v)] .
$$
Its dot product with $x-x^*$ vanishes when $s(x)=s(x^*)$. Convexity gives the claim. Any such $x$ now proves an upper bound. The certificate uses a rational approximation of the tilted probabilities below, adjusting a star of edges to balance one feasible score vector exactly. It checks that every adjusted probability lies strictly between zero and one.

**Dual bound.** For any real model vector $w$, add $w^\top(s(x)-h)$ to the objective and minimize freely over $x$ and $h\in\mathcal H$. Minimizing the Bernoulli terms by differentiation gives
$$
-\sum_{e=uv}N_e\log(p_e e^{-w_u}+(1-p_e)e^{-w_v})
-\max_{h\in\mathcal H} w^\top h .
$$
This is a lower bound. The last term's maximizing allocation sends every missing point to the endpoint of larger $w$, splitting ties arbitrarily. The certificate stores integer ratios for the approximate automated strengths and for $e^w$. The latter give four levels, in descending order G, C, the pair DV and the pair AL. Their three strict upper sets happen to be the three cuts used in the inconsistent-call bound.

**Control of numerical error.** Let $\tilde p$ be the probabilities from the integer strength proxy and let $\eta$ be half the absolute score residual summed over vertices. Put $b=\min_e N_e\tilde p_e(1-\tilde p_e)$. Here the graph is complete and $\eta<b$. If the range of errors in the six log strengths is $R$, an adjacent gap in their ordered errors is at least $R/5$. Across the cut at that gap all changes of fitted probability point the same way. Increasing a logit by $z>0$ increases its probability by at least $\tilde p(1-\tilde p)(1-e^{-z})$. The score change across the cut therefore gives $\eta\ge b(1-e^{-R/5})$. Hence $R\le 5\log(b/(b-\eta))$. Every KL term changes by at most $R$ per battle because its derivative with respect to the reference logit is $p-x$. The program widens both bounds by $2400R$. It encloses logarithms by rational interval arithmetic using powers of two, the first 32 terms of the series for $2\operatorname{atanh}((t-1)/(t+1))$ on $1\le t\le2$, and a geometric tail bound.

## References and source credits

1. Bora Kargi and David Salinas (2026). [From Uncertain Judgments to Calibrated Rankings: Conformal Elo Estimation for LLM Evaluation](https://arxiv.org/abs/2606.13221). NeurIPS. [Annotation release](https://huggingface.co/datasets/kbora/SoftElo/tree/4608e45a522d3f569061ff462d7e4ee934c77d7f).
2. Wei-Lin Chiang et al. (2024). [Chatbot Arena: An Open Platform for Evaluating LLMs by Human Preference](https://arxiv.org/abs/2403.04132). Kelly Tang, Wei-Lin Chiang and Anastasios N. Angelopoulos (2025). [Arena Explorer: A Topic Modeling Pipeline for LLM Evals & Analytics](https://huggingface.co/datasets/lmarena-ai/arena-human-preference-100k). See also the [140K source card](https://huggingface.co/datasets/lmarena-ai/arena-human-preference-140k).
3. Richard M. Karp (1972). [Reducibility among Combinatorial Problems](https://doi.org/10.1007/978-1-4684-2001-2_9).
4. Lianmin Zheng et al. (2023). [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685). [Public paired judgments](https://huggingface.co/datasets/lmsys/mt_bench_human_judgments/tree/f7d2896d2cc5d80f8b55c2bbc722613555233c25).
5. Bin Zhu, Yi Xie and Yanghui Rao (2026). [Stopping and Routing LLM Judge Panels](https://arxiv.org/abs/2608.19802).
6. Sourabrata Mukherjee et al. (2026). [The Geometry of LLM-as-Judge: Why Inter-LLM Consensus Is Not Human Alignment](https://arxiv.org/abs/2606.03043).
7. Jenny Y. Huang, Yunyi Shen, Dennis Wei and Tamara Broderick (2026). [Dropping Just a Handful of Preferences Can Change Top Large Language Model Rankings](https://arxiv.org/abs/2508.11847). ICLR.
8. Hosna Oyarhoseini, Jimmy Lin and Amir-Hossein Karimi (2026). [A Unified Perturbation Framework for Analyzing Leaderboard Stability and Manipulation](https://arxiv.org/abs/2605.15761).
9. Richard A. Brualdi and Kathleen Kiernan (2009). [Landau's and Rado's Theorems and Partial Tournaments](https://doi.org/10.37236/240).
10. Erik Thörnblad (2016). [Another Proof of Moon's Theorem on Generalised Tournament Score Sequences](https://arxiv.org/abs/1605.06407).
11. Ralph Allan Bradley and Milton E. Terry (1952). [Rank analysis of incomplete block designs. The method of paired comparisons](https://doi.org/10.1093/biomet/39.3-4.324).
12. Roger R. Davidson (1970). [On Extending the Bradley-Terry Model to Accommodate Ties in Paired Comparison Experiments](https://doi.org/10.1080/01621459.1970.10481082). JASA, 65, 317–328.
13. Bin Zhu, Yi Xie and Yanghui Rao (2026). [A Finite-Calibration Regime Map for LLM Judge Panels](https://arxiv.org/abs/2606.01034).
14. Fariya Afrin and Ibne Farabi Shihab (2026). [When Accuracy Gaps Fail to Certify. Auditing Cross-Domain Recalibration of LLM Judges](https://arxiv.org/abs/2609.27954).
15. Russell Yang et al. (2026). [JudgmentBench: Comparing Rubric and Preference Evaluation for Quality Assessment](https://arxiv.org/abs/2605.25240v5). [NeurIPS 2026](https://openreview.net/forum?id=AkC78nUjam). [November comparative judgments](https://huggingface.co/datasets/judgmentbench/JudgmentBench/tree/e4ae23e37c50065d4740b35bf7643616b709e436).
16. Anik Jha (2026). [Whose Gold? Annotator-Pool Disagreement Is Large at the Item Level, and Hidden by Small Leaderboards](https://arxiv.org/abs/2608.15980v1).

Sources [1], [4] and [15] provide third-party data. The accompanying source ledger specifies licenses, filters, changes, provenance and the distinction between the annotation and response dates.
