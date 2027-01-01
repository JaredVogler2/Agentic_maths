# Which workshop scores certify urgent coverage?

This appendix uses the [Scania audit](SCANIA.md). Take a prefix of $k$ grade-4 alerts. Let $m_y$ be the number of available grade-4 alerts with true label $y$ and $M=\sum m_y$. Write $x_y$ for counts in the prefix. The loss when suppressing all alerts is $L_0$. The exact retained loss is

$$
 L(k)=L_0+10k-g(x),\qquad
 g(x)=201x_1+302x_2+403x_3+510x_4. \tag{1}
$$

The shift by 10 charges the false alarm first. Throughout, the native benchmark sums integer losses over all $n$ vehicles. Comparing means at a specified decimal precision is our own reporting experiment.

## 1. Score ceilings with one outcome per truck

**Proposition.** For one queue with upper loss limits $B_j$ at increasing ranks $k_j$, let $P(t)$ be the sum of the largest $t$ weights from the multiset of nonurgent alerts with weights $0,201,302,403$. Let $a_j$ be the smallest integer $q$ in $[\max(0,k_j-M+m_4),\min(k_j,m_4)]$ satisfying

$$
 510q+P(k_j-q)\ge L_0+10k_j-B_j.
$$

A missing minimum means infeasibility. Include $(k,a)=(0,0),(M,m_4)$. Otherwise the sharp simultaneous lower and upper urgent counts at rank $t$ are

$$
 \ell(t)=\max_j\{a_j-(k_j-t)_+\},\qquad u(t)=\min(t,m_4).
$$

**Proof.** The left side of the test increases with $q$. Every feasible count curve must dominate the thresholds, be nondecreasing and increase by at most one per slot. Both displayed curves satisfy those conditions and the endpoints. For any such integer curve put urgent trucks where it increases, then fill all remaining positions in decreasing order of nonurgent weight. This maximizes the score reduction at every checkpoint conditional on those urgent counts. Both extrema follow. $\square$

**Two real orders.** A truck belongs to a pair of bands, one for G and one for U. Band $j$ ends at $k_j=\lceil nj/200\rceil$ for $1\le j\le40$, with band 41 for the remainder. The single-queue lower curves in the primary fit are zero through band 38, then $(1,1)$ for G and $(1,2)$ for U. We attain both by putting one urgent label in each of the cross-cells $(39,39)$ and $(41,40)$ and the other 35 in $(41,41)$. For the upper curves, put urgent labels throughout the union of both first bands and the remaining seven in $(2,2)$. In both constructions, place classes 3, 2 and 1 successively in the available cells ordered by the larger band index, then the smaller, then the ordered pair. Fill with 0. The [replay](scripts/scania.py) verifies all 80 losses directly. Even the lower witness improves each loss by at least 96 points.

At 5% the two sets differ by 11 trucks per side. Hence counts $g,u$ can differ by at most 11. To check the converse, put $\min(g,u)$ urgent labels in their intersection, the excess on its corresponding side and $37-\max(g,u)$ outside. Within each region use the same cell order, then place nonurgent labels as above. The replay checks all 742 integer pairs, with a minimum improvement of 9,162 points across the 80 ceilings and all 742 witnesses. These numerical sufficiency statements use the observed overlap counts. Single-queue bounds need not be jointly sharp for arbitrary orderings.

## 2. Equality, rounded displays and coherent histories

An exact report fixes an integer right side in (1). If the mean loss displays as $r/10^d$ under rounding to nearest with halves rounded up, the possible integers satisfy

$$
 (2r-1)n\le2\cdot10^d L(k)<(2r+1)n.
$$

Enumerate $0\le x\le m$ with $\sum x_y=k$ passing that test. Several reports from one list are feasible exactly when one can pick their vectors in coordinatewise increasing order, allowing ties. Consecutive differences supply the band totals and the remainder fills the tail. Forward and backward elimination of unreachable vectors gives every attainable count, including holes in its support.

In primary G at 20%, 50,874 points over 5,045 trucks display as 10.084, allowing totals 50,872 through 50,876. With only that display and the nominal matrix, the exact urgent support is $\{2,17,18\}$.

| Selected counts in truth order 0, 1, 2, 3, 4 | Total | Urgent |
|---|---:|---:|
| 963, 13, 8, 23, 2 | 50,872 | 2 |
| 972, 5, 4, 11, 17 (observed) | 50,874 | 17 |
| 967, 13, 9, 2, 18 | 50,873 | 18 |

Linking the five planned three-decimal G displays at 1%, 2%, 5%, 10% and 20% leaves $\{12,13\}$ at 10% and $\{17,18\}$ at 20%. None of the other 35 half-percent reports suffices alone to resolve all five. Of 595 possible pairs, 35 suffice, including 6.5% and 12.5%. This search uses the test displays retrospectively.

| Primary reports | G unique alone | G linked | U unique alone | U linked |
|---|---:|---:|---:|---:|
| Native total | 40 | 40 | 40 | 40 |
| Mean, three decimals | 17 | 40 | 17 | 38 |
| Mean, two decimals | 0 | 20 | 0 | 14 |

Each linked column uses all 40 endpoints of that **one** ordering. At two decimals the largest G width falls from 28 individually to two jointly.

For counts $x,z$ on two prefixes with known overlap $o$, a common assignment exists exactly when

$$
 \sum_y\max(0,x_y+z_y-m_y)\le o\le\sum_y\min(x_y,z_y).
$$

Indeed the intersection counts range over independent integer intervals before imposing their sum. Choose them to sum to $o$, then fill the two differences and the complement. For many prefixes use this only as a necessary test. In the primary three-decimal case it removes the final ambiguities at U bands 39 and 40. Feasibility follows separately by a full assignment. The replay uses integral flows to allocate each class to the band intersections with the prescribed row and column margins, checking all capacities after each allocation. Sequential flows are a witness search. Failure for some input would not certify infeasibility.

## 3. How far apart could two equal-loss histories be?

Now keep the nominal matrix but allow **any common loss report**. If the lower-coverage prefix has $d>0$ fewer urgent cases, write $v$ for its class counts minus those of the higher-coverage prefix. All possible differences are

$$
 v=(6d-101r,\ b,\ 403r-25d-2b,\ b+20d-302r,\ -d) \tag{2}
$$

for integers $r,b$. To see this, (1) gives $201v_1+302v_2+403v_3=510d$. Subtracting the corresponding multiples of 101 shows $v_1+v_2+v_3+5d=101r$. Solve with $v_1=b$ and $\sum v_i=0$.

**Sharp test.** A trade (2) works at rank $k$ if and only if $|v_i|\le m_i$ for each $i$ and $s=\sum_i(v_i)_+\le\min(k,M-k)$. The positive and negative parts consume $s$ positions each in opposite histories. There are $M-2s$ remaining common labels from which to choose the other $k-s$ positions. Conversely any two assignments require those positions and label counts. This is finite since $3v_1+4v_2+5v_3=102r$.

For the primary $m=(2151,13,10,23,37)$, the only positive gaps, followed in parentheses by their smallest $s$, are 1 (14), 15 (26) and 16 (21). The independent checker exhausts all 26,649 signed triples $(v_1,v_2,v_3)$ against the original cost table. The largest trade uses $(-5,1,1,19,-16)$.

**All 80 reports together.** Put this trade in the first 26 slots. The lower history uses one label 1, one 2 and nineteen 3s. The other uses sixteen 4s. Fill the rest with 0. The first bands share 22 positions, enough to do this within their intersection. In successive matching bands put a common 4 for 21 bands, a 3 for four, a 2 for nine, and two 1s for each of the last five. All these labels fit in the diagonal intersections. Put residual nonzero labels in the common tail. Fill every open position with 0. Both histories preserve the nominal matrix. Loss decreases strictly at each reported checkpoint and agrees across both histories and both orders. At 253 slots the common loss is 45,880 and counts are **9 versus 25**. The difference 16 is maximal at every checkpoint.

**A separate published matrix.** Table VI of [Dimidov et al.](https://arxiv.org/abs/2606.12486v1) reports 3,052 grade-4 predictions with counts $(2928,22,12,39,51)$ and Table III reports an overall XGBoost loss of 37,733. We ask what follows if a workshop takes grade 4 first, using any fixed order within it. No original ranking or achieved capacity result is assumed. At 253 slots loss can range from 8,857 to 58,630 in the sense of sharp endpoints, and urgent counts from 0 to 51. Keep the other grades unchanged. The 88,875 signed triples give a maximum equal-loss gap of 16 at the first checkpoint and 32 from the second onward. Place one copy of the trade in each of the first two bands. In the remaining 38 bands put a common 4 for 19 bands, a 3 for one, a 2 for ten and two 1s for eight. Fill as before. Both losses again decrease strictly, with **8 and 40** urgent cases at a common 38,230 points at 253 slots. These constructions concern possible reports, independent of the measured scores in Section 2.

## 4. A sharp spacing guarantee independent of the histogram

For two blocks of $h$ grade-4 alerts with different urgent counts, the smallest absolute difference in $g$ is 107 at $h=1$ and

$$
 \max(0,7-\lfloor h/2\rfloor)\qquad (h\ge2).
$$

Write $R=x_1+x_2+x_3+x_4$, $U=x_4$, $J=2x_1+3x_2+4x_3+5x_4$. Then $g=101J+6U-R$. For $2\le h\le13$, unequal $J$ gives a gap at least $101-7h$, larger than required. With $J=J'$ and $d=U-U'\ge1$,

$$
 2R+3U\le J=J'\le4R'+U',\qquad
 R-R'\le\lfloor R/2-3d/4\rfloor\le\lfloor h/2\rfloor-1 .
$$

Thus $g-g'\ge7-\lfloor h/2\rfloor$. For $h=2t$, $1\le t\le7$, use $2t-2$ labels 1, one 2 and one 4 against $t+1$ labels 3 and $t-1$ zeros. Their gap is $7-t$. Pad both sides with zeros for odd lengths and beyond 14. The singleton result follows directly from (1).

Consequently exact cumulative losses spaced at most 13 alerts apart, starting at zero, identify urgent counts at every reported point. Four-decimal means also determine integer totals here. At two or three decimals, reporting every single alert suffices by induction since distinct single-step increments differ by at least 101 points. A display interval spans at most 50.45 points.

The following swaps, with common suffixes completing the primary histogram, show sharp failures. Digits denote true labels in grade-4 queue order.

| Rule | Alternative starts | First differing coverage |
|---|---|---:|
| One decimal every alert | 34 vs 43 | 1 |
| Two decimals every second | 11243303 vs 03332411 | 4 |
| Three decimals every second | Prepend 40 zeros to both preceding strings | 44 |
| Exact every 14 | Take the two 14-alert blocks above in opposite orders | 14 |

Each pair agrees at every displayed checkpoint under its rule, including the end. If the actual count is available, publishing it directly avoids reliance on any of these numerical coincidences.
