# A sharp finite deletion threshold beyond one job

The assumptions and charges are those of Theorem 5 of the [paper](paper.md). In particular, the original $m$ jobs are nominally feasible and pass the joint-cap test. We use $\Gamma\ge1$, a prompt floor $p_0$, extension limit $\Delta$, page size $B$, and the charge $g_i(t)=\lceil(p_i+t)/B\rceil$. Write
$$
a_0=\lceil(p_0+1)/B\rceil,\qquad
r=\lceil\Delta/B\rceil,\qquad
\delta=\Delta-(r-1)B,\qquad S_0=mr-k(a_0+r).
$$
Thus $1\le\delta\le B$.

**Theorem 5a.** Let $k\ge2$, $m\ge 2k^2$ and $\Gamma\ge k-1$. A robust subset of at least $m-k$ jobs exists in **every** such cohort exactly in the following cases.

- If $\Gamma\ge m-k$, it always exists.
- If $k\le\Gamma<m-k$, it exists universally if and only if $S_0\le0$.
- If $\Gamma=k-1$, it exists universally if and only if
$$
S_0\le0\qquad\text{or}\qquad
[S_0=1\ \text{and}\ (\delta=1\ \text{or}\ p_0=Ba_0-1)] .
$$
Whenever the guarantee fails, there is an example whose minimum deletion count is exactly $k+1$. For $\Gamma=k$ the second rule holds already for $m\ge k^2$ with $m>2k$. For $\Gamma>k$ it holds for every $m>k$ in the indicated range.

In particular this covers **all budgets and page sizes for two deletions when $m\ge8$**. With $m=32$, $B=16$ and $\Gamma=\Delta=1$, the sharp two-deletion threshold is 224 prompt tokens. At 223 the example below defeats every pair. The distinction within a page also matters. With $m=9$, $B=16$, $\Gamma=1$ and $\Delta=2$, floors 46 and 47 both give a first charge of three pages. Only the latter guarantees two deletions suffice.

## Upper bound at the exceptional integer

Retaining any $m-k\le\Gamma$ jobs works by joint caps. When $S_0\le0$ delete the $k$ latest nominal deadlines as in Theorem 5. Now let $\Gamma=k-1$ and $S_0=1$, and write $a=a_0$. In particular
$$
(m-k)r=ka+1,\qquad a\ge kr.
$$

We will use an equality condition. Suppose that after $k$ deletions a violation at $v$ is witnessed by nominal survivors and a set $E$ of at most $\Gamma$ eligible returns. Both types must occur by joint caps and nominal feasibility. Take $s=\min_{i\in E}d_i$, so $v-s\le\Delta$. If all $k$ deletions were nominally active at $s$, their total cost there is at least $ka$. All jobs in the witness were active at $s$ and gained at most $r$ apiece. Since the load at $v$ strictly exceeds the original capacity, the integer equality above forces all the following. Every survivor belongs to the witness and gains exactly $r$ pages. Every deleted job costs exactly $a$ at $s$. When $\delta=1$, a gain of $r$ requires $p_i+s$ divisible by $B$, so $p_i+s\ge Ba$ for every survivor in this case.

Delete a set $G$ of the $k-1$ latest nominal deadlines. Let $b\in G$ have smallest prompt. If there is a violation, each witness has a nominal survivor. All jobs of $G$ were nominally active at that tick. The returns must cost more than all of $G$, so some return has prompt strictly larger than $p_b$. Among all such returns in all violating witnesses, choose $j$ of latest nominal deadline. Delete $j$ too.

If a violation remains, take a witness as above. It also witnesses a violation with just $G$ deleted, since reinstating $j$ cannot decrease the nominal charge and the same overrun set can still be used. Consequently $s\le d_j$. All $k$ omissions were present at $s$, so the equality condition applies. At $p_0=Ba-1$ this would force $p_j=p_b=Ba-1$, a contradiction.

It remains to handle $\delta=1$. In that case every surviving prompt is at least $Ba-s\ge p_j>p_b$. Let $H$ be a job of latest nominal deadline among these survivors. Restore $b$ and delete $H$ in its place. Suppose there were a violation at $w$ with return set $E'$ and $s'=\min_{i\in E'}d_i$.

1. If $s'\le\min(d_H,d_j)$, the equality condition applies to the new deletions. This forces $p_b+s'\ge Ba$ and $p_H+s'\le Ba$, contradicting $p_H>p_b$.
2. Otherwise if $w\le d_H$, then $s'>d_j$. With only $G$ deleted, $H$ would be nominal at $w$ with charge $g_H(w)\ge g_b(w)$. Since $d_b\ge d_H$, the restored job $b$ cannot belong to $E'$. The same $E'$ would witness a violation. One of those returns must have prompt larger than $p_b$, contradicting maximality of $d_j$.
3. If $w>d_H$, the only possible nominal survivor is $b$, which must therefore be present. Every return has deadline at most $d_H$. At $s'$ the original nominal row includes $H$ and the entire witness. The latter has at most $k$ jobs and gains at most $kr$ pages. The charge of $H$ is at least $a\ge kr$, again impossible.

This gives an effective repair. At each endpoint a largest-$\Gamma$ return set suffices to **detect** a violation. To use the specified maximality rule, check membership of each candidate $j$ in a violating witness by adding it to the largest $\Gamma-1$ other eligible returns. The endpoint scan still suffices for a prescribed member. If it participates at an interior tick, it also participates at the next endpoint with weakly larger charges.

## Two simple lower constructions for larger budgets

In all constructions put $T=1+\Delta$. Whenever $S_0>0$, first take $a=a_0$ and $L=a+r$. A prompt $Ba-1$ then costs $a$ initially and $L$ at $T$.

For $\Gamma>k$ and $\Gamma<m-k$, take identical prompts $Ba-1$, exactly $k+1$ jobs of deadline one, the rest of deadline $T$ and all caps $T$. Capacity $\max\{ma,(m-k-1)L\}$ passes nominal and joint caps. All $k+1$ short jobs may extend simultaneously. Any $m-k$ survivors then cost $(m-k)L>C$. Dropping all $k+1$ short jobs works.

For $\Gamma=k<m-k$ and $m\ge k^2$, use $m-1$ ordinary jobs with prompt $p=Ba-1$, and one job $I$ of prompt $B(kL+1-r)-1$, deadline one and cap $T$. Take $C=(m-1)L$. At tick one the total is $C+1-S_0\le C$. At $T$, $I$ can add $kL+1$ to a full nominal row of ordinary jobs. Omitting any $k$ ordinary jobs therefore fails.

For a later tick put $U=BL-p$ and $W=U+\Delta$. Then $U\ge T$, and every ordinary job costs $L$ at $U$ and $L+r$ at $W$ if still live. Of these jobs let $h=\lfloor C/(L+r)\rfloor$ have deadline and cap $W$, another $k$ deadline $U$ and cap $W$, and the rest deadline and cap $T$. This is possible because $h\ge k$ and
$$
(m-k)(L+r)>C,\qquad\text{so}\qquad h+k\le m-1 .
$$
The strict inequality follows from $(m-k)r>(k-1)L$, since $m\ge k^2$ and $L<mr/k$. All nominal loads fit. Joint caps hold through $T$ since $(2k-1)L+1\le C$, and later since $k(L+r)\le C$. At $W$ simultaneous extension forces at least $k$ ordinary omissions. Together with $I$ these are $k+1$, and deleting $I$ and those $k$ extendible ordinary jobs works.

## Three separate scenarios when $\Gamma=k-1$ and $S_0\ge2$

Set $L=\lfloor(mr-2)/k\rfloor$, $a=L-r\ge a_0$ and $p=Ba-1$. Then $2\le S=mr-kL\le k+1$. Write
$$
n=m-k-1,\quad q=\left\lceil\frac{kL+1}{n}\right\rceil,\quad
Q=L+q,\quad C=nQ,\quad f=nq-kL-1.
$$
Thus $f\ge0$ is the extra charge of a job that fills the first row. We have $r\le q\le 2r$ since $nr\le kL+1\le mr$ and $m\le2n$. Use $V=T+qB$, so $V-\Delta\ge T$, and the following $m$ jobs.

| Group | Count | Prompt | Nominal deadline | Cap |
|:--|--:|:--|:--|:--|
| $I$ | 1 | $B(kL+2-r)-1$ | 1 | $T$ |
| Filler | 1 | $p+Bf$ | $T$ | $T$ |
| $J$ | 1 | $p+B$ | $V-\Delta$ | $V$ |
| Other middle jobs | $k-2$ | $p$ | $V-\Delta$ | $V$ |
| Ordinary jobs | $n$ | $p$ | specified below | specified below |

At $T$ the ordinary jobs cost $L$ and $J$ costs $L+1$. At $V$ the corresponding charges are $Q$ and $Q+1$, and at $V-\Delta$ both are smaller by $r$.

For the last stage take $U=BQ-p\ge V$ and $W=U+\Delta$. Of the $n$ ordinary jobs let $h=\lfloor C/(Q+r)\rfloor$ have deadline and cap $W$, another $k-1$ deadline $U$ and cap $W$, and the others deadline and cap $V$. The following bounds justify the counts and the nominal row before the middle return.
$$
(k-1)Q+1\le(m-2)r,\qquad
(k-2)(Q+r)<nr,\qquad
k-1\le h\le n-(k-1).
$$
For the first two, substitute $Q\le (m/k+2)r-2/k$ and $m\ge2k^2$, using integrality for the first. The second gives $C<(n-k+2)(Q+r)$, proving the upper bound on $h$. Also $n\ge2(k-1)$ and $Q\ge r$ give the lower bound.

At tick one the nominal charge is $C+2-S\le C$. After the first departure through $T$ it is at most $(m-1)L+f+1=C$. At $V-\Delta$ the middle and ordinary jobs need $(m-2)(Q-r)+1\le C$. The ordinary jobs alone reach $C$ at $V$, fit through $U$ and then need at most $h(Q+r)\le C$. These checks give nominal feasibility. For joint caps through $T$, every set of $k-1$ jobs costs at most $(2k-2)L+3+f\le C$. Later every job costs at most $Q+r$ and $h\ge k-1$.

Consider three distinct admissible runs.

1. At $W$ the last $k-1$ extendible ordinary jobs all extend. This forces at least $k-1$ ordinary deletions because $(h+1)(Q+r)>C$.
2. At $V$ return all $k-1$ middle jobs. Their extra load is $(k-1)Q+1$ above a full ordinary row. Spending all $k$ deletions on ordinary jobs would already fail at $T$ when $I$ returns. Thus, with at most $k$ omissions, exactly $k-1$ are ordinary and the single other omission must be a middle job.
3. At $T$ return just $I$. It adds $kL+2$ to the full row, while the $k-1$ ordinary omissions and any one middle omission free at most $kL+1$.

Dropping $I$, $J$ and the last $k-1$ extendible ordinary jobs suffices. Only $k-2$ regular middle jobs can now extend, covered by the $k-1$ ordinary deletions through $V$.

## Separating adjacent prompt floors at $S_0=1$

Let $\Gamma=k-1$, $S_0=1$, $\delta\ge2$ and $p_0\le Ba_0-2$. Put $a=a_0$, $L=a+r$, so $mr=kL+1$. In particular $m\ge2k^2+1$ and $L\ge2kr$. Use low and high prompts $p=Ba-2$ and $p+1$. Both cost $a$ initially and $L$ at $T$. At the tick $V=BQ-p$ their charges will differ by one. Here the construction forces a single low-prompt deletion on a final row. That one-page difference then prevents $k-1$ deletions from handling the middle row.

In both cases below the first special job $I$ has prompt $B(kL+1-r)-1$, deadline one and cap $T$. There are $k-1$ middle jobs of high prompt and $n$ ordinary jobs, of which $H$ have high prompt. Use the following counts and capacities.

- For $r=1$, take $n=m-k$, $H=(k-1)L$, $Q=L$ and $C=(m-1)L=nQ+H$. Then $n-H=L+1-k\ge k$.
- For $r\ge2$, use
$$
n=m-k-1,\quad H=n-k,\quad q=\left\lceil\frac{kL-H}{n}\right\rceil,\quad
Q=L+q,\quad C=nQ+H.
$$
Include a filler job of prompt $p+Bf$ and deadline and cap $T$, where $f=C-(m-1)L\ge0$. Here $r\le q\le2r-2$. Indeed
$$
q=r-1+\left\lceil\frac{(k+1)r+k-1}{n}\right\rceil .
$$
For $k\ge3$, $n\ge2k^2-k$ gives $(k+1)r+k-1\le n(r-1)$ already at $r=2$ and hence for all larger $r$. For $k=2$, $r$ is odd by $mr=kL+1$, so $r\ge3$ and $n\ge6$ suffices.

Give the middle jobs deadline $D=V-((r-1)B+1)$ and cap $V$. Then $D\ge T$, and both prompts cost $Q+1-r$ at $D$. At $V$ the low jobs cost $Q$, the high jobs $Q+1$. Keep exactly $k$ low ordinary jobs for the final test and give every other ordinary job deadline and cap $V$. Set $U=B\lfloor C/k\rfloor-p\ge V$ and $W=U+1$. One of the final $k$ jobs has deadline $U$ and cap $W$. The rest have deadline and cap $W$.

To check nominal feasibility, the total at tick one and the nominal row at $T$ both equal $C$. At $D$ the nominal load is $(m-1)L=C$ when $r=1$. When $r\ge2$ it is $(m-2)(Q+1-r)\le C$ since
$$
(m-2)r-(k-1)(Q+1)-k\ge L-2kr\ge0 ,
$$
using $Q\le L+2r-2$. The ordinary jobs fill $C$ at $V$. The final $k$ jobs fit through $U$ and $k-1$ fit at $W$, since $\lfloor C/k\rfloor\ge k-1$. Joint caps hold through $T$ by $(2k-2)L+1+f\le C$, taking $f=0$ without a filler. After $T$ through $V$ they hold by $(k-1)(Q+1)\le C$. For $V<t\le U$ every live job is nominal, so its joint-cap test follows from nominal feasibility. At $W$ use the previous calculation.

At $W$ allowing the one possible return makes the last $k$ jobs cost $k(\lfloor C/k\rfloor+1)>C$, so one of these low jobs must go. At $V$ the middle jobs can add $(k-1)(Q+1)$ to a full row. If any of the $k$ omissions is $I$ or the filler, at most $k-1$ deletions contribute there, and at least one of them saves just $Q$. Hence no such omission is possible. But then all $k$ omissions save only $kL$ at $T$ when $I$ can add $kL+1$ to a full row. Deleting $I$, all middle jobs and the final extendible job works, as no extension remains. $\square$

This gives a sharp threshold for the stated range. It leaves open the full answer for $\Gamma<k-1$ and for smaller cohorts outside the indicated cases.

## A 32-job witness and computational checks

For two permitted deletions, $B=16$ and $\Gamma=\Delta=1$, the threshold at $m=32$ is 224 tokens. Here is the construction with a 223-token minimum and capacity 493.

| Count | Prompt | Deadline | Cap |
|--:|--:|--:|--:|
| 1 | 495 | 1 | 2 |
| 1 | 655 | 2 | 2 |
| 1 | 239 | 33 | 34 |
| 27 | 223 | 50 | 50 |
| 1 | 223 | 49 | 50 |
| 1 | 223 | 34 | 34 |

At tick 50 the last overrun makes 28 jobs cost 504 pages, forcing at least one deletion from those 28. At tick 34 the 29 ordinary jobs fill capacity and the possible return costs 18 pages. A single ordinary omission buys 17. If two ordinary jobs are omitted, or one ordinary job and the 239-token job, the omissions save at most 31 at tick 2. The 495-token job can then add 32 pages to a full row. These are three different one-overrun scenarios. Dropping the three extendible jobs works.

The [integer checks](scripts/multi.py) reproduce the [test record](evidence/multi.json). Across 4,423 constructed examples they test 388,950 deletion allocations over groups of identical jobs and a successful repair of size $k+1$ for each cohort. An independent pass expands 1,293 examples, tests all ticks under all admissible sets of cap extensions and rules out 166,237 labeled sets of $k$ omissions. The upper-bound retest includes 12,859 small multisets under two opposite tie orders, 180 designed cases and 400 other synthetic profiles. It also gives 11 examples where deleting the latest $k$ fails even though a valid $k$-job repair exists. All inputs are synthetic, and the finite checks do not prove the theorem.

The [solver comparison](scripts/cross.py) independently runs the study's original subset optimizer on 330 examples. Its [record](evidence/cross.json) covers all five constructions.

A [separate implementation](scripts/threshold_audit.py) reconstructs the five lower families and solves a covering problem for the specified violation scenarios. Each state records the savings in each scenario, capped at the required amounts. No state with at most $k$ omissions met every requirement in the [4,301 cases](evidence/threshold_audit.json), which range from $k=2$ to $k=13$. The calculation also checks each proposed repair with all its remaining jobs extended. The case counts from the different implementations can overlap.
