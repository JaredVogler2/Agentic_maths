# Fixed inspection orders with unequal test costs

**Question.** Suppose an aircraft subsystem passes when at least four of its six pumps and at least two of its three sensors work. An inspector pays for each test, in a fixed order, up to and including the first test that certifies success or failure. Which order should the inspector print? This supplement gives an approximation scheme even when the prices and pass probabilities are all different. The result concerns computation of the fixed benchmark. The cost of that benchmark relative to adaptive testing is a separate question in the [main paper](paper.md).

**Theorem 1e (proposed).** For any fixed $0<\epsilon\le 1$, a deterministic algorithm computes a permutation with expected cost at most $(1+\epsilon)F$ in polynomial time. Here $F$ is the minimum expected cost among fixed permutations with no skipping until certification. The tests are independent with known rational pass probabilities strictly between zero and one and positive rational costs in binary. The following functions are covered.

1. Any symmetric Boolean function, including any threshold on the number of working components. More generally the function may be an arbitrary table of the counts of successes within a fixed number of types.
2. Any read-once AND/OR formula.
3. Any binary tree of arbitrary Boolean gates on disjoint modules of kind 1, with a fixed upper bound $d$ on the number of types **in each module**. The number of modules can grow. A module occurs just once. Every test belongs to exactly one type in one module.

A leaf that is a single bit gives case 2. A single module gives case 1. Costs and probabilities can differ within the same type. Unobserved tests are allowed both outcomes when checking certification. The proof also permits zero-cost tests, which we always place at the start. A constant function has cost zero. The polynomial degree depends on $\epsilon$ and $d$. The proof gives no efficiency claim for high accuracy at industrial scale.

## Relation to earlier algorithms

[Nielsen, Rohwedder and Schewior, Theorem 2 and Section 5](https://arxiv.org/abs/2507.05877v2) give a polynomial-time approximation scheme (PTAS) for symmetric functions with unit costs. They ask whether there is a PTAS for arbitrary costs. They point to the problem with independent guesses in logarithmically many price classes. Part 1 proposes a positive answer. We use their idea of restarting at shifted time scales and optimizing partial orders for short ranges. See also [Sitters, Sections 2–3](https://arxiv.org/abs/1307.4289v3) on segmented minimum latency problems.

The step that allows unequal prices is a swap argument applied to **blocks of completion times**. In an optimum for a block problem, tests assigned to a later date cannot straddle an earlier test of the same rounded price and type in probability order. This reduces each price class to two short descriptions starting at opposite ends. We allow descriptions of different lengths and bound their *sum*. There are only polynomially many descriptions over all price classes combined. Expanding the descriptions adds tests to each set, so probability comparisons need only inclusion.

[Happach, Hellerstein and Lidbetter, Section 5, Theorem 11](https://arxiv.org/abs/2004.05954v4) ([journal version](https://doi.org/10.1287/ijoc.2021.1124)) give a factor of eight for read-once AND/OR formulas, in pseudopolynomial time for general integer costs. We use their idea of combining probabilities of certificates. To handle binary prices and very small residual probabilities, track all three possible states at a fixed number of deadlines using multiplicative rounding. This lets us combine the count modules without enumerating their joint choices. The [companion algorithm](ORDER.md) gives a smaller polynomial for a weaker unit-cost guarantee on read-once formulas. A separate [hardness proof](HARD.md) treats the exact optimum for a symmetric function with two changes. These comparisons identify the antecedents checked. They do not establish priority.

## From short chains to one fixed order

Let $Z$ be the set of free tests. Move all of them to the start. This cannot increase cost because it only gives extra information at any positive expenditure. If $P(Z)=0$, stop for free, where $P$ denotes the probability of an unresolved answer defined below. Otherwise scale the cheapest positive cost to one. Fix a rational $\delta$ with $0<\delta\le\epsilon/12$, put $r=1+\delta$, and let $b_i=r^i$, $0\le i\le T$, where $T$ is the first index at which $b_T$ covers the sum of all prices. The number of dates is polynomial in the binary input length for fixed accuracy. All prices, dates, weights and comparisons use rationals.

Write $P(S)$ for the probability that observing all tests in a set $S$ fails to certify the answer. It decreases weakly under inclusion. Write $O_i$ for the longest prefix of one optimal permutation whose price is at most $b_i$, measured as if every test were executed. If the random cost on a realization is $X$, observing $O_i$ leaves the answer uncertain precisely when $X>b_i$. Thus
$$
 b_0 P(Z)+\sum_{i<T}(b_{i+1}-b_i) P(O_i) \le r F . \tag{1}
$$
The left side rounds each positive completion up to a grid point. On certification by the free tests $X=0$ and the charge is zero. Otherwise $X\ge1$.

Put $K=\lceil1/\delta^2\rceil$. For each of the $K$ possible residues cut the sequence of dates after every $i<T$ of that residue modulo $K$. This gives windows of at most $K$ dates each. For $i<T$ use weights
$$
 w_i=b_{i+1}-b_i+b_i\mathbf1_{\{\text{cut after }i\}},\qquad w_T=0 .
$$
Each window is solved independently. We need a nested chain of sets $S_i$ in each window, of total test cost at most $(1+4\delta)b_i$ at every date, with $S_T$ all tests in the last window. For each window require
$$
 \sum_{i\text{ in window}} w_i P(S_i)
 \le (1+\delta)\sum_{i\text{ in window}} w_i P(O_i). \tag{2}
$$
In particular these are comparisons with the same optimal permutation even though it is unknown.

Print the free tests first. Then print the successive set differences within each window, starting each window from the empty set. Delete every repeated test after its first occurrence. For each date $i$ the total cost printed so far is at most
$$
 D_i=(1+4\delta)\left(b_i+\sum_{\substack{h<i\\\text{cut after }h}} b_h\right).
$$
By then all of $S_i$ has appeared. The expected cost is bounded by charging each outcome still unresolved after free tests up to the first $D_i$ with certification by that date. Since $D_{i+1}-D_i=(1+4\delta)w_i$, the bound is
$$
 (1+4\delta)\left[b_0P(Z)+\sum_{i<T}w_i P(S_i)\right].
$$
Averaging the cut weights on the *reference sets* adds $\sum_{i<T}b_i P(O_i)/K$, at most $1/(K\delta)$ times the sum in (1). Choose the offset minimizing the computed bound. By (1) and (2) the result costs at most
$$
 (1+4\delta)(1+\delta)(1+1/(K\delta))rF
 \le (1+4\delta)(1+\delta)^3 F \le (1+\epsilon) F . \tag{3}
$$
Only a finite enumeration is needed. Work in one window from now on.

## Price classes and exchange

Write $a$ and $b$ for the first and last budgets of the window, and $\ell$ for its length. Thus $R=b/a\le r^K$, bounded by a constant at fixed accuracy. An assignment gives each test a label in $\{1,\ldots,\ell,\ell+1\}$, its first local date, or $\ell+1$ if unused. Its set at a date consists of all tests assigned up to that date.

Use the following comparison problem. It will be approximated, so solving it directly is unnecessary.

- Put all tests cheaper than $\tau=\delta a/n$ in the first set at modified price zero. Their true total cost is at most $\delta a$. If some tests actually cost zero, include them here too.
- Exclude every test more expensive than $b$. For every remaining test round its price up to the next point of $\tau,r\tau,r^2\tau,\ldots$, leaving a grid price unchanged. Denote the new price by $u$. The number of positive price levels is at most $2+\log_r(Rn/\delta)$.
- At each date require total modified price at most $r b_i$. Impose the final all-tests condition when relevant. Minimize the left side of (2).

The reference prefixes with the cheap tests added are feasible. Consequently this optimum is no greater than the right side of (2) without its factor $1+\delta$. First assume the probabilities are distinct within each group defined below. Among minimizers choose one whose label vector is lexicographically least, in a fixed order that within each group of common module, type and positive modified price lists tests by nondecreasing pass probability. Break equal probabilities by index. Call this the reference assignment for the remainder of the proof.

**No straddling.** In a group there cannot be three positions $x<y<z$ with labels $j,i,j$ and $i<j$. Indeed, swapping the label of $y$ with that of either endpoint preserves prices and feasibility. Only the dates from $i$ through $j-1$ can be affected, including the last date if $j$ denotes unused. At each affected date exactly the middle test is selected among these three. Keeping all other choices fixed, the objective for those dates has the form $A+Bp$ when the selected test has probability $p$. Condition on all other observations. The outcomes of the single selected test give two fixed costs because the three tests are interchangeable in the function and unobserved tests have full support. Independence then gives the affine expression, with common coefficients for all three choices.

A linear function minimized at the middle of three ordered points takes its minimum at the left endpoint too. Replacing the middle choice by the left one contradicts lexicographic minimality. This argument needs the weighted objective for the window. The three alternatives need not be ordered separately at each date.

For probabilities tied within groups, perturb them into the open interval in strict order respecting the index tie break, and take a sequence of such perturbations tending to zero. Feasibility is unchanged. Among finitely many assignments, one chosen for the perturbed problems occurs infinitely often. Its objective in the limit is optimal by continuity and it still has no straddling in the fixed order. Use this assignment as the reference. No perturbation is needed in the algorithm.

**Few runs.** The latest label occupies a single interval, possibly empty. Delete that interval. The same property holds on the remaining sequence for the next label. Inserting a contiguous interval adds at most two runs. Hence the original word has at most $2\ell+1$ constant runs, and the selected part lies in two end segments separated by the unused interval. With no unused tests take the whole word as the left segment. These statements apply inside each price group of each type separately.

## A polynomial list for one module

Many modules may share the same prices. To avoid paying an additive rounding error for each module out of the same budget, give each module a separate scale.

Let $U$ be the total modified price selected in one module by the end of this window in the reference assignment. Include the option $U=0$, for which only the initially free tests are used. Otherwise $1\le U\le r b$ after scaling. Try as $B$ all integer powers of two from one through the first at least $r b$. One guess satisfies $U\le B<2U$. Let $L\ge1$ be the number of nonempty positive groups in this module, so $L=O_{\delta,d}(1+\log n)$. Set
$$
 \eta=\delta/(4R),\qquad
 m_u=\max\!\left(1,\left\lfloor\frac{\eta B}{4KL u}\right\rfloor\right)
 \tag{4}
$$
for the group of modified price $u$.

Starting from the left end of the group, partition it into blocks of $m_u$ tests, with possibly a shorter last block. Do this separately starting from the right end. A description gives a prefix of blocks in **each** of these two lists and one date label in $\{1,\ldots,\ell\}$ for each described block. A test receives the earliest label assigned to it, default unused. Some descriptions overlap.

To encode the reference assignment, cover the two selected end segments by their respective shortest block prefixes. In a covered block assign the earliest label of a selected test from the segment it covers. This adds all reference tests by their original dates. At a fixed date any extra test in a block is separated from a test scheduled by that date by a change of label in that block. There are at most $2\ell$ such blocks per orientation. Unit blocks introduce no extras. For $m_u>1$ the extra price per group is bounded by $4K m_u u\le\eta B/L$. Thus the total extra price of the module is at most $\eta B$ at each date.

If $s_u$ tests are selected in the group, the two prefixes together use at most $2+s_u/m_u$ blocks. For every group,
$$
 \frac{1}{m_u}\le \frac{8KL u}{\eta B}.
$$
The number of blocks described across the module is therefore at most
$$
 Q=\left\lceil 2L+8KL/\eta \right\rceil ,
$$
using $\sum s_u u=U\le B$, with the sum over groups. Enumerate all $2L$ nonnegative prefix lengths totaling at most $Q$, rejecting impossible lengths. Their number is at most $\binom{Q+2L}{2L}$. There are at most $K^Q$ choices of block labels per length vector. This product is at most $2^{O_{\delta,d}(1+\log n)}$. The exponent is linear in the number of price classes. Guessing an arbitrary endpoint of the full test list in each class would lose this property.

For each module retain its list of actual nested test sets. Enforce all forced inclusions and exclusions and, if necessary, full inclusion at the last date. The lists jointly contain an expansion of the reference assignment. Since the sum of all $U$ is at most $r b$, at every date the extra price across modules is at most $2\eta r b\le\delta a$. In true prices the combined expansion costs at most
$$
 r b_i+\delta a+\delta a \le (1+3\delta)b_i .
 \tag{5}
$$
Its objective is no larger than that of the reference assignment by inclusion, irrespective of their respective costs. With only one module we can simply evaluate the feasible entries and choose the best. This proves (2) in particular for the arbitrary-cost symmetric case, once the probability calculation below is given.

## Computing uncertainty and merging many modules

At one date the observed bits of a module restrict its possible output to one of three states, $\{0\},\{1\},\{0,1\}$. For each type compute the distribution of its observed success count by multiplying the linear probability generating functions of the selected tests. For a vector of such counts the set of possible full counts is a box, from each observed count up to that count plus the number still untested of that type. Read the distinct output values on the box from the given table. Sum probabilities over the vectors leading to each of the three states. Since $d$ is fixed this takes polynomial time even by scanning the entire table for each count vector.

At a gate with Boolean map $g$, states $A$ and $B$ give the image $\{g(x,y):x\in A,\ y\in B\}$. Every pair of child completions can be combined because their test sets are disjoint. The two states are independent, so the probability of a given output state is a sum of products of child probabilities, all nonnegative. The probability of $\{0,1\}$ at the root is $P(S_i)$. The calculation is separate at each date. Correlation between successive dates does not enter (2).

Here is an explicit trimming procedure for choosing entries jointly when there are $m$ modules. Set $h_i=\delta b_i/m$. For each entry in a module list record the integer cost coordinate $\lfloor c_i/h_i\rfloor$ at each date, using the module's true cumulative cost $c_i$. At an internal gate **add these integers**, without rounding again. Discard entries exceeding $(1+3\delta)b_i/h_i$ at any date. The reference expansion in (5) and all of its restrictions pass these tests. Any accepted root entry has true cumulative cost at most $(1+4\delta)b_i$, since each of the $m$ original roundings loses less than $h_i$.

An entry stores these integer coordinates, the three exact state probabilities at each date and a witness. For indexing a probability, reserve a bin for zero and use intervals of ratio $\lambda=1+\delta/(4m)$ for positive values, with a bin boundary at one. At every module, retain one entry for each combined key of integer prices and probability bins. At each gate try every pair of retained child entries, computing the actual probabilities from their witnesses by the product rule, and trim in the same way. All forced tests and the full final set when required are enforced in the module lists, before this step.

For any subtree with $v$ nodes, the reference expansion has a representative with the same vector of integer prices and with each state probability at most $\lambda^v$ times its corresponding reference probability. A leaf incurs at most one factor. At a gate the nonnegative product rule multiplies the two bounds, and binning adds at most one factor. Zero is preserved. Integer coordinates never change in a merge except by the prescribed addition. The root has $2m-1$ nodes, so
$$
 \lambda^{2m-1}\le e^{\delta/2}\le 1+\delta.
$$
Choose the retained root witness minimizing the objective. The reference expansion was no worse than the window optimum in uncertainty. This proves (2) and completes (3).

For the bit bound, let $D$ be the product of all input probability denominators. Every state event has probability an integer multiple of $1/D$. Compute at each node using the product of denominators in its subtree as a common denominator. There are $O(1+(m/\delta)\log D)$ bins, constructible by repeated rational multiplication. The number of price coordinates per date per entry is one, with $O(m/\delta)$ possible values. Each key uses at most $K$ dates. Candidate sets, bin indices, all exact arithmetic, the number of offsets and the number of window problems are therefore polynomial in the binary input length for fixed $\epsilon,d$. Binning only noncertification would be insufficient, since a gate can depend on either certified outcome.

An [independent challenge](CHALLENGE.md) checks the restart bound with widely separated costs, long descriptions and the probability compression. A [coupon collection application](COUPONS.md) uses the short-window part of the approximation argument with a different stopping rule.

## Scope of the claim

The restart rule handles arbitrary binary price ratios by optimizing independent short chains. The interval argument applies only to interchangeable tests in the target function, and price rounding is what makes the swap feasible. Independence is needed both for the affine comparison and the product recursion. A correlated inspection record, a rule that deletes irrelevant tests, or exposure of outcomes before the next test can change the problem. No claim about the exact computational complexity of the optimum is required for this approximation scheme.

## How to challenge the calculation

Take the OR of three tests with probabilities $1/3,2/3,2/3$, equal prices and a single available place. Use zero for selected and one for unused. The lexicographically least optimal label vector is $(1,0,1)$, a forbidden triple. The tied optimum $(1,1,0)$ has the required form. Sorting with an index tie break and taking the first unperturbed optimum would lead to an incorrect proof.

The [reference planner](scripts/planner.py) uses fractions, nested block lists and the three-state recursion. For very small menus it can enumerate all assignments directly. The implementation uses the two ends even for singleton blocks when the direct shortcut is off. A grid fitting in a single window needs no offset enumeration. The implementation uses the actual ratio $b/a$ for $R$. All of these choices preserve the bounds. For example, from the scripts directory one can compute a two-out-of-three order as follows.

~~~python
from fractions import Fraction as F
from planner import Module, plan
system = Module(((0, 1, 2),), {(i,): int(i >= 2) for i in range(4)})
order, cost, upper = plan(system, [1, 2, 2], [F(2,5), F(3,5), F(4,5)])
~~~

With the default $\epsilon=1$ this returns order $(0,1,2)$ and expected cost $101/25$. In this small case the cost is optimal. The theoretical approximation ratio is a worst-case bound.

The [checker](scripts/scheme.py) and [output](evidence/scheme.json) include the following separate tests of the proof.

- Enumerate 588,256 assignments in three-date problems. In each of 15,446 quota comparisons an optimum with no forbidden triple exists. In 124 comparisons the lexicographically least optimizer itself violates the condition, all with probability ties.
- Test 22,816 group words including deliberately oversized blocks to exercise overlaps. There are 53,263 date checks with strict inclusion. Separately check (4) at 156 larger budgets with 451 groups for which the computed block size exceeds one.
- Directly evaluate every completion pattern on ten small systems and enumerate every permutation to check the returned cost and bound. These include free tests, a count table with two types and a nonmonotone gate.
- Check 28 three-module gate problems against a direct search over 146 feasible assignments each. Test the restart calculation on 976 offsets and 1,976 completion dates with several windows. The large-scale checks concern the block and weight inequalities, not a large-scale run of the optimizer.
