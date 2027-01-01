# When can one matching rule achieve the separate task bounds?

## A convention with decision consequences

Suppose every harness uses labels $0,\ldots,m-1$ within a task. A curator renames the labels on one task, using the **same permutation in every arm**. The actual matched outcomes, the independent product calculation and all within-task equalities of labels stay fixed. But the convention that **one joint label law** applies across all tasks can now have different implications.

In the [mobile analysis](MOBILE.md), one such change can remove a strict guarantee at a quarter price. In the original retail study, one change can turn a common-law maximum of $1/2$ into $45/89$. This supplement studies the information lost when the within-task keys survive but the naming convention across tasks does not. It is exploratory. If cross-task labels have a documented meaning, retaining that meaning is a substantive restriction.

We give an exact classification for binary scores and a finite number of labels. With three labels one naming convention can always recover the entire taskwise interval. With four labels and three arms there is a sharp quantitative obstruction, confined to rows in which all three arms have two failures. In the 278-task historical panel we show how to recover both taskwise endpoints, and prove the smallest number of changed rows needed to do so simultaneously.

## The mobile reversal in six rows

Use the MUG order of the [mobile extract](evidence/mobile_scores.json), with M3A and mobile-use followed by Ghost. Labels 0, 1, 2 stand for seeds 186, 483, 567. Write $x_{ijk}=9p_{ijk}$ for the common triple law in class P. Every axis-parallel line sums to one, so $0\le x_{ijk}\le1$. Let $r$ count the imputed successes among the two missing U scores.

A row can alter its all-failure probability under P only if all three failure indicators vary. With three labels each such indicator is a constant plus $s$ times the indicator of a single label. Use $s=1$ for a unique failure and $s=-1$ for a unique success. All lower-order terms in their product are fixed by the pair margins. The variable term in the scaled all-failure mass is the product of the signs times one entry of $x$.

| Template, one-based | Product of signs | Exceptional labels in MUG order |
|--:|--:|:--|
| 31 | $-1$ | `210` |
| 50 | $+1$ | `210` |
| 65 | $+1$ | `222` |
| 68 | $-1$ | `020` |
| 75 | $-1$ | `122` |
| 77 | $+1$ | `122` |

The same six rows occur for every completion. The first and last pairs of terms cancel. Subtract all-failure mass from eligibility to obtain

$$
q(p)=\frac{76-r+x_{020}-x_{222}}{296-3r}.
$$

The constants follow by summing the product counts, where each $x_{ijk}=1/3$. If up to $b$ templates may be renamed, the exact endpoints are

$$
\frac{76-r\ \pm\big(1+\min(b,2)\big)}{296-3r}.
$$

Indeed a single edit changes the numerator by at most one. Relative to the product value the absolute deviation cannot exceed three because there are three terms of each sign. For attainment, first interchange labels 1 and 2 on template 77, changing `122` to `211`. Next do the same on template 50, changing `210` to `120`. At each stage the lower and upper witnesses are respectively $k=j-i-1$ and $k=j-i+1$ modulo three, with $i,j$ uniform independent.

Thus one simultaneous swap brings the lower endpoint to $1/4$ if $r=0$ and below $1/4$ otherwise. Two swaps put the lower endpoint strictly below $1/4$ for every completion. The upper endpoint remains above it. The product and identical-label decisions are unchanged.

## General classification

For $h\ge3$ arms let $P_h$ be the set of laws of $h$ labels for which deleting **any** coordinate gives the uniform product law. This is class P for $h=3$. The set is independent of the binary outcomes. On task $t$ write $A_{ti}$ for the set of labels at which arm $i$ fails. Let

$$
d_t=\prod_{i<h}\frac{|A_{ti}|}{m},\qquad
z_t=P\{X_i\in A_{ti}\text{ for all }i\},\qquad
q=1-\frac{\sum_t z_t}{\sum_t d_t}.
$$

Use equal task weights and assume $\sum_t d_t>0$. Under $P_h$ the denominator is fixed. With **separate** laws each task may select its own $P_h$ law. Under a **renamed common** law choose one permutation $\sigma_t$ of the $m$ labels on each task, replace all its sets by $\sigma_t(A_{ti})$, then apply one $P_h$ law to the panel. Choices of names are fixed before drawing labels. For fixed names the achievable rates form a closed interval by convexity. Every such interval contains the product rate. Thus their union is also a closed interval.

**Theorem 6.** Every finite binary panel admits **one** choice of names whose common-law interval equals the separate-law interval if and only if one of the following holds.

* $m=1$.
* $m=2$ and $h$ is odd.
* $m=3$.

In all other cases even allowing different names at the two endpoints can leave a strict gap. For $m=2$ and even $h$, two rows suffice to force $q=1/2$ instead of the separate interval $[0,1]$. For each $m\ge4$ we give a panel whose separate minimum is zero while every renamed common law has positive recovery. Extreme gaps transfer to the other end by complementing the final arm. Randomizing names and laws before label draws cannot exceed the stated outer bounds.

### Binary margins and the positive cases

Write $a_i=|A_i|/m$ on one row. The binary failure pattern law is determined up to one parameter. Relative to the product law, the probability of each pattern differs by

$$
(-1)^{j}\theta,\qquad j=\text{number of nonfailures}.
$$

Indeed any two adjacent patterns have opposite deviations because the corresponding $(h-1)$-coordinate margin is fixed. Conversely every nonnegative table of this form lifts to a label law. Sample the pattern, then sample labels independently and uniformly in their designated sets or complements. The required label margins follow from the binary product margins. A pattern requiring an empty set has zero probability.

One label is immediate. For two or three labels any nonconstant failure indicator has the single exceptional label representation used above. Rows with a constant arm have fixed $z_t$. On remaining rows $z_t$ is affine in the probability of the exceptional tuple, with coefficient $+1$ or $-1$. A single label cell has probability between 0 and $m^{1-h}$.

In the stated positive cases choose units $b_i$ modulo $m$ with $\sum_i b_i$ also a unit. Use all ones for $m=2$ and odd $h$. For $m=3$ take all ones unless $3$ divides $h$, when one coefficient becomes $-1$. Use the two laws uniform on

$$
\sum_i b_i X_i=0\pmod m
\quad\text{and}\quad
\sum_i b_i X_i=1\pmod m .
$$

Both lie in $P_h$, as every missing coordinate is uniquely determined. Translating all the labels of one row by the same amount can put its exceptional tuple in either support. Choose the support according to the sign, so the first law simultaneously minimizes all $z_t$ and the second maximizes them. This proves the result with a single naming convention.

For $m=2$ and even $h$, use one row failing only at label zero in each arm and another whose exceptional tuple differs in just one position. Simultaneous complementation on a row preserves the parity of its tuple. Under any $P_h$ law, masses are constant on each parity and the two cell masses sum to $2^{1-h}$. Thus the common total of all-failure masses is $2^{1-h}$ against total eligibility $2\cdot2^{1-h}$. Separate laws may select either parity independently.

### A sharp four-label bound

**Theorem 7.** With four labels and three arms, let $B$ be the number of fully balanced rows, those with two failures in every arm. Put $D=\sum_t |A_{t1}|\,|A_{t2}|>0$. A single naming convention suffices to bring both common endpoints within $B/D$ of the separate endpoints. Equivalently, the error at either end is at most one quarter times the share of eligibility contributed by fully balanced rows. The coefficient $1/4$ is sharp even allowing arbitrary fractional laws and endpoint-specific names.

**Proof of sufficiency.** Use the following two Latin squares, each with uniform independent first two labels. A digit gives the third label in the corresponding cell, with rows and columns ordered $0,1,2,3$.

$$
L=\begin{pmatrix}0&1&2&3\\1&2&3&0\\3&0&1&2\\2&3&0&1\end{pmatrix},
\qquad
H=\begin{pmatrix}2&3&0&1\\3&0&1&2\\1&2&3&0\\0&1&2&3\end{pmatrix}.
$$

On a row with failure counts $a,b,c$, the separate endpoints for $16z_t$ follow by binary nonnegativity, as in the [paper](paper.md).

$$
\begin{aligned}
l&=\max(0,a(b+c-4),b(a+c-4),c(a+b-4)),\\
u&=\min(ab,ac,bc,16-4(a+b+c)+ab+ac+bc).
\end{aligned}
$$

Here is an exhaustive small certificate. The four label columns each consist of three failure bits. Their unordered multiset specifies the row up to common renaming, giving $\binom{11}{4}=330$ cases. For a square $S$, let $n(S)$ count the pairs of failing first and second labels whose entry in $S$ is a failing third label. Use the following integer calculation.

    For each nondecreasing list of four members of {000,...,111} in binary
        Compute a, b, c from the bit sums and then l, u
        For each of the 24 ways to order the list at labels 0 through 3
            Count n(L) and n(H) in their 16 cells
            Record max(n(L) - l, u - n(H))
        Take the smallest recorded error for this list

| Type | Lists | Error zero | Error one |
|:--|--:|--:|--:|
| At least one constant arm | 158 | 158 | 0 |
| No constant arm, zero balanced arms | 40 | 40 | 0 |
| No constant arm, one balanced arm | 72 | 72 | 0 |
| No constant arm, two balanced arms | 48 | 48 | 0 |
| Three balanced arms | 12 | 0 | 12 |

The [checker](scripts/relabel.py) implements these loops in `universal`. Using the minimizing order separately on each row and summing the errors proves sufficiency. An error of one for these specific squares need not be optimal among all possible laws for that row.

**Sharpness, also an obstruction for all $h\ge3$.** Set $A=\{0,1\}$, $B'=\{0,2\}$, $C=\{0,3\}$. One task has failure set $A$ in every arm. A second has sets $A,B',C$ followed by copies of $A$. Each has separate minimum recovery zero by the parity construction below.

For any balanced task let $Y_i=2\,\mathbf1_{A_i}(X_i)-1$ and $\Pi=\prod_i Y_i$. Every binary pattern of a fixed parity has the same probability by the alternating formula. Consequently the task's conditional recovery is $P(\Pi=-1)$. The first row's signs, viewed as functions on the four labels, all have the same direction up to sign. The second row's first three signs represent all three distinct directions, which are orthogonal under the uniform distribution. Both facts survive any allowed renaming. Among the pointwise sign products between rows at the first three coordinates, one is constant and another is centered. The expectation of the product of all $h$ such terms is zero, since the constant may be removed and every remaining projection is independent. Thus the two parities disagree with probability $1/2$. Their two failure-parity probabilities sum to at least $1/2$. Equal eligibility gives $q\ge1/4$.

Represent the four labels by two bits. A uniform law with bitwise sum zero lies in $P_h$ and makes the first task's parity always positive. The second is then negative half the time. This attains $1/4$ with the original names. For three arms $B/D=2/8$, proving sharpness. $\square$

## Completing Theorem 6 for every larger alphabet

Set $r=\lfloor m/2\rfloor$ and give every arm exactly $r$ failing labels. A separate law on each row can achieve $q=0$. Indeed with $a=r/m$ choose $\theta=a^{h-1}(1-a)$ in the alternating formula. Every cell from which mass is subtracted has odd $j\ge1$ and product mass $a^{h-j}(1-a)^j\ge\theta$. Thus the all-failure probability reaches $a^{h-1}$, all the eligibility.

Use a triple of sets $A,B,C$ of size $r$ to specify each row. If $h>3$, append copies of $A$. We construct $T$ rows with different overlap profiles and rule out common attainment under any simultaneous relabeling within rows.

### Even $m\ge6$

The profile consists of the three numbers $|A\cap B|,|B\cap C|,|C\cap A|$, each reduced to the smaller of itself and $r$ minus itself. The profile is invariant under label permutations and complementing individual sets. We use the following lists.

* If $r$ is odd, use two rows. In the first row take $A=B=C$. In the second, take $A=B$ and $|A\cap C|=1$.
* If $r=2n$, use $T=m$ rows. Take the all-equal row and the three permutations of $(0,u,u)$ for $1\le u\le n$. Use two identical sets and a third overlapping them in $u$ elements. Add $n-1$ profiles with two entries $n$ and the other $u$, $1\le u<n$, in a fixed order. Take $B,C$ to meet $A$ in $n$ elements each, with overlap $u$ inside $A$ and disjoint halves outside. This gives $1+3n+(n-1)=m$ distinct profiles.

Take any naming. There must be two rows whose first-coordinate sign vectors are not orthogonal. For odd $r$, orthogonality would require an intersection of size $r/2$. For even $r$, the $m$ vectors lie in the $(m-1)$-dimensional space orthogonal to constants.

Call the two rows $s,t$. Let $V_i$ be the product of their two signs on coordinate $i$, and $v_i=E V_i$. Put $M=\max_i|v_i|>0$. At least one $|v_i|$ is strictly below one since otherwise the sets would coincide up to complementation in every arm and the profiles would agree. For each $i$,

$$
\left|v_i-\prod_{j\ne i}v_j\right|
=\left|E\left[V_i\left(1-\Pi_s\Pi_t\right)\right]\right|
\le 2P(\Pi_s\ne\Pi_t).
$$

This uses independence of the other $h-1$ coordinates. Choose a maximizing $i$. If $M<1$, the left side is at least $M-M^{h-1}\ge M(1-M)$. The $v_i$ are integer multiples of $1/r$, so this is at least $(r-1)/r^2$. If $M=1$ it is at least $1/r$. The two row recoveries sum to at least the disagreement probability. Equal eligibility gives the quantitative gap

$$
q\ge\frac{r-1}{2Tr^2}>0.
$$

### Odd $m=2r+1\ge5$

Use the **unreduced** profile $(|A\cap B|,|B\cap C|,|C\cap A|)$. The proof needs a restriction on two rows that have nearly maximal all-failure mass. For Latin squares the corresponding exact intersection restrictions are related to [Browning, Vojtěchovský and Wanless](https://arxiv.org/abs/1509.05665v1), Section 1. We give the required fractional calculation because the shared law need not be a Latin square, and the rows may have positive loss.

After any relabeling define

$$
\ell_t=r^{h-1}-m^{h-1}z_t\ge0,\qquad
q=\frac{\sum_t\ell_t}{Tr^{h-1}} .
$$

Suppose $\sum_t\ell_t<1$. For two rows define $a=|A\cap A'|$, $b=|B\cap B'|$, $c=|C\cap C'|$. We claim that if their profiles are different, then

$$
a\in\{0,\lfloor r/2\rfloor\}.
$$

Assume $a>0$. Fix all $h-3$ extra labels to a common element of $A\cap A'$. For $h=3$ no conditioning is needed. Conditional on this slice, the first three coordinates $(X,Y,Z)$ have uniform product margins on every pair. Scale their conditional probabilities by $m^2$, so each specified pair has mass one.

In this scale the shortfall of the triple's all-failure mass from $r^2$ equals the mass of any particular pattern with exactly one arm succeeding. This is because each pair of failing sets has mass $r^2$. Each row's slice shortfall is at most $\ell_t$ for that row. Indeed the sum of shortfalls over the $r^{h-3}$ choices of extra labels in that row's first set is exactly $\ell_t$. Each slice has probability $m^{-(h-3)}$ and each shortfall is nonnegative. The two shortfalls therefore sum to less than one. In the following comparisons each exception uses at most one specified single-success pattern from each row. Integer inequalities between pair masses permit dropping an error strictly below one.

1. If $X\in A\cap A'$ and $Y\in B\cap B'$, then $Z\in C\cap C'$ except for that error. Compare pair masses and cycle the coordinates to obtain $ab=ac=bc$.
2. If $X\in A\setminus A'$ and $Y\in B'\setminus B$, then $Z\notin C\cup C'$ except for the error. Comparing the first and third coordinates gives
   $$
   (r-a)(r-b)\le(r-a)(1+c).
   $$
3. If $X\in A\cap A'$ and $Y\in B\setminus B'$, then $Z\in C\setminus C'$ except for the error. Comparing the last two coordinates gives
   $$
   a(r-b)\le(r-b)(r-c).
   $$

If $a=b=c>0$ and $a<r$, the last two inequalities give $r-a\le1+a$ and $a\le r-a$, forcing $a=\lfloor r/2\rfloor$. If all three equal $r$, the sets and profiles coincide. The only remaining case has $b=c=0$. The second step then forces $a=r$ since $r\ge2$. But for $X\in A=A'$ and $Y\notin B\cup B'$, the same single-success comparison requires $Z\notin C\cup C'$ except for the error. Both outside sets have size one, giving $r\le1$, a contradiction. This proves the claim.

Now take rows with distinct profiles. For $r=2$ the first sets must be distinct, so there are at most $\binom52=10$ rows. For $r\ge3$ each first set has at most one disjoint neighbor. Two such neighbors would overlap in at least $r-1>\lfloor r/2\rfloor$. Let $G$ be the Gram matrix of the $T$ vectors $2\mathbf1_A-\mathbf1$ of length $m$. Off the diagonal its entries are $2-m$ for disjoint pairs and $\pm1$ for the others. Its rank is at most $m$, so Cauchy–Schwarz gives

$$
(Tm)^2\le m\,\operatorname{tr}(G^2)
\le mT\left[m^2+(T-1)+(m-2)^2-1\right].
$$

Thus $T\le2(m-1)=4r$.

To exceed these bounds take one all-equal profile and $3r$ profiles from making two sets identical and a third overlap them in $0,\ldots,r-1$ elements. Take $A,B$ disjoint and add $(0,u,r-u)$ for $1\le u<r$ by splitting $C$ between them. Add $(0,0,r-1)$ using the unique element outside their union. There are $4r+1$ rows. For $r=2$ add the other two cyclic permutations of this last profile to obtain 11. This contradicts the bound in both cases. Consequently $\sum_t\ell_t\ge1$ and $q\ge 1/(Tr^{h-1})>0$, completing Theorem 6. $\square$

## Historical panel. Eleven renamings are necessary and sufficient

Use the [278 historical rows](evidence/panel.csv), ordered as in the file and numbered from one without the header. The column order is Claude 3.7 Sonnet, GPT-4.1, o4-mini. The taskwise endpoints refer to separately optimizing the all-failure masses under P. With the first and second arms chosen from any two columns, the corresponding pair eligibility is fixed, so optimizing those masses also optimizes recovery. Constant rows here include any row with at least one constant arm.

Only 23 rows have all three arms varying. One is fully balanced. A single naming convention attains both taskwise endpoints on every row, hence also for all three choices of backup, all three domains and their pooled panel. To read each Latin square below, use the labels of Claude and GPT-4.1 as uniform independent row and column indices. Each digit gives the o4-mini label. The two Latin laws for the lower and upper all-failure masses are respectively

    2103 1230 3021 0312
    3012 0321 1203 2130

Within each of the following rows replace the four old labels in order by the four digits shown. Leave all others intact.

| Old labels 0123 become | Row numbers |
|:--|:--|
| 0231 | 16, 23 |
| 0132 | 58, 72, 97, 159 |
| 1203 | 117, 208, 260 |
| 0213 | 210 |
| 1302 | 212 |

The [script](scripts/relabel.py) compares the two Latin counts with the binary endpoints on every row. For example, with o4-mini last in retail this expands the P interval $[86,96]/185$ to $[85,97]/185$.

**Why fewer cannot work.** At most ten changed rows would leave at least 13 of the varying rows unchanged. A common law attaining the sum of the taskwise maxima must attain every maximum, and similarly for the minima. This observation permits a finite exclusion valid for fractional laws too.

Scale cells to $16p$ so every line sums to one. In a row with counts $a,b,c$ and target $z=16z_t$, the masses of the eight binary patterns in lexicographic order are

$$
\begin{aligned}
&16-4(a+b+c)+ab+ac+bc-z,\quad 4c-ac-bc+z,\\
&4b-ab-bc+z,\quad bc-z,\quad 4a-ab-ac+z,\\
&ac-z,\quad ab-z,\quad z .
\end{aligned}
$$

Forbid every cell in a zero-mass pattern. A line with no live cell rules the case out. A line with one live cell forces that cell to one, forbidding every other cell on any line through it. Iterate until no change. Do this separately at the two targets $l,u$. The following is an exhaustive certificate with monotone pruning.

    Visit all 13-element subsets of the 23 varying rows
        Add the zero constraints for each row, separately at l and u
        Apply the line rule after each added row
        Discard the branch when either target has an empty line

Only the subset consisting of rows 16, 61, 72, 97, 120, 124, 157, 159, 202, 210, 212, 218 and 231 survives. Each target now has 48 forbidden cells and just one live cell on every line. Their forced Latin squares are respectively

    1023 2130 3201 0312
    0132 1320 2013 3201

For row 260, whose masks are `1010`, `0101`, `1100`, none of the 24 simultaneous permutations attains both targets with these squares. This excludes even a convention chosen specifically to support the two different endpoint laws. The [transcript](evidence/relabel.txt) records the exhaustive test.

**A single change can matter for a decision.** In retail with GPT-4.1 last the original certified P upper rate is exactly $1/2$. Rename row 117 alone by `1230`. The Latin square `0123 1032 3210 2301`, in the original three-column order, gives 88 all-failure units against 178 eligible, attaining the taskwise upper rate $45/89>1/2$. This is a separate example with its own law. These calculations do not change the verdict when the original cross-task naming convention is specified.

### Scope and background

This analysis augments the [paper's comparison](paper.md) between shared and separate laws. It does not infer that archived labels were actually changed. In particular the mobile seeds are documented. It asks how much a guarantee depends on preserving their names across templates.

The alternating binary parameter and support constraints use standard probability and transportation arguments. Classical Latin-square intersection restrictions inform the odd-alphabet proof. For the wider fractional setting see [Linial and Luria](https://arxiv.org/abs/1208.4218), [Taranenko](https://arxiv.org/abs/2502.09149v1) and [Linial, Luria and Trakhtman](https://arxiv.org/abs/2604.09290v1). The historical exclusion uses only the elementary support test. No classification of all such vertices or novelty of the underlying polytopes is claimed.
