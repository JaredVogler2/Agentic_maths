# Which votes reproduce the published JudgmentBench summaries?

For a separate problem with unlinked human vote patterns and a single judge assigned to each complete case, see the [assignment game](BLIND.md).

## A finite test with a 2026 generator and eight judges

On 1,530 legal-work comparisons, we can choose recorded machine votes that reproduce both unrounded aggregate human recovery measures from JudgmentBench, the pooled counts for every profile pair and the human Bradley–Terry likelihood in **24 of 30 tasks**. Matching 25 is impossible under these constraints. Holding all these constraints fixed, the possible numbers of disagreements with the lawyers are **exactly 300 through 918 in steps of two**. The maximum is 60% of the votes. A different target, preserving every task likelihood plus both aggregate measures, requires direct use of at least **17** human votes outside the machine panel. The minimum falls to **16** at the paper's printed precision.

These are limits on retrospective selection after seeing every human verdict. They do not tell an evaluator which verdicts to ask a human for. No new model was run. All comparisons use the same fixed schedule. This supplement extends the [main study](paper.md) to a separate source with strict binary preferences. Its three candidates are prompt profiles applied to one generator. The Arena and MT-Bench applications retain their own tie rules and comparison units.

### Population and source checks

Yang et al. [1] generated work products with Claude Opus 4.6 using three levels on six prompted dimensions. Write $I,G,E$ for intermediate, good and excellent. Their order describes a design intervention. It does not establish legal correctness. Different people could see different generated outputs from the same profile. The original comparative arm has 510 complete evaluator-task blocks from 51 contributing lawyers. Every block compares the same three outputs in all three pairings. Each task contains $m_t=11$ to $23$ such blocks, hence $n_t=3m_t$ comparisons. The 1,530 choices distinguish 1,311 outputs and 1,527 unordered output pairs. Three pairs occur twice. We retain each recorded choice once.

The original [May release](https://huggingface.co/datasets/judgmentbench/JudgmentBench/tree/945ff52f4c63c17006dc30ec35fefbddf3ccf58d) already contained human, GPT-5.4 and GPT-5.4-mini comparisons. The [November 5, 2026 revision](https://huggingface.co/datasets/judgmentbench/JudgmentBench/tree/e4ae23e37c50065d4740b35bf7643616b709e436) retains all three checksums and adds six judging models. The generator was [announced February 5, 2026](https://www.anthropic.com/news/claude-opus-4-6). November dates the expanded judging panel. We do not date generation or individual calls from the release date.

We matched each human assignment to every machine record using task, participant tag, annotation order, task slot and method step. Both shown output identifiers, display order and profile levels had to coincide. The preferred identifier had to agree with the recorded A/B choice. A second join using task, participant tag and the unordered pair of actual output identifiers gave identical agreement counts. All nine comparative files have 1,530 unique, matched assignments. No ballot was dropped. No task texts, answer texts, comments, participant tags or output identifiers are distributed here.

### What the published means measure

Each strict vote awards one point to its winner. Let $x_t$ be the three human point totals in task $t$. Given the schedule, the part of the Bradley–Terry log likelihood depending on the centered strengths $\theta$ is
$$
\ell_t(\theta)=\theta^\top x_t-
m_t\sum_{i<j}\log(e^{\theta_i}+e^{\theta_j}).
$$
Thus equality of the full function is equivalent to equality of $x_t$. For necessity, a difference orthogonal to every centered vector must be constant and its entries sum to zero.

Every reported human task and every machine selection used below to calculate ranks has scores strictly between $0$ and $2m_t$. Thus its directed win graph is strongly connected. With three candidates, failure of this condition would give a singleton source or sink across a cut, implying all wins or all losses for one candidate. This ensures a finite unique centered fit by the argument after equation (1) of the [main study](paper.md). Its ordering agrees with point totals including ties. In the fitted equations $x_i=m_t\sum_{j\ne i}\sigma(\theta_i-\theta_j)$ with logistic function $\sigma$, comparing $i$ with $j$ gives the sign of $\theta_i-\theta_j$ in the head-to-head and in the differences against each shared opponent.

Yang et al. [1, Appendix A.3] compare that ordering with $I<G<E$ by Spearman correlation $R_t$ and also count the fraction $W_t$ of votes favoring the higher prompted level. We use their [average ranks for partial ties and zero for a complete tie](https://github.com/liftlab-SLS/JudgmentBench/blob/6c80dd5c36a9e9c373275e1e312700f3ff4dec9c/analysis/analysis_vSubmit.R#L398-L466) with exact score order. Each task receives equal weight in $\bar R,\bar W$. The source uses numerical optimization with a near-tie convention. We recover its human point estimates to the displayed precision directly from integer counts.

The human task correlations comprise 24 ones, three halves, two values $\sqrt{3}/2$ and one zero. The full tie occurs on task 7 and partial ties on tasks 16 and 24. The exact means are
$$
\bar R=\frac{51+2\sqrt3}{60}\simeq0.908,\qquad
\bar W=\frac{1952910053}{2920488480}\simeq0.669.
$$
Pooling ballots instead gives $1023/1530$ for the higher-profile share. The distinction disappears to three decimals here but affects exact feasibility.

| Evaluator | Published $\bar W$ | Recomputed $\bar W$ | Matches with lawyer |
|:--|--:|--:|--:|
| Human | 0.669 | 0.669 | Reference |
| GPT-5.4 | 0.599 | 0.599 | 811 |
| GPT-5.4-mini | 0.702 | 0.702 | 894 |
| Claude Opus 4.8 | 0.890 | 0.890 | 1,004 |
| Claude Sonnet 5 | 0.852 | 0.852 | 962 |
| Gemini 3.1 Pro | 0.820 | 0.820 | 955 |
| Gemini 3.6 Flash | 0.819 | 0.819 | 945 |
| Qwen 3.7 Max | 0.841 | 0.841 | 972 |
| GLM-5.2 | 0.875 | 0.875 | 980 |

The first numeric column comes from [1, Table 10], the second from the [task counts](evidence/jb_scores.csv). The final column uses all 1,530 paired assignments with equal ballot weights. For instance, Claude Opus 4.8 recovers the design order on about 89% by the source metric and agrees with the lawyer on 65.6% by the latter measure. Across the eight judges, 346 ballots have unanimous agreement with the human, 149 have unanimous disagreement and 1,035 have a split panel. Among those 149, machines unanimously prefer the higher profile 147 times.

## Exactly matching the two means

### Encoding the available choices

Orient the three pairs cyclically as $I\to G,G\to E,E\to I$. Count wins at the head. For one task write $u,v,w$ for changes in those three counts from the human record. Then
$$
\Delta x_t=(w-u,\ u-v,\ v-w),\qquad
n_t\Delta W_t=u+v-w. \tag{J1}
$$
The minus sign on the last term reflects that the head is $I$. A task likelihood is preserved exactly when $u=v=w=z_t$, in which case its higher-profile count changes by $z_t$.

For each edge record four nonnegative integers $(p,f,a,b)$. There are $p$ human tail wins with unanimous machine head wins and $f$ human head wins with unanimous machine tail wins. These force positive and negative changes respectively. There are $a$ human tail wins and $b$ human head wins where the machines offer both choices. The remaining ballots force agreement. With a fresh choice of machine for each ballot, every integer net change in
$$
[L,U]=[p-f-b,\ p-f+a] \tag{J2}
$$
is attainable. In particular, if $s$ is the proposed net change, select $x$ optional positive and $y$ optional negative changes with $x-y=r=s-(p-f)$. One may take $x$ anywhere from $\max(0,r)$ to $\min(a,b+r)$ and put $y=x-r$. The resulting number of disagreements runs in steps of two from
$$
p+f+|r|\quad\text{through}\quad p+f+a+b-|a-b-r|. \tag{J3}
$$
This follows from $p+f+x+y$. Each construction can use the first supporting judge in any fixed order. The intervals for disjoint ballot groups add with the same step.

### A sharp bound on the number of identical task likelihoods

**Theorem J1.** Choose any recorded machine vote on each comparison from the eight judges. Requiring the exact human $\bar W$ and pooled profile point totals already limits the number of unchanged task likelihoods to 24. This limit is attained while also matching the exact human $\bar R$ and all three pooled pair histograms. Under those stronger conditions and with 24 unchanged likelihoods, the exact set of disagreement counts is $300,302,\ldots,918$. We require finite task fits for the selected records when comparing the rank statistic.

**Upper bound.** The following are the three intervals (J2) from [the support counts](evidence/jb_support.csv). The final column bounds the change $w-u$ in the intermediate profile's score.

| Task | $n_t$ | $I\to G$ | $G\to E$ | $E\to I$ | $\max\Delta x_{t,I}$ |
|--:|--:|--:|--:|--:|--:|
| 7 | 42 | $[0,6]$ | $[-5,6]$ | $[-8,-3]$ | $-3$ |
| 9 | 63 | $[-6,5]$ | $[-4,7]$ | $[-7,-6]$ | $0$ |
| 16 | 57 | $[-4,7]$ | $[-5,10]$ | $[-6,-1]$ | $3$ |
| 22 | 48 | $[-2,4]$ | $[-3,10]$ | $[-7,-5]$ | $-3$ |
| 30 | 51 | $[3,10]$ | $[-5,4]$ | $[-5,-5]$ | $-8$ |

Tasks 7, 9, 22 and 30 have empty intersections, ruling out identical likelihoods. Task 16 has intersection $[-4,-1]$. It alone has $19\mid n_t$. Write $M=\operatorname{lcm}_t n_t=16{,}062{,}686{,}640$. Equality of $\bar W$ requires
$$
\sum_t (M/n_t)(u_t+v_t-w_t)=0. \tag{J4}
$$
Modulo 19, only task 16 has an invertible coefficient, all other terms vanishing. If task 16 had identical likelihood, its summand would require $19\mid z_{16}$, which the intersection excludes. These five tasks together change the intermediate profile's total by at most $-11$. Restoring the pooled total requires a sixth task with a changed score. Hence at most 24 likelihoods match.

**Attainment.** The [two certificates](evidence/jb_witness.csv) each specify 30 triples $(u,v,w)$. The six changed likelihoods are those in the table and task 13. The checks use only integer additions, a weighted sum and score ordering. Both sequences of triples sum to $(0,0,0)$ and satisfy (J4). Recomputing $2R_t$ as an integer plus an integer times $\sqrt3$ gives summed coefficients $(51,2)$ in each case. Every coordinate lies in (J2). Summing (J3) gives $300,302,\ldots,878$ for A and $400,402,\ldots,918$ for B. Any match of the pooled pair counts requires even disagreement because on each pair every additional head win is offset by a lost one.

**Excluding more extreme counts.** The following finite recurrence, implemented in the [endpoint check](judgment/sharp.py), rules out both tails. It even allows separated outcomes ranked by points when searching for possible improvements. The witnesses themselves have finite fits.

For each task enumerate the Cartesian product of the three intervals in (J2). Each triple has a least and greatest dissent from (J3). Attach its six integer coordinates
$$
(w-u,\ u-v,\ a_t,\ b_t,\ (M/n_t)r_t,\ r_t),\qquad r_t=u+v-w,
$$
where $a_t+b_t\sqrt3$ is the change in $2R_t$. These coefficients are integers. With three profiles, twice the correlation is in $\{0,\pm1,\pm2,\pm\sqrt3\}$ by direct ranking. Equality of the mean correlation is equivalent to zero sums of both coefficients since $\sqrt3$ is irrational. Equality of the higher-profile mean is zero sum of the fifth coordinate. The first, second and last sums are zero exactly when the pooled edge changes sum to zero on each of the three pairs. Indeed the first two imply equal pooled changes, after which the last gives the common change. Thus all six zero sums encode precisely the target equalities.

The five tasks in the first table of intervals must change. For each choice of one further task from the other 25, restrict the other 24 to triples with $u=v=w$. Begin at zero with both extrema zero and process tasks by adding their six-coordinate records and their two extrema. At each resulting key keep the least lower endpoint and greatest upper endpoint over all predecessors. This is exact because future choices use only the accumulated key. The resulting zero-key entries are as follows. All omitted cases are infeasible.

| Sixth changed task | 2 | 4 | 5 | 6 | 8 | 12 | 13 | 17 | 23 |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Least dissent | 306 | 312 | 316 | 304 | 304 | 312 | 300 | 306 | 310 |
| Greatest dissent | 916 | 910 | 890 | 904 | 912 | 890 | 918 | 884 | 890 |

For efficiency, first discard local values of the fifth coordinate that the other weights' common divisor cannot cancel. Process the five mandatory changes together, discarding partial first-four-coordinate sums without a possible path to cancellation by the sixth task. This uses a forward reachability pass and backward filtering. For a simple early bound, the remaining tasks' maximum possible first-coordinate changes must suffice to offset any negative partial change. After adding the sixth task the remaining first four coordinates stay fixed at zero. The untouched likelihoods can be combined in groups of equal size $n_t$.

If partial sums in the last two coordinates are $A,B$ and the remaining weights are $w_i=M/n_i$, choose any one of those weights $b$. Completion requires $\gcd_i(w_i-b)$ to divide $A-bB$, since the remaining contributions after this subtraction are $(w_i-b)r_i$. For zero divisor require equality to zero. With no remaining weights test both sums directly. These filters remove only infeasible states. The extrema over the nine attainable cases and the overlapping witness progressions prove the exact set. $\square$

The gain in one metric can hide a loss on a different task. Under B, human scores on task 13 are $(5,21,25)$ and the selected scores are $(24,25,2)$. This moves the excellent profile from first to last. On task 7 the complete human tie changes to $(10,16,16)$. Matching both aggregate means therefore allows a substantial change in the profile ordering on one task.

## Preserving every task likelihood

We now permit a **direct override** on a ballot where no available judge chose the human answer. An override returns that human answer. All supported choices cost zero, including a human-matching vote offered by just one judge. We first minimize the number of overrides and only then vary disagreement at that minimum. All human ballots may be inspected throughout. The count measures departures from the recorded machine support. It gives no estimate of how many human reviews would be needed in production.

An edge can now achieve every $s\in[-f-b,p+a]$. Its least override count is the distance from $s$ to (J2), since an override changes the count by one. If $s<L$, override $L-s$ of the $p$ forced positives. If $s>U$, override $s-U$ of the $f$ forced negatives. Inside the interval no override is needed. For equality at minimum cost outside the interval every override must act in the required direction. Reduce the corresponding forced count and apply (J3) again with the adjusted $r$.

For each task tabulate all common $z$ that preserve the three scores. Sum the three least override counts and the endpoints in (J3). Denote the resulting cost by $c_t(z)$ and disagreement bounds by $\ell_t(z),h_t(z)$. This is an exact table. With $z$ fixed, additional overrides can never improve a minimum-cost solution.

| Required equalities with the human record | Minimum overrides | Disagreements at minimum | Step |
|:--|--:|--:|--:|
| Pooled profile points alone | 0 | 264–1,063 | 1 |
| All task likelihoods | 16 | 259–911 | 1 |
| All likelihoods and pooled higher share | 16 | 264–874 | 2 |
| All likelihoods and $\bar W$ rounding to 0.669 | 16 | 261–880 | 1 |
| All likelihoods and exact $\bar W$ | 17 | 267–875 | 1 |
| All likelihoods and both exact higher shares | 17 | 270–872 | 2 |
| All likelihoods and each $W_t$ | 25 | 248–854 | 2 |

The intervals with the indicated step are exhaustive. Equality of every task likelihood implies equality of $\bar R$. Preserving each $W_t$ as well means $z_t=0$, equivalently matching every task's pair histograms. Changes in the minimum override count change the class over which the third column is optimized. A smaller lower endpoint at greater override cost is consistent with these objectives.

### Why 16 becomes 17, and when it does not

Without a mean constraint, tasks 7, 9, 22 and 30 require $3,2,3,8$ overrides respectively. For example, task 30's first and third intervals are eight units apart. Their combined distance to any common $z$ is at least eight, attained at $z=0$ inside the second interval and the expanded supports. The same distance argument or the three-edge table proves the other entries. Every remaining task has a common ordinary value. Thus the minimum is 16. At this minimum task 16 must still have $-4\le z_{16}\le -1$. The factor 19 in (J4) proves that an exact mean requires at least 17 overrides. The [saved integer choices](evidence/jb_solutions.json) attain 17.

More sharply, at cost 16 the least possible absolute error in $\bar W$ is
$$
\frac{1}{30M}=\frac{1}{481{,}880{,}599{,}200}\simeq 2.0752\cdot10^{-12}.
$$
A nonzero residual in (J4) is an integer of absolute value at least one. The saved solution with scaled residual $+1$ attains this lower bound. Thus the cost increase is specific to exact arithmetic on individual realized votes. Rounding to three decimals removes it. Even the mean can be matched in expectation by mixing this selection with a cost-16 selection below the target, using the smallest $z$ among each task's least-cost choices. The latter gives 0.595296 after rounding.

### Finite certificates for the ranges

For exact means define $A=\sum_t(M/n_t)z_t$ and for a pooled higher share define $B=\sum_t z_t$. Start a table at $(0,0)$ with cost zero and the singleton dissent set $\{0\}$. Omit any unconstrained coordinate. At task $t$, translate each key by $((M/n_t)z,z)$ for every allowed $z$. Add $c_t(z)$ and take the set sum with $\{\ell_t(z),\ell_t(z)+2,\ldots,h_t(z)\}$. Retain the least cost at each new key and the union of dissent sets on ties. This is exact by induction since all future constraints depend on the processed choices only through the key. When targeting $A=0$ one can discard a key if the remaining weights' greatest common divisor cannot divide its required correction. The implementation checks all final sets as integer bit vectors. The exact mean uses at most 587 keys per stage in the full panel with the archived processing order. Retaining both coordinates uses at most 9,340.

For the printed mean we give a second certificate that avoids searching a tolerance band. Restrict each task to $Z_t=\arg\min c_t(z)$. Let $d$ denote the realized disagreement and $W'$ the selected mean. For $d\le260$ use $\lambda=1/(30\cdot33)$. Separating the tasks gives
$$
W'\ge\bar W-260\lambda+
\sum_t\min_{z\in Z_t}\left(\frac{z}{30n_t}+\lambda\ell_t(z)\right)
=\frac{64603546769}{96376119840}>0.6695.
$$
For $d\ge881$ use $\lambda=1/(30\cdot48)$ and obtain
$$
W'\le\bar W-881\lambda+
\sum_t\max_{z\in Z_t}\left(\frac{z}{30n_t}+\lambda h_t(z)\right)
=\frac{46003493137}{68840085600}<0.6685.
$$
The four saved choices inside the rounding band give $261$–$839$, $262$–$840$, $356$–$880$ and $355$–$879$, each in steps of two. They certify the full interval independently of any endpoint convention for rounding.

### Changing the available judges

For the pooled target each single judge fails. GPT-5.4-mini has the smallest distance, 65 points under half the absolute score difference. Exactly 11 of 28 pairs can reproduce the pooled points by ballot-level choice. Here is the effect of changing the panel while retaining all 1,530 comparisons. The middle column requires all task likelihoods alone. The final two columns add the exact task-average higher-profile share.

| Available judges | Overrides | With mean | Disagreements with mean |
|:--|--:|--:|--:|
| All eight | 16 | 17 | 267–875 |
| Original two GPT judges | 94 | 97 | 479–617 |
| Six added in November | 81 | 85 | 361–662 |
| Exclude both Claude judges | 18 | 19 | 299–845 |
| Exclude GPT-5.4 only | 35 | 36 | 318–803 |
| Exclude GPT-5.4-mini only | 30 | 31 | 303–822 |
| Exclude both Gemini judges | 17 | 18 | 313–842 |

The two original judges alone permit 504 through 817 disagreements without overrides at pooled score equality. The complementary six alone also match the pooled target. Yet the two sets together require far fewer overrides at task resolution. This comparison is about support across a fixed set of choices. The source used GPT-5.4 in design validation and the generator shares a provider with both Claude judges. Family-conditioned preference and correlated errors are relevant concerns [2,3]. No independence, causal model or performance ordering is inferred from exclusions.

## From profiles to individual outputs

The profile is only one possible unit of aggregation. Give each actual output its own vertex and orient each available disagreement from the human winner to the human loser. Call an arc forced if no machine agrees. A selected set of disagreement arcs preserves all output point counts if and only if each vertex has equal selected indegree and outdegree. Every such set decomposes into directed cycles. To see this, follow unused arcs until a vertex repeats, remove the resulting cycle and continue. An arc between distinct strongly connected components cannot lie on a cycle. No finite fit needs to exist on this sparse graph.

Of 1,184 available disagreement arcs, 1,063 run between components and include 136 of the 149 forced arcs. Those 136 must all be overridden. The remaining arcs lie in 40 nontrivial components. The [component census](evidence/jb_graph.json) stores their shapes up to relabeling. In each of 13 directed triangles one forced arc requires selecting all three arcs at minimum cost. Another 25 unforced triangles may be entirely taken or left. A two-vertex component permits zero or two arcs. In the one four-vertex component the two directed triangles share an arc, so zero or three arcs may be taken. This proves that **136 overrides suffice** and that disagreement runs through exactly
$$
\{39+3j+2b:0\le j\le26,\ b\in\{0,1\},\ j\text{ integral}\}.
$$
The largest possible disagreement here is 119, compared with 875 for the exact two means and all task likelihoods at that problem's own minimum cost.

Separate the three outputs afresh within each evaluator-task block. A transitive human triangle has no nonempty balanced subset. In a cyclic triangle one may reverse all three votes only if the panel allows it on every edge. Of 510 blocks, 63 are cyclic. Thirteen of the reversible cycles each contain one forced disagreement and another 26 contain none. The others require matching every vote. Again 136 overrides are necessary and sufficient. Now only $39,42,\ldots,117$ disagreements occur at that minimum. This calculation uses anonymous block counts and makes no inference about the contributors.

## A general cut formula for direct overrides

Consider any finite graph of strict binary comparisons. Every ballot has a fixed human winner and a nonempty set of recorded strict choices. The selector can choose separately on each ballot or override it to the human winner. On a vertex set $V$ with $q\ge2$ vertices, let $A$ be the multiset of disagreement arcs oriented from the human winner to the loser. Let $F\subseteq A$ be those forced absent an override. Arcs with no possible disagreement are omitted. For $X,Y\subseteq V$ write $F(X,Y)$ for arcs from $X$ to $Y$, counting multiplicity, and similarly for $A$.

Let $D$ be the minimum half-$\ell_1$ score distance using only machine votes, and $C(d)$ the minimum number of direct overrides when this distance may be at most an integer $d\ge0$. Define the human point excess guaranteed over machine-only choices on a set by
$$
g(S)=|F(S,\bar S)|-|A(\bar S,S)|.
$$
Taking the complementary set gives the excess convention in Proposition 1 of the main study. Every ballot has an integral unit interval or a fixed endpoint. The integral flow construction there gives $D=\max_S g(S)$, including the empty set. In particular an integer solution attains the continuous minimum.

**Theorem J2.** Over strictly nested chains of nonempty proper subsets $S_1\supsetneq\cdots\supsetneq S_k$, allowing also the empty chain,
$$
C(d)=\max\left\{
\sum_{j=1}^k(g(S_j)-d)
-\sum_{j=1}^{k-1}|F(S_{j+1},\bar S_j)|
\right\}. \tag{J5}
$$
Consequently
$$
(D-d)^+\le C(d)\le(q-1)(D-d)^+.
$$
A path with $r$ parallel forced arcs along each link attains the upper bound for $0\le d\le r$. With three vertices the exact tradeoff is
$$
C(d)=\max\{0,D-d,C(0)-2d\}. \tag{J6}
$$

**Proof.** Use standard minimum-cost circulation optimality [4]. The potential dual is a special case of Tatti's shifted hierarchy penalty [9, Proposition 1]. In that formulation maximize the reward for sending one unit on a forced arc, assigning shift one to forced arcs and zero everywhere else, including the auxiliary arcs below. Subtract the maximum reward from $|F|$ to recover $C(d)$. We give the argument to derive the nested sets and their adjacent-level correction. Select each disagreement by sending a unit along its arc of capacity one, at cost $-1$ on $F$ and zero otherwise. Add the constant $|F|$. For each original vertex $v$ add free unbounded arcs $v\to\alpha$ and $\omega\to v$, together with one free arc $\alpha\to\omega$ of capacity $d$. Any original imbalance needs at least its total positive mass on the common arc. Routing this mass from vertices of surplus to vertices of deficit through the two extra nodes attains the minimum. Thus circulation with the specified capacity is equivalent to the score tolerance. An integral circulation exists at optimum. Starting at zero and augmenting integral amounts around negative residual cycles strictly decreases integer cost, bounded below by $-|F|$ before the constant. Every such cycle has a finite bottleneck because it uses a bounded arc or a finite reverse residual capacity.

For completeness let $p$ be integer potentials. Adding $p_u-p_v$ to the arc cost from $u$ to $v$ leaves circulation cost unchanged. Ignoring balance and minimizing each reduced cost separately gives a lower bound. It is exact for potentials given by shortest distances in the final residual graph from a new free source to all vertices. There are then no negative residual cycles. All available forward residual arcs have nonnegative reduced cost and all used arcs have nonpositive reduced cost because their reversals are available. Every arc is therefore locally minimizing.

The unbounded arcs require $p_\alpha\le p_v\le p_\omega$. Taking the extreme original potentials for these two bounds maximizes the dual expression. With these choices the minimum cost including its constant equals the maximum over integer potentials on $V$ of
$$
\sum_{uv\in F}\min(1,p_u-p_v)+
\sum_{uv\in A\setminus F}\min(0,p_u-p_v)
-d(\max p-\min p).
$$
Shift the minimum to zero and compress unoccupied integer levels. Positive contributions remain unchanged, negative ones can only improve and the range cannot grow. Write $S_j=\{v:p_v\ge j\}$. An arc with $p_u<p_v$ contributes $-1$ on every level it enters. A forced arc with $p_u>p_v$ leaves $p_u-p_v$ levels but should contribute only once. Counting its adjacent level pairs subtracts exactly $p_u-p_v-1$, giving the correction in (J5). Conversely each indicated chain gives these potentials by counting set memberships. This proves equality.

A single cut gives the lower bound and at most $q-1$ levels give the upper bound. In the path example each prefix cut requires at least $r-d$ overrides on its own link. Keeping $\min(r,d)$ disagreements per link attains the bound. For three vertices the longest chain has length two. The zero-, one- and two-level expressions have slopes $0,-1,-2$ in $d$. If the two-level intercept does not attain $C(0)$, replacing it by $C(0)$ cannot improve on the other two lines for $d\ge0$. This proves (J6). $\square$

For the three-profile task data, the no-override distance is also the gap $\max(0,\max L-\min U)$ across the three intervals. Indeed the half absolute discrepancy in (J1) is $\max(u,v,w)-\min(u,v,w)$. The closest three choices either coincide or can all be taken between $\min U$ and $\max L$. With independent tasks and a common total distance budget, (J6) shows precisely when a marginal point of tolerance is worth two overrides. In each task the first $C(0)-D$ units save two each and the rest through $D$ save one each. These savings may be allocated in descending order. The original GPT pair has summed $D=89$ and summed $C(0)=94$. Five units of tolerance across tasks reduce the required direct votes by ten. For all eight judges both sums are 16, so each additional unit saves just one. This tradeoff concerns scores alone. Equation (J4) couples tasks and cannot be imposed by this argument.

## A complexity boundary for the mean across tasks

Consider any list of tasks with three ordered profiles $I<G<E$. In task $t$, each pair appears $m_t$ times. Each ballot records the strict human choice and two strict machine choices. Use the cyclic edge directions $I\to G$, $G\to E$, $E\to I$, writing one for a win at the head. A selected panel preserves the three point totals for a task precisely when the changes in head wins on the three directed edges equal a common integer $z_t$. Its change in the number of preferences for the higher profile is $z_t+z_t-z_t=z_t$.

**Theorem J3.** It is NP-complete to decide whether recorded machine votes can be selected to preserve both the full Bradley–Terry likelihood in every task and the mean across tasks of the within-task fraction favoring the higher profile. This holds with two judges who each already preserve every task likelihood. Ballots can be listed explicitly in complete three-comparison blocks, with strict transitive choices in every block for the human and both judges. Every task can have a finite fit and a strict common score order. The variant restricted to selecting a single judge for each whole task is also NP-complete.

No direct overrides are allowed. This is a different difficulty from choosing a small subset of a large judge pool in the main study. With two given judges and all likelihoods fixed, omitting the mean condition leaves independent local intersection tests. With equal task sizes the mean adds only a simple bounded sum. The result below concerns varying task sizes. It uses established prime-denominator methods [5] and is related to exact searches over restricted multisets of unit fractions [6].

**Proof.** The requirements are checkable in polynomial time. The rational sum has polynomial bit length, for example using the product of all task sizes as denominator. By the cyclic identity the remaining condition after score matching is
$$
\sum_t z_t/m_t=0. \tag{J7}
$$
The corresponding formula for pooling the individual comparisons is just $\sum_t z_t=0$.

**Ballot construction.** In a group of three blocks, let the human vectors be $100$, $010$, $001$ and consider instead the vectors $110$, $011$, $101$, in that order. Every vector describes a transitive ranking since the only cycles are $000$ and $111$. The change adds one head win along each edge. In a task of $m>3a$ blocks, use $a\ge1$ disjoint copies of this group, give the first judge the human votes and the second judge the changed votes. Fill remaining blocks for all three parties with the order $E>G>I$. For per-ballot selection the feasible changes retaining scores are exactly $z\in\{0,\ldots,a\}$. The only switches are $a$ available unit increases per edge, and changing whole groups realizes every listed value. Either endpoint uses just one judge. To force $z=-1$, use one group with the human vectors $110,011,101$ and both judges using $100,010,001$, then the same padding. Each three-block group gives three points to each profile before and after the changes. The common padding gives strictly increasing scores. Every pair has wins in both directions in the first group, so the centered Bradley–Terry fit is finite and unique. The two judges preserve the human likelihood separately in each task.

**Encoding.** Use Karp's three-dimensional matching [7] in its exact-cover form. The elements belong to three equal disjoint sets and each input triple contains one element from each. The objective is to cover each element exactly once. Give each of the $n$ elements a distinct prime $p_i>n+r+16$, where $r$ is the number of input triples. The first $n$ such primes are polynomially bounded and can be found by sieving the first $2n+r+16$ primes [5, Corollary 1] and discarding the small ones. Include a forced task with $m=p_i$ for each element. For each triple $S$ write $P=\prod_{i\in S}p_i$. Choose $q>P$ satisfying
$$
q(P/p_i)\equiv1\pmod{p_i}\qquad(i\in S),
$$
and divisible by none of the other element primes. The three residues specify one solution $q_0$ with $1\le q_0<P$ by the Chinese remainder theorem. Of the $n+1$ candidates $q_0+kP$ for $1\le k\le n+1$, each outside prime excludes at most one. Thus a suitable $q$ exists and $q<(n+2)P$. Define
$$
a=\frac{q\sum_{i\in S}(P/p_i)-1}{P}.
$$
This is an integer by the congruences, with $1\le a<q/4$ since $q>P$ and the primes exceed 16. Create two optional tasks for $S$. Use $m=Pq$ and $z=x_S\in\{0,1\}$ in the first, $m=q$ and $z=y_S\in\{0,\ldots,a\}$ in the second. All tasks meet the padding requirement. The largest task size is polynomial even with explicit ballots because each $P$ uses only three primes.

For an exact cover use $x_S=1,y_S=a$ on each selected triple and zero otherwise. Indeed $1/(Pq)+a/q=\sum_{i\in S}1/p_i$, so the forced tasks cancel these terms in (J7). All choices are endpoints and use only one judge per task. Conversely, multiply (J7) by $p_i$ and reduce modulo $p_i$ after canceling that factor from denominators containing it. All remaining denominators are invertible there. The forced task for element $i$ contributes $-1$, each incident first task contributes $x_S$ by the choice of $q$, and every other task contributes zero. Thus $\sum_{S\ni i}x_S\equiv1\pmod{p_i}$. As $r<p_i$, the count is exactly one. This proves necessity even for arbitrary choices from row to row. $\square$

**Precision matters.** The hardness concerns exact equality. For additive error $\varepsilon>0$, round each attainable within-task change $z_t/(3m_t)$ to the nearest multiple of $\varepsilon$. A sum table over tasks now needs only $O(T/\varepsilon)$ possible integer totals for $T$ tasks and $0<\varepsilon\le1$. Keep one predecessor with minimum direct human use at each total if a budget is imposed. Assume at least one feasible profile-preserving choice under the budget. Pick the nearest-to-zero retained total within budget. Each mean changes by at most $\varepsilon/2$ under rounding, so the achieved absolute error is within $\varepsilon$ of the best possible. This procedure keeps all within-task likelihoods exact.

## Interpretation and verification

Preserving the two means in [1] permits different answers at the level of a task, an output or a single preference. Jha [8] already illustrates that different human pools can give the same six-model ranking with substantial item disagreement. Here we require a selection from recorded automated choices on exactly the same observations. We give bounds for stronger targets including full likelihoods and the published task-average statistics. Neither that distinction nor this targeted search establishes priority.

These are deterministic results on the comparative arm. Yang et al. report an advantage of comparative over rubric judgments in recovering the prompted order. We reproduce their comparative means and leave the rubric contrast, bootstrap, time comparisons, mixed profiles and length-inversion follow-up unevaluated. The source documents a strong association of intended quality with length [1, Appendix A.2]. Its completed assignments involve repeated evaluators and some repeated outputs. A fit on fixed ballots may be identical even when resampling, subgroup comparisons, or out-of-sample decisions would differ. No legal-quality, lawyer-competence or cross-model ranking conclusion follows. The original authors describe their ethics review and reuse terms in Appendices C.3 and A.7.

The [extremum search](judgment/sharp.py) was rerun with a different task order, direct ballot recursion, an explicit midrank calculation and a finite-fit restriction. The same table resulted. The converter separately realizes both endpoints on the original machine ballots. The [offline calculation](judgment/solve.py) and [independent algorithm check](judgment/retest.py) use only aggregated evidence. A separate ballot recursion verifies the local formulas. A second search first groups equal task sizes and works with reduced rational residuals. The two methods agree on minimum costs and disagreement endpoints. Exhaustive selectors check (J5) for 729 three-vertex graphs, 15,625 four-vertex graphs and four paths with repeated arcs. The [reduction tests](judgment/hardness.py) check transitive blocks and 576 finite set systems, including all 256 instances with three parts of size two. These tests support internal reproducibility. The proofs carry the universal claims. Reconstruction of the joins, graph census and panel counts requires the [pinned converter](judgment/extract.py). See the [reproduction guide](METHODS.md) and [reuse ledger](SOURCES.md).

## References

1. Russell Yang, Ruishi Chen, Pierce Kelaita, Riya Ranjan, Sibo Ma, Charles Dickens, Matthew Guillod, Megan Ma and Julian Nyarko (2026). [JudgmentBench: Comparing Rubric and Preference Evaluation for Quality Assessment](https://arxiv.org/abs/2605.25240v5). [NeurIPS, Evaluations and Datasets](https://openreview.net/forum?id=AkC78nUjam). See Sections 3–4, Appendices A.2, A.3, A.5, A.7 and B.1, and Table 10.
2. David Ababio Awuni et al. (2026). [Who Judges Matters: Measuring Family-Conditioned Preference in LLM-as-Judge Panels](https://arxiv.org/abs/2609.17857v1).
3. Guneet Kohli (2026). [Nine Judges, Two Effective Votes: Correlated Errors Undermine LLM Evaluation Panels](https://arxiv.org/abs/2605.29800v2).
4. MIT OpenCourseWare (2010). [Introduction to Minimum Cost Flows](https://ocw.mit.edu/courses/15-082j-network-optimization-fall-2010/resources/mit15_082jf10_lec13/), Network Optimization, Lecture 13.
5. Dominik Wojtczak (2018). [On Strong NP-Completeness of Rational Problems](https://arxiv.org/abs/1802.09465v1), Corollary 1, Lemma 1 and Theorems 4–5.
6. Greg Martin and Yue Shi (2021). [An Algorithm for Egyptian Fraction Representations with Restricted Denominators](https://arxiv.org/abs/2107.05076v1), Theorem 2.2.
7. Richard M. Karp (1972). [Reducibility among Combinatorial Problems](https://doi.org/10.1007/978-1-4684-2001-2_9).
8. Anik Jha (2026). [Whose Gold? Annotator-Pool Disagreement Is Large at the Item Level, and Hidden by Small Leaderboards](https://arxiv.org/abs/2608.15980v1), Figure 1 and Table 1.
9. Nikolaj Tatti (2017). [Tiers for peers: a practical algorithm for discovering hierarchy in weighted networks](https://doi.org/10.1007/s10618-016-0485-7). [Open manuscript, Section 3.2](https://arxiv.org/abs/1903.02999v2).
