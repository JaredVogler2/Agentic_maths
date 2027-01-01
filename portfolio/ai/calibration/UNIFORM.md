# The exact cost of equal probabilities

A planner may need a list of $k$ equally likely entries, allowing repetitions. The planner still chooses among all available votes on a case, predicting every three-vote pattern at the exact human frequency on every entry. As in [the unknown pairing game](BLIND.md), the adversary commits before the draw. The distinction between a uniform list and a support limit matters. Here it also changes **which labels protect the value**.

Use the November panel and write $U_k$ for the best guaranteed expected number of complete matches with exactly $k$ equally likely entries. Put $171k=471f+r$ with integers $0\le r<471$.

**Theorem U.** For all $k\ge1$,
$$
 kU_k=186f+\max\{0,\ r-285,\ \min(r,306)-250\} \tag{U1}
$$
with two exceptions. At $k=7$ the term after $186f$ is zero. At $k=10$ it is 26. The best guarantee for counting only matches on pattern 3 has the same formula with the last term omitted and no exceptions.

| List length | Counting pattern 3 only | Full guarantee | If unequal probabilities are allowed |
|--:|--:|--:|--:|
| 3 | $62$ | $62$ | $62$ |
| 4 | $93/2$ | $93/2$ | $62$ |
| 7 | $372/7$ | $372/7$ | $741/11$ |
| 10 | $57$ | $292/5$ | $10602/157$ |
| 13 | $798/13$ | $800/13$ | $10602/157$ |
| 54 | $3534/54$ | $3569/54$ | $10602/157$ |
| 157 | $10602/157$ | $10602/157$ | $10602/157$ |

With ten entries the extra $7/5$ matches cannot be explained by any one-label argument for pattern 3. A reservation of label 1 in strategically selected cases enforces them. Beyond the two exceptions in (U1), there is a strict gain over the focal-only value exactly when $250<r<341$. Since $r$ cycles through the 157 multiples of three in $[0,470]$, this occurs in 30 residues modulo 157. The last column uses [the support theorem](SUPPORT.md).

## Upper bound by the labels actually used

Work in integer units, before dividing by $k$. As before, 12 cases lack pattern 3, 27 force it and 471 are optional. Write $x_i$ for its count on optional case $i$. These counts sum to $171k$. Exactly 306 optional cases can also offer pattern 1. Let $G$ be the subset where at least one of the $k$ plans actually predicts 1, $h=|G|$. The adversary puts human 3 on the 12 unavailable cases and on 186 optional cases. Of these 186, it suffices to require that at least $h-250$ belong to $G$.

Indeed 312 positions remain. As in [the complementary cut argument](SUPPORT.md), all subsets of the other seven labels pass their avoidance cuts using the full offer sets, except possibly the singleton 1. If $u$ cases of $G$ have received human 3, at most $h-u$ of the 312 remaining positions are unusable for 1 when avoiding all realized recommendations. For $u\ge h-250$ this leaves at least 62, as needed.

Consequently a common threshold gives the focal upper bound if $h\le250$. For any $h$, counting only matches on pattern 3, the best possible integer upper bound is
$$
 C_k=\max_{t\in\{0,\ldots,k\}}\min\{186t,171k-285t\}
 =186f+\max(0,r-285).
$$
The minimum of the two lines is maximized on the grid at $f$ or $f+1$. The order statistic argument for (B1) gives the bound. It is always attained for that single-label game as shown below.

When $h>250$ write $G^c$ for the other optional cases. As in (S1), the upper bound for all labels is the maximum over $0\le s\le t\le k$ of
$$
 (h-250)t+(436-h)s-\sum_{G}(t-x_i)^+-\sum_{G^c}(s-x_i)^+ .\tag{U2}
$$
Both thresholds can be taken integral, since the grid lines at all $x_i$, together with the diagonal, partition the square into affine pieces with integer vertices. For $\delta=t-s$ the expression is bounded by
$$
 \min\{186t-(436-h)\delta,\ 171k-285t+35\delta\}
 \le (10602k-10180\delta)/157 .
$$
The last inequality uses $h\le306$ and intersects the two lines in $t$. The best common integer threshold is within $186\cdot285/471=17670/157$ of the continuous common optimum. This follows by rounding $171k/471$ either way. Thus $\delta\ge2$ cannot help. For $\delta=1$ only $t=f+1$ can improve $C_k$, by direct comparison at $t\le f$ or $t\ge f+2$. Substituting gives
$$
 186f+\min(h,r)-250 .
$$
This proves the upper bound in (U1) without the two exceptions.


### Two exceptional budgets

There are 71 cases whose only offers are 1 and 3. Call the set of these cases $A$. One other case offers only 1. Define $z=\sum_{i\in A}(x_i-f-1)^+$. At $t=f+1$, $s=f$, the second line used above can be reduced by at least $z$. In replacing each positive part by its linear argument, we lost $(x_i-t)^+$ on $G$ and $(x_i-s)^+$ outside $G$. Thus (U2) is at most
$$
 186f+\min(h,r-z)-250.
$$
At least $71(k-f-1)-z$ copies of label 1 are consumed in $A$, in addition to $k$ copies on the case offering only 1. The $h$ cases in $G$ therefore number at most
$$
 71+62k-k-71(k-f-1)+z=71(f+2)-10k+z .
$$
Consequently $\min(h,r-z)\le\lfloor(71(f+2)-10k+r)/2\rfloor$. This upper bound is 234 at $k=7$ and 276 at $k=10$. Together with the common-threshold bound these are the two stated corrections.

## Constructions

All feasibility claims below use integer cuts on the published offer counts. The [checker](judgment/uniform.py) and [record](evidence/jb_uniform.json) specify all cases. Order the 510 cases by ascending offer mask as in the earlier assignment file.

**A cyclic focal construction.** Index the optional cases from $i=0$ to 470. On entry $j$ assign machine 3 there exactly when
$$
 (57 i+57 j)\bmod157\ \ge 100 .
$$
Add the 27 forced cases. As $j$ ranges from zero through 156 the 157 sets are distinct and each has the required size. Indeed 57 is coprime to 157 and the optional cases contain three complete cycles. Each entry can be filled on the other seven labels separately. The smallest slack over the 126 nonempty proper cuts and all entries is 14. Repeat the list periodically. Over its first $k$ entries, optional case $i$ receives exactly
$$
 \lfloor 57(i+k)/157\rfloor-\lfloor57i/157\rfloor
$$
copies, either $f$ or $f+1$. Therefore its 186 smallest optional counts sum to $C_k$. This proves the focal-only assertion for every $k$. With 62 in place of 57, cutoff 95, the 12 unavailable cases in place of the 27 forced ones, and fills outside the offers, the analogous construction gives 157 distinct human entries and minimum proper slack 25. These are different witnesses from the earlier lists, which permitted repeated schedules.

**Using a second pattern.** Reserve a single copy of machine 1 in each case of a named group $G$ of $h$ optional cases. Additional occurrences can be permitted. Prescribe counts $x_i$ of machine 3 in every optional case and give it all forced cases as usual. Define
$$
 D_G=\sum_{i\in G}(f+1-x_i)^+
        +\sum_{i\in G^c}(f-x_i)^+ .
$$
If exactly $u$ human 3s fall in $G$, at least $186$ human 3s occur on optional or forced cases and they earn at least $186f+u-D_G$ matches. At least $h-250-u$ human 1s must fall in $G$ because only $312-h+u$ remaining slots lie outside. These earn at least that many additional matches. Together the guarantee is at least
$$
 186f+h-250-D_G .\tag{U3}
$$
This argument allows the human assignment to use fewer than 12 unavailable cases for pattern 3.


Here are the choices that attain the remaining cases $250<r<341$, $k\ne7$. It suffices for now to consider $1\le k\le167$. Begin with $f$ copies of 3 per optional case. An instruction to distribute $q$ additional copies over an ordered group of size $n$ gives its $i$-th case, counted from one, $\lfloor iq/n\rfloor-\lfloor(i-1)q/n\rfloor$ copies.

- In the ordinary case take $G$ to be all 306 optional cases offering 1. Distribute $\min(306,r)$ extra copies on $G$, and the rest on $G^c$. Then $D_G=(306-r)^+$.
- For $k=10$ let $G$ contain the 71 cases in $A$ and the first 205 of the other 235 optional cases offering 1. Give each case of $G$ one extra 3, and distribute 21 more on $A$. Then $h=276$ and $D_G=0$.
- For $k=13$ use the full group of 306, give each of its cases one extra 3, then distribute 10 more on $A$ and 23 on $G^c$. Then $D_G=0$.

In each construction use the residual slot count $c_i$ at case $i$ after the reservations. The seven remaining supplies are $k b_j-h{\bf1}\{j=1\}$ for $j\ne3$. Their sum equals $\sum_i c_i$. The checker verifies $c_i\ge0$ and for each of the 127 nonempty sets $B$ of those labels that
$$
 \sum_{i:S_i\cap B\ne\varnothing} c_i
 \ \ge\ \sum_{j\in B}(k b_j-h{\bf1}\{j=1\}).
$$
Thus an integer flow completes the table. Decompose it into $k$ full plans by the assignment argument in [the game analysis](BLIND.md). Equation (U3) gives the claimed value in each case. The checker also supplies alternative balanced counts for lengths which need no reservation.

Finally $f$ increases by 57 and $r$ is unchanged on adding 157 to $k$. For $k\ge11$ the proposed integer guarantee therefore increases by $186\cdot57=10602$. Concatenate the 157-entry optimal list to any attaining list of that smaller length. Each list's guaranteed sum holds against the same adversary, so the increases are achieved. By induction from lengths through 167 this covers every positive integer. $\square$

## Interpretation

At ten tickets the best possible guarantee counting only pattern 3 is 57. The construction achieving the best full guarantee of 58.4 protects only 55.8 through that pattern alone. It gives up some protection there to make simultaneous avoidance of the other labels impossible. The complement cuts and the 71 cases offering exactly 1 and 3 explain why availability of label 1 and its actual use cannot be treated as interchangeable. These exact counts apply to this panel and a deliberately lost linkage.

[Afiouni, Černý and Ling, Proposition 4](https://arxiv.org/abs/2412.14337v1) already show that a uniform list's value can decrease with list length in finite games. The systematic sampling construction is standard. See [Hasler, Eustache and Tillé, Section 3.2](https://arxiv.org/abs/2607.26544v1) and [Pea, Qualité and Tillé](https://doi.org/10.1016/j.csda.2007.04.011). Our proposed distinction is (U1) with the two quota effects, the periodicity and the difference between protecting one label and all labels.


## Replay

Run these commands from the study directory. The first uses the Python standard library. It checks against [the exact record](evidence/jb_uniform.json). The second uses SciPy and NumPy to fill the tables by integer flow and independently minimize agreement over full human assignments. It checks 174 lengths including all lengths through 167. See the [separate results](evidence/jb_uniform_check.txt) for the assignment minima. We used SciPy 1.17.0 and NumPy 2.3.5.

~~~sh
python3 -B judgment/uniform.py
python3 -B judgment/uniform_check.py
~~~

