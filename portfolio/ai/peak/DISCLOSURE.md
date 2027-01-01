# A shortest certificate for a single reserve decision

Use the terminology and assumptions of [Theorem 16](AGGREGATE.md) with one possible extension. An auditor sees the release curve. A recipient knows path lengths, deadlines, private charges and a sufficient nominal budget $C$, but no page identities. What is the smallest number of entries of the release curve that can settle whether the robust peak exceeds $C$?

A certificate lists **index and count** pairs from the actual curve. The conclusion must hold for every compatible tree satisfying those equalities. The recipient draws no inference from the choice of indices or from the number disclosed. This is not a bound on bits of communication. An unconstrained sender could transmit a decision bit.

**Theorem 16b.** A certificate of **no positive reserve** can be minimized exactly by hitting intervals of consecutive deadline indices. At most $m-1$ entries are needed for $m$ jobs, and this is sharp. A certificate of **positive reserve** needs at most two entries whenever possible, and two can be necessary. Either kind of certificate may be impossible even with the complete curve if there are tied deadlines.

## 1. Certifying that all overruns fit

Write $X_j=S_j-A_j$ as in (A4), and let $X^0$ denote the actual values. Define $H_j=\sum_{k<j}h_k$ with $h_k=u_k-\ell_k$. One reported value at index $s$ bounds every $X_j$ by
$$
 b_j(s)=X_s^0+(H_s-H_j)^+ .
$$
The exact upper envelope with multiple reports is the pointwise minimum of their individual bounds and the envelope from the budget alone. This is (A4).

Consider any candidate extension $i\in G_j$ whose upper load exceeds $C$ without reports. Its term in (A2) becomes safe exactly when at least one of
$$
 \begin{aligned}
 X_j&\le C-B_j-v_i-\max(A_{j+1},a_i),\\
 X_{j+1}&\le C-B_j-v_i-A_{j+1}-a_i
 \end{aligned} \tag{D1}
$$
holds on the upper envelope. The original budget alone cannot satisfy either condition for this candidate. Thus some **single** reported entry must do so. For a fixed coordinate $j$, $b_j(s)$ decreases weakly up to $j$ and increases weakly afterwards, because $X_s^0$ decreases and $X_s^0+H_s$ increases. Each test in (D1) therefore gives an interval of successful indices, possibly empty. Nonempty intervals contain their central index, and the two centers are adjacent. Their union is an interval. To implement the two binary searches, the first inequality alone suffices for indices $s\le j$ because $b_j(s)=b_{j+1}(s)$ there. For $s\ge j+1$ the second alone suffices because $b_j(s)=b_{j+1}(s)+h_j$ and $h_j\ge\min(A_{j+1},a_i)$. At the last group, the second coordinate is the already known zero, and individual feasibility makes all its extensions safe.

For each offending job form this interval. An empty one means that even the full release curve cannot rule out a violation. Otherwise take the smallest right endpoint, record that index and remove every interval containing the index. Repeat until no intervals remain. The selected intervals that supplied the successive endpoints are disjoint, since all intervals remaining at each step begin strictly to the right. Their number lower-bounds every feasible certificate. This proves optimality. There are at most $m-1$ intervals since no last-deadline job is needed. After computing the curves, binary searches for endpoints and sorting take $O(m\log m)$ time.

## 2. Certifying that some overrun must exceed capacity

In (A3), the minimum worst load of group $j$ depends only on the adjacent values $X_j,X_{j+1}$ and is nondecreasing in both. If a positive certificate exists, the full curve certifies it by some group. Showing the two adjacent counts of that group suffices.

To check whether a single entry would suffice, only the same two positions need be considered for each group. A report at $s\le j$ gives lower bounds on both coordinates no stronger than disclosing $X_j^0$ itself. For example $X_s^0-(H_j-H_s)\le X_j^0$ and the next bound subtracts another $h_j$. A report at $s\ge j+1$ is dominated by the report at $j+1$. This follows by the other direction of (A4). Test first with no report, then with each of the two reports, then with both. The endpoint $J+1$ is always known. Use the smallest successful certificate over all groups. If no group succeeds, necessity of extra capacity has not been established.

## 3. Examples showing the bounds cannot be lowered

**Two entries to establish a violation.** Use two tokens per page, one private page at minimum, four three-token prompts and deadlines $1,1,4,4$. Every job has one static page and a one-token remainder. Take $C=8$. The full two-entry curve $(3,2)$ gives nominal peak eight and worst load nine. At least one early job holds a static page outside the two later pages, and it can extend at tick two. But $(3,1)$ and $(2,2)$ both have robust peak at most eight. Each agrees with one of the original counts. Both entries are necessary since the observer knows nominal feasibility and need not assume the peak is exactly eight.

**One entry per job except the last to establish safety.** Fix $m\ge2$, $B\ge2$ tokens per page, $q=1$ and zero prompt remainders. Give every job $m$ complete pages. With $n_j=m-j+1$ set $u_1'=2$ and $T_1=2m$. For $2\le j\le m$ define
$$
 u_j'=1+\lfloor T_{j-1}/n_j\rfloor,\qquad T_j=n_j u_j'.
$$
The $u'_j$ increase strictly and $1\le T_j-T_{j-1}\le n_j$. Use one job at each deadline $B(u_j'-1)$, increasing the last deadline by one tick. Set $C=m+T_m$ and $S_j=C-T_j$. This is feasible by (A1), with last static count $m$ and earlier differences in $[1,m-1]$. At every nonfinal deadline all live private charges increase from $u_j'-1$ to $u_j'$ on an extension tick. Thus with the extension present the load is exactly $C$. The final nominal row attains $C$ and its extension is safe.

For **any** $j<m$, increase only $S_j$ by one. Its difference with the following term was below $m$ and the preceding gap, if present, was positive. Thus (A1) remains feasible. The nominal load is still within $C$, but the overrun from deadline $j$ now exceeds the budget by one. Omitting any one of the first $m-1$ entries therefore loses the safety certificate. $\square$

The [implementation](scripts/disclosure.py) checks these examples and constructs shortest certificates. [The independent check](scripts/disclosure_test.py) tries every subset of readings against explicit compatible trees on small instances. [The trace audit](READINGS.md) reports counts on the 2026 data.
