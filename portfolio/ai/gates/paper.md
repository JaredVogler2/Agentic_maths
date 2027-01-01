# How resource limits can reverse an agent comparison

## Abstract

A service can count a successful interaction only if it uses sufficiently few messages and tool calls. How large a reversal of the overall success comparison can such a rule produce? We allow any coordinatewise nonincreasing acceptance probability and bound its variation across tasks by $\eta$. For finite records the sharp lead is a constant plus a sum of terms $\min(1,a_j\eta)$, where the $a_j$ are integer increments in matching cost. Every admissible list occurs with one resource and distinct integer ranks. With one trial per task per arm we determine the minimum number of tasks, including the cases in which a second resource saves a task. Joining the two endpoint comparisons by a straight line can understate the sharp lead by a quarter of the reference successes. The text analysis covers 1,824 historical telecom opportunities and 776 banking opportunities evaluated in 2026. In banking, Claude Opus 5 has 189 successes against 156 for Opus 4.7. Limiting credit to runs with at most 23 assistant tool calls reverses the counts to 44 and 101. The largest possible lead for Opus 4.7 under any common monotone rule on the four measured resources is 61. For two December 2026 voice submissions, requiring an Interaction quality pass turns a three-task deficit into a lead of at least 73. This holds for every within-cell pairing of task and quality records, even with unresolved ratings assigned adversely. Ignoring nonresponse, no common monotone rule on the other four flags and the exact issue share forces a reversal without a penalty for unscored Generation. Leading both overall and on shared successes requires a penalty cap above 8/61. These are retrospective bounds on fixed outcomes.

## Why one success rate is insufficient

An operations team may tolerate a long service exchange for a complicated request while expecting a short exchange for a routine one. Two choices enter the comparison. One is how to trade a tool call against another turn of dialogue. The other is whether requests at the same resource use should receive the same credit across tasks.

We avoid specifying a conversion rate by comparing under every monotone rule on the recorded resources. A success at a given resource vector can receive no more credit than a success using weakly less of every resource on the same task. At one endpoint a single rule applies to every task. At the other each task can have its own rule. We derive the sharp sensitivity curve joining those endpoints and test which comparisons actually change in public agent data.

This approach has an important boundary. A recorded success that took 25 calls can lose credit under a cap of 23. The record cannot tell whether a system informed of that cap would have found a shorter route.

### Prior work

Kapoor and coauthors argue that agent evaluations should control costs and consider accuracy and cost jointly. Han and coauthors' RideWay assigns an efficiency discount to successful trajectories using excess tool calls and user-facing turns. Wu and coauthors' EcoAgent-Bench specifies priced actions and explicit budgets during a task. Huang shows that a linear price on agent cost changes the selected system on a common set of $\tau^2$-Bench tasks. Our question concerns an entire class of post hoc rules applied to a fixed set of runs.

Multivariate stochastic order and its transport characterizations have a substantial history, including Strassen and the dominance checks of Range and Østerdal. Rioux and coauthors apply multivariate transport to benchmarking models. Müller and Wiesel develop parameterized relaxations of stochastic dominance. Their Lemma 5.5 supplies a general transport duality that includes our first formula. The matching sequence is also established. Rosenmann discusses the cardinality assignment sequence and its concavity for maximization. We give a self-contained reduction for the resource question. Our proposed contributions are the one-resource inverse characterization, the minimum number of tasks needed for each list, sharp bounds on interpolation error and a finite audit of benchmark panels. We make no claim to a new general matching algorithm.

## Reference and comparison arms

Consider the same number $N$ of trial opportunities in two arms. In the reference arm A let $n$ be the number of successes, indexed by $i$, with task label $t_i$ and resource vector $r_i\in\mathbb R^d$. In B let there be $m$ successes indexed by $j$, with label $u_j$ and resources $s_j$. Failures always receive zero. A rule $g_t(r)$ is the credit probability for a success on task $t$ with resource vector $r$.

For $0\leq\eta\leq1$ impose

$$
0\leq g_t(r)\leq1,\qquad
r\leq r' \Longrightarrow g_t(r)\geq g_t(r'),\qquad
|g_t(r)-g_u(r)|\leq\eta.
$$

The order compares coordinates separately. The last bound holds for every pair of tasks at the same resource vector. The score uses the same function for both arms. Define the largest lead, in expected credited successes, by

$$
D(\eta)=\sup_g\left[\sum_{i=1}^n g_{t_i}(r_i)-
                            \sum_{j=1}^m g_{u_j}(s_j)\right].
$$

For $N>0$, divide by $N$ to obtain a difference of rates. The always-closed rule ensures $D\geq0$. Thus $D(0)=0$ means B weakly beats A under every common rule. A positive value exhibits an admissible rule favoring A. We deliberately report the direction challenging an overall lead by B.

At the endpoints the optimizing rules can be deterministic. Indeed thresholding the credit values by a common uniform random variable gives monotone zero-one functions, preserving equality across tasks when $\eta=0$. Some threshold performs at least as well as the average. At intermediate $\eta$, the bound concerns probabilities. For a deterministic rule, any $\eta<1$ would force equality across tasks. The distinction matters when interpreting interpolation between endpoints.

## An exact matching formula

Draw an edge from successful A record $i$ to successful B record $j$ if $s_j\leq r_i$. In words, the B record uses no more of any resource. Let $c_{ij}$ be zero for the same task and one otherwise. For a matching $M$ let $c(M)$ be its number of cross-task edges.

**Theorem 1.** For every $\eta\in[0,1]$,

$$
D(\eta)=\min_M\{n-|M|+\eta c(M)\}.
$$

**Proof.** On an edge the A credit minus B credit is at most $\eta c_{ij}$ by monotonicity followed by the task bound. An unmatched A success contributes at most one. Ignoring unmatched B successes gives the claimed upper bound for each matching.

Conversely maximize the weight of a matching with edge weights $1-\eta c_{ij}$. The bipartite matching linear program has an integral optimum. To recall why, orient every edge from A to B and negate the B rows of the vertex-edge incidence matrix. In a square submatrix a column with at most one nonzero permits determinant expansion. If each column has two nonzeros their sum is zero, giving dependent rows. Thus the matrix is totally unimodular, and unit capacities give integral vertices.

By duality there are nonnegative potentials $\alpha_i,\beta_j$ minimizing $\sum_i\alpha_i+\sum_j\beta_j$ with $\alpha_i+\beta_j\geq1-\eta c_{ij}$ on each edge. They can be clipped to one. Set

$$
g_t(r)=\max\left(\{0\}\cup
  \{1-\alpha_i-\eta\,\mathbf{1}\{t_i\ne t\}: r\leq r_i\}\right).
$$

Increasing resources deletes candidates. Each candidate changes by at most $\eta$ when the task changes. On an A record the credit is at least $1-\alpha_i$. At a B record each candidate is bounded by $\beta_j$ because it comes from an incident edge. The lead is at least $n-\sum_i\alpha_i-\sum_j\beta_j$, the proposed minimum. $\square$

The same result follows from the transport duality of Müller and Wiesel. Include a failure point $\bot$ and set the directed cost from $\bot$ to any record to zero and from a success to $\bot$ to one. For successes $(t,r)$ and $(u,s)$ the cost is $\eta\,\mathbf{1}\{t\ne u\}$ if $s\le r$, and one otherwise. This cost satisfies the triangle inequality by transitivity of the resource order and the triangle inequality for task mismatches. Setting the potential at $\bot$ to zero gives the credit constraints on the recorded points. The same maximum formula as in the direct proof extends them to unobserved points using every recorded success as a candidate. A full assignment of the $N$ equally weighted opportunities, with failures included, recovers the partial matching optimum after multiplying by $N$.

A useful extension replaces $\eta c_{ij}$ by any task pseudometric $\rho(t_i,u_j)\leq1$ and imposes the same pairwise bounds on the rule. The proof uses the triangle inequality in the extension formula. The integer structure below is specific to a common price for every task mismatch.

### The integer increments

Let $m_0$ be the largest matching using only same-task edges and $m_1$ the largest matching without that restriction. Let $C(k)$ be the smallest number of cross-task edges in any matching of size $k$, including $C(0)=0$. For $K=m_1-m_0$ define

$$
a_j=C(m_0+j)-C(m_0+j-1),\qquad j=1,\ldots,K .
$$

**Theorem 2.** These increments are positive integers in nondecreasing order, with sum $S=C(m_1)\leq m_1$. The entire curve is

$$
D(\eta)=n-m_1+\sum_{j=1}^{K}\min(1,a_j\eta).
$$

In particular $D(0)=n-m_1$ and $D(1)=n-m_0$. The endpoints and the curve determine the list uniquely.

**Proof.** Compare optimal matchings of sizes $k-1$ and $k+1$. In their symmetric difference each component is an alternating path or cycle. The larger matching has a net surplus of two edges, so at least one component gives it a surplus of one. Swap membership along such a component. The two resulting matchings have size $k$ and preserve total cost. Hence $2C(k)\leq C(k-1)+C(k+1)$. Costs vanish up to $m_0$ and increase by at least one at the first subsequent step, proving the increment properties.

By Theorem 1 we minimize $n-k+\eta C(k)$. There is an optimum with $k\geq m_0$. Each additional edge changes this objective by $-1+\eta a_j$. Since these differences are nondecreasing, take the negative ones and any desired adjacent ties. Rearranging gives the formula. At each interior breakpoint $1/h$ the drop in slope divided by $h$ counts increments equal to $h$, for $h\geq2$. The endpoint difference gives $K$ and hence the remaining number equal to one. $\square$

The increment $a_j$ counts extra cross-task pairs needed to gain one matched success, including the cost of rearranging earlier pairs. It can exceed one. There is an initial slope $S$ just to the right of zero. This quantifies how heavily a favorable pooled comparison relies on interchangeability across tasks.

## Inverse characterization and the cost of linear interpolation

**Theorem 3.** Fix $0\le m_0\le m_1\le \min(n,m)$, all integers. Every nondecreasing list $a_1,\ldots,a_K$ of positive integers with $K=m_1-m_0$ and $S=\sum_i a_i\le m_1$ is realized by a panel with a single resource and one trial per task in each arm. All $n+m$ successful records can have distinct integer resource ranks.

The minimum number of tasks under this one-trial requirement is $\max(n,m)$ apart from the following exceptions, which need one additional task.

- With one resource, the exception is $n=m=m_1$ and $S=K>0$.
- With two or more resources, the exception is $n=m=m_1$ and $S=K=1$.

These counts refer to the common task list, allowing the empty panel when both counts vanish. Failures fill any unused trial slots.

A second resource can therefore reduce the number of tasks only when both arms are perfectly matched, all positive increments are one and at least two such increments occur. The construction produces a new panel. It gives no guarantee that aggregating measured resources in an existing panel preserves its curve. The appendix proves the result. The main difficulty on a line is that records from different blocks can match. A bound on the sum of their resource differences controls every such matching.

### Sharp sensitivity between the endpoints

Let $L(\eta)=(1-\eta)D(0)+\eta D(1)$. This straight line is the most one can gain by randomizing between the best common rule and the best unrestricted rule with probabilities $1-\eta$ and $\eta$. Pointwise variation of at most $\eta$ allows more general rules.

For $S>0$, Theorem 2 gives

$$
\begin{aligned}
0\leq D(\eta)-L(\eta)
&\leq\min\{K(1-\eta),\eta(S-K)\},\\
\max_\eta(D(\eta)-L(\eta))
&\leq K(1-K/S)\leq S/4\leq n/4 .
\end{aligned}
$$

The two upper lines follow from bounding each capped term by one and by $a_j\eta$ respectively. They cross at $K/S$. When $S=0$ the curve is constant.

More precisely, for fixed $K,S>0$ write $S=qK+r$, $0\leq r<K$. The pointwise upper envelope is realized by $K-r$ copies of $q$ and $r$ copies of $q+1$. The pointwise lower envelope is realized by $K-1$ ones and one copy of $S-K+1$. To prove this, the function $a\mapsto\min(1,\eta a)$ is concave. Moving one unit from a larger to a smaller entry whose values differ by at least two cannot reduce the sum. Repeating gives the balanced list. In the opposite direction, moving units into a largest entry until every other entry equals one cannot increase the sum. Both lists are realizable by Theorem 3.

**Two tasks suffice for equality.** Both arms have two successes, at low and high use of a single resource. The tasks in that order are 0 and 1 for A and 1 and 0 for B. The only same-task edge leaves one A success unmatched. Matching both successes requires two cross-task edges. Thus $D(\eta)=\min(1,2\eta)$. At $\eta=1/2$, assign low-resource credit $(1,1/2)$ and high-resource credit $(0,1/2)$ in task order. The lead is one against an endpoint interpolation of $1/2$. The gap is exactly $n/4$.

## Audit design and implementation

For each successful recorded run we count assistant messages, user-simulator messages, assistant-requested tool calls and simulator-requested tool calls. Message counts include recorded opening messages. Multiple calls requested in one message count separately. The user is simulated, so the counts represent logged interaction burden. They do not measure a person's effort, dollars, latency or unique completed actions.

We use a minimum-cost augmenting path algorithm to compute all $C(k)$. Starting with an optimal size-$k$ matching, forward edges cost zero or one and reverse matched edges cost the negative of their original cost. A least-cost augmenting path yields an optimal size-$(k+1)$ matching. This follows by decomposing the difference to an optimal larger matching into residual walks in the unit-capacity source-to-sink network. The net increase of one gives one path and cycles. A negative-cost cycle would contradict optimality at size $k$. The script uses repeated relaxation to handle negative reverse costs.

### An independent integer check

For $\eta=p/q$, multiply credits by $q$. Create one indicator node for each success at levels $1,\ldots,q$. Selecting level $\ell$ implies selecting every lower level. Across each edge, selecting A level $\ell$ implies selecting B level $\ell-pc_{ij}$ whenever that level is positive. Selected A nodes contribute $+1$ and selected B nodes $-1$. To maximize this score, connect the source to each A node and each B node to the sink with capacity one. Give each implication capacity $qn+1$. A minimum cut respects all implications because the empty selection costs only $qn$.

Selected levels yield feasible point credits after division by $q$. To extend them globally, substitute the A credits for $1-\alpha_i$ in the extension from Theorem 1. This cannot decrease their advantage. Hence the independently constructed gates furnish lower witnesses. At every reported breakpoint the witness equals the matching upper bound. Between consecutive breakpoints the same matching is optimal at both ends. Interpolating the endpoint gates preserves monotonicity and the interpolated task bound, proving equality throughout the interval. These checks avoid floating-point agreement as a stopping criterion.

## Results from two text releases

### Panels

The historical 2025 panel uses the original policy as A and the workflow document as B under the same default interactive mode in the telecom domain of $\tau^2$-Bench. Each arm has $114\times4=456$ slots, separately for GPT-4.1 and o4-mini. All four files contain the same embedded task records. Within each model the agent and simulator configuration records agree across the two policies. The original paper reported a workflow improvement. Our question is whether that lead survives resource adjustment.

The transfer panel uses the 2026 banking-knowledge AllTools results for Claude Opus 4.7 as A and Opus 5 as B. The evaluation dates in the metadata are July 23 and August 3 respectively. Each arm has $97\times4=388$ scored slots, matching embedded tasks, the GPT-5.2 simulator and a version 1.0.1 protocol. All four reported reliability summaries per arm were reconstructed from rewards. Two other GPT files examined had two and 41 missing rewards among 388 slots and were excluded. The transfer compares model versions, so it does not isolate a policy-document intervention.

Both releases use four recorded trial labels per task. A companion study of third-attempt recovery uses 1,300 of the same scored text runs, including 912 default-policy telecom and 388 Opus 5 banking runs. The two audits answer different questions on partly shared evidence. Matching two successes is a mathematical certificate of an aggregate inequality. It does not assert that their simulated users or random draws were the same. No pooled estimate across releases is used.

### The sharp lead curves

| Panel | A successes | B successes | $m_0$ | $m_1$ | $C(m_1)$ |
|:--|--:|--:|--:|--:|--:|
| GPT-4.1 telecom | 156 | 236 | 74 | 156 | 94 |
| o4-mini telecom | 192 | 271 | 103 | 173 | 75 |
| Opus banking | 156 | 189 | 21 | 95 | 76 |

The nonzero increments have counts $(71,10,1)$ at sizes $(1,2,3)$ for GPT-4.1. The corresponding counts at sizes $(1,2)$ are $(65,5)$ for o4-mini and $(72,2)$ for banking. Thus for GPT-4.1,

$$
D(\eta)=71\eta+10\min(1,2\eta)+\min(1,3\eta).
$$

At $\eta=1/2$ this gives $46.5$ expected credited successes, against $41$ from linear interpolation. The discrepancy is 5.5 out of 456 opportunities. Theorem 3 permits larger gaps. Their prevalence is unknown.

| Panel | $D(0)$ | $D(0.10)$ | $D(0.25)$ | $D(0.50)$ | $D(1)$ |
|:--|--:|--:|--:|--:|--:|
| GPT-4.1 telecom | 0 | 9.4 | 23.5 | 46.5 | 82 |
| o4-mini telecom | 19 | 26.5 | 37.75 | 56.5 | 89 |
| Opus banking | 61 | 68.6 | 80 | 99 | 135 |

For GPT-4.1, a common rule can never favor the reference policy. Every one of its 156 successes can be matched to a different workflow success using no more of any resource. Every such full matching changes tasks at least 94 times. The fully task-specific bound of 82 follows from only 74 same-task matches. Without using any resources, task-specific weighting alone gives an advantage of at most 12. The two remaining comparisons give 11 and 36 respectively when resource use is ignored.

![The left panel divides maximal leads by the number of slots per arm. The right panel credits banking successes with assistant tool counts below or equal to the displayed cap. The vertical line marks 23 calls.](figures/gates.pdf)

### Can ordinary limits realize the effect?

A single cap on simulator-requested tools of one call accepts 35 original and 17 workflow successes for o4-mini. Under arbitrary common monotone rules the sharp counts are 36 against 17, a lead of 19. A single cap on assistant-requested tools alone gives the original arm no positive lead in this telecom comparison.

In banking, a cap of 23 assistant tool calls accepts 101 Opus 4.7 successes and 44 Opus 5 successes. At 23 calls, 29 tasks favor Opus 4.7, eight favor Opus 5 and 60 tie. A cap of 22 accepts 97 and 40, giving the same lead of 57. A cap of 20 gives 78 versus 35 and a cap of 30 gives 120 versus 89. The 23-call value illustrates one maximizing threshold selected after inspecting the panel. Every integer cap from 2 through 41 gives Opus 4.7 a strictly larger credited count. No other nonnegative integer cap does.

For an ordinary rectangular rule all four counts must respect separate caps. Its exact best reference leads are 0, 18 and 57 across the three comparisons. To enumerate the possibilities it suffices to try caps at A coordinates. For any rectangle accepting an A success, shrink each cap to the largest value of that coordinate among accepted A records. All accepted A records remain, and no additional B record enters. The empty rule covers the remaining case. The implementation intersects bit sets and merges identical selections. Arbitrary common downsets can improve over the best rectangle by one run for o4-mini and four runs for Opus.

### Sensitivity to deleting observations

We remove each task and all its trials from both arms, repeating the common-rule maximum. For GPT-4.1, 112 deletions retain the zero bound. Two leave a lead of one. For o4-mini all 114 deletions retain a positive lead from 16 to 19. All 97 banking deletions retain leads from 57 to 64. A separate historical test drops one trial label on every task, in turn.

| Removed label | GPT-4.1 endpoints | o4-mini endpoints |
|:--|--:|--:|
| 0 | 1, 60 | 14, 68 |
| 1 | 0, 63 | 15, 73 |
| 2 | 0, 61 | 10, 69 |
| 3 | 1, 68 | 18, 68 |

The ordering in each cell is $D(0),D(1)$ on 342 opportunities per arm. These deletion results show fragility in an exact zero while the broader gap between pooled and task-specific rules remains. They are sensitivity checks on a finite panel. They are not confidence intervals.

### Selecting a cap without the scored task

We also test a rule that selects a single resource coordinate and an integer limit to maximize the reference lead using all but one task. It scores the chosen cap on the withheld task only. Repeat for every task and sum the held-out counts. Break ties by the order in the resource definition, then by the smallest cap, allowing $-1$ for the empty rule. This separates cap selection from each scored task. The overall procedure and direction of comparison were chosen after inspecting the data.

For Opus, 93 of 97 folds choose at most 22 assistant tool calls and four choose at most 23. The held-out totals are 97 for Opus 4.7 and 44 for Opus 5. For o4-mini, 112 of 114 folds choose at most one simulator tool call and two choose at most six simulator messages. The totals are 34 versus 18. For GPT-4.1 the totals are zero versus one, with 113 folds selecting the empty rule. These counts come from overlapping training sets. They cannot be treated as independent replications.

With the 23-call limit fixed, at least 18 banking tasks must be removed to erase the reference lead. At least ten are needed to erase the uncapped lead in the opposite direction. These counts are exact. Sort each task's contribution to the given lead in descending order and find the shortest prefix whose sum reaches it. No other deletion of the same size can reduce the lead further.

## Can summaries alone force a reversal?

Two December 2026 voice submissions provide an unusually close comparison. On the same 900 opportunities, Gemini Live 1 (A) records 792 task successes and GPT Live 1.2 (B) records 795. Their public trial summaries identify tasks. Their separate quality summaries identify simulations. How much of a comparison survives without linking the two?

We use the two most recent full-frame entries in the pinned $\tau^2$-Bench voice-v2 manifest, submitted December 16 and 13. Six languages cross three service domains with 50 tasks per cell and one trial per task. Cell replaces task as the permitted rule label. The [pinned manifest](https://raw.githubusercontent.com/sierra-research/tau2-bench/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions/manifest.json) uses submission dates. Actual evaluation dates may differ. The package specification requires a quality row for every scored call. We verify counts, labels and frame agreement, take this correspondence as given and allow **every within-cell bijection** independently in each arm. We never join by row position. This deliberately restricts the information used. The underlying run files may permit linkage.

**Scalar rule with missing links.** In a cell of $b$ calls with $s$ successful tasks and $p$ burdens at or below a cap, the sharp credited count lies between $[s+p-b]_+$ and $\min(s,p)$. These are the classical Fréchet bounds. More is true for an ordered burden. Assign A's successes to the largest burdens and B's to the smallest. Moving a success to a higher burden cannot increase its credit. Consequently this one assignment minimizes the lead for **all** admissible rules simultaneously, including ties. The opposite assignment maximizes it. When a burden has an independently allowed range, put it at the corresponding extreme first. Thus optimizing the two assigned panels gives sharp bounds $D^-(\eta),D^+(\eta)$ for every $\eta$. The lower bound is also the largest lead a single rule can guarantee before the linkage is known. This argument requires a total order.

### Which quality conditions matter?

Interaction passes with fewer than two adverse flags among five. Generation quality passes with issues on at most a quarter of eligible utterances, subject to coverage checks. Both are separate from task reward. We use the package's call-level verdicts across six languages. Ray and coauthors' earlier $\tau$-Multilingual paper reports a mean over Interaction components and an utterance-level Generation score excluding English. We require documented passes, then let every unresolved flag or unscored verdict resolve either way as a stress test. Requiring both passes preserves their observed association within quality rows. The table gives sharp A minus B differences in credited task successes, separately for each rule.

| Quality gate | Pass counts A / B | Lead with explicit passes | Lead allowing unresolved ratings |
|:--|--:|--:|--:|
| Interaction | 395 / 220 | 78 to 272 | 73 to 279 |
| Generation | 537 / 503 | $-74$ to 135 | $-166$ to 145 |
| Both | 246 / 133 | 26 to 195 | 16 to 203 |

For example, even with unresolved Interaction ratings assigned adversely, A must have at least 298 credited successes and B can have at most 225. Under a common gate the **three-success deficit becomes a lead of at least 73**. The credited lead stays at least 34 after deleting any one language. Removing telecom instead lowers the guarantee to $-4$. Deletions can also change the initial ordering.

**Does the lead persist on tasks both systems completed?** The trial summaries can be paired across arms by task while keeping all quality links hidden. Both systems succeeded on 732 tasks, only A on 60, only B on 63 and neither on 45. Restricting credit to the 732 shared successes still gives A a lead of **24 to 322** under Interaction. Generation alone gives $[-219,196]$ and requiring both gives $[-15,222]$. These ranges allow unresolved ratings to go either way. Each cell retains all 50 quality records because any could correspond to a shared success. Appendix B proves sharpness. This subset is selected using both outcomes and cannot predict comparative performance on new tasks.

The result depends on the definition of Interaction. We retain the two-flag failure threshold and remove each criterion in turn. Only removing nonresponse eliminates the guarantee. The interval becomes $[-197,15]$. Omitting the tool-misuse judgment gives $[77,291]$. Nonresponse is flagged in 224 A calls and 832 B calls. It combines missed turns, mean response latency above three seconds and failure to yield to an interruption. These counts cannot isolate the cause.

Let a success always earn $1-\lambda$ credit. Award the remaining $\lambda$ on passing Interaction, ignoring the nonresponse criterion with probability $\theta$. The two pass sets nest. Order calls by whether they pass both rules, pass only the relaxed rule or pass neither. At each endpoint one assignment works for all $\lambda,\theta\in[0,1]$. The sharp interval is

$$
\left[-3+(76-270\theta)\lambda,\quad -3+(282-264\theta)\lambda\right].
$$

With all criteria retained, a strict reversal is possible above a discount of $1/94$ and forced above $3/76$, just under 4%. With full discount it is forced exactly when $\theta<73/270$. Allowing separate credit rules by cell on the scalar number of adverse flags yields $D^-(\eta)=73+23\eta+42\min(1,2\eta)$ and $D^+(\eta)=279+17\eta$ under the same uncertainty about linkage and flags.

![December voice comparisons. Bars give sharp ranges over missing links and unresolved ratings. The last two rows omit one Interaction criterion. Above the curve on the right, A leads strictly under every permitted completion.](figures/voice.pdf)

### How much detail must be retained?

For both quality passes together, pooling all 900 calls before bounding the lead gives $[-5,226]$. Retaining only the six language groups gives $[10,207]$. Thus a benchmark can certify a reversal without publishing individual links. The second appendix shows why at most four groups suffice to retain the full lower bound for any one fixed binary gate.

Literal caps on the reported utterance field are less stable. Caps of 9 and 58 give intervals $[-201,-31]$ and $[11,21]$. The field counts judge units, with 11 zeros for A and 67 for B. Allowing just those zeros to represent unknown counts reduces $D^-(0)$ from 11 to zero. No common monotone rule on that field then guarantees a positive lead. These exploratory caps say little about speaking time.

The result is specific to the submitted packages. On the 13 cells without task errors in either October predecessor, the Interaction interval allowing unresolved ratings is $[-211,9]$, versus $[71,228]$ for December on the same cells. The recorded run conditions differ. The December GPT entry reports prompt tuning on public tasks, a different caller reviewer, resumed grading, possible retry resets and a local preparation stop over a speech-fidelity limit. We compare archived observations and cannot separate model, infrastructure and evaluation effects. The intervals describe missing linkage and rating resolution on a fixed frame. They carry no sampling or deployment guarantee.

### Can any other rule preserve the reversal?

Consider common monotone rules on the reported Interaction flags and the exact Generation issue share. The [policy frontier](UNLINKED.md) gives two tests for the December submissions. Ignoring both nonresponse and the fact that Generation was sometimes unscored, no such rule can guarantee a reversal, even allowing arbitrary interactions among the other four flags and the issue share. With no separate penalty for unscored Generation, a rule can guarantee a reversal exactly when the allowed change in credit for one nonresponse flag exceeds $1/166$.

If a policy ignores nonresponse, a penalty cap above $3/31$ for unscored Generation is necessary and sufficient for a guaranteed reversal overall. To lead both overall and on shared successes under a single rule requires a cap strictly above $8/61$. These are retrospective bounds on expected credit. Penalizing an unscored call expresses a service policy. It supplies no evidence about the quality of the missing answer.

[Theorem A](QUOTAS.md) characterizes when optimization over gates and hidden assignments can be exchanged for all panels in its model. In a related sensitivity problem with total cross-label cost $S$, keep only $h$ possible linkages to trace a curve of worst-case leads. The [finite coefficient](LISTS.md) determines the worst possible overstatement from the best such list to within one success. It is zero for $S<h(h+3)/2$, and asymptotic to approximately $1.48424 S/h^3$ as both $h$ and $S/h^3$ diverge. On the four-flag cell analysis of these particular submissions, just one nested linkage suffices for both curves.

## A held-out comparison with a service requirement

A [separate test](MOTION.md) uses three complete sets of 1,700 VLA-Arena simulations recorded in November 2026. A four-call limit selected on initial states 10–14 produced 7 credited successes against 1 for a fine-tuned Qwen system versus GPT-6 Astra. On the remaining states the result was 3–3. Without the limit Astra led 599 to 487. The [posted analysis plan](MOTION_PLAN.md) designated this comparison in advance. The secondary result differed when we counted simulator steps.

A subsequent question is how many of the stronger arm's successes can retain credit if a new rule must put the other system ahead by one expected success. With calls as the sole resource, the maximum over all common decreasing credit functions is about 34.04 of 1,201 on the pooled data. Adding steps as a second resource raises it to about 315.02. The [retention analysis](COVERAGE.md) gives sharp bounds under ties and equal-probability choices. A [second note](COVERAGE_COST.md) gives a grid algorithm for two resources and a four-resource hardness construction with distinct coordinates. The reported pooling results use hindsight.

## Verification and limitations

The offline replay tests 16,384 incidence-and-label cases, comprising every three-by-three incidence graph and all binary task assignments up to a global label swap. It compares shortest augmentations with all partial injections. For the inverse theorem it tests 8,010 one-resource constructions through matching size 12 and 435 two-resource examples saving a task through size 30. A separate dynamic program checks all 32,054 rank orders and labelings up to relabeling with one successful slot per task and arm, for one through five tasks. The replay also checks 283 separate two-coordinate block constructions, all 16 resource projections per empirical comparison and maximum-closure witnesses at every breakpoint. Input files are pinned by checksums. The original source audit was repeated, with no conversations included in the release.

For the voice extension the audit uses 1,800 December calls and an additional 1,300 October calls on complete cells. The text and voice subset contains 5,700 scores. The companion third-attempt study uses all 3,100 voice task scores analyzed here, bringing the total overlap to 4,400 records. Across the two studies there are 20,183 distinct scored records after adding a separate 5,100-episode simulation panel, including 1,708 mobile scores used only in the third-attempt study. Independent integer flow reproduces all 16 voice curves. Direct enumeration covers 6,561 small marginal panels at five variation levels. A separate enumeration checks 216 shared-success bounds and 17,496 three-row cases. The shared-success analysis and the comparison with October reuse the December observations.

The maximization can exploit task identities, rare combinations and the observed outcomes. A favorable witness demonstrates sensitivity. Selecting that witness for deployment and evaluating it on the same records would overstate the evidence. A prospective test should fix tasks or defensible task families, allowed rule variation and the resource definition before collecting fresh runs. Where a hard cap changes behavior, the system must be evaluated under that cap.

The resource vectors weight all messages or calls of a given type equally. A tool request can be inexpensive or burdensome, successful or erroneous. The model records gross counts. The comparison also gives zero to interrupted and unsuccessful attempts regardless of their resource use. A provider optimizing total cost over all attempts would need a different objective. Both 2026 model comparisons and the 2025 policy contrast are descriptive. Changes in software, tools, task definitions and simulator settings limit transfer to other releases.

An external review should first check whether pointwise credit variation is appropriate. If the operational policy randomly chooses between two whole rules at the start of a shift, the endpoint mixture has a direct interpretation. If task-specific exceptions arise independently at each burden level, the larger envelope can matter. A second question is whether a task pseudometric tied to service categories gives better guidance than a uniform mismatch price.

## Appendix A. Proof of Theorem 3

We first construct the resource levels and specify which pairs can match on the same task. We will assign the remaining task labels at the end.

For each increment $h\ge2$, create one A and one B success at each of the $h$ levels $0,1/(h-1),\ldots,1$. Give each A above zero and the B one level below it a common task of their own. This yields $h-1$ disjoint same-task edges. The difference between the resources on each edge is $1/(h-1)$. Matching the two arms by equal levels instead gives $h$ cross-task edges.

Write $u$ for the number of increments equal to one. For each such increment create a block of length one by adding a pair of records, one on each side at a shared level, using the distinct levels $i/(u+1)$ for $1\le i\le u$. Their task labels will differ. Add $m_1-S$ pairs at level zero, giving each pair its own shared task. The two arms now have identical resource multisets of size $m_1$ in $[0,1]$. Finish with $n-m_1$ isolated A successes at $-1$ and $m-m_1$ isolated B successes at 2.

The isolated records cannot participate in any match. The maximum cardinality is $m_1$. There are precisely $m_0$ eligible same-task pairs under the label assignment described below. To reach cardinality $m_0+j$ for $0\le j\le K$, match the $j$ shortest blocks by equal levels and use only the same-task edges elsewhere. The cross-task cost is $\sum_{i=1}^j a_i$.

### Why cross-block matches cannot lower the cost

Different blocks can interact on a line. To show they do not reduce that cost, put $\ell=K-j$. In any matching of size $m_1-\ell$, the total resource difference over its edges is at most $\ell$. Indeed it equals the sum of the $\ell$ unmatched B levels in $[0,1]$ minus that of the $\ell$ unmatched A levels there. Each matched difference is nonnegative. Among the positive differences on same-task edges, the smallest come from the longest blocks. All $h-1$ such edges within a block of length $h\ge2$ consume a total difference of one. Consequently at most $\sum_{i=j+1}^K(a_i-1)$ positive-difference same-task edges fit in a budget of $\ell$. If there are fewer than $\ell$ such blocks this already counts every available edge. Adding the $m_1-S$ remaining same-task edges and subtracting the resulting upper bound from the matching size gives exactly the claimed lower bound $\sum_{i=1}^j a_i$ on cost.

### How to reuse task labels

Assign the remaining labels without creating eligible same-task pairs. The $m_0$ previously specified labels are all distinct. The unassigned levels in ascending order are

$$
\begin{aligned}
A&:\quad (-1)^{[n-m_1]},\quad 0^{[K-u]},\quad v_1,\ldots,v_u,\\
B&:\quad v_1,\ldots,v_u,\quad 1^{[K-u]},\quad 2^{[m-m_1]},
\end{aligned}
$$

where brackets denote repetitions and $v_i=i/(u+1)$. Let $L$ be the length of the shorter list, reduced by one in the stated one-resource exception. Pair the first $L$ entries of A with the last $L$ of B in increasing order. In every pair the A level is strictly smaller. For pairs using two middle levels $v_i,v_j$, the index shift $j-i$ equals $\max(n-m_1,m-m_1)+K-u$, with an extra one in the exception. Otherwise strict order follows directly from the displayed lists. Give each pair its own task and use a separate task for each unused entry. None of these pairs is eligible. This uses $\max(n,m)$ tasks plus one in the exception. Ranking all records by level, with B before A at ties, preserves every comparison from A to B and produces distinct positive integer resources.

### Why the exceptions need an extra task

At least $\max(n,m)$ tasks are necessary. If $n=m=m_1$ and $S=K>0$, suppose only $m_1$ tasks are available. Every task then has one success on each side. A minimum-cost perfect matching uses $m_0$ same-task edges. Removing these pairs leaves identical task sets on both sides. No further same-task pair is eligible by maximality of $m_0$. On the line each residual task must therefore have strictly lower A use than B use. Summing contradicts the existence of a perfect matching on those residual records. For $K=1$ the single remaining record on each side must match on the same task, a contradiction in any dimension.

Finally let $n=m=m_1$ and $S=K\ge2$. For $i=1,\ldots,m_1$ put the B and A records at $(2i,2(m_1-i))$ and $(2i+1,2(m_1-i)+1)$, respectively. Only equal indices can match. Assign distinct tasks to the A records and cyclically permute their first $K$ labels on the B side, keeping all other labels in place. This realizes the required increments with exactly $m_1$ tasks in two coordinates. Additional coordinates can be constant. $\square$

## Appendix B. Comparing submissions without joining their records

This supplement gives the calculations for the voice transfer in the resource-limit study. Every gate assigns failed tasks zero. We measure leads in credited successes and use the same gate in both arms. The official task rewards stay fixed.

### Which summaries retain a sharp lower bound?

Fix one binary gate. In cell $t$ of size $b_t$ let $s_{At}$ and $s_{Bt}$ count task successes. Let $p_{At}$ be the number of definite passes of the gate, and $q_{Bt}$ the number of possible passes. If unresolved ratings can take either value, the sharp lower bound on A's lead is

$$
L=\sum_t [s_{At}+p_{At}-b_t]_+-\sum_t\min(s_{Bt},q_{Bt}).
$$

The first sum pairs A successes with nonpasses first. The second pairs B successes with passes first. The upper bound follows by reversing arms and negating. These are Fréchet intersection bounds within each cell, a special case of the two-variable bounds in Puccetti and Wang, equation (3.5). All bounds condition on the specified summaries alone. They neither assume independence nor claim that each permitted linkage could arise from the underlying simulator.

**Shared task successes.** Match the December trial summaries by language, domain, canonical task and trial index. Write $s_{11,t}$ for the number of tasks in cell $t$ on which both arms succeeded. Count credit only on those tasks. In the displayed formula replace both $s_{At}$ and $s_{Bt}$ by $s_{11,t}$, leaving $b_t$ and all gate counts unchanged.

To prove sharpness, fix one arm and a cell. Any $s_{11,t}$ quality rows can be assigned bijectively to the shared successes. The remaining rows can fill the remaining positions regardless of the other task rewards. At the lower endpoint for A, use the fewest available passes by assigning definite nonpasses and unresolved rows first, resolving the latter to fail. For B assign definite passes and unresolved rows first, resolving the latter to pass. These choices are compatible because the two arms have separate quality records. Reversing the choices attains the upper endpoint. For the conjunction, keep Interaction and Generation together on each quality row throughout. The extrema are for each gate separately.

| Gate on 732 shared successes | Explicit passes only | Unresolved ratings allowed |
|:--|--:|--:|
| Interaction | 29 to 315 | 24 to 322 |
| Generation | $-128$ to 186 | $-219$ to 196 |
| Both | $-5$ to 214 | $-15$ to 222 |

Entries give A minus B in credited successes. Allowing unresolved ratings, Interaction gives A at least 249 and B at most 225. Requiring both reduces these numbers to 128 and 143. Of these three gates only Interaction certifies a lead on this subset. The analysis does not establish which particular tasks would retain credit.

**Four-group calculation.** Return to the full cell success counts. Put $x_t=s_{At}+p_{At}-b_t$ and $y_t=q_{Bt}-s_{Bt}$. Then

$$
L=\sum_t\big([x_t]_++[y_t]_+-q_{Bt}\big).
$$

When replacing several cells by one group, all three quantities inside the brackets or linear term sum. For either vector $z=x,y$, the lost contribution of group $H$ is

$$
\sum_{t\in H}[z_t]_+-\left[\sum_{t\in H}z_t\right]_+
=\min\left(\sum_{t\in H}[z_t]_+,\sum_{t\in H}[-z_t]_+\right).
$$

A grouping preserves the full lower bound exactly when no group contains both strict signs of either vector. Partition by sign pair, assigning zeros to either sign. This uses at most four groups. Four can be necessary. Take four cells of four calls, two task successes in each arm per cell, and give the two arms pass counts $(1,1),(1,3),(3,1),(3,3)$ respectively. Every merger loses a positive contribution.

This compression concerns one fixed common gate and one endpoint. It can use the data to choose groups. A grouping need not preserve another gate, the opposite endpoint, the original cell labels for varying rules or any privacy guarantee. For the December conjunction of Interaction and Generation, with unresolved ratings allowed either way, the full lower bound is 16. Two sign groups preserve 16. Simply reporting Chinese airline separately from the other 850 calls gives 5. The three domain totals give $-5$.

### Why optimization commutes with the missing links

In each cell sort burdens in increasing order. For any nonincreasing credit rule, any $s$ successes earn at least the sum of the last $s$ credits and at most the sum of the first $s$. Assign A at the end and B at the beginning to attain the lower endpoint simultaneously for all rules, and swap for the upper endpoint. Tied burdens have identical credit. Let $H(g,w)$ denote the lead for rule $g$ and a feasible completion $w$ of the withheld links and unresolved burdens. A common minimizing completion $w_-$ gives

$$
\max_g\min_w H(g,w)=\max_g H(g,w_-)=\min_w\max_g H(g,w).
$$

Indeed $H(g,w_-)\le H(g,w)$ for each rule and completion. For the last equality take the maximum on both sides and use feasibility of $w_-$. The same ordered assignment works at every permitted variation $\eta$. This property need not hold for partially ordered burdens. Two incomparable burdens can each be preferred by an admissible rule. With one success to assign, neither location is uniformly worse.

This example rules out one assignment minimizing every rule. Optimizing the gate and taking the least favorable linkage can still commute. [Theorem A](QUOTAS.md) proves this for cell quotas and more generally for matroid bases. The [multidimensional analysis](UNLINKED.md) applies it to the December submissions.

For Interaction we resolve unknown flags adversely or favorably as appropriate. For the nested policy, removing nonresponse never reduces the set passing at a threshold of two flags. Setting unknown flags to zero simultaneously expands both pass sets, and setting them to one shrinks both. Order calls by passing the strict rule, passing only the relaxed rule or failing both. For each endpoint the sharp lead is the same affine mixture of the uncapped lead and the two hard-gate leads. The two triples are $(-3,73,-197)$ and $(-3,279,15)$. The mixture weights are $1-\lambda$, $\lambda(1-\theta)$ and $\lambda\theta$.

Holding task counts and the Interaction definition fixed, at least 73 changes of documented binary pass/fail verdicts are required to erase the strict guarantee in December, even after unresolved ratings are assigned adversely. Each change affects the lower bound by at most one. It suffices to turn 73 documented B failures into passes in cells where B has more task successes than possible passes, never exceeding this difference. The replay constructs such a tie. This calculation counts changes of recorded verdicts. One change of the scoring definition can alter many verdicts at once.

### A scalar dynamic program independent of matching

Consider either extremal assignment. Let $L$ be the number of distinct ordered burden ranks. Write $F_t(j)$ for the A minus B cumulative count of successes through rank $j$ in cell $t$, with $F_t(0)=0$. Define

$$
G(i,j)=\sum_t\max_{i\le x\le j}F_t(x),\qquad
S_k=\max_{0=i_0\le\cdots\le i_k=L}\sum_{h=1}^k G(i_{h-1},i_h).
$$

Here $i,j,x$ are integer cutoff indices. The value at zero variation is $d=\max_j\sum_t F_t(j)$, since a common nonincreasing credit is a mixture of common thresholds. For $k\ge1$ the value at $\eta=1/k$ is $S_k/k$.

To see this, round every credit $g$ to $\lfloor kg+U\rfloor/k$ with the same random $U$ uniform on $[0,1)$. This preserves monotonicity and the allowed variation of one grid step. Expected credit is unchanged, so a grid optimum exists. Each cell's grid rule averages $k$ threshold rules. Order the layers from highest required credit to lowest. At a given rank the number of accepting layers in any two cells differs by at most one. Equivalently, the largest cutoff in any layer is at most the smallest cutoff in the next layer. A violation admits a rank accepted through the higher credit level in one cell while the other cell rejects even at the next lower level. Conversely a layer-count difference of at least two yields such a violation. Thus the layers admit separating boundaries $i_h$ and each cell can maximize its cutoff separately within each band. This gives $S_k$ by adding the signed counts. Between observed ranks, use step functions with common breakpoints.

For intermediate $\eta>0$ put $j=\lfloor1/\eta\rfloor$ and $\delta=1-j\eta$. The exact value is

$$
D(\eta)=(\eta-\delta)S_j+\delta S_{j+1}.
$$

Write each credit as the integral of its threshold indicators at levels $y\in(0,1]$. Collect levels $y,y+\eta,\ldots$ for $0<y\le\eta$. Their count is $j+1$ on a set of length $\delta$ and $j$ on its complement. The same layer separation follows from the variation bound, giving the displayed upper bound by integration. Mixing the grid optima with probabilities $j(\eta-\delta)$ and $(j+1)\delta$ attains it. The probabilities sum to one and their weighted variation is $\eta$.

For $k\ge L$, $S_{k+1}=S_k+d$. Indeed $k+1$ bands must contain a zero-width band, removable at loss at most $d$. Conversely split a band at a maximizer of the common lead $d$. In each cell at least one half retains its original maximum, and the other is at least its value at the split. This adds at least $d$. Taking $S_0=0$, the multiplicity of $\min(1,k\eta)$ is $2S_k-S_{k-1}-S_{k+1}$ for $1\le k\le L$. The coefficients are nonnegative. Mixing rules makes $D$ concave as a function of the permitted variation, extended constantly beyond one. Hence $kD(1/k)$ is concave for positive $k$ by the perspective operation, with limit zero at zero. Equivalently, mix $k_1,k_2$ in proportions $w,1-w$ and apply concavity of $D$ with weights proportional to $wk_1,(1-w)k_2$. The second differences telescope to $S_j/j$ at every reciprocal variation after adding $d$. The recurrence for the best partition of $[0,j]$ takes the maximum over the preceding boundary. With running interval maxima the full computation uses $O(TL^2+L^3)$ arithmetic operations for $T$ cells and $O(TL+L^2)$ memory.

The replay independently calculates the entire curve by minimum-cost flow. In each cell a chain goes from higher to lower ranks at zero cost. At each rank cells can switch via a shared node at cost one. Each A success supplies one unit and each B success can absorb one. The shortest path cost is zero within a cell and one between cells whenever the destination rank is no higher than the source. Integer flows therefore reproduce the matching problem in the paper. This calculation uses the actual extremal order assignments. The dynamic program uses the cumulative intersection formulas.

## References

* V. Barres, H. Dong, S. Ray, X. Si and K. Narasimhan (2025). [τ²-Bench: Evaluating Conversational Agents in a Dual-Control Environment](https://arxiv.org/abs/2506.07982v1).
* S. Kapoor, B. Stroebl, Z. S. Siegel, N. Nadgir and A. Narayanan (2024). [AI Agents That Matter](https://arxiv.org/abs/2407.01502).
* Q. Han, B. Fang, M. Hou and C. Liu (2026). [RideWay: Benchmarking Efficient Task Completion for Tool-Using Language Agents](https://arxiv.org/abs/2609.17985v1).
* J. Wu, M. Gong, F. Cheng and Q. Zhao (2026). [EcoAgent-Bench: Evaluating Economic Decision-Making in Budget-Constrained LLM Agents](https://arxiv.org/abs/2608.05519v1).
* W.-J. Huang (2026). [What Does an LLM-Agent Leaderboard Rank Actually Compare?](https://arxiv.org/abs/2609.07785v1), Section V.D.
* S. Ray, E. dos Santos Paiva, R. Valenzuela, K. Narasimhan, K. Dhandhania and V. Barres (2026). [τ-Multilingual: Benchmarking Voice Agents Across Languages](https://arxiv.org/abs/2609.35820v1), Section 3.4.
* G. Puccetti and R. Wang (2015, revised 2025). [Extremal dependence concepts](https://arxiv.org/abs/1512.03232v3), equation (3.5).
* V. Strassen (1965). [The Existence of Probability Measures with Given Marginals](https://doi.org/10.1214/aoms/1177700153).
* T. M. Range and L. P. Østerdal (2019). [First-order dominance: stronger characterization and a bivariate checking algorithm](https://doi.org/10.1007/s10107-017-1213-9).
* G. Rioux, A. Nitsure, M. Rigotti, K. Greenewald and Y. Mroueh (2024). [Multivariate Stochastic Dominance via Optimal Transport and Applications to Models Benchmarking](https://arxiv.org/abs/2406.06425v1).
* A. Müller and J. Wiesel (2026). [Almost stochastic dominance via optimal transport](https://arxiv.org/abs/2607.28215).
* A. Rosenmann (2022, online). [Computing the sequence of k-cardinality assignments](https://doi.org/10.1007/s10878-022-00889-4).
* Sierra Research. [Historical task and trajectory archive](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/data/tau2/results/final) and [submission archive](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions). Exact source objects and checksums accompany the study.
