# How many successes must a scoring rule discard to reverse a ranking?

A rule that changes a comparison by counting one success and ignoring all the rest has limited operational appeal. We therefore ask for the largest number of successes that can still earn credit in the originally better arm while giving the other arm a specified lead. This is an exploratory extension motivated by the [posted comparison's held-out tie](MOTION.md). The [public protocol](MOTION_PLAN.md) did not specify the results in this note.

## 1. The constraint

There are $n$ successful observations from A and $m>n$ from B. Each success has a resource vector. The numbers of trial opportunities in the two arms are equal, with unsuccessful observations earning zero. A common scoring rule gives the same credit in both arms to the same resource vector. If the rule admits a cost, it must also admit every coordinatewise smaller cost. A deterministic rule is thus a lower set in the finite partially ordered set of observed vectors. It extends by downward closure to every cost. Ties at the same vector are inseparable. Task-specific exceptions are excluded here.

Write $(a,b)$ for the two credited counts. Require $a-b\ge g$ for a positive integer $g$. Let $D$ denote the largest $b$ subject to this requirement. Let $D_L$ maximize the mean $b$ over an equiprobable list of $L$ deterministic rules, requiring a mean lead of at least $g$. Repeated rules are permitted, and each draw applies one rule to both arms. Write $D_\infty$ for the corresponding optimum with arbitrary probabilities. The constraint is on the mean, so a drawn rule can favor B. Since $a>b$ and $n<m$ in the required mean, $b/m$ is also the smaller of the two retained fractions.

A monotone rule taking values in $[0,1]$ is equivalent for this question to arbitrary randomization. Threshold its credits at a common uniform draw to get a deterministic lower set. Conversely the probabilities from any lottery are valid credits. Thus all three problems are feasible exactly when one deterministic rule can deliver lead $g$. Assume feasibility below. We always have $D\le D_L\le D_\infty\le n-g$.

## 2. A sharp bound at every menu length

Let $h\ge1$ bound the number of B successes at a single identical cost vector. There is no corresponding restriction on A. Put

$$
 N=n-g+1,\qquad d=D,\qquad e=\min(N,d+h),\qquad j=\lceil L/e\rceil.
$$

**Theorem R1.** Over all panels with given $n,m,g,d$ and multiplicity bound $h$,

$$
 \begin{aligned}
 L D_L&\le\min\{L(N-1)-j(N-e),\ jd+(L-j)m\},\\
 D_\infty&\le N(1-1/e).
 \end{aligned} \tag{R1}
$$

One scalar-resource panel attains both bounds for **all** $L$ simultaneously, for every $1\le g\le n<m$, $0\le d\le n-g$ and $h\ge1$.

**Proof.** Call a lower set high if it gives lead at least $g$, low otherwise. A high set has $b\le d$. Extend it by admitting one currently minimal excluded cost vector at a time until its lead drops below $g$. This step exists because the full panel has negative lead. Just before that step B has at most $d$ credits, and just after it B has at most $d+h$. A credits can only increase and end at most $d+h+g-1$ at the crossing. Therefore every high set earns at most $g-1+e$ on A and its lead is at most $g-1+e$. Every low set has lead at most $g-1$.

A feasible lottery must therefore put mass at least $1/e$ on high sets. For an equal list this requires at least $j$ slots. Relative to awarding all $n$ A successes, each high slot sacrifices at least $N-e$. Subtract the required lead $Lg$ from this bound on total A credit to obtain the first entry of the minimum. The other follows by counting B credits directly. With high mass at least $1/e$, the first argument gives the displayed continuous bound.

**Simultaneous attainment.** Give all successes increasing scalar costs in the following order. Use a new cost for each observation except the stated tie.

1. $g-1+e$ observations from A.
2. $d$ observations from B, one by one.
3. $e-d$ observations from B, all tied.
4. $N-e$ pairs, each consisting of B followed by A.
5. The remaining $m-N$ observations from B.

A deterministic rule takes a prefix through a complete cost block. The tied block, of size at most $h$, drops the lead to $g-1$. No subsequent cutoff restores it. Hence $D=d$. The initial high point with B credit zero mixed in proportion $1/e$ with the point $(n,N)$ gives $D_\infty=N(1-1/e)$.

For a list, use $j$ high cutoffs retaining $g-1+e$ A credits each and the remaining $L-j$ low cutoffs retaining $n$ A credits each. The high slots can retain any integer from zero to $d$ on B and the low slots any integer from $N$ to $m$. Their sums span every integer from $(L-j)N$ to $jd+(L-j)m$. The lead constraint caps the total at $L(N-1)-j(N-e)$. This cap is at least the lower endpoint since $je\ge L$. This proves the claim. $\square$

**Scale of the effect.** With no tied B costs, $e=d+1$. The worst difference $D_\infty-D$ over all $d$ is

$$
 N+1-\min_{1\le r\le N,\ r\ {\rm integral}}(r+N/r).
$$

Only the two integers bracketing $\sqrt N$ need checking, by monotonicity on either side. Thus randomization can retain almost $N$ additional successes even with a single burden and distinct resource levels. This is an extremal comparison. It does not establish that a particular service should randomize.

## 3. Exact worst loss from equally likely draws

A service may accept lotteries but require a uniform random integer from one through $L$.

**Theorem R2.** Fix $n,g,L$ and allow any finite $m>n$. If no two B successes have identical resource vectors, the exact maximum of $D_\infty-D_L$ is

$$
 \max_{0\le u\le n-g,\ u\ {\rm integral}}
 \frac{u(n-g-u)}{Lu+1}. \tag{R2}
$$

The bound holds on any finite resource order. Scalar observations with all costs distinct suffice for equality.

**Proof.** The convex hull of the attainable deterministic score pairs gives the randomized region. If an optimal pair is itself deterministic, the loss is zero. Otherwise one can take a mixture of a high point $(a,b)$ with lead $g+u$, $u\ge1$, and a low point $(x,y)$ with lead $g-v$, $v\ge1$, achieving mean lead exactly $g$. This follows by optimizing a linear functional over the hull intersected with one half-plane. The low weight is $u/(u+v)$.

Use $s=\lfloor Lu/(u+v)\rfloor$ low entries and $L-s$ high entries. The total lead surplus is the integer $r=Lu-s(u+v)$. Extend entries one cost vector at a time until the total lead first equals $Lg$. It must eventually cross because taking all observations in every entry gives negative lead. No step can decrease the lead by more than one. The total B credit increases by at least $r$ because the A credit cannot decrease. Thus the loss from the continuous optimum is at most

$$
 \frac{1}{L}\left[\frac{r}{u+v}(y-b)-r\right]
 =\frac{1}{L}\frac{r}{u+v}(x-a)
 \le \frac{u(n-g-u)}{Lu+1}.
$$

Indeed $x-a\le n-g-u$ and $r/(u+v)\le Lu/(Lu+1)$, because $r\le Lu$ and $u+v\ge r+1$. If $x-a<0$ the original pair could not have been optimal.

For any strictly positive candidate in (R2), give increasing distinct costs to $g+u$ observations from A, then $n-g+(L-1)u+1$ from B, then the remaining $n-g-u$ from A. Append B observations if necessary to make $m>n$. Even immediately after all A observations, the deficit from the required lead is $(L-1)u+1$. No list of length $L$ can include an entry touching the last block of A, since each other entry offers surplus at most $u$. Thus $D_L=u$, attainable by retaining the first $u$ observations from B in each entry. Mixing the initial A block with the prefix ending at the last A, with the latter chosen with probability $u/(Lu+1)$, attains the gap in (R2). The cases $n-g\le1$ give zero directly. $\square$

## 4. Interpretation and checks

The derivation relies on a finite chain of expanding sets with a known largest downward step in the lead. It does not require the resource order to be total. The construction in Theorem R1 depends only on counts, so the sharp universal bound cannot be tightened from those counts alone. A given panel can be much more restrictive.

[Exact tests](motion/limits.py) enumerate 8,868 ordered patterns of tied cost blocks for $n=1,\ldots,4$ and $m=n+1$. They optimize lotteries by repeated integer convolution, and arbitrary probability choices by checking every pair of cutoffs. There are 35,080 feasible panel, margin and length comparisons, including 5,980 without tied B observations. Further checks cover 12,600 sharp menu examples and 315 sharp rounding examples. See the [counts](motion/limits.json) and [computational companion](COVERAGE_COST.md).

The convex-hull argument is standard. [Hardt, Price and Srebro](https://arxiv.org/abs/1610.02413) use randomization on ROC regions for equalized odds. [Agarwal and Deshpande](https://arxiv.org/abs/2406.03142) compare deterministic and randomized fair classification. We read the relevant problem formulations and randomization arguments. Our constraint concerns two systems evaluated on the same lower set with an integer success-count lead. The candidate results are the sharp joint dependence on ties, the deterministic retention level and menu length, and the exact worst rounding loss. The search is selective and priority deserves independent assessment.
