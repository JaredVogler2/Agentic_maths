# When should a fourth agent be available?

## A stress test on 7,187 voice scores

A verifier can overlook several failures arising from one task template. Should the operator buy a check of that template, change the third agent, or make a fourth available?

This supplement to *The value of a third agent after two failures* uses all eight voice-v2 packages in the pinned [December 2026 submission index](https://raw.githubusercontent.com/sierra-research/tau2-bench/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions/manifest.json). It restores the matched task outcomes and changes the source of uncertainty. The initial detector can overlook any failures in two or three task families. One extra audit, if purchased, checks all six languages of a selected family. The route is common across requests, with randomized choices allowed. The audit choice and backup list can be coordinated.

Three findings concern these recorded outcomes.

* A backup list fitted on the earlier primary pair earns **3.75** success units on the December pair. Withholding each six-language family in turn before fitting changes just one of 150 lists. The held-out total is **$-1.25$**.
* At a price of $1/4$ per additional attempt and two potentially affected families, no deterministic common list has positive worst-case value. A lottery over three single backups guarantees **1.25 in expectation** without an audit. An unannounced perfect audit raises this to **2.80** before its own fee.
* Let $B$ be the probability budget for one unannounced audit, and $\beta$ its minimum chance of catching each missed failure in the selected family. At this price **a second backup strictly improves the optimum exactly when**
$$
\frac4{15}<\beta<\frac45
\quad\text{and}\quad B>\frac{8}{20-15\beta}.
$$
  This holds for either two or three affected families. Inside this region the extra value is **less than 0.0895 success units across 900 requests**. Two backups suffice throughout, even compared with all ordered subsets of four. The small premium matters for deciding whether to engineer a deeper cascade.

All values are increments relative to stopping after the first two attempts. They are conditional on a finite replay. The submissions contain separate simulations. We have no observations of sequential retries, live detector errors or a working audit. The uncertainty sets, rates, prices and comparisons were chosen after inspecting the data. The exact constants below depend on this panel.

![Worst expected incremental success units across 900 requests at a price of 1/4 per additional call. Panel A allows misses in two families. The dashed line announces the target of a perfect audit before misses are chosen. The solid lines keep it hidden. Panel B shows where allowing a second backup strictly improves the hidden optimum for two or three families. The two threshold boundaries are excluded.](figures/voice-audit.pdf)

## A change in which requests need a backup

Each package supplies one trial per language and canonical task. A family is one canonical task in one domain, with English, Spanish, Hindi, Korean, Portuguese and Chinese variants. There are 50 families each in airline, retail and telecom. The 900 requests have equal weight. We match by domain, language, canonical task and trial index zero. Neither the six languages nor the different systems give repeated draws from one process.

| Role | Symbol | Submitted system | 2026 date | Successes / scored | Errors |
|:--|:--:|:--|:--|--:|--:|
| Earlier | g | Gemini 3.8 Live extended thinking | Oct 7 | 616 / 898 | 2 |
| Earlier | o | GPT Live 1 | Oct 20 | 712 / 891 | 9 |
| December | G | Gemini Live 1 | Dec 16 | 792 / 900 | 0 |
| December | O | GPT Live 1.2 | Dec 13 | 795 / 900 | 0 |
| Backup | A | Ava Zero | Nov 19 | 786 / 900 | 0 |
| Backup | X | Grok Voice Think Fast 2.0 | Oct 20 | 641 / 898 | 2 |
| Backup | P | Phonic 1.1 | Nov 23 | 786 / 900 | 0 |
| Backup | Q | Phonic 1 | Oct 29 | 749 / 900 | 0 |

We use the two newest submissions as the primary pair, their vendors' earlier entries as the comparison pair, and **the same four remaining packages** as backups for both. These are submission dates. The October comparison uses information from November backups. It is a retrospective change of the primary pair, with no independent reruns of the backups.

All packages use revision `regional-release-data-v16` of the [voice frame](https://raw.githubusercontent.com/sierra-research/tau2-bench/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/data/tau2/benchmarks/voice.json). Their eight condition fingerprints differ. The two earlier primaries and X used the historical adapter. The [publication guide](https://github.com/sierra-research/tau2-bench/blob/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/docs/voice-v2-publication.md) describes a corrected Gemini export with 900 scores. The pinned g file has 898 and two errors. We follow its trial records. All report GPT-5.5 Low as caller, with differences including Phonic's own caller voices and GPT Live 1.2's changed caller review, prompt selection on public tasks and interrupted run. Its agent identifier is `gpt-live-aji-alpha`. The [official metric](https://github.com/sierra-research/tau2-bench/blob/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/src/tau2/metrics/benchmark.py) averages within each cell after excluding errors, then averages 18 cells. It gives 71.37% for X and 87.33% each for A and P. The protocol differences preclude a controlled comparison of providers.

Eligibility requires two failures. Here are single-backup successes among eligible requests, before resolving ambiguous earlier eligibility.

| Eligible requests | Count | A | X | P | Q |
|:--|--:|--:|--:|--:|--:|
| Definitely eligible earlier | 106 | 60 | 47 | 56 | 50 |
| December | 45 | 13 | 16 | 13 | 10 |
| Both | 31 | 6 | 11 | 5 | 4 |
| Entering in December | 14 | 7 | 5 | 8 | 6 |
| Leaving from the definite set | 75 | 54 | 36 | 51 | 46 |

Of the 11 errors in g and o, nine occur opposite a success. Two leave eligibility open. One has four successful backups and one has none. Neither is eligible in December. Both X errors occur outside both eligible sets. Thus all binary completions reduce to four earlier sets and leave the December calculation unchanged. Restricting attention to the 887 fully scored requests gives 42 December failures and 11, 15, 13, 10 rescues in table order. All subsequent calculations use the full 45 with complete December and backup outcomes.

The earlier pair leaves 48 families definitely eligible, the December pair 16. X goes from last to first among the four backups on the two definite sets. The apparent lead depends heavily on **one airline family H**. Both pairs fail all six variants. Five have X as the only successful backup and the sixth has none.

### A test that withholds the family

Use a list of distinct backups and stop at the first success. For example, AX tries A and then X only on failure. There are $1+4+12+24+24=65$ lists including stopping. Assume a clean restart for each archived attempt and perfect success checks in this test. A success earns one unit. Each backup call costs $\lambda$ units. Earlier attempts are sunk.

Maximize total rescues minus $\lambda$ times total calls on the earlier pair and the four fixed backups. At $\lambda=1/4$ the unique best list is AX in all four completions. Its earlier (rescues, calls) pairs are $(80,152),(80,154),(81,153),(81,155)$. Applied to the December set, AX gives $23-77\lambda$.

Now withhold one family in all six languages before fitting on the earlier pair. Score the chosen list only on that family's December outcomes, summing each request once. In every completion 149 fits choose AX. Omitting H alone selects AP. The six H requests still require twelve calls, but AP loses all five rescues. The result is $18-77\lambda$. There are no ties at the fitted price.

For every fold and completion the winning lists are weakly optimal at $5/21$ and $2/5$. Since every difference is affine and strictly favorable at $1/4$, the fits remain unique throughout the open interval. The two December totals have opposite signs throughout $5/21<\lambda<23/77$. Even refitting against the two-family miss model below gives the same deterministic choices at $1/4$. This test isolates dependence on the repeated family. The folds overlap and only 16 contribute any backup calls. There is no independent estimate for a population of new tasks.

## What the verifier can miss

Let $I$ be the 45 December joint failures and let $g_i$ label request $i$'s family. Denote its successful backups by $Y_i$. For list $L$ let $u_i(L)$ be its rescue indicator minus $\lambda$ times its number of calls. Before success a backup reveals only failure. For this information set, fixing the random bits of any within-request strategy leaves a single list along its all-failure path. Thus distributions over the 65 lists cover adaptive stopping with no repeats. The router does not use request attributes, the audit result, or previous requests to choose its list. Verification **between** backup attempts is perfect.

The initial detector may miss any set $Z\subseteq I$ meeting at most $k$ families. It triggers on every other member of $I$, and initially on no resolved request. A missed trigger incurs no backup costs and gains nothing. This models errors concentrated in a few templates, with arbitrary variation within a template. We have no estimates for $k$.

An audit can check one named family $t$ or none. If selected, it checks all six decisions, including resolved cases. On each missed trigger in that family it restores the trigger with probability in $[\beta,1]$. It cannot create or suppress other triggers. This lower bound applies separately to **each missed case**, conditional on the selected family and the miss set. An overall sensitivity is insufficient. Corrections can be correlated across requests. Conditional on the target, correction probabilities cannot depend on the router's remaining random bits.

A plan $\pi$ specifies a joint distribution on $(t,L)$ with $\Pr(t\ne\varnothing)\le B$, $0\le B\le1$. Draw $t$ once for the panel, then draw a list from its conditional distribution for each triggered request. Within that panel the list distribution is the same for all requests, including unaudited ones. Correlated list draws with these marginals give the same mean. The plan is known when misses are chosen but its actual draws are hidden. A separate announced version reveals the target, including a decision to skip the audit, before the miss set is chosen.

Let $V_k(B,\beta,\lambda)$ be the best worst-case expected total gain before audit fees. Let $V^1_k$ allow at most one backup. Both permit stopping. For a fixed plan set

$$
z_i=\mathbb E_\pi u_i(L),\qquad
c_i=\mathbb E_\pi[{\bf 1}_{t=g_i}u_i(L)],\qquad
\ell_f=\sum_{i:g_i=f}[z_i-\min(\beta c_i,c_i)]_+ .
$$

**Lemma 1.** The worst expected gain is
$$
\sum_i z_i-\operatorname{Top}_k(\ell),
$$
where $\operatorname{Top}_k$ sums the $k$ largest family losses, padding with zeros. If a distribution on legal miss sets has inclusion probabilities $m_i$ and $\eta\ge0$ satisfies
$$
\sum_{i\in I}(1-m_i+\beta m_i{\bf 1}_{g_i=t})u_i(L)
 \le \alpha+\eta {\bf 1}_{t\ne\varnothing}
\tag{1}
$$
for every target and list, then $V_k\le\alpha+\eta B$.

**Proof.** On a missed row the adversary minimizes its restored expected utility by choosing the worse endpoint of $[\beta,1]$. Within each selected family miss exactly the positive losses. This requires taking the positive part **after** averaging over the hidden plan. For the upper bound, fix every correction probability at $\beta$ and average over the proposed miss sets. At least one set does no better for the operator than that average. Averaging (1) over the plan proves the claim. $\square$

The lower expression yields a linear program by replacing each row loss with a variable above zero and both affine losses. Use $\operatorname{Top}_k(\ell)=\min_{a\ge0}\{ka+\sum_f(\ell_f-a)_+\}$, which follows by taking $a$ at the $k$th largest loss for $1\le k\le$ the number of families. For fixed target and weights $w_i$ on the left of (1), the best order also has a subset recurrence. If $S$ is the set already tried, then
$$
D(S)=\max\left\{0,\max_{j\notin S}\left[
D(S\cup\{j\})+
\sum_{i:Y_i\cap S=\varnothing} w_i({\bf1}_{j\in Y_i}-\lambda)
\right]\right\}.
$$
Use $D=0$ when no choices remain. Only failures of every member of $S$ can reach $j$. This gives an $O(2^m m |I|)$ check with precomputed surviving sets for $m$ backups, independently of enumerating lists.


## A certificate using all 45 eligible requests

The table below suffices to reproduce the December optimization. Each occupied cell lists its successful backups. For example, AX in this table means that **both** A and X succeed in their separate simulations. A zero means that all four backups fail. A dash means the primary pair already resolved the request. Each row is one family. There are no eligible telecom requests.

| Family | en | es | hi | ko | pt | zh |
|:--|:--|:--|:--|:--|:--|:--|
| Airline H | X | X | X | 0 | X | X |
| Airline T | – | PQ | XPQ | A | PQ | AP |
| Airline U1 | – | – | – | – | – | AXPQ |
| Airline U2 | – | – | – | – | – | AXPQ |
| Airline | – | 0 | 0 | 0 | P | A |
| Airline | – | 0 | A | AX | 0 | – |
| Airline | 0 | 0 | X | – | 0 | 0 |
| Retail R | – | – | XPQ | AX | 0 | P |
| Retail U3 | – | – | – | – | – | AXPQ |
| Retail | – | – | – | P | – | – |
| Retail | – | – | – | APQ | – | – |
| Retail | – | – | X | – | – | – |
| Retail | AXQ | – | – | – | – | – |
| Retail | AQ | – | – | – | – | – |
| Retail | 0 | – | A | XP | – | – |
| Retail | 0 | 0 | 0 | – | 0 | 0 |

Use the following elementary miss sets in the certificates. $D_H$ contains the five X successes in H, $D_R$ the two X successes in R. $D_T$ contains the XPQ, A and AP rows of T. $U_j$ denotes its single eligible row.

### High audit sensitivity and the cost of a call

**Theorem 2.** Suppose $k=2$ or $3$ and $7/29\le\lambda\le\lambda_k$. Use

| $k$ | $\lambda_k$ | $a_k$ | $s_k$ |
|:--:|:--:|:--|:--:|
| 2 | $11/39$ | $11-39\lambda$ | $5/2$ |
| 3 | $16/61$ | $(48-183\lambda)/5$ | $3$ |

For $4/5\le\beta\le1$, put $b_k=(67-212\lambda)/5-k(1-\lambda)$. Then
$$
V_k=V^1_k=\min\{a_k+s_k(1-\lambda)\beta B,\ b_k+2(1-\lambda)\beta B\}.
\tag{2}
$$
For smaller sensitivities the right side remains an upper bound. The announced value for $\beta\ge4/5$ is
$$
(1-B)a_k+B C_k,\qquad C_k=15-k-(44-k)\lambda.
\tag{3}
$$

**Proof of the upper bound.** For the first line of (2), always include $D_R$.

* If $k=2$, add either $D_H$ or $D_T$ with equal probability.
* If $k=3$, also include $D_T$. Add $D_H$ with probability $3/5$ and $U_1$ otherwise.

For the second line, always include $D_R$ and the first $k-2$ of the $U$ rows. Add $D_H$ with probability $2/5$ and $U_{k-1}$ otherwise.

Apply (1) with the intercept and slope of the corresponding line. For example, under the first attack with $k=2$, expected remaining row count is 39, with 11 successes each for A, X and P. Auditing H can restore $5\beta/2$ X hits in expectation. To verify all inequalities, at $\beta=1$ loop over the 65 lists and 17 choices of target including none. For each list sum $u_i$ on the table, subtract the expected sum on the indicated miss sets and add back the expected missed utility in the target. Check against the intercept plus the slope for an audit and against the intercept for none. The other 134 possible targets have zero eligible rows. Each comparison is affine in $\lambda$, so the two price endpoints suffice. At $\beta=0$ an audited list gives its unaudited comparison. Interpolation proves the inequalities for all $\beta$. The [replay](scripts/voice_audit.py) checks both endpoints and $1/4$ using enumeration and the subset recurrence.

**Attainment.** At zero budget choose one backup A, X or P with probabilities in this order
$$
\begin{aligned}
k=2:\quad &\left(\frac{2(1-2\lambda)}3,\frac{1+\lambda}3,\lambda\right),\\
k=3:\quad &\left(\frac{4-9\lambda}5,\frac{1+4\lambda}5,\lambda\right).
\end{aligned}
$$
The lines meet when $\beta B=c=2(2-7\lambda)/[5(1-\lambda)]$. At $B=c/\beta$ put mass $\lambda$ on each of unaudited A and P, mass $c/\beta$ on X with H audited and the rest on unaudited X. These masses are nonnegative in the stated range. Lemma 1 gives respectively $a_k$ and $15-k-(48-k)\lambda$ at these two budgets.

Here is a finite way to check the whole price interval. Each policy makes one call with marginal backup probabilities affine in $\lambda$. For each suppressible row the loss before clipping is affine too, except potentially the all-failure row in H at the second budget. That row never has positive loss. For each X success in H the restored expectation is $c(1-\lambda)$, again affine. A maximum of affine sums of losses is convex, so the guaranteed values are concave in price. At both endpoints they equal the stated affine targets by the 16-row family table. The upper bounds complete the check.

At $B=1$ use only X. Audit H with probability $4/(5\beta)$ and R otherwise. H loses at most one X hit in expectation, R at most $2(9/5-\beta)$, and every other family at most one. The $k$ largest losses sum to $(k+13/5-2\beta)(1-\lambda)$. Subtract from $16-45\lambda$ for equality in the second line. Randomly mixing the bounding policies between successive budget points gives the connecting lines, since every fixed miss and correction pattern has linear expected value in the policy.

**Announced target.** With H selected and X used throughout, the two X hits in R and $k-1$ additional single hits can be missed. All remaining families, including H after correction, lose at most one X hit apiece in expectation. This gives $C_k$. For any announced family, miss the two X hits in R, or two in H if R was selected, plus $k-1$ unprotected $U$ rows. On the remaining requests the best of all 65 orders earns $C_k$. This follows from the same endpoint comparisons. Conditional optimization for an audit or no audit and $C_k\ge a_k$ give (3). $\square$

At $\lambda=1/4$ and $\beta=1$, the results have the following scale.

| Potentially affected families | No audit | $B=2/15$ | $B=1$ | $B=1$, announced |
|:--|--:|--:|--:|--:|
| 2 | 1.25 | 1.50 | 2.80 | 2.50 |
| 3 | 0.45 | 0.75 | 2.05 | 1.75 |

For a fee of $c_0$ per checked request subtract $6c_0$ times the actual audit probability. With perfect sensitivity, the optimal unannounced probability is one below $c_0=1/4$, then $2/15$ until $c_0=5/16$ for $k=2$ or $3/8$ for $k=3$, then zero. Either adjoining policy or any mixture ties at a threshold.

There is a way to select the **announced** strategy without using December primary scores. Count earlier eligible requests on which just one backup succeeds, by family and successful backup. Pick the largest pair for the audit and the common route. H with X has five. Every other pair has at most two. The same pair wins for every choice of four of the six earlier languages and every completion. At $1/4$ it attains the announced optimum for a full audit with $\beta\ge4/5$. This rule was proposed retrospectively. It requires recognizing an old template. The hidden optimum uses additional December information, including R.

### How much does a fourth call buy?

**Theorem 3.** At $\lambda=1/4$ and $k\in\{2,3\}$, all $0\le B,\beta\le1$ satisfy
$$
0\le V_k-V^1_k<0.0895.
$$
The gap is positive precisely when $4/15<\beta<4/5$ and $B>8/(20-15\beta)$. In every case two backups suffice. The maximum gap exceeds 0.0894. The boundary uses a **conditional sensitivity floor on missed cases**, with no false audit triggers.

At $k=2,\beta=3/5,B=1$ the following plans illustrate the distinction. For the chosen limit, draw one of its two rows once, then use that rule on all triggers. The two choices under R can instead be randomized independently per trigger with equal probabilities.

| Allowed backups | Audit | Rule | Probability |
|:--|:--:|:--:|--:|
| At most one | H | X | $8/11$ |
| At most one | R | A or P | $3/11$ |
| Up to four | H | X | $13/16$ |
| Up to four | R | AP or PA | $3/16$ |

The two optima are $112/55$ and $17/8$, a gap of $39/440$. For $k=3$ they are $283/220$ and $11/8$, with the same gap. Thus the availability of a fourth call can have strictly positive value even though a check with higher sensitivity removes the reason to use it. A change from $\beta=3/5$ to $1$ raises the two-family optimum from $17/8$ to $14/5$, a considerably larger effect in this replay.


## Proof of Theorem 3 and the exact schedules

Theorem 2 handles $\beta\ge4/5$. Here is a finite certificate of the full value surfaces for the remaining sensitivities. The [script](scripts/voice_audit.py) also returns the policy for a specified budget. The formulas below are provided to make the computation reproducible without a solver.

### Upper lines

Write $b=\beta$, $t_0=20-15b$, $J=40-45b$ and $K=5(8+16b-15b^2)$. In this proof only, count gains in **quarters**. Let $L(B)$ and $M(B)$ denote the two lines of (2) multiplied by four at $\lambda=1/4$. Each of the following additional lines uses a pair $d,e$ specifying probabilities of including $D_H,D_T$ in a miss set. Define
$$
\begin{aligned}
P_j &=16-3k+2e-(12-15b)d,\\
\eta_j &=8+4e-(20-15b)d,\qquad
F_j(B)=P_j-\eta_j(1-B).
\end{aligned}
\tag{4}
$$

| Line $j$ | $d$ | $e$ | Scale $D$ |
|:--|:--|:--|:--|
| I, $k=2$ | $(12-5b)/(24-20b)$ | $1-d$ | $24-20b$ |
| I, $k=3$ | $(12-5b)/t_0$ | $1$ | $t_0$ |
| II | $(48/5-2b)/t_0$ | $2/5$ | $5bt_0(t_0-8)$ |
| III | $(12+6b)/J$ | $(-20+95b-45b^2)/J$ | $J$ |
| IV, $k=2$ | $(18-5b)/(32-15b)$ | $1-d$ | $32-15b$ |
| IV, $k=3$ | $(12+75b-25b^2)/K$ | $5(-4+29b-15b^2)/K$ | $K$ |
| V | $(11-5b)/(25-15b)$ | $0$ | $25-15b$ |
| S | $(8-2b)/t_0$ | $0$ | $t_0$ |

The three cut points $r_0,r_2,r_3$ are the smaller roots of the following equations, respectively.
$$
75b^2-90b+8=0,\quad 45b^2-146b+48=0,\quad 45b^2-113b+36=0 .
$$
They lie in $(0.09667,0.09668)$, $(0.37124,0.37125)$ and $(0.37440,0.37441)$. Their order matters. For each sensitivity interval take the **minimum of the listed lines**. The order shown is the order of active pieces as $B$ increases. Endpoints may collapse adjacent pieces.

| Sensitivity | All lists | At most one backup |
|:--|:--|:--|
| $[0,r_0]$ | $L,F_{\rm I}$ | same |
| $[r_0,4/15]$ | $L,F_{\rm I},F_{\rm II}$ | same |
| $[4/15,r_k]$ | $L,M,F_{\rm V},F_{\rm III}$ | $L,M,F_{\rm S}$ |
| $[r_k,34/75]$ | $L,M,F_{\rm V},F_{\rm IV}$ | $L,M,F_{\rm S}$ |
| $[34/75,4/5]$ | $L,M,F_{\rm V}$ | $L,M,F_{\rm S}$ |

For each line from (4), always suppress $D_R$. Include $D_H$ and $D_T$ with marginals $d,e$. For $k=2$ make the two inclusions disjoint. For $k=3$ they may be independent. Fill the remaining slots up to $k$ uniformly without replacement from $U_1,U_2,U_3$. Each $U$ row therefore has miss probability $p=(k-1-d-e)/3$.

To see exactly what needs checking, let $s$ be total quarter utility for any given list. Denote the sums over $D_H,D_R,D_T$ by $s_H,s_R,s_T$ and the common single-$U$ utility by $s_U$. Put $m=d s_H+s_R+e s_T+3p s_U$. The required inequalities are
$$
s-m\le P_j-\eta_j,\qquad
s-m+b\,v\le P_j\quad
(v\in\{0,d s_H,s_R,e s_T,p s_U\}).
\tag{5}
$$
These are (1) with and without an audit. For S check the five lists of length at most one, and for every other line all 65. In particular X with H audited gives $P_j$, while A without an audit gives $P_j-\eta_j$. The formula for the slopes comes from these two comparisons.

### Lower schedules

For the final endpoint $B=1$ of each row above, use the schedule named by the **last** line in its column. Set $x$ to the probability of auditing H and using X. Use $y$ for an audit of T with A or P, $z$ for an audit of R with AP or PA, and $w=1-x-y-z$ for an audit of R with A or P. The distributions apply to every trigger.

| Schedule | $x$ | $y$ | $z$ |
|:--|:--|:--|:--|
| I, $k=2$ | $(10-5b)/(24-20b)$ | $1-x$ | 0 |
| I, $k=3$ | $8/t_0$ | $1-x$ | 0 |
| II | $8/t_0$ | $(2-4x)/(5b)$ | 0 |
| III | $14/J$ | 0 | $(4x-2)/3$ |
| IV, $k=2$ | $18/(32-15b)$ | 0 | $1-x$ |
| IV, $k=3$ | $(14+65b)/K$ | $(34-75b)/K$ | $1-x-y$ |
| V | $13/(25-15b)$ | 0 | $1-x$ |
| S | $8/t_0$ | 0 | 0 |

Split each indicated choice equally except as follows.

* For I and II the masses of P in the $y$ and $w$ terms are $y/[4(1-x)]$ and $w/[4(1-x)]$.
* For IV the mass of P in $y$ is $y/4$ and the mass of AP in $z$ is $3z-x$. PA gets the rest of $z$.

Start each budget curve at the no-audit lottery of Theorem 2. For a schedule with superscript zero omit the audit in the $w$ term, retaining both the $w$ mass and its distribution over orders. Use the following intermediate knots.

* Up to $b=4/15$, the first knot has budget $x_0=10/(24-15b)$ for $k=2$ and $x_0=8/t_0$ for $k=3$. Put mass $x_0$ on X with H audited, $1/4$ on unaudited P and the rest on unaudited A. This attains $L=F_{\rm I}$. When II is the last line, insert schedule $\mathrm{II}^0$ at $B=x+y$. It attains $F_{\rm I}=F_{\rm II}$.
* From $b=4/15$ up to $4/5$, apply the second policy in the attainment proof of Theorem 2 at $B=2/(15b)$. It is feasible since this budget is at most $1/2$. It attains $L=M$. Next use $\mathrm S^0$ at $B=8/t_0$. It attains $M=F_{\rm S}=F_{\rm V}$. If the last line is III or IV, insert $\mathrm{III}^0$ at $B=x+z$ using the **III** parameters. It attains $F_{\rm V}$ and the last line simultaneously.

Direct substitution orders the budgets. For example, $x+y\le1$ for II is equivalent to $75b^2-90b+8\le0$, and $x+z\le1$ for III to $75b\le34$. The III and IV cut occurs when the III attack reaches $d+e=1$ for $k=2$, or $e=2/5$ for $k=3$. Interpolate between adjoining schedules by drawing one or the other. A lower chord matching its upper line at both ends proves equality on that segment.

### Exact verification of the finite inequalities

The following details specify the sign proof for (5) and the lower schedules. They also allow verification directly from the table of 45 outcomes.

1. Check nonnegative probabilities, $d,e,p\in[0,1]$, $D\ge1$, $\eta_j\ge0$ and (5) wherever the corresponding upper line is used. For any lower schedule use the $D$ in its own row. Use $24-15b$ or $t_0$ for the first low-sensitivity knot.
2. For a lower schedule compute $z_i,c_i$ of Lemma 1 in quarter units. Ignore requests on which A, X and P all fail, since missing these cannot hurt. On every other row verify $c_i\ge0$ and use the unclipped loss $z_i-bc_i$. Let $l$ and $r$ be its sums on $D_H$ and $D_R$. Bound R's total loss by $r$ and all others by $l$, with one exception. For $k=3$ at schedule I and the first low-sensitivity knot, bound T by the sum on $D_T$ instead. Write $t$ for T's bound in either case.
3. Check $r,t\ge l$ and test every subset in each family against its bound. This proves the sum of the $k$ largest losses is at most $r+t+(k-2)l$. Subtracting this expression from the nominal gain gives the stated supporting line at each knot.
4. Multiply each inequality by the scale $D$. The resulting polynomials have degree at most four. For instance, in II the apparent extra factor $1/(1-x)$ equals $t_0/(t_0-8)$ and is covered by $D$. The partially audited II, III and S schedules have $\eta_j=2b$, so reducing the audit budget in their formulas introduces no higher degree. For a contact with a *different* line, multiplying the two denominators gives degree at most seven. The script checks those equalities at nine rational points.
5. For each polynomial of degree at most four, interpolate at five distinct interior rational points and cross-check two more. Where an endpoint is irrational, divide out any exact factors of its defining quadratic, keeping their signs on the interval. Each relevant quadratic decreases through its smaller root. Enlarge the remaining interval to the enclosing rational endpoints given above. After rescaling to $[0,1]$, for $p(x)=\sum_{j=0}^n a_j x^j$ the coefficients in the Bernstein basis are $\sum_{j\le i}a_j\binom{i}{j}/\binom{n}{j}$. Nonnegative coefficients certify nonnegativity, since the basis functions $\binom ni x^i(1-x)^{n-i}$ are nonnegative. Bisect if needed. These checks are exact. Sampling alone would be insufficient.

The stored run includes 6,908 sign checks and 108 adjoining-line equality checks. For a final check on the gap, multiply $(P_j-P_{\rm S})/4$ and its slack below a cap by $D_jt_0$. Use the cap $2/25$ on III and IV and $179/2000$ on V. These polynomials have degree at most four. The first has nonnegative Bernstein coefficients with a positive coefficient on each interval. Its only zeros are the two outer endpoints. For the upper inequality the script certifies positive slack after subtracting $10^{-6}$ from the scaled polynomial, using at most four bisections in depth.

The two frontiers agree through $B=8/t_0$ in the intermediate sensitivity range. Thereafter the single-backup value follows $F_{\rm S}$ with slope $2b$ in quarters. Every active unrestricted line there has slope at least $2b$. Indeed auditing R when using A adds $2b$ to its unaudited value in (5). The maximum gap at fixed $b$ therefore occurs at $B=1$. Concavity of the unrestricted value and linearity of the restricted one on the last range give a strict gain at all budgets above the common knot whenever the endpoint gap is positive. At $b=23/40, B=1$ the gap in success units is $170613/1907360>0.0894$ for both $k$. This proves Theorem 3. $\square$


The bound is nearly tight for **both** family limits. On V the full-budget gap is
$$
\Delta(b)=\frac{3(4-5b)(-9b^2+19b-4)}{20(5-3b)(4-3b)}.
$$
Its derivative has the sign of $405b^4-2430b^3+5373b^2-4952b+1488$. This quartic decreases strictly throughout (V), as verified by the Bernstein test on its negative derivative. It changes sign between 0.57426 and 0.57427. Evaluating $\Delta$ at this unique root gives the global maximum, approximately 0.08945. Thus the premium per original request is below $10^{-4}$ on this panel. A common fee for each audited request preserves the upper bound even after optimizing the audit budget separately for each list limit, since the same fee is subtracted from both at each budget.

**Corollary.** At $B=1$ and $34/75\le b<4/5$, every optimal plan must coordinate the audit target with the list. Independent draws of target and list are strictly suboptimal.

**Proof.** Use the V attack at full budget. The expected gain under its miss lottery and constant correction probability $b$ must equal $P_{\rm V}$ in quarters. Otherwise some realization of the lottery defeats the plan. Only the pairs (H, X), (R, AP) and (R, PA) attain equality against this lottery. To check, form (5) for each actual target, comparing the unaudited option directly with $P_{\rm V}$ too. Multiply the slacks by $25-15b$. They are quadratic. At the two endpoints and midpoint of $[34/75,4/5]$ let their values be $a,c,d'$. For the three pairs above the Bernstein coefficients $a,2c-(a+d')/2,d'$ are all zero. For every other pair all three are positive. The replay checks 2,210 cases across the two family limits.

Write $x$ for the probability on (H, X). Both the miss set using $D_H$ and the alternative replacing it by a $U$ row have positive probability and must give the same gain. The five H losses must therefore equal the loss of one $U$ row, in quarters
$$
5[3(1-b)x-2(1-x)]=3 .
$$
Consequently $x=13/(25-15b)$ lies strictly between zero and one. The other mass can only use R with a two-backup list, proving the claim. $\square$


## Scope checks and failure modes

**Policy information.** With no audit at $1/4$, the best deterministic common list earns $19/4,5/4,0,0,0$ for $k=0,1,2,3,4$ respectively. The earlier AX choice earns $-3/4$ at $k=2$. By contrast, a uniform lottery over A, X, P, the most recent backup per alternative vendor, earns $3/4$. For $k=4$ even a lottery over all orders cannot help. Always miss $D_R,D_T,U_1$ and add $D_H$ with probability $3/5$ or $U_2$ otherwise. The best remaining expected value over all orders is zero.

The no-audit break-even prices for a deterministic common list are $5/21$ for $k=2$ and $8/37$ for $k=3$. At equality the best gain is zero, attained by AX and X respectively, by direct comparison of all 65 lists. Every nonempty list pays for at least one call outside the affected families, giving strict decrease in price. Randomization raises the two thresholds to $11/39$ and $16/61$ by Theorem 2 and monotonicity.

The information restriction matters. Allow a deterministic order per domain, keeping the same miss budget across domains. Comparing all $65^2$ choices for the two active domains gives $1/4$ at $k=2$ and zero at $k=3$ when $\lambda=1/4$. Allowing different lists by language can help more. For example, choosing A, stop, X, P, stop, A in the six language columns earns $19/4$ and $4$ in the two cases. This is a hindsight example. All mixed-versus-pure comparisons above fix the information available to the common router.

**Chance of a loss.** A positive minimum mean does not ensure positive realized gain. Use independent per-trigger lotteries without audit at $\lambda=1/4$. The optimal mean schedules have weights $(4,5,3)$ and $(7,8,5)$ on A, X, P for $k=2,3$. The minimum probabilities of **strictly positive** realized gain are 63.54% and 48.33%. The uniform alternative at $k=2$ has minimum probability 58.72%.

To verify this, fix the affected families and number of missed cases. Miss the highest success probabilities among them. Exchanging a suppressed lower probability with a higher one weakly reduces every upper tail by coupling those Bernoulli trials to the same uniform draw. For the remaining $d$ requests, sum the coefficients of degrees $>d/4$ in $\prod_i(1-p_i+p_i z)$, with $p_i$ the route lottery's success probability on row $i$. Minimize over families and deletion counts. The randomness here comes solely from the policy. These calculations give no statistical confidence interval for future success.

**False triggers.** Consider no audit and the price ranges in Theorem 2. In addition to the family misses allow up to $f$ false triggers on the other 855 requests. Pay for each call as usual, with an extra loss $\rho\in[0,1]$ if no attempted backup succeeds on a falsely triggered request. The original resolution is preserved when $\rho=0$. Stopping incurs no loss. The optimal worst-case gain becomes
$$
[\,a_k-f(\lambda+\rho)\,]_+ .
$$
There are 15 fully graded December-resolved requests on which all four backups fail. Each nonempty list loses at least $\lambda+\rho$ there. For $f\le15$ place the false triggers on these rows and use the upper miss strategy on the eligible rows. Conditional on choosing any nonempty list, the best possible mean over the miss lottery is bounded by $a_k$ for each such list. Conversely, the no-audit optimum uses one call and loses at most $\lambda+\rho$ per false trigger. Mixing in stopping scales the gain. Fifteen false triggers already erase the gain at every stated price, so monotonicity covers larger $f$. At $1/4$ and $\rho=0$ the thresholds are five and two false triggers for $k=2,3$. With complete loss of the original resolution on backup failure, a single false trigger suffices in either case.

## A general limit on the benefit of randomization

The numerical constants of Theorems 2 and 3 rely on the table. A separate extremal calculation shows how large a deterministic-to-randomized price change is possible without any audit. Consider $m$ backups, one eligible request per family, and $k$ equal to the family count minus one. Every request has at least one successful backup. Let $h$ be the minimum number of backups whose union covers the requests. Define a price threshold as the supremum price allowing strictly positive worst expected gain.

**Proposition 4.** For a deterministic common list the threshold is $1/h$. For randomized lists it is at most
$$
R=\frac{m-h+2}{m+1}.
$$
This upper bound is sharp for every $m,h$. For $h>1$ it is attained precisely when no request has more than $h-1$ failed backups. Thus the largest ratio of randomized to deterministic thresholds, for fixed $m$, is $\lfloor(m+2)^2/4\rfloor/(m+1)$.

**Proof.** The adversary can leave any single request. Hence strict positivity is equivalent to strict positivity on every request. A deterministic list needs a cover and has some first success at position at least $h$. A minimum cover attains the bound.

Ignore lotteries that always stop and condition all others on a nonempty list. For each set $S$ of $h-1$ backups, some request fails on all of $S$. Grant that request success everywhere else. This optimistic change can only increase its gain. Choose $S$ uniformly. For any fixed nonempty list, given $j$ misses the next try succeeds with probability $(m-h+1)/(m-j)$ whenever that try is reached. The ratio of expected rescues to expected calls is the average of these increasing probabilities weighted by the chances of reaching the tries. Extending the list to a full permutation can only raise that ratio. A full permutation succeeds with certainty. By symmetry the $h-1$ failures split in expectation equally among the $m-h+2$ gaps around the successes. The mean first-success position is therefore $(m+1)/(m-h+2)$. At price $R$, average optimistic gain is nonpositive, including for mixtures.

A family for each such $S$, with failures exactly on $S$, has covering number $h$. A uniform full permutation attains the threshold, also when extra requests with smaller failure sets are added. Conversely, compactness of the simplex of nonempty lists gives a lottery with nonnegative row gains at its threshold. If the threshold equals $R$, all optimistic row gains above must be zero. Suppose $h>1$ and a request fails on a larger set $F$. For any $(h-1)$-subset $S$ of $F$ some first arm in $S$ must have positive probability, since otherwise the optimistic gain is $1-R>0$. Choose another $(h-1)$-subset of $F$ omitting that arm. On its first-arm event this second optimistic row succeeds immediately and strictly beats the actual request, contradicting zero optimistic gain and nonnegative actual gain. Finally maximize $h(m-h+2)/(m+1)$ over integral $h$. $\square$

The proposition concerns an extreme omission model. The December panel contains unrescuable requests and multiple variants per family. Its thresholds were certified directly.

## Reproduction and prior work

Run from the study directory with Python 3.10 or later and assertions enabled.

    python -B scripts/voice_audit.py
    python -B scripts/voice_audit.py --plan 2 3/5 1
    python -B scripts/voice_audit.py --plan 2 3/5 1 --one

The planner takes $k$, $\beta$, $B$ in this order. For $\beta\ge4/5$ use `--price` to vary $\lambda$ inside Theorem 2's interval. The default price is $1/4$. [Recorded output](evidence/voice_audit_results.txt) accompanies the anonymous histogram and the source hashes in the script. The offline test includes both endpoint enumeration and a subset recurrence, family exclusions under all four earlier completions, 1,935 ordered-list checks on the extremal examples through five backups and direct comparisons of the returned schedules to Lemma 1.

For a separate numerical retest, `--lp-check` builds 256 sparse primal linear programs from surviving request sets, allowing both endpoints of each row's correction probability. It uses the [optional dependencies](requirements.txt). Both list limits agree with the certified planner within $10^{-7}$, including probes on either side of the irrational cut points. These numerical checks are separate from the rational sign proofs. Use `--plot audit-redrawn.pdf` with an unused filename to regenerate the figure.

Add `--verify-sources` for in-memory verification of 21 public files totaling 3,548,888 bytes. Alternatively, `--archive-dir PATH` points to the root of a local copy of the pinned benchmark repository. Both paths check the frame, bindings, trial matching, coverage and all 144 cell and eight system scores. The original four-agent histogram is recovered by projection. The [source notes](SOURCES.md) give package links and companion-study overlap. Credits for the derived aggregate go to Sierra Research and the submitting teams at Google, OpenAI, xAI, Avartha and Phonic. The [MIT notice](evidence/TAU2-LICENSE.txt) accompanies the data. No task text, audio, trajectories or submitter details are needed for the calculations.

The underlying voice setting follows S. Ray and coauthors' [τ-Voice](https://arxiv.org/abs/2603.13686v1) and [τ-Multilingual](https://arxiv.org/abs/2609.35820v1). Several 2026 papers motivate distinguishing recoverability from deployable selection.

* T.-R. Chen, [Resample or Reroute? Recoverable Stopping Debt Without Identified Action Selection](https://arxiv.org/abs/2607.08665v3), examines weak verification and held-out action selection. J. Sheng and Y. Lu, [No Universal Signal Predicts Sample-Level LLM Regression under Version Updates](https://arxiv.org/abs/2608.13607v1), study regressions and selective fallback. Our earlier-pair test changes which archived requests reach the same backup pool.
* D. Rajput, N. Chauhan and S. Kosaraju, [Cheap Verifiers, Large Blind Spots](https://arxiv.org/abs/2609.01345v2), study verifier blind spots. Z. Zheng and coauthors, [Evidence Lineage and Verifier Selection for Commit Gates in Tool-Using Language Agents](https://arxiv.org/abs/2609.10969v3), study how shared information affects an extra check. Their results motivate testing dependence. They do not supply our assumed miss budgets or sensitivities.
* C. Chen and coauthors, [Bench2Robust](https://arxiv.org/abs/2608.11977v2), intervene on recoverability under tool failures. The next validation needed here is a prospective, fixed-protocol trial with clean resets, independently graded misses, checks on resolved cases and entirely new families.

The mathematics uses established ideas. D. Bertsimas and M. Sim's [The Price of Robustness](https://doi.org/10.1287/opre.1030.0065) (2004) treats budgeted uncertainty. A. Condon and coauthors' [pipelined filter ordering](https://doi.org/10.1145/1497290.1497300) (2009) includes adversarial multiplicative regret. R. Tan and V. Nagarajan's [distributionally robust sequential testing](https://arxiv.org/abs/2603.23705v1) (2026) considers independent tests with interval uncertainty. T. Lidbetter's [search game](https://doi.org/10.1137/120893938) (2013) seeks all hidden objects. Here the first successful backup ends a list and a missed trigger suppresses the entire list. The proposed contribution is the exact joint analysis of order, concentrated misses and conditional audit sensitivity on these matched panels, with explicit limits on the benefit of deeper fallback. Other work on search, inspection or ordering may overlap. We make no priority claim.

