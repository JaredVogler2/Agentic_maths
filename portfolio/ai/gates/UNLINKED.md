# How much can a single quality rule change the December voice comparison?

The [fixed-gate audit](VOICE.md) reports an Interaction result that depends on whether the nonresponse flag is counted. Here we ask a stronger question. Could *some other* monotone rule certify the same direction if it ignored nonresponse? We optimize over all such rules on specified quality fields, allowing arbitrary dependence between the task rewards and the quality records within each cell. We then ask for **one rule** that works both overall and on the tasks both submissions completed.

## Findings

* Without using nonresponse or penalizing unscored Generation, no common monotone rule on the other four flags and the Generation issue share can guarantee a reversal. This holds even with the exact issue shares on scored calls, arbitrary interactions between features, and potential later resolution of missing values.
* With no separate penalty for unscored Generation, the maximum change in credit allowed for one nonresponse flag must exceed $1/166$ to guarantee a reversal. This threshold is sufficient too.
* Suppose nonresponse cannot be used. Counting an unscored Generation result against a call can then change the answer. The exact penalty cap required to win overall is strictly above $3/31$. To win **both** overall and on shared successes with one rule requires a cap strictly above $8/61$. Both numbers use the exact issue shares. The exact-share tradeoff is attained by randomizing over just four simple gates and the always-open rule.
* If only the four remaining Interaction flags are used, allowing equal-burden credit to vary by more than $3/145$ between language/domain cells also permits a guaranteed overall reversal. A single hypothetical linkage attains both least favorable curves at all cell-variation levels in this panel.

All comparisons use fixed December 2026 submission packages with different run conditions. The optimization is retrospective, including the choice of cutoffs. An unscored row indicates missing coverage. A penalty for it is a policy choice, with no inference about what an adjudicator would have found.

![Penalty frontiers and largest simultaneous guarantees](figures/links.svg)

On the left, “both” means the full comparison and the shared-success comparison. “Share” uses the exact issue ratio, while “binary” uses the published failure threshold. The right panel shows the tradeoff when a policy ignores nonresponse and can withhold all credit for missing Generation coverage. Points $P$ and $C$ are simple rules defined below. Percentages are rounded. The displayed formulas give exact cutoffs.

## Panel and admissible policies

A denotes the Gemini Live 1 package and B the GPT Live 1.2 package. Each has 50 task trials and 50 separate quality records per cell, in 18 language/domain cells. On 900 scored task pairs, 732 succeed in both arms, 60 in A only, 63 in B only and 45 in neither. Failures always receive zero. We use the same rule for each arm. A completion assigns the quality records to the tasks by any bijection in each cell, separately by arm. It never separates different fields of one quality record.

Let $H_F(g)$ denote the **least** lead of A over B under gate $g$ on the full comparison. Let $H_S(g)$ be the least lead when credit counts only on the shared successes. Both are in expected credited successes. The linkage is held fixed when taking the expectation over the gate. For a fixed rule, one assignment minimizes both. In each cell put A's lowest credits on shared successes, then on A-only successes. For B reverse the credit ordering and place the highest credits on shared successes, then on B-only successes. Remaining slots are unrestricted. The populations overlap, and the second is selected using both outcomes.

The [published scoring code](https://raw.githubusercontent.com/sierra-research/tau2-bench/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/src/tau2/metrics/call_quality.py) defines five Interaction flags. They are nonresponse $N$, interruption $I$, selectivity $S$, monologue $M$ and tool misuse $U$. One denotes an adverse flag. Nonresponse combines missed turns, mean response latency over three seconds or failure to yield. Interruption instead captures more than three agent onsets over caller speech. There are 224 flagged and five unresolved nonresponse records on A, and 832 flagged and none unresolved on B. The additional binary field $X$ marks an unscored Generation result, affecting 15 A and 92 B calls. For scored calls let $z$ be the ratio of issue count to scored utterance count in the published Generation fields. The issues concern naturalness or speech fidelity. Its binary version is $\mathbf 1\{z>1/4\}$, the published call-level failure threshold. Unknown flags can be either zero or one. For the upper bounds we even allow use of a latent $z\in[0,1]$ for unscored calls, with $X$ still indicating original coverage. These are analytic completions, with no claim about implementability by the simulator. By monotonicity the least favorable values of all unresolved fields are one for A and zero for B. We retain the measured $X$ throughout.

A common rule $g$ has range $[0,1]$, gives one at the all-clear, documented, zero-issue profile and is weakly decreasing in all coordinates. Moving $N$ from 0 to 1 at fixed other coordinates can lower credit by at most $\alpha$. Similarly changing $X$ can lower credit by at most $\beta$, for $0\le\alpha,\beta\le1$. Thus $\alpha=0$ prohibits using $N$. All our lower witnesses can be applied without imputing $z$ when $X=1$. More precisely, their credit there is independent of $z$. The upper bounds apply even if this observability condition is dropped. The same sharp values hold in both classes. When $\beta=0$, the stricter observable class necessarily ignores $z$ as well, since the two coverage states must agree at every $z$.

The normalization fixes the natural unit of credit. In particular the always-closed rule in the main paper is excluded. At $\alpha=\beta=0$, dropping normalization changes the maximum overall guarantee from $-3$ to zero. Indeed the same upper certificate gives $-3g(\mathbf 0)\le0$.

## Two exact single-population values

Set $b=\min(\beta,1-\alpha)$. The largest guaranteed lead for **each population separately** is

$$
d+n\alpha+x b+e\min(\alpha,b).
\tag{1}
$$

| Population | Generation input | $d$ | $n$ | $x$ | $e$ |
|:--|:--|--:|--:|--:|--:|
| Full | Binary | $-3$ | 498 | 18 | 1 |
| Full | Exact share | $-3$ | 498 | 31 | 2 |
| Shared | Either | 0 | 435 | 12 | 1 |

For example, allowing an unrestricted nonresponse penalty but ignoring unscored status gives a maximum of 495 overall. Using just the four other Interaction flags plus unscored status, the simple rule “withhold credit if Generation is unscored **and** interruption is flagged” gives at least 15 overall and 12 on shared successes. This uses the joint pattern of missingness and interruption. It does not require estimating a missing issue share.

**Proof by pairings and gates.** To equalize totals, include three fictitious perfect A successes in the full analysis and none in the shared comparison. The fictitious rows each contribute known credit one. With adverse values for unresolved fields, select the required success quotas within each cell and pair the resulting two arms, freely across cells. Cells restrict which rows can count as successes, while comparisons of credits under a common gate need not be within a cell.

For every row of the table there are two explicit pairings in the [certificates](evidence/links_certificates.json). In each, B is weakly better on $I,S,M,U,z$ in every pair. If B is worse on $X$ it is also worse on $N$. The two counts of pairs on which B is worse on $(N,X)$ respectively are $(n,x+e)$ and $(n+e,x)$. Each nonresponse-only violation contributes at most $\alpha$ to A's lead. A joint violation contributes at most $\min(1,\alpha+\beta)=\alpha+b$. Other pairs contribute at most zero. Subtract the fictitious credits and take the smaller of these two bounds to get (1). At zero penalties even a single one of these linkages bounds every rule in the class.

For the lower bounds write $O=1$ and use four gates with values zero or one.

| Gate | Condition for credit |
|:--|:--|
| $R$ | $N=0$ |
| $P$ | $IX=0$ |
| $C$ | $X=M=0$ and $z$ at most the first cap below |
| $D$ | $X=M=0$ and $z$ at most the second cap below |

| Flag state | Cap for $C$ | Cap for $D$ |
|:--|--:|--:|
| $I=0$ | $7/15$ | $7/15$ |
| $I=1,\ U=0$ | $1/8$ | $5/26$ |
| $I=1,\ U=1$ | $3/28$ | $4/25$ |

We found these caps by examining optimizing rules on the observed profiles and simplifying their cutoffs. They have no claimed service-quality interpretation. Each gate obeys the monotonicity and normalization conditions. For binary Generation, or either shared comparison, the gate

$$
(1-\alpha-b)O+\alpha R+bP
$$

attains (1). For the full exact-share comparison take

$$
(1-\alpha-b)O+\alpha R+(b-\alpha)_+C+\min(\alpha,b)D.
$$

To verify attainment it suffices to check $O$, $R$, the relevant single gate $P$ or $C$, and the equal mixture $RP$ or $RD$, where a string denotes its *average* of gates. Indeed, for $\alpha\ge b$ mix $O,R$ and the equal mixture with weights $1-\alpha-b,\alpha-b,2b$. When $\alpha\le b$ mix $O$, the relevant single gate and the equal mixture with weights $1-\alpha-b,b-\alpha,2\alpha$. Each worst lead is concave as a function of the rule, so the guarantee is at least the interpolation of the verified guarantees. The upper bound matches it. The table in the next section contains the individual checks. $\square$

## A single gate for two comparisons

The exact-share gate $C$ gives a worst lead of 28 overall but $-20$ on shared successes. A rule is allowed to trade off these two guarantees. In particular with $\alpha=0$ the complete requirements for a pair of guaranteed lower bounds $(f,s)$ are

$$
f\le -3+31\beta,\qquad s\le12\beta,\qquad
32f+13s\le -96+732\beta.
\tag{2}
$$

The last inequality is the tradeoff missed by reporting separate optimizations. At $\beta=1$ the largest overall guarantee subject to a nonnegative shared guarantee is $159/8$, attained by $5P/8+3C/8$. This uses a random gate with the same distribution for both arms. The figures concern expected credits. A deterministic gate need not achieve every intermediate tradeoff.

**An exact strict-win test.** For any $\alpha,\beta$ in the exact-share analysis, one common rule gives strictly positive guarantees on *both* populations if and only if all four inequalities hold.

$$
\begin{aligned}
21726\alpha+732b&>96,\\
7248\alpha+261b&>33,\\
500\alpha+31b&>3,\\
498\alpha+33b&>3.
\end{aligned}
\tag{3}
$$

Necessity follows by applying the same pairing argument to weighted sums of the two guarantees. For weights $p,q$ create $p$ copies of the full quotas and $q$ copies of the shared quotas, keeping all copies separate for selection. Pair freely among the selected rows of the two expanded arms, including $3p$ perfect A rows. Since each copy of a population contributes at least its own worst lead, **any** such pairing bounds $pH_F(g)+qH_S(g)$ from above. No pairing in this proof is posited to be the actual linkage. The four certificates have $(p,q)$ equal to $(32,13),(11,4),(1,0),(1,0)$, respectively. The coefficients on the left in (3) are exactly the counts of $N$ and $X$ violations. The constants are $3p$.

For sufficiency the lower boundary in $(\alpha,b)$ runs through the following points, verified by intersecting consecutive lines of (3) and the axes. The first column divides every other entry. Rule coefficients are weights. Unallocated weight goes to $O$.

| Divisor | $\alpha$ | $b$ | $R$ | $P$ | $C$ | $D$ | $H_F$ | $H_S$ |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 61 | 0 | 8 | 0 | 5 | 3 | 0 | 0 | 0 |
| 811 | 2 | 47 | 2 | 2 | 43 | 2 | 0 | 0 |
| 7849 | 20 | 437 | 20 | 0 | 417 | 20 | 0 | 0 |
| 177 | 1 | 1 | 1 | 0 | 0 | 1 | 0 | 415 |
| 166 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 435 |

The leads are exact sorted-quota calculations. Interpolation gives nonnegative guarantees along the boundary by concavity. For a strict point move inward along its ray to the boundary, say to $(t\alpha,t b)$ with $t<1$. Replace $(1-t)(\alpha+b)$ of the always-open weight by $(1-t)\alpha R+(1-t)bP$. Both $R$ and $P$ strictly improve both guarantees over $O$, proving sufficiency. $\square$

### Full tradeoff for arbitrary penalty caps

The following table gives a finite formula for the entire exact-share tradeoff. Use the nonnegative weight vector $(p,q)$ for overall and shared guarantees. In a price row $(a,c)$, set $(\alpha,b)=(a,c)/(a+c)$. A string denotes a rule averaging its letters. The displayed pair $(v,w)$ is its scaled excess

$$
(v,w)=(a+c)(H_F+3,H_S)-a(498,435).
$$

| $(a,c)$ | Gates and scaled excess pairs |
|:--|:--|
| $(0,1)$ | $P:(18,12)$, $C:(31,-20)$ |
| $(1,3)$ | $RPPP:(55,37)$, $RPPC:(69,8)$, $RPCD:(83,-25)$, $RCCD:(95,-58)$ |
| $(1,2)$ | $RPP:(37,25)$, $RPC:(51,-4)$, $RCD:(64,-38)$ |
| $(1,1)$ | $RP:(19,13)$, $RC:(32,-17)$, $RD:(33,-20)$ |
| $(1,0)$ | $R:(0,0)$ |

At a displayed price the maximum of $pH_F+qH_S$ is

$$
-3p+\frac{a(498p+435q)+\max_{(v,w)\text{ in the row}}(pv+qw)}{a+c}.
\tag{4}
$$

On the triangle $\alpha+b\le1$, interpolate linearly from the origin (value $-3p$) and the two consecutive displayed points bracketing the direction of $(\alpha,b)$. It suffices to check target guarantees $(f,s)$ by requiring $pf+qs$ no larger than these maxima at nine weights in increasing order of $p/q$.

$$
(0,1),\ (29,14),\ (30,13),\ (33,14),\ (32,13),\ (34,13),\ (11,4),\ (3,1),\ (1,0).
$$

**Verification of (4).** At each weight listed, each consecutive pair of price directions has an upper certificate with violation counts $498p+435q+\Delta$ for $N$ and $V$ for $X$, including every $X$ violation among the $N$ violations. After subtracting the baseline, the bound is $\Delta\alpha+Vb$. The [verifier](scripts/links.py) computes the required integers by solving the two equations $a\Delta+cV=\max(pv+qw)$ for the consecutive rows. It checks the actual pairing, quotas, available multiplicities, ordinary dominance, and both counts. Several pairs reuse the same certificate. There are 24 distinct exact-share certificates, plus two additional binary ones for (1). The upper bound is linear throughout each price triangle. Mixtures of the displayed policies and $O$ achieve it by concavity.

For any two adjacent weights, at each price row some **one** displayed gate attains both maxima. The verifier checks this directly. The price interpolation of those gates therefore attains the two neighboring weight bounds at the same time. Taking nonnegative linear combinations proves exactness for every intermediate weight. If a point satisfying the nine inequalities were outside the downward hull of the finitely many constructed guarantees at that price, strict separation would give a nonnegative supporting weight. The established interpolation would contradict that separation. This also proves (2), since at the first price row only the switch at $(32,13)$ matters. $\square$

## A different relaxation using just four flags

Return to the four Interaction flags $(I,S,M,U)$ only. Keep normalization but allow equal-burden credits to vary by at most $\eta$ across the 18 language/domain cells as in the main paper. The sharp worst-case A leads are

$$
\begin{aligned}
F(\eta)&=-3+63\eta+41\min(1,2\eta),\\
S(\eta)&=\phantom{-3+{}}77\eta+6\min(1,2\eta).
\end{aligned}
\tag{5}
$$

The rules optimizing the two curves can differ. A single completion of the quality links, however, realizes both curves at every $\eta$ after reoptimization. Thus the regret in [Theorem B](QUOTAS.md) vanishes here even though both curves bend. Whether a single linkage achieves all the other analyses is left open.

For (5), the [evidence](evidence/links_cells.json) specifies selected counts of each four-bit profile within every cell and arm. Shared selections are subsets of the full selections for the same profile. They therefore extend to one physical assignment of rows to the paired trial outcomes. To impose full credit at the ideal profile, add 51 **fixed** perfect A successes per cell outside the selection quotas. These artificial rows can only match ideal B rows. This number suffices because at most 50 B rows occur per cell. Equivalently in the expanded optimization increasing all ideal-profile credits to one preserves admissibility and cannot decrease the expanded objective. Subtract the known $18\cdot51$ credits at the end.

Two matchings in each population give the upper bounds. In the full comparison they pair 795 rows with 145 cross-cell edges, or 754 with 63. In the shared comparison they pair 732 with 89, or 726 with 77. Apply Theorem 1 to each and take the smaller upper line. The lower witnesses are the all-open rule at zero variation and explicit gate tables at $1/2$ and 1. The [checks](scripts/links_cells.py) verify ordering, normalization and variation over the whole binary cube, and recompute both adverse tails of cell credits for each gate. Interpolation proves (5).

With the most favorable choices of unresolved flags and links, the maximum at zero variation rises to 166 overall and 212 on shared successes. The same gate achieves both. It requires no interruption and rules out simultaneous selectivity and monologue flags. Exhaustive evaluation of the 167 nonempty decreasing subsets of the four-bit cube gives these maxima. Deterministic gates suffice for a favorable comparison by common thresholding at fixed links. These possibilities show why recording links matters. Their attainability in the simulator is unknown.

## Reproduction and scope

Use standard Python 3.10 or later without optimization, from the study directory.

    python -B scripts/links.py
    python -B scripts/links_cells.py
    python -B scripts/quotas.py
    python -B scripts/lists.py

The first two commands use the [anonymized panel](evidence/links_panel.json). The first independently verifies [52,489 nonzero pair counts](evidence/links_certificates.json), 13 policy comparisons, the strict-win points and the complete price and weight interpolation against [recorded results](evidence/links.json). The second verifies (5), solves it again by integer flow and checks the favorable endpoint. The last two test the [matching and regret results](QUOTAS.md) and [finite constants](LISTS.md) on independent mathematical examples.

To reproduce the [figure](figures/links.svg) offline run the following with any new output filename.

    python -B scripts/links_figure.py links-redrawn.svg

Two optional audits can be run independently.

    python -B scripts/links_solve.py
    python -B scripts/links_source.py

The first regenerates all matching bounds offline. It searches using minimum-cost paths and batching of equal-cost augmentations. The second reads four pinned public files, checks their lengths and SHA-256 digests against [the source ledger](evidence/voice_sources.json), verifies the paired task frame plus per-call quality fields and regenerates the panel in memory. For cached inputs append `--archive-dir PATH` with the short filenames from the ledger.

The data are derived from [Sierra Research's December archive](https://github.com/sierra-research/tau2-bench/tree/9826b62bc1ef4d00e70339c0d84a083d7e35ec79/web/leaderboard/public/submissions), credited to Sierra Research and the submitting Google and OpenAI teams. See [the license](evidence/TAU2-LICENSE.txt) and [source notes](SOURCES.md) for the specific submissions, caller and retry disclosures, submission conditions and related studies. Each panel cell gives its language/domain name, the counts of both successes, A only, B only and neither, then the two histograms. A bin contains the five flags in order $N,I,S,M,U$, with a question mark for unknown, the global ascending ordinal rank of the issue share (minus one when unscored), and a count. The rank coding retains ties. The header maps the exact cap fractions to their ranks. The masks used by the verifier insert $X$ second. Sparse certificates use integer triples giving a left row-class index, a right index and the matched multiplicity. Indices use the sorted order in the function `supplies` in the verifier. Minus one on the left denotes a fictitious perfect row.

No task-to-quality join, new model trial, call adjudication, audio or customer behavior measurement enters the result. The 1,800 December task scores used here are among the 4,400 scores this study shares with the companion third-attempt study. That overall overlap includes 1,300 October voice scores and 1,300 text scores. The extrema condition on the released summaries under the stated information restriction. They provide no statistical confidence statement or estimate of a model effect. The optimized rules and thresholds need independent, prospectively specified testing before operational use.
