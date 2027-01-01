# The value of a third agent after two failures

## Abstract

After two attempts fail, is a third worth its cost? Given multiple trials per task and agent, one matching law across tasks can give different answers even with every pairwise label table fixed. We give sharp recovery bounds, identify which third-order measurements suffice and quantify the distance to break-even. In the June 2025 retail panel, recovery ranges from $86/185$ to $96/185$ under pairwise-uniform matching. The least total variation from product matching to half-value break-even is $3/32$ with those margins. In a 2026 banking panel some endpoints require more than mixtures of Latin squares. In a planned external check on AndroidWorld released in December 2026, the primary matched and product designs both favor stopping at a quarter price. One of 12 orders reverses under all missing-score completions. In an exploratory analysis, preserving the visible goal through stopping rules out every such reversal. We derive sharp bounds for any cascade length under a limit on mismatched requests and classify when common renaming can recover taskwise bounds. Separately, on 7,187 voice scores, withholding whole task families can reverse a fitted fallback decision. We identify precisely when a fourth attempt adds value under concentrated verifier misses and one optional audit. All effects concern finite replay designs. The logs do not establish how live retries or verifiers behave.

## What the evaluator needs to decide

Suppose a successful resolution is worth one unit. A third attempt costs $\lambda$ units whenever it is invoked, even if it fails. With perfect verification and a clean restart, invoking the final backup has positive expected incremental value exactly when

$$
q=\Pr(\text{third succeeds}\mid\text{first two fail})>\lambda .
$$

A small change in overall success can matter more among the cases that actually reach this decision. In the retail example below, changes in the final recovery rate span 5.41 percentage points under fixed pairwise tables. The corresponding span over all requests is only 0.55 points. A team deciding whether to buy another attempt incurs its cost on the smaller group.

The question arises in a retrospective evaluation where each task has several scored runs for each candidate. An evaluator can sample the trial labels independently, use the same label across models, or design a balanced replay across all tasks. Another evaluator may receive only a description of the pairwise matching tables. The two need to know which conclusions depend on further design choices.

We separate six questions.

1. What is the sharp interval of recovery rates under a specified amount of matching information?
2. Which additional measurements are sufficient to fix the answer, and how much change from product sampling can reverse a decision?
3. Do deterministic balanced schedules suffice on released agent benchmarks?
4. With one score per task and model, which fallback policies survive a release of only paired outcome counts?
5. When matched outcomes are known, how much could another backup or an audit help if a verifier overlooks failures in a few task families?
6. What if changing a trial label also changes the request? How much mismatch is needed to change a decision?

The first three questions concern multi-trial text panels. The next two address disclosure and verification in the voice panels. The last arises in a mobile benchmark with parameterized tasks. The analysis is conditional on recorded outcomes. If the evaluator controls the joint law and commits to independent sampling, the product answer is known. Bounds are useful for comparing designs and auditing whether a reported decision survives missing design information.

### Related work and the narrower contribution

Barres and coauthors introduced $\tau^2$-Bench and reported reliability over repeated trials. Rabanser and coauthors analyze agent reliability more generally. Teng-Ruei Chen distinguishes a single-commit decision from a hindsight union, derives the range compatible with the success marginals and describes product resampling of archived outputs. Josef Chen proves that pairwise error laws can leave the probability of universal failure undetermined. Ramachandra and Natarajan give sharp Bernoulli bounds under pairwise independence. The existence of nonintegral tristochastic arrays is established in the combinatorial literature, including Linial and Luria.

Here the observations are finite binary panels. A common trial-label rule simultaneously determines the joint law on every task. That restriction couples the attainable taskwise bounds. Conditioning on eligibility creates a fractional objective when the first pair is unrestricted. We study the shared-rule audit and its information and sensitivity calculations on text panels. The voice application uses the matched multilingual benchmark setting of Ray and coauthors. It gives a single certificate for the best guaranteed value at every price under four restrictions on policy information. The [extended voice analysis](AUDIT.md) then studies the additional value of a fourth attempt when errors can cluster by task. Related work on rerouting under weak verification includes [Chen (2026)](https://arxiv.org/abs/2607.08665v3). The general insufficiency of pairwise information and the geometry of the underlying polytopes are established results.

The mobile comparison connects to [covariate-aware transport](https://arxiv.org/abs/2502.01164v2), which can penalize cross-group assignments, and to [work on reliability of computer-use agents](https://arxiv.org/abs/2604.17849v1). Here the budget counts a request once if any labels used through stopping change class. The new calculations concern this stopping rule and the distinction between sharing a labeling convention across tasks and sharing one only within each task.

## From archived scores to a decision

There are $n$ equally weighted tasks and three models. For model $a$ and task $t$, let $f_{ta}(i)$ be one for a failed attempt with label $i$ and zero for a success. Labels belong to $\{0,\ldots,m-1\}$. Let $(i,j,k)$ denote labels of the first, second and last model, respectively. Select the task uniformly and a triple from one law $p$ independent of the task. The law may have dependent coordinates. The first two models are interchangeable for the final recovery calculation. Their order can matter for other costs.

Define counts in each cell by

$$
D_{ijk}=\sum_t f_{t1}(i)f_{t2}(j),\qquad
W_{ijk}=\sum_t f_{t1}(i)f_{t2}(j)(1-f_{t3}(k)).
$$

The first count is eligibility. The second counts rescues. With the ordinary inner product over the $m^3$ cells,

$$
q(p)=\frac{\langle p,W\rangle}{\langle p,D\rangle},\qquad
V_\lambda(p)=\frac{\langle p,W-\lambda D\rangle}{n}.
$$

Here $V_\lambda$ is the incremental value per original request. The calculation assumes that failures can be detected, earlier attempts do not alter a later one and backup cost does not vary across eligible requests. The score can be measured after the fact in a benchmark even when no live verification rule is available.

### Matching information

We distinguish three nested sets of laws.

| Class | Constraints on the label triple |
|:--|:--|
| U | Each coordinate is uniform. |
| B | U holds and the first two coordinates have the uniform product law. |
| P | All three pairs have the uniform product law. |

The independent product law belongs to all three sets. Identical labels belong to U alone for $m>1$. In P any two models have independent trial labels conditional on a fixed task. Their binary outcomes can still be associated after mixing tasks. No claim of statistical independence among the original agent runs is required.

**Example.** Take $m=2$ and four tasks indexed by the even-parity binary triples. On task $t$ each model fails only at the label in its own coordinate of $t$. Every label triple gives $D=1$. Under the uniform law on the four even triples the third attempt always fails on the eligible task. Under the uniform law on the four odd triples it always succeeds. Both laws are in P. The product law gives $q=1/2$. If one samples a single label and assigns the other two by permutations, the two sampled triples are complementary, one even and one odd. Every such schedule gives exactly $1/2$, so that shortcut can miss the entire range.

### Sharp shared-rule bounds

**Proposition 1.** Let $A x=b$, $x\geq0$ describe the relevant margin constraints in the scaled variables $x=m^2p$. Assume that $\langle x,D\rangle>0$ on the entire feasible set. A feasible witness $x_*$ with ratio $q_*$ certifies the lower endpoint if there is a vector $y$ such that

$$
A^\mathsf{T} y\leq W-q_*D,\qquad b^\mathsf{T}y=0.
$$

For the upper endpoint replace the right side of the first inequality by $q_*D-W$. Such witnesses exist at the endpoints. Every intermediate ratio is attainable.

**Proof.** The constraints define a compact polytope. The ratio is continuous there. The lower-end inequalities imply $\langle x,W-q_*D\rangle\geq b^\mathsf{T}y=0$ for each feasible $x$. Equality at the witness proves sharpness. Conversely, at a minimizing ratio the linear objective $W-q_*D$ has minimum zero. Finite linear programming duality gives the required vector. The upper endpoint follows with the reversed objective. Mixing endpoint laws continuously realizes the intermediate values. $\square$

The data checks require the stronger condition $\min_{ijk} D_{ijk}>0$. If some admissible laws never invoke the final backup, conditional recovery under those laws is undefined. Their incremental value per request remains zero. Our certificates do not extrapolate a conditional rate to them.

The optional optimizer works by repeatedly minimizing a signed linear objective at a candidate ratio, then taking the ratio at the resulting solution. It is a version of the standard Dinkelbach method. We use exact fractions to check the final constraints and do not depend on a numerical termination tolerance for the reported conclusions.

### What changes if the matching can vary by task?

This relaxation is useful when only per-task success counts are retained. Write $a,b,c$ for the failure fractions of the three models on one task. Write $d$ for the probability of the first two failures and $w$ for the probability of rescue on that task. Under U,

$$
L=\max(0,a+b-1)\leq d\leq H=\min(a,b),
\qquad (d-c)_+\leq w\leq \min(d,1-c).
$$

Use $[z]_{L,H}=\max(L,\min(z,H))$. With a separate law on each task, the lower endpoint is the ratio of summed $w$ to summed $d$ obtained by using $d=[c]_{L,H}$ and $w=(d-c)_+$ everywhere. The upper endpoint uses $d=[1-c]_{L,H}$ and $w=\min(d,1-c)$. This statement assumes positive denominators, guaranteed for instance by $\sum_t L_t>0$.

To see why the choices work for the entire panel, subtract $\rho d$ from each candidate numerator with $0\leq\rho\leq1$. The lower expression decreases up to $d=c$ and then increases. The upper expression increases up to $d=1-c$ and then decreases, allowing flat pieces at the extremes. The clipped choices therefore optimize the sum for every $\rho$, including the endpoint ratio. For B, simply set $d=ab$ in the same bounds on $w$.

Under P, put $d=ab$ and let $z$ be the all-failure probability. The eight binary outcome masses are determined by $a,b,c$ and $z$. Nonnegativity gives precisely

$$
\begin{aligned}
z_{\min}&=\max\{0,a(b+c-1),b(a+c-1),c(a+b-1)\},\\
z_{\max}&=\min\{ab,ac,bc,1-a-b-c+ab+ac+bc\}.
\end{aligned}
$$

Use $w=ab-z$ with the larger $z$ for the lower endpoint. All the event-level constructions lift to label laws. First sample the three binary outcomes, then sample each label independently and uniformly from the labels that give its sampled outcome. Empty sets correspond to outcomes with zero probability. Every required one-way or two-way product label margin is preserved. The taskwise envelopes can thus be attained under the relaxed rule. Simultaneous attainment under one shared law requires additional structure.

## Which third-order measurements matter?

Let $A$ encode all three pairwise tables, each fixed and jointly compatible. Suppose some feasible law is strictly positive and the fixed denominator $\langle p,D\rangle$ is positive. Without eligibility there is no conditional recovery probability. For a tensor $T$, take its third difference by comparing each of its three coordinates to the reference label $m-1$. For $i,j,k<m-1$, write

$$
\Delta T(i,j,k)=
\sum_{\epsilon\in\{0,1\}^3}(-1)^{\epsilon_1+\epsilon_2+\epsilon_3}
T(i_{\epsilon_1},j_{\epsilon_2},k_{\epsilon_3}),
$$

where $i_0=i$, $i_1=m-1$ and likewise for $j,k$.

**Proposition 2.** Pairwise tables identify $q$ precisely when $\Delta W=0$. After additionally observing linear summaries $\langle p,T_\ell\rangle$, recovery is identifiable for every possible set of summary values precisely when $\Delta W$ belongs to the span of the $\Delta T_\ell$.

**Proof.** A sum of functions of at most two coordinates has zero third difference. If the difference is zero, expanding at the reference labels expresses each entry using only such functions. Hence the null space of $\Delta$ is the row space of $A$. Membership in the stated span is sufficient by linearity. If it fails, there is a vector $h$ annihilated by all margin constraints and all observed summaries, with $\langle h,W\rangle\ne0$. A sufficiently small positive and negative multiple of $h$ can be added to the interior law. This preserves the observations and changes recovery. $\square$

If the decision price lies strictly inside the attainable interval, the same criterion applies to determining the sign for every admissible law. Take a strictly positive law at break-even, obtained by mixing an interior point with a point on the opposite side when necessary. Perturb it as in the proof. This argument also applies to a deterministic adaptive sequence of task probes. Run the sequence at that break-even point. If the observed tensors fail the span condition, the two perturbed laws follow the same sequence but demand opposite decisions.

Consider releasing individual task all-failure rates as the only extra summaries. The contrast for task $t$ is the tensor product of the three vectors of differences $f_{ta}(i)-f_{ta}(m-1)$. A constant arm annihilates it. In the 2025 retail panel, 11 tasks have three nonconstant arms. The 11 contrast vectors have rational rank 11. For an equally weighted sum, omitting any one keeps the total outside the span of the remainder. Thus all 11 individual task rates are necessary for a universally valid half-value decision using this restricted release format. A direct release of the aggregate all-failure rate would suffice in one number. This result concerns exact rates from a specified summary menu. Sample size is a separate question.

## How far from product matching is a reversal?

Write $p_0$ for a strictly positive reference law in P and $\mathrm{TV}(p,p_0)=\tfrac12\sum|p-p_0|$. Let $\mathrm{osc}(u)=\max u-\min u$.

**Proposition 3.** The sharp local change in expected rescues per unit of total variation, in either direction, is

$$
L_*=\min_y \mathrm{osc}(W-A^\mathsf{T}y).
$$

For every radius $\delta$ this gives an upper bound $L_*\delta$ on the absolute change. The bound is attained for sufficiently small positive radii.

**Proof.** Subtracting $A^\mathsf{T}y$ does not change an inner product with any feasible difference $h$. The positive and negative parts of $h$ have the same mass, at most $\delta$. This proves the bound. For sharpness maximize $\langle W,u-v\rangle$ with $u,v$ probability vectors satisfying $Au=Av$. The dual minimizes $\alpha+\beta$ with $\alpha\geq W_i-(A^\mathsf{T}y)_i$ and $\beta\geq-W_i+(A^\mathsf{T}y)_i$ for every cell $i$. Eliminating the two scalars gives $L_*$. At an optimizer add $\delta(u-v)$ to $p_0$. Strict positivity ensures feasibility for small enough $\delta$. Reversing the difference gives the other direction. If $L_*=0$, the objective is constant. $\square$

The same proof applies to any fixed margin matrix and any linear score. In particular, use $W-\lambda D$ for a decision threshold $\lambda$ when eligibility varies. A change in its expected sign is a change in the conditional decision provided eligibility remains positive.

For larger changes, an exact frontier can be obtained with a family of linear programs. In scaled coordinates let $x_0=m^2p_0$. For sign $s\in\{-1,1\}$, minimize $\sum u_i$ subject to

$$
A x=b,\qquad x-x_0=u-v,\qquad
s\langle W,x-x_0\rangle\geq g,\qquad x,u,v\geq0 .
$$

Dividing the optimum by $m^2$ gives the minimum TV distance to achieve a scaled change of at least $g$. This is a convex piecewise linear function of $g$. We certify each segment by matching primal solutions at its ends and a common dual supporting line. Interpolating the primal solutions and applying that same dual gives equal bounds throughout the segment.

## Historical panel and a worked decision

The June 2025 archive contains four trials from each of Claude 3.7 Sonnet, GPT-4.1 and o4-mini in the default mode with a GPT-4.1 user simulator. Call these arms C, G and O in this section. We used all 50 airline, 114 retail and 114 telecom tasks with all three arms, yielding 3,336 binary rewards. The three embedded task records agree within each domain for each task. Four maximum-step terminations retain their recorded scores. This is the pre-1.x historical release. The maintainers report changes to 29 airline tasks and all 114 retail tasks. No current leaderboard performance is inferred.

The trial indices 0 through 3 carry the same recorded seed labels 626729, 373753, 361454 and 1567 on every task and arm. The June 10 public runner uses one label per trial across tasks. These observations establish a common index. They cannot establish that the providers generated common random draws or honored each seed. The replay uses only the indices.

| Panel | Tasks | Nonconstant triples | Contrast rank | Recovery under P, O last |
|:--|--:|--:|--:|--:|
| Airline | 50 | 3 | 3 | 26.98–28.17% |
| Retail | 114 | 11 | 11 | 46.49–51.89% |
| Telecom | 114 | 9 | 9 | 12.91–13.67% |
| Pooled | 278 | 23 | 23 | 21.19–22.00% |

The pooled row shares one matching law across all domains. Each task gets equal weight. Its interval is not an average of the separate conditional intervals.

### Retail with o4-mini last

In retail, $\langle p,D\rangle=185/16$ under B or P. Eligibility therefore affects $185/(16\cdot114)$ of original requests. Product matching gives $\langle p,W\rangle=91/16$. The following intervals are exact.

| Matching information | One law for all tasks | Separate law per task |
|:--|:--|:--|
| U | $17/45$ to $29/48$ | $14/51$ to $38/53$ |
| B | $78/185$ to $105/185$ | $69/185$ to $116/185$ |
| P | $86/185$ to $96/185$ | $85/185$ to $97/185$ |

Matching the identical trial index across all three models rescues 26 of 48 eligible attempts. This exceeds half, whereas the product rate $91/185$ is below half. Identical labels are in U but violate B and P. The P row shows that the decision can also reverse without changing any pairwise table.

A balanced deterministic schedule first draws $(i,j)$ uniformly and sets $k$ to the entry of a Latin square at $(i,j)$. Every pair then has the uniform law. Two such schedules realize the lower and upper P endpoints respectively,

$$
\begin{pmatrix}
3&1&0&2\\0&3&2&1\\2&0&1&3\\1&2&3&0
\end{pmatrix}
\quad\text{and}\quad
\begin{pmatrix}
0&1&2&3\\1&0&3&2\\3&2&1&0\\2&3&0&1
\end{pmatrix}.
$$

At $\lambda=1/2$ the incremental value per eligible request ranges from $-6.5/185$ to $3.5/185$. A decision against invoking the backup at product matching is therefore sensitive to alignment.

### How much probability must move?

At the half-value decision put $R=2W-D$. Its expectation under product matching is $-3/16$. Subtract a sum of functions of the fixed margins. Their expectations cannot change. The remaining oscillation bounds the possible gain per unit of TV. The appendix constructs both the lower bounds and the matching changes of probability.

| Fixed label tables | Residual oscillation | Minimum TV to reach half-value |
|:--|--:|--:|
| U. Each label | 6 | $1/32$ |
| B. Initial pair and backup label | $16/3$ | $9/256$ |
| P. Every pair | 2 | $3/32$ |

Thus the restriction to all three uniform pairs triples the distance needed under U. The U calculation uses $R$ because changing the initial pairing may change how often the backup is eligible.

For a direct distance certificate in P, there are pair functions $U_{ij},V_{ik},Z_{jk}$ with $W-U-V-Z$ taking only values zero and one. The three four-by-four matrices are in the short verification script. Proposition 3 gives a gain of at most one expected rescue count per unit TV. Reaching break-even requires $185/32-91/16=3/32$. From the uniform 64-cell law, move the entire mass of each of the following six cells to the cell with first index $5-i$, keeping $j,k$ fixed,

$$
(2,0,2), (2,1,0), (2,3,3), (3,0,3), (3,1,2), (3,3,0).
$$

Each pair table is unchanged. The gain is $6/64=3/32$. Equality defines indifference. A strict reversal requires more distance, with infimum $3/32$ by mixing the break-even witness with the upper-end schedule.

![Retail conditional recovery. U, B and P successively fix more of the matching law. The dashed line marks a cost of half a success. The right panel gives the two sharp bounds in P at each allowed distance from product matching.](figures/retail.pdf)

Increasing or decreasing scaled rescues by five attains the P endpoints. The minimum TV to the upper end is $11/16$, versus $5/8$ to the lower end. The respective frontiers have five and seven linear pieces. The asymmetry persists although the endpoint distances in recovery from the product estimate are equal.

### Fragility and controls

Removing one retail task at a time, the two schedules above remain on opposite sides of half-value in 112 of 114 deletions. Removing anonymized row 36 or 38 gives upper endpoints $84/169$ and $88/177$. Each of these rows contains a constant arm, so its contribution is fixed across P and subtracting it preserves optimality of the original schedules.

Removing one common label globally is more disruptive. The four respective P intervals are $[52/109,56/109]$, $[22/47,24/47]$, $[28/55,29/55]$ and $[16/35,52/105]$. The first two straddle half-value, the third lies above it and the fourth below. These are deterministic deletion tests. They provide no sampling confidence interval.

## Transfer to the 2026 banking benchmark

We repeated the interval calculations on a separate Sierra Research AllTools release. The four complete models were Claude Opus 5 (C), Grok 4.5 (G), Kimi K3 (K) and Qwen 3.8 Max (Q). Here C and G are new model labels. The submission metadata dates evaluations to July 24 and August 3, 2026, under version 1.0.1 with a GPT-5.2 user simulator. Each model supplies all 97 banking tasks at the same four label indices. We checked all 1,552 rewards and reproduced the four reported reliability summaries per model. A GPT-5.6-sol file examined during selection contained 41 infrastructure errors with no reward among 388 records and was excluded. We do not impute error outcomes or reconcile separate leaderboard versions.

The four complete panels form a convenience sample chosen for a common benchmark configuration and full coverage. We analyzed every triple and every choice of last model. The table gives one illustrative order per triple. The full 12 orders are in the replay transcript.

| First two | Last | Product | U range | P range |
|:--|:--|--:|--:|--:|
| C, G | K | 8.83% | 5.96–12.90% | 8.21–9.52% |
| G, Q | C | 13.75% | 10.71–16.78% | 13.125–14.464% |
| C, K | Q | 23.61% | 19.62–28.05% | 23.11–24.19% |
| G, K | Q | 24.86% | 21.71–28.65% | 24.22–25.64% |

For Grok and Kimi followed by Qwen, the P interval $[85/351,10/39]$ straddles a quarter-value price. The product rate $349/1404$ falls slightly below that price. The half-value decision from the older retail panel does not repeat here. Each 2026 P interval lies below one half. The transfer tests the method and the dependence of an action on price.

### Relabeling the trials

Consider a logging system that reports a trial number and leaves the matching rule implicit. One evaluator aligns identical trial numbers. A second independently samples one of four labels for each model. The two evaluators make opposite decisions at a price of $3/20$ when Grok and Qwen are followed by Opus. The identical-label rule recovers $22/142=11/71$, above that price. The product rule gives $11/80$, below it. Even the P maximum $81/560$ falls below that price. Thus requiring independent labels in each pair rules out the favorable identical-label result.

We counted decision signs across two discrete collections of rules. A permutation rule draws one uniform label and uses fixed permutations of it for the other two models. A Latin rule draws two independent labels and determines the third as above. Each collection has 576 members. Entries give the counts below, at and above the price.

| Replay | Price | Permutations | Latin squares |
|:--|--:|--:|--:|
| Retail, O last | $1/2$ | 315, 24, 237 | 486, 0, 90 |
| Banking, G and Q then C | $3/20$ | 486, 42, 48 | 576, 0, 0 |
| Banking, G and K then Q | $1/4$ | 310, 21, 245 | 424, 0, 152 |

A uniform mixture over either collection gives product matching. Symmetry under independent relabelings makes every triple equally likely. Mixing the laws before conditioning weights each constituent recovery by its eligibility probability. The sign counts characterize sensitivity to individual schedules. They do not estimate probabilities of actual provider behavior.

### When balanced schedules are insufficient

In P the scaled array $x$ has each line sum equal to one. A Latin square gives a zero-one feasible array. A randomized selection of Latin squares gives a convex combination of these. For the C, G, Q triple the largest scaled all-failure count among all 576 order-four Latin squares is 486. The full optimum is $973/2$, attained by a feasible array with entries in $\{0,1/2,1\}$. A matching dual proves this optimum. Whatever model is last, its eligibility count is fixed in P. The gap in scaled rescues is therefore $1/2$ for each ordering. These are three consequences of one all-failure tensor. With C last the lower rate is $21/160$, compared with $37/280$ from the best deterministic lower witness. The difference is about 0.09 percentage points. The main consequence is methodological. Enumerating every Latin square cannot generally certify the sharp interval even for a realized agent score tensor.

## Can a release of paired outcomes support a fallback policy?

The four most recent voice-v2 submissions in the [pinned benchmark index](https://raw.githubusercontent.com/sierra-research/tau2-bench/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions/manifest.json) have one scored trial per model and task. We use the two December 2026 submissions, Gemini Live 1 (G) and GPT Live 1.2 (O), first. November submissions Ava Zero (A) and Phonic 1.1 (P) are the backups. Here P denotes a system. The text matching classes play no role in this calculation. Submission dates may differ from evaluation dates. Each package covers 900 aligned opportunities, with 50 tasks in each of 18 combinations of language and service domain. All tasks are scored. Their evaluation conditions differ. The GPT package describes a change to caller screening and an interrupted run. Phonic used its own caller voices. Matching uses domain, canonical task and language. These are separate simulations with no recorded fallback sequence. Languages are distinct tasks in the replay, never random seeds.

Here trial matching is fixed. We hide the four-way outcome table and retain every pairwise binary outcome table within each language and domain cell. These are tables of observed successes and failures, distinct from the tables of matching probabilities in the text analysis. This deliberate restriction models releasing summaries. The archived rows give the answer against which to check the audit.

The G and O submissions record 792 and 795 successes respectively, with 732 shared successes and 45 shared failures. A and P each succeed on 786 tasks overall and recover 13 of the 45. Just five recoveries coincide. With only the six pair tables per cell, A can recover 9 to 29 and P 7 to 26. Releasing the two triple tables for $(G,O,A)$ and $(G,O,P)$ in every cell fixes each recovery count at 13. Yet the other backup can still recover 6 to 11 of the 32 remaining failures. That range crosses a quarter-value price. Adding both remaining triple tables narrows the range to 7 to 8. The observed count is 8.

### A single certificate for every price

After G and O both fail, a rule can stop, try either backup or try one and then the other on failure. We assume perfect success checks and fresh attempts in this calculation. A policy block may combine cells. The rule sees only the block label and binary success checks. It uses the same action distribution throughout the block. Consider a block with $d$ eligible requests. Write $a,p,u$ for separate minimum counts recovered by A, P and their union over all compatible tables. Set $r=\max(a,p)$. For every common price $\lambda\ge0$, the guaranteed value in this panel, allowing randomization, is the sum over blocks of
$$
\max\{0,\ r-\lambda d,\ u-\lambda(2d-r)\}.
$$
Omit the last term when allowing only one backup. Starting with the larger guaranteed count proves the lower bound, since a second backup is charged only after a miss. For the upper bound one feasible completion has union $u$ and larger individual count $r$ in every block of all four partitions below. Against that completion no action or mixture can do better. The two individual minima need not be jointly attainable. In Hindi retail the separate minima are one and zero. The certificate has one recovery apiece on distinct tasks.

The [certificate](evidence/voice_retry_results.txt) lists all 18 tables of this completion. Cells vary freely across the release, with no cross-language outcome constraints. The two independent enumerations below agree on 317 possible local count tables in total. Their Cartesian product gives 92,483,016,192,000 combinations.

* In each cell let $F_S$ count tasks on which all systems in $S$ fail. The release gives these numbers up to order two, with $F_\varnothing=50$. Enumerate the four triple counts, retaining their nonnegative three-way marginals. For any set $T$ the number with failure set exactly $T$ is $\sum_{S\supseteq T}(-1)^{|S|-|T|}F_S$. Each of the 16 counts is affine in the remaining four-way count. Nonnegativity gives its exact integer range.
* Alternatively, split the four G and O outcome groups by A. Its failure count in the joint-failure group determines the counts in the other three groups by the A and G, and A and O, tables. Repeat for P. In a group of size $m$ with $x,y$ failures of A and P, their intersection ranges from $\max(0,x+y-m)$ to $\min(x,y)$. Retain all combinations with the released total intersection.

Each integer table assigns the 50 cell tasks to the 16 patterns. Summing separate extrema within each block therefore gives sharp bounds. For the constant rule $(d,r,u)=(45,9,13)$, giving price cutoffs $1/9$ and $1/5$.

### Testing the decision beyond the fitted tables

At $\lambda=1/4$ the table reports total incremental success units across 900 opportunities. For each of 150 folds we withhold one canonical task in one domain across all six languages. On the remaining 894 opportunities we choose the deterministic action with the highest worst-case gain in each block, using only the training pair tables. The last column sums the observed gains on the six withheld opportunities in each fold, allowing up to two backups. Ties favor stopping, A, P, A then P, and P then A, in that order. The observed column scores the fitted rule on the original complete outcomes.

| Rule uses | Guarantee, one | Guarantee, two | Observed, two | Held out, two |
|:--|--:|--:|--:|--:|
| Constant | 0 | 0 | 0 | 0 |
| Domain | 0.25 | 0.25 | 0.25 | $-4$ |
| Language | 2 | 2 | 3 | 2 |
| Both | 4.25 | 4.50 | 4.50 | 1 |

The domain-only sign change holds under all 120 fixed rankings for breaking ties. The fitted policy tries one backup in airline and stops elsewhere. Refitting can change the action, so this test evaluates the selection procedure. With both labels the held-out total ranges from $-1.25$ to $1$, or zero to one if stopping wins ties. Only 16 of the 150 families ever reach a backup. Thus a guarantee against suppressed counts on a fixed panel can coexist with fragile decisions on withheld tasks. These retrospective folds share training data and give no population guarantee.

### What if the verifier misses failures?

Consider the verifier that decides whether to invoke a single backup after the first two attempts. Conservatively allow up to $m$ eligible requests to be missed and $f$ unnecessary calls on resolved requests within the policy's scope. Both bounds are nonnegative integers capped by the available requests of the corresponding type. Assume existing successes survive, every backup call costs $1/4$, and the verifier adds no charge. With $r$ rescues in $d$ eligible opportunities the worst gain in quarters is
$$
4r-d-3\min(m,r)-f.
$$
Missing a rescue loses three quarters, while missing an unsuccessful retry saves one quarter. The bound is attained by targeting rescues first. Increasing $r$ cannot reduce the bound.

On the full observed panel, trying either backup everywhere would rescue 13 of 45. Strict gain under every error placement requires $3m+f<7$. Even with no misses, seven unnecessary calls among the 855 resolved requests erase the advantage. The single-backup rule fitted to the 18 cells tries A in Korean and Chinese airline requests and P in Portuguese airline requests. It guarantees eight rescues among 15 eligible requests. Here there are 135 resolved requests in scope and the sharp condition is $3m+f<17$. No live error rates were measured.

## When verification misses a task family

The [extended voice study](AUDIT.md) restores the matched outcomes and introduces a different uncertainty. A detector may overlook several failures on the same task template. We include all eight full-frame submissions at the pinned revision, giving 7,187 scored trials after 13 infrastructure errors. These include the 3,600 above.

Alongside the G and O pair, take their vendors' October submissions as an earlier pair. Keep the same four backups for both, adding Grok Voice Think Fast 2.0 (X) and Phonic 1 to A and P. X recovers 47 of 106 definite earlier joint failures, fewer than any other backup, yet leads with 16 of 45 on the December pair. Five of those 16 are unique to X on a single airline template. The backup outcomes are reused.

At $\lambda=1/4$, fit one sequence to the earlier pair without misses. Of all 65 ordered subsets including stopping, A then X wins uniquely and earns $23-77/4=3.75$ on December. Withhold each family in all six languages before fitting. Just one of 150 lists changes, choosing P after A on the airline family. The held-out total is $18-77/4=-1.25$. These findings survive every binary completion of the earlier errors.

Now allow arbitrary missed triggers within at most two or three families on the December panel, with no false triggers. The router uses the same distribution of lists for all requests and verifies backup success perfectly. The missed set can depend on the scores and policy but is fixed before the random draws. At a quarter price no deterministic common list has positive worst-case gain. With two affected families, choosing one backup A, X or P with probabilities $4/12,5/12,3/12$ guarantees **1.25 expected success units** across 900 requests.

With probability at most $B$, an unannounced audit checks all six decisions on one selected template. Its probability of restoring each missed trigger there is at least $\beta$. The audit cannot introduce errors. The operator may coordinate the list with the audit target. A perfect audit at $B=1$ raises the two-family optimum to **2.80** before fees. For either family limit the fourth attempt adds value precisely when
$$
4/15<\beta<4/5,\qquad B>8/(20-15\beta).
$$
Even there its premium over an optimized single backup is less than 0.0895 success units across all 900 requests. The supplement gives the exact policies, matching upper bounds, announced-target control, false-trigger sensitivity and an offline planner. The information restriction matters. Language-specific deterministic choices can already yield positive gain without an audit. No actual detector, repeated live attempt or causal version improvement was measured.

## External check on mobile agents

### The planned comparison did not reverse

The [dated plan](MOBILE_PLAN.md) was [posted publicly](https://github.com/JaredVogler2/Agentic_maths/blob/d117b07fc213b7cbedd1f3c26043a79a2fc59c92/portfolio/ai/fallback/MOBILE_PLAN.md) before we retrieved the score files. We had seen the archive's aggregate totals and used them to choose the primary roles. This was a project protocol without independent registration. [Loan's December 28, 2026 release](https://huggingface.co/datasets/CKL/mobile-harness-leaderboard-results/tree/f8496aacba68954c86bceaf02efe22dac34a933c) compares four harnesses around DeepSeek-V4.1-Flash-1017, an October build. The [mobile report](MOBILE.md) includes the complete design, caveats and retests.

AndroidWorld has 116 templates at three seeds. We used the two highest totals among the three fully scored harnesses, Mobilerun and M3A, then Ghost 2.0. The matched replay recovers 14 of 91 shared failures. Independent seed sampling gives 140 rescues among 774 eligible product cells. The conditional rates are $2/13$ and $70/387$. The sharp P range is $[22/129,8/43]$. All favor stopping at the planned prices $1/4$ and $1/2$.

Of 12 choices of the first pair and backup, only M3A and mobile-use followed by Ghost reverses the product versus matched decision at $1/4$. For all four completions of the two missing mobile-use outcomes, matching favors stopping and every common P law favors buying. The smallest positive guarantee is just $1/6$ of a success over 348 opportunities. On 80 separately released MobileWorld tasks with one seed each, the original primary order gives $14/38$ to $14/36$ after all completions. That favors buying at a quarter but stopping at a half. Neither study recorded sequential retries.

### What if a seed changes the request?

The remaining mobile analyses are exploratory. On 74 of the 116 AndroidWorld templates, the three seeds give three distinct goal strings. [Rawles and coauthors](https://arxiv.org/abs/2405.14573v5) document that task parameters can depend on the seed. Product sampling may combine different requests. The [mismatch analysis](MISMATCH.md) lets each template use an arbitrary law with uniform one-way label margins. Require the goal text to remain identical through the last reached attempt. Even the largest attainable rate over all 39 role and completion cases is only $25/102$. Every case favors stopping at a quarter. Under the original P restriction, crediting mixed-goal rescues at 95% of full value also removes the single favorable reversal.

More generally, take $h$ arms called through the first success. On $n$ labels in one class of identical goals, let $s_i$ denote successes on arm $i$. Compute

$$
r=\min(n-s_1,\ldots,n-s_{h-1},s_h),\qquad
b=\left(n-\sum_i s_i\right)_+.
$$

Sum over classes in one template to obtain $R_0,N_0$, and compute on all its labels together to obtain $R_*,N_*$. With at most $k$ expected requests crossing classes through stopping, one law attains the most final rescues and the fewest all-failures simultaneously,

$$
R=\min(R_0+k,R_*),\qquad N=\max(N_0-k,N_*).
$$

Repairing crossed requests gives these bounds. Starting with an aligned optimum, exchanges with uncalled labels attain them. Each unit of budget can raise value by one, then by either $1-\lambda$ or $\lambda$ until saturation. This gives a pooled budget rule by sorting the gains. With integer budgets, permutations suffice even for arbitrary payoffs by stopping position. Checking every preassigned label, including unused ones, changes this conclusion. For the primary mobile order, the least mean count at which a quarter-price break-even is attainable rises from seven to 14 per 348. Theorems 4–5 give the constructions and the boundary for permutation lotteries.

### When label names survive only within a task

A different convention preserves every matched key but simultaneously permutes the label names of all arms on a task. One shared P law can then mean something different. For the secondary mobile reversal, a single such change can remove its strict P guarantee without changing either the matched or product rate.

The [relabeling supplement](RELABEL.md) considers $h\ge3$ arms with every $(h-1)$-label projection uniform. One naming convention always suffices to attain the entire separate-task interval precisely with one label, three labels, or two labels and odd $h$. For four labels and three arms the worst endpoint error after choosing names is bounded by one quarter of the eligibility share of rows where every arm has two failures. This coefficient is sharp. In the 278 historical tasks, 11 changed rows are necessary and sufficient to attain both taskwise endpoints under one naming convention. The calculation concerns sensitivity to the cross-task naming assumption. The original label-based conclusions stand when that convention is fixed.

## Verification, limitations and next tests

This study analyzes 4,888 text trials, 7,187 voice scores and 1,708 mobile scores. Of the latter, 1,628 enter decision calculations and the 80 MobileWorld mobile-use scores are used only to verify the released panel. The companion resource-limits study shares 4,400 of these 13,783 scores, including 912 default GPT-4.1 and o4-mini telecom trials, 388 Opus 5 banking trials, all 1,800 December voice scores and 1,300 October scores. The two studies address different questions. No mobile scores are shared. The voice supplement verifies all order and audit inequalities with rational arithmetic. An optional independent linear program reproduces 256 values numerically.

The voice check verifies all 18 certificate tables and compares two methods across 169 distinct sets of pair margins, including the training folds. The text analysis verifies 174 signed ratio endpoints with exact primal and dual fractions. These cover 12 historical or pooled orders, four label deletions, one parity control and 12 banking orders in three constraint classes. Another 24 pairs of optimal solutions and supports check the distance curves. As independent checks, the replay enumerates deterministic permutation and Latin schedules, uses a capacity-state assignment recursion under B, and constructs 250 binary endpoint distributions for all three-event marginal counts with denominator four. The B recursion assigns each first-pair cell one backup label, with $m$ copies of every label. These assignments attain the certified B extrema in all tested cases. In U one pooled historical endpoint exceeds the corresponding permutation maximum by $1/58311$, alongside the larger parity control.

Two exact methods retest 78 mobile P endpoints. The reached-mismatch checks include 55,980 small panels with two to six arms and an independent flow construction. The relabeling checks include an exact exclusion for fractional laws on the pooled text data.

The identities are conditional on exact archived scores, task weights and simulated clean resets. They do not provide a causal comparison between models, an estimate of future customer outcomes or a recommendation to spend more on retries. No cross-release trend is identified. A live service may preserve conversational history, change the user state or have to pay for a verifier. The text and voice prices, policy classes and sensitivity checks were chosen for illustration after inspecting those panels. The mobile plan fixed both prices and the primary order after seeing aggregate totals but before reading either score CSV. The voice submissions use different protocols. Neither this analysis nor its held-out folds establish fair provider comparisons.

An independent review should test whether label matching is a policy variable for the intended service. If it is, a prospective experiment can preregister independent and balanced designs, fix task weights and record the entire joint sampling law along with verifier errors. For the voice calculation, fix the rule and tie priority first, then test on previously unseen task families with recorded verification errors. If the text matching law is already specified, the immediate question is whether the score table survives a fresh benchmark run. If task-specific dependence is plausible and unrecorded, the taskwise envelope gives a more conservative comparison.

## Appendix. Certificates for three sharp distances

Number a cell $(i,j,k)$ by $16i+4j+k$, with each index starting at zero. Product matching places four units of mass at each cell, in units of $1/256$. The moves below retain the indicated margins. In each case, the expectation of $R=2W-D$ reaches zero. For the lower bound, let $H$ be a sum of functions of the fixed margins. Then

$$
\langle p-p_0,R\rangle
\leq \mathrm{TV}(p,p_0)\,\mathrm{osc}(R-H).
$$

**Uniform single labels.** Choose $H_{ijk}=u_i+v_j+z_k$ with

$$
u=(0,1,0,0),\quad v=(1,0,0,2),\quad z=(-5,-6,-4,-3).
$$

The oscillation is 6. Move four units each from cell 4 to 10 and 58 to 52. The distance is $8/256=(3/16)/6=1/32$. This changes the first pair table.

**Uniform initial pair and backup label.** Choose $H_{ijk}=(M_{ij}+z_k)/3$ with

$$
M=\begin{pmatrix}
3&-11&0&-3\\
6&2&3&2\\
0&-2&0&0\\
3&-1&-4&3
\end{pmatrix},
\quad z=(-12,-16,-8,-4).
$$

The oscillation is $16/3$. Move three units along each of $8\to9$, $37\to38$ and $54\to52$. The distance is $9/256=(3/16)/(16/3)$.

**Uniform pairs throughout.** Double the earlier pair functions for $W$ and subtract $D$, a function of the first two labels. The resulting residual for $R$ takes values zero and two. The six transfers in the main text have distance $24/256=(3/16)/2=3/32$.

Each distance reaches indifference. Mixing the corresponding witness with an arbitrarily small positive weight on the upper P schedule yields strict preference for a backup in the same class. Thus the stated distances are infima for strict reversals.

## References

* V. Barres, H. Dong, S. Ray, X. Si and K. Narasimhan (2025). [τ²-Bench: Evaluating Conversational Agents in a Dual-Control Environment](https://arxiv.org/abs/2506.07982v1).
* S. Ray and coauthors (2026). [τ-Voice](https://arxiv.org/abs/2603.13686v1) and [τ-Multilingual](https://arxiv.org/abs/2609.35820v1).
* S. Rabanser, S. Kapoor, P. Kirgis, K. Liu, S. Utpala and A. Narayanan (2026). [Towards a Science of AI Agent Reliability](https://arxiv.org/abs/2602.16666v3).
* T.-R. Chen (2026). [What Does a Routing Oracle Measure Under Stochastic Decoding? Coupling, Scorer Choice, and Single-Commit Ceilings](https://arxiv.org/abs/2607.03436v4).
* J. Chen (2026). [When Does Combining Language Models Help? A Co-Failure Ceiling on Routing, Voting, and Mixture-of-Agents Across 67 Frontier Models](https://arxiv.org/abs/2606.27288).
* A. K. Ramachandra and K. Natarajan (2023). [Tight Probability Bounds with Pairwise Independence](https://arxiv.org/abs/2006.00516v6). SIAM Journal on Discrete Mathematics.
* N. Linial and Z. Luria (2013). [On the Vertices of the d-Dimensional Birkhoff Polytope](https://arxiv.org/abs/1208.4218). Discrete & Computational Geometry.
* W. Dinkelbach (1967). [On Nonlinear Fractional Programming](https://doi.org/10.1287/mnsc.13.7.492). Management Science.
* Sierra Research. [Historical release and task warning](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/data/tau2/results/final) and [2026 public submission metadata](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions). Checksummed source manifests accompany this study.
* C. K. Loan (2026). [Mobile Harness Leaderboard](https://huggingface.co/datasets/CKL/mobile-harness-leaderboard-results/tree/f8496aacba68954c86bceaf02efe22dac34a933c). The [license and extraction notes](SOURCES.md) identify the exact panels.
* C. Rawles and coauthors (2025). [AndroidWorld](https://arxiv.org/abs/2405.14573v5). ICLR. Q. Kong and coauthors (2025). [MobileWorld](https://arxiv.org/abs/2512.19432v3).
* S. Lin, Z. Gao, J. Blanchet and P. Glynn (2025). [Tightening Causal Bounds via Covariate-Aware Optimal Transport](https://arxiv.org/abs/2502.01164v2). ICML.
* G. Gonzalez-Pumariega and coauthors (2026). [On the Reliability of Computer Use Agents](https://arxiv.org/abs/2604.17849v1).
