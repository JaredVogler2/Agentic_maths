# The sharp order for unrestricted read-once formulas

**Theorem 1d.** Every monotone read-once AND/OR formula on $n\ge2$ independent tests of unit cost satisfies
$$
 F\le C A\, n/(1+\ln n)^2.
$$
Here $A$ is minimum expected cost over adaptive exact evaluators, and $F$ is the minimum expected cost under a fixed permutation. Every test in the prefix through certification is paid, including tests rendered irrelevant by earlier outcomes. The formula has one occurrence of each test and uses no constants. Deterministic subexpressions, if present, can first be simplified away. The constant is absolute, with no restrictions on depth, arity, alternation or the individual test probabilities in $(0,1)$. The fair branching example in Theorem 1 of the [main paper](paper.md) shows sharp order even at probability $1/2$ throughout. All logarithms here are natural.

The proof partitions the formula into smaller groups and recurses on their inspection schedules. We charge two or more missing requirements to the smaller schedules. If a single requirement is missing, count the groups whose individual completion would settle the outcome. An exponential estimate on each power-of-two range of this count controls the expense of finding just one such group. The argument develops the success-count method for [unrestricted path trees](FREE.md) with two additional operations. A required AND splits the opportunities exclusively, while a connector may transmit or force the answer.

## A stronger one-sided task

Allow one optional additional input bit, called the parameter. Its value need not be specified until the end. A randomized adaptive procedure probes ordinary tests and either abstains, or names a parameter value and certifies truth at that value from the observations. Write $N$ for its number of probes and $A_*=\mathbb E N$. It may use arbitrary private randomness independent of the input bits. Assume no repeated queries, as they never help. A report is valid only if every completion of the untested ordinary bits gives truth at the named parameter value.

Put $t=1+\ln n$. Let $\mathcal X$ be any finite geometric grid of positive numbers at most one, with successive values doubling. We prove that for each $x\in\mathcal X$ there exists a random fixed subset of expected size at most $xn$, independent of the tests and procedure, for which
$$
\sum_{x\in\mathcal X} x\Pr(\text{truth is reported but the subset at }x\text{ misses it})
\le C A_*/t^2 .
\tag{1}
$$
A miss means the subset fails to certify truth at the parameter value actually reported. Only individual marginal distributions matter. The subsets may be chosen independently. Reports requiring no probe are already certified by the empty subset. Thus using the empty subset when $x<1/t^2$ costs at most $2 A_*/t^2$ in this sum. The same construction for all $x$ proves the bound for bounded $n$ after enlarging $C$.

## A partition into groups

Suppress unary gates and represent the formula using binary gates. Fix $B=\lceil n^{19/20}\rceil$. Mark all nodes with more than $B$ ordinary leaves below them. If there is a parameter, also mark the path to its occurrence. For large $n$ such marks form a rooted tree. A marked terminal other than the parameter has at most $2B$ ordinary leaves, all of which form one terminal group. There are at most $n/B$ of these terminals. The parameter itself becomes a separate free terminal. The marked forks remain gates.

Along each maximal string of one-child marked nodes, collect their unmarked side formulas consecutively into groups. End a group upon reaching at least $B$ tests or at the end of the string. Each group has at most $2B$ ordinary tests and a single input from below. It forms a connector, a monotone read-once formula in its own tests and that one input. The groups are disjoint and their number is $O(1+n/B)$ since there are that many strings and at most one short final group per string.

If the connector path to its input consists entirely of OR gates, write it as an OR of its child and a terminal group of its own side tests. Combine adjacent OR gates, which can now have arbitrary arity. Every remaining connector has an AND on its input path. Thus any true proof continuing through a connector uses at least one side test there. AND gates outside connectors remain binary. Use the same construction for both parameter values. Keep the parameter terminal and all gates incident to it in place.

## The single missing group estimate

Suppose each group has an independently chosen fixed subset of its own tests exposed. These subsets can have arbitrary distributions independent of all input bits and the adaptive procedure. For the estimate fix the parameter if present. A group is an opportunity at the root when disclosing all its tests in addition to the existing subsets certifies truth, and the subsets alone do not. Define this likewise in any subtree, and let $K_v$ count such groups, taking $K_v=0$ when truth is already certified. Write $K=K_{\mathrm{root}}$.

Whenever the procedure reports truth at this parameter, choose a minimal true proof supported by its tested bits and the parameter. Such a proof exists because setting all untested bits to zero is a possible completion. It selects one successful child at OR and both at AND. Choose it independently of the fixed subsets. A terminal or connector group belongs to the proof if its private test bits occur in it. Consider any rule selecting one opportunity belonging to this proof when there is one. It may inspect all outcomes to select. The path $\pi$ to it ends at its terminal group or at the connector containing it. Every node of this path has an opportunity, and no node on it is already certified.

For arbitrary $T\ge 8$ we give a deterministic list of at most $C T^2 e^T$ groups from the formula and exposure probabilities. Let $E$ denote the event of selecting an opportunity in the proof outside the list. The key estimate is
$$
\sum_{x\in\mathcal X} x\,\mathbb E[\mathbf1_{E(x)} e^{-xK(x)/10}]\le C A_*/T^2 .
\tag{2}
$$
The subsets exposed, the list, the opportunity count $K(x)$ and the selection rule may differ at every $x$. The input and adaptive procedure are the same. Conditional on the exposures and input, the exponential bounds the probability of missing every opportunity if each entire group is independently added with probability $x/10$. The selection may use the initial exposures and the full input. It is made before those additional independent draws. Work first at one fixed $x$, suppressing its label.

The optional parameter occurs at most once. For each hypothetical value of it use the unconditional product law of the ordinary bits. Count a selection only on a report naming that value. Never condition this law on the procedure making such a report. The entire vector of exposure masks is independent of the joint vector of ordinary bits and private procedure coins. Masks from distinct groups are mutually independent.

### Exact recursions

At a node $v$ let $C_v$ mean certification of truth by the initial subsets. Write $q_v=\Pr(C_v^c)$, $h_v=\Pr(K_v>0)$ and $s_v=h_v/q_v$ when $q_v>0$, otherwise zero. A link $e=(v,i)$ is open when the external conditions at its parent allow a single opportunity in child $i$ to be used at $v$. Let $p_e$ be its open probability. Openness depends only on data outside that child. Use conditional calculations only on events of positive probability.

At an OR gate the link to $i$ is open when all siblings of $i$ are uncertified. An opportunity coming from $i$ already entails that $i$ itself is uncertified. Thus $q_v=\prod_i q_i$, $p_e=\prod_{j\ne i}q_j$. Conditional on noncertification the child counts are independent conditional counts and add. Set
$$
\lambda_v=\sum_i s_i,\qquad s_v=1-\prod_i(1-s_i).
$$
Use this formula only when $q_v>0$.

At a binary AND gate a link to $i$ is open when the sibling $j$ is certified. Put $p_e=1-q_j$, $q_v=1-(1-q_i)(1-q_j)$ and $\alpha_i=p_e q_i/q_v$. Conditional on noncertification, with probability $\alpha_i$ the count is that in the uncertified child $i$. These two cases are exclusive and otherwise the count is zero. In particular $s_v=\sum_i\alpha_i s_i$.

At a connector, forcing its remaining private bits to zero gives one of three maps of the child bit. Write $Z=\mathbf1,\mathrm{id},\mathbf0$ respectively for the constant one, the identity and the constant zero. Let $Z^*$ be the actual map after completing that group. It is pointwise at least $Z$. A link to the continuing child is open precisely for $Z=\mathrm{id}$. With $i$ the continuing child, put $p_e=\Pr(Z=\mathrm{id})$, $z=\Pr(Z=\mathbf0)$ and $q_v=z+p_e q_i$. Conditional on noncertification we have two cases.

- With probability $\alpha=p_e q_i/q_v$, $Z=\mathrm{id}$ and the child is uncertified. The count is the child's conditional count plus an independent Bernoulli with parameter $y=\Pr(Z^*=\mathbf1\mid Z=\mathrm{id})$ for the connector itself.
- Otherwise $Z=\mathbf0$ and the count is a single Bernoulli for whether the connector alone now suffices. Call its probability $y_0$. It includes the possibility $Z^*=\mathrm{id}$ when the child was already certified.

Thus with $s_1=1-(1-s_i)(1-y)$ we have $s_v=\alpha s_1+(1-\alpha)y_0$. Probabilities of empty cases may be assigned arbitrarily. At a terminal the count is at most one.

### Exponential estimates for paths

Use $a(q)=1/8+q/64$ and $b=1/64$. For a link $e=(v,i)$ and $u\in[0,1]$ write
$$
g_e(u)=
\begin{cases}
(1-p_e)u,&\text{at a binary AND},\\
(1-p_e)q_i u,&\text{elsewhere}.
\end{cases}
$$
The charge per traversed link is $g_e(s_i)$ plus $\lambda_v-s_v$ at OR, just $g_e(s_i)$ elsewhere. Write $J(\rho)$ for their sum. For each opportunity in a subtree take its path from the subtree root to the owning group, ending before the outgoing link if it ends at a connector. We claim
$$
W_v=\mathbb E\left[4^{-K_v}\sum_{\rho\ \text{to opportunities}}
 \exp(b J(\rho))\right]\le h_v\exp(-a(q_v)s_v).
\tag{3}
$$

We will also use a second estimate. Fix a positive integer $k$. Put $h_v^{[k]}=\Pr(K_v\ge k)$ and $s_v^{[k]}=h_v^{[k]}/q_v$, or zero for the conditional probability when $q_v=0$. If $k\le K_v<2k$, at most one open link leads to a child with count at least $k$, by the recursions. Follow that link if it exists, continuing in this manner as long as possible. Write $J_v^{[k]}$ for the sum of just $g_e(s_i^{[k]})$ along this unique sequence of links, taking zero for an empty sequence. We claim
$$
W_v^{[k]}=
\mathbb E[\tfrac14\exp(b J_v^{[k]})\,;\ k\le K_v<2k]
\le h_v^{[k]}\exp(-a(q_v)s_v^{[k]}).
\tag{4}
$$

Prove both by induction, dividing by $q_v$ to work conditional on noncertification whenever $q_v>0$. Terminals are immediate since their count is at most one. Put $f_a(u)=u e^{-au}$, whose derivative on $[0,1]$ is at least $1/2$ when $0\le a\le1/4$.

**OR.** With $a=a(q_v)$, $a(q_i)u-b g_e(u)=a u$ because $q_v=p_e q_i$. For any $u_i\in[0,1]$, $\lambda=\sum u_i$, $r=1-\prod_i(1-u_i)$,
$$
e^{b(\lambda-r)}
\sum_i u_i e^{-a u_i}\prod_{j\ne i}(1-3u_j/4)
\le f_a(r).
$$
Indeed $1-3u/4\le(1-u/2)e^{-a u}$. After removing the exponential factors the sum is $\mathbb E[M 2^{1-M}]\le r$, where $M$ counts independent successes with probabilities $u_i$. Finally $b\le a$ and $\lambda\ge r$.

For (3) take $u_i=s_i$. Other children have conditional expected negative power of four at most $1-3u_j/4$, giving exactly the displayed bound. For (4) take $u_i=s_i^{[k]}$. A continuation through child $i$ requires all other counts below $k$, of probabilities $1-u_j$. Dropping the factor $e^{b(\lambda-r)}\ge1$ only reduces the bound. This accounts for all continuations with a contribution at most $f_a(r)$. An event $K_v\ge k$ with no child reaching $k$ has conditional probability $s_v^{[k]}-r$. Its contribution is at most one quarter of this, which fits in $f_a(s_v^{[k]})-f_a(r)$ by the derivative bound.

**AND.** In either estimate take $u_i$ to be the corresponding child probability conditional on noncertification. The target probability at the parent is $\sum_i\alpha_i u_i$. For (4), an opportunity count in the prescribed range must come entirely from the single uncertified child. Put $a_i'=a(q_i)-b(1-p_e)\ge7/64$. The conditional induction bound is $\sum_i\alpha_i f_{a_i'}(u_i)$. For nonnegative weights $l_i$ and $0<a_i'\le1$, $0\le u_i\le1$, concavity of $y e^{-y}$ on $[0,1]$ gives
$$
\sum_i l_i f_{a_i'}(u_i)\le S\exp(-S/\sum_i l_i/a_i'),
\qquad S=\sum_i l_i u_i .
$$
This follows by weighting with $l_i/a_i'$. Here $a(q_v)-a_i'=q_j(2-q_i)/64\le q_j/32$. Therefore
$$
\sum_i\alpha_i a(q_v)/a_i'
\le \sum_i\alpha_i+\tfrac27\sum_i\alpha_i q_j
\le 1-q_i q_j/q_v+\tfrac47 q_i q_j/q_v\le1,
$$
using $i,j$ on the last line for the two children. This proves both bounds.

**Connector.** Put $a'=a(q_i)-b(1-p_e)q_i\ge1/8$. In the first conditional case of the connector, (3) uses the OR calculation with coefficient $a(q_i)$ and the child and one independent Bernoulli. The extra exponential charge on traversal is at most $\exp(b(1-p_e)q_i s_1)$, even if allowed for the local opportunity too. Thus this case contributes at most $f_{a'}(s_1)$ before multiplication by $\alpha$. For (4), let $u_1$ denote the probability of count at least $k$ in this same case. Continuation contributes at most $f_{a'}(s_i^{[k]})$. The local increment can bring the count across $k$ with probability $u_1-s_i^{[k]}$. As at OR, the derivative bound gives a combined bound $f_{a'}(u_1)$.

In the second case the count is at most one. With $u_0$ the relevant probability in this case, the bound is $u_0/4\le f_1(u_0)$. Since $a(q_v)-a'=z/64$ and $z\le1-\alpha$, we have
$$
\alpha a(q_v)/a'+(1-\alpha)a(q_v)
\le \alpha+\tfrac14(1-\alpha)+\tfrac9{64}(1-\alpha)\le1 .
$$
The same concavity argument completes (3) and (4). Empty sums or zero-probability nodes contribute zero throughout.

### A short list and its code

We may ignore links with $p_e h_i=0$, which cannot carry the selected opportunity. For each remaining link use a code fraction
$$
r_e=
\begin{cases}
s_i/\lambda_v,&\text{OR},\\
p_e h_i/h_v,&\text{AND or connector}.
\end{cases}
$$
At each node these sum to at most one, by the recursions. The code length to a node is the sum of $\ln(1/r_e)$ on its path from the root. Include every terminal or connector group whose owner has depth at most $\lceil T^2\rceil$ and code length at most $T$. At any depth the negative exponentials of the lengths sum to at most one. Thus the list has the required size.

Write $N$ for the actual number of probes and $L$ for the length of the selected path in links. Every AND node on the path requires a probe in its sibling, except possibly once when the sibling is proved by the free parameter alone. Each connector that the path continues through requires a private probe. These probes are in disjoint sets. There are no consecutive OR nodes, so $L\le2(N+1)+1\le5N$ on selection. Indeed $N\ge1$ when an opportunity on the proof has been selected. Consequently $L>T^2$ contributes at most $5A_*/T^2$ at a single scale before weighting by $x$.

On the path to its endpoint $w$ set
$$
D=\sum_{e\in\pi}\ln(1/p_e),\qquad
U=\sum_{\text{OR }v\text{ on }\pi}\ln(\lambda_v/s_v).
$$
At OR, $s_i/s_v=p_e h_i/h_v$. Therefore the code length telescopes to
$$
U+D+\ln(h_{\rm root}/h_w).
\tag{5}
$$

### Balancing rare sibling conditions

Put $\tau=T^{-3}$. We may discard selections visiting a vertex with $h_v<\tau$ at a probability cost of at most $\tau A_*$. Indeed the first such vertices form an antichain. Selection through one requires the procedure to enter that subtree and a local opportunity there. The former event depends only on the outside inputs and the private seed, before the first test in the subtree. The expected number of antichain subtrees entered is at most $A_*$. A selected local opportunity must be in a group containing an actual probe of the proof. Call the remaining selections good.

Put $c_i=1-q_i$ and $\tilde c_i=\max(c_i,\tau)$. Exclude from the sum $D$ only OR links for which
$$
p_e<1/16,\qquad c_i<\sqrt{p_e}.
$$
Write $D'$ for the retained sum. On a good path through such an excluded link $p_e\ge q_v\ge\tau$, so
$$
\ln(\tilde c_v/\tilde c_i)
\ge\ln(15/16)+\tfrac12\ln(1/p_e)\ge\tfrac13\ln(1/p_e).
$$
All OR links have $\tilde c_v\ge\tilde c_i$. At AND and connector links $c_v\ge p_e c_i$, hence also $\tilde c_v\ge p_e\tilde c_i$. Telescoping the logs shows that on a good path
$$
D\le 4D'+3\ln(1/\tau).
\tag{6}
$$

### Charging passage probabilities one range at a time

Fix $k=1,2,4,\ldots$. Form $D'_k$ from the retained links of the selected path having $p_e<1$ and $k\le K_i<2k$ in the **child**. Set $D$, $D'$ and $D'_k$ to zero if no selection is made. This convention counts a link even when the parent has at least $2k$ opportunities. On these links let $g_e=g_e(s_i^{[k]})>0$ and let $G_e$ be their suffix sum starting at $e$. With the sums restricted to these links, Cauchy–Schwarz gives
$$
(D'_k)^2\le
\left(\sum_{e}g_e e^{-bG_e}\right)
\left(\sum_e\frac{\ln^2(1/p_e)}{g_e} e^{bG_e}\right).
$$
The first factor is at most $1/b$ by comparison with the integral of $e^{-bu}$ over $u\ge0$ using right endpoints.

Let $Q_e$ mean that the procedure enters child $i$ of $v$ and all links strictly above $e$ are open. Let $P_e$ mean that $e$ itself is open. The joint event $Q_e\cap P_e$ is independent of the entire subtree at $i$. In particular a first request is decided before any data there are available.

When $e$ is counted in $D'_k$, this joint event holds and $G_e\le1+J_i^{[k]}$. Indeed counts cannot increase down the selected path. Until they fall below $k$, each step after $e$ follows the unique continuation used in (4). Thus (4) gives
$$
\mathbb E[\mathbf1_{\{e\ {\rm counted}\}} e^{bG_e}]
\le4e^b W_i^{[k]}\Pr(Q_e\cap P_e)
\le4e^b h_i^{[k]}\Pr(Q_e\cap P_e).
\tag{7}
$$
This holds also after restricting both sides to a specified first part probed at $v$, an event known on entering $i$. At a connector the parts are the private group and the continuing child. For this calculation abbreviate $h_i^{[k]}$ as $H_i$.

For each part $j$ write $B_{vj}$ for the event of entering $v$ first through $j$ with all links above $v$ open. This is independent of everything inside $v$. For an ordinary link from $v$ to $j$, write $p_j$ for its open probability. We have
$$
\sum_{v,j}(1-p_j)\Pr(B_{vj})\le A_*,
\tag{8}
$$
summing over ordinary links including continuations. Each summand equals the probability that that first link is closed with all links above open. Each paid probe accounts for at most one such closed link. Also the sum of $\Pr(B_{vj})$ over first entries through a private group at connectors is at most $A_*$, since each such private group needs its own probe.

Multiply (7) by $\ln^2(1/p_e)/g_e$. Use
$$
p\ln^2(1/p)\le(1-p)^2\qquad (0<p\le1)
\tag{9}
$$
by $\sinh y\ge y$ at $y=\ln(1/p)/2$. Apart from an absolute factor, the bound for a specified first part $j$ is at most
$$
\Pr(B_{vj})\frac{p_e H_i\ln^2(1/p_e)}{g_e}.
\tag{10}
$$
Indeed $Q_e\cap P_e$ on that restriction entails $B_{vj}\cap P_e$. In particular, when the target child $i$ itself was first, (10) is at most $(1-p_e)\Pr(B_{vi})$ by (9) since $g_e\ge(1-p_e)H_i$. This is paid by (8).

For a later child $i$ use the following cases.

- At a connector, a first entry to the private group pays (10) by (9).
- At AND, when the other child $j$ was first, $H_i/g_e=q_i/(1-p_e)$. So (10) is at most $q_i(1-p_e)\Pr(B_{vj})\le(1-p_j)\Pr(B_{vj})$, paid by (8). This is where the stronger AND charge in (4) matters.
- At OR with $p_e\ge1/16$, use (7) directly and $\ln^2(1/p_e)/(1-p_e)\le C$. Over all vertices the number of parts entered after the first is at most the number of paid probes. Indeed the tree of touched parts, with a separate private leaf at each connector, has at most that many touched groups as leaves. Summing outdegree minus one over internal vertices gives one less than this count if it is nonempty.
- At OR with $p_e<1/16$, a retained link satisfies $c_i\ge\sqrt{p_e}$. For fixed first child $j$, let $M=\sum_{k\ne j}c_k$. Then $p_e\le\exp(1-M)$ for each $i\ne j$ and $p_j\le\exp(-M)$. Therefore
$$
\sum_{i\ne j\ {\rm in\ this\ case}}\frac{p_e\ln^2(1/p_e)}{1-p_e}
\le C\sum_{i\ne j\ {\rm in\ this\ case}}p_e^{3/4}
\le C e^{(1-M)/4} M
\le C'(1-p_j).
$$
This covers the sum of (10) using (8), even at arbitrarily large OR gates.

Consequently for every $k$ in use,
$$
\mathbb E[(D'_k)^2]\le C A_*.
\tag{11}
$$
The constant here is independent of $k$, which matters for summation over the grid. On any selection, $D'=\sum_{k\le K} D'_k$ over these powers of two. Thus
$$
\begin{aligned}
\mathbb E[(D')^2 e^{-xK/10}]
&\le \sum_{k,\ell}\mathbb E[D'_k D'_\ell] e^{-x(k+\ell)/20}\\
&\le C A_*\left(\sum_{k=1,2,4,\ldots}e^{-xk/20}\right)^2
\le C' A_*(1+\ln(1/x))^2 .
\end{aligned}
\tag{12}
$$
Both thresholds $k,\ell$ are at most $K$ whenever the corresponding product of passage sums is nonzero on an outcome. Use Cauchy–Schwarz and (11) for its expectation. The last bound splits the series at $k=1/x$ and uses the doubly exponential tail after that point.

### Finishing the single missing group estimate

For an OR node write $\lambda=\lambda_v$ and $s=s_v$. From independence,
$$
s\ge\lambda/(1+\lambda),\qquad
s\ge 1-(1-s_i)/(1+\lambda-s_i).
$$
The first gives $(y-1)/y\le s$ for $y=\lambda/s$. By (9), $\ln^2 y\le(y-1)^2/y\le\lambda-s$. The second gives $\ln y\le\lambda-s_i$. Consequently
$$
U^2\le L J(\pi),\qquad
U\le J(\pi)+\sum_{\rm OR}(s_v-s_i)
\le J(\pi)+1+\sum_{\rm nonOR}\ln(1/\alpha_i).
$$
Indeed on non-OR links $s_v\ge\alpha_i s_i$, so $s_i-s_v\le1-\alpha_i\le\ln(1/\alpha_i)$. Extend $\alpha_i=p_e q_i/q_v$ to OR links where it is one. The last sum telescopes to $D+\ln(q_{\rm root}/q_w)\le D+\ln(1/h_w)$.

Assume $T$ sufficiently large that $9\ln T\le T/16$ and $T\ge8$. Bounded smaller values are covered by increasing constants, since selection requires a probe and $\sum_{x\in\mathcal X}x\le2$. At any fixed $x$, selections with $L>T^2$ or a discarded vertex cost $O(A_*/T^2)$ before the grid weight. Good selections with $D>T/8$ require $D'>T/64$ by (6). By (12) they contribute at most $C A_* (1+\ln(1/x))^2/T^2$ before the grid weight. Summing after multiplication by $x$ preserves order $A_*/T^2$ since $\sum_{x\in\mathcal X}x(1+\ln(1/x))^2$ is bounded absolutely.

All remaining selections outside the list have code length greater than $T$, since their length in links is at most $T^2$. By (5) they have $U>3T/4$ and hence $J(\pi)>T/2-1$. If $K\ln4<bJ(\pi)/2$, the selected path contributes at least $\exp(bT/8)$ to the expression in (3) at the root. The event of making any probe is independent of the input and exposure subsets, of probability at most $A_*$. Thus this case costs at most $A_*\exp(-bT/8)$ before the grid weight.

Otherwise $K\ge c T^2/N$, by $U^2\le L J(\pi)$ and $L\le5N$, for an absolute $c>0$. For a fixed outcome and procedure seed with $N>0$ we have
$$
\sum_{x\in\mathcal X} x e^{-c xT^2/(10N)}\le C N/T^2 .
$$
Indeed on $[x/2,x]$ the integrand $e^{-c u T^2/(10N)}$ is at least its value at $x$ and these intervals have disjoint interiors. Take expectations to finish (2). This last summation works because the number of adaptive probes is the same at every scale, even when the exposed subsets and selected paths change.

## Inductive assembly

Prove (1) by induction on $n$, for all randomized adaptive procedures as specified there. For sufficiently large $n$, restrict now to $x\in\mathcal X$ with $x\ge1/t^2$. Choose the groups as above.

Each group $d$ has its own local randomized procedure. Draw all outside bits and the original seed as private randomness. Simulate the original procedure, making only the requests in $d$ as paid probes. From its report select the proof by a fixed rule independent of any exposure subsets. If it uses this group, report the local true requirement. At a terminal it is just that terminal's truth. At a connector set its single input parameter to one if the proof continues through that child, and to zero if the proof uses only the connector's side tests. In the latter case the proof establishes truth even at parameter zero. Abstain when no local proof is required. This is an admissible procedure because the outside random draws are independent of the group. Denote its expected cost by $A_d$, so $\sum_d A_d=A_*$. Coupling the draws to the actual outside bits when analyzing local misses preserves these marginals.

Expose all groups with $n_d<n^{9/10}$ ordinary tests. For each group in the remaining set $\mathcal D$ apply induction independently at the grid with budgets $4x/5$, using $t_d=1+\ln n_d\ge9t/10$ and $n_d\le2B<n$. These choices are independent of the actual inputs and procedure. By counting missed requirements, the total contribution of two or more such misses satisfies
$$
\begin{aligned}
\sum_x x\Pr(\text{at least two misses at }x)
&\le\frac12 \sum_d\sum_x x\Pr(\text{group }d\text{ missed at }x)\\
&\le \frac{C}{2(4/5)}\sum_{d\in\mathcal D} A_d/t_d^2
\le \frac{C}{2(4/5)(9/10)^2} A_*/t^2 .
\end{aligned}
\tag{13}
$$
Here $C$ is the induction constant in (1), and its final multiplier is less than $0.78$.

Take $T=(\ln n)/100$. At each $x$ add all groups in the deterministic short list of (2) for either possible value of the parameter. Include the entire group even if some of its tests are already exposed. Together with the small groups this adds at most
$$
O((1+n/B)n^{9/10}+T^2 e^T B)=o(n/t^2)\le xn/10
$$
tests for large $n$. Finally add every entire group independently with probability $x/10$. Total expected size is at most $xn$.

If no requirement is missed, composing the certificates gives truth. If exactly one is missed and the root is not already certified, completing the missed group alone suffices. It is therefore an opportunity in the selected proof. Any listed opportunity is handled by the deterministic addition. Otherwise, conditional on inputs and initial subsets, the chance the last addition misses all the opportunities is at most $(1-x/10)^K\le e^{-xK/10}$. Apply (2) separately for each parameter. This and the small values of $x$ cost at most $C' A_*/t^2$ in total with an absolute $C'$ independent of the induction constant. Together with (13) this proves (1) by choosing $C$ sufficiently large.

## A fixed permutation without skips

Use an optimal exact adaptive evaluator. For each of the two outcomes regard it as a one-sided procedure reporting only on that outcome. For zero, complement the bits and exchange AND and OR so the result applies literally. Let $\mathcal X$ consist of $2^{-m},2^{-m+1},\ldots,1$ with $1/t^2\le2^{-m}<2/t^2$. Use mutually independent random subsets from (1) for the two directions and all grid values. Concatenate the subsets in increasing grid order, using any internal ordering and deleting repeats. Append any remaining tests in an arbitrary order.

The first stage costs at most $4n/t^2$ in expectation. Write $r(x)$ for the sum of the two miss probabilities at $x$. Reaching stage $2x$ requires missing the appropriate certificate at $x$. The new lists are independent of that event, so expected cost at that stage is at most $4nx r(x)$. The appended remainder costs at most $n r(1)$ in expectation. By (1) the total is $O(n A/t^2)$, since $A\ge1$ for a nonconstant formula. Some deterministic permutation attains this bound. This proves the theorem. $\square$

## Why the ranges in (11) matter

Consider a complete binary tree of depth $d$ with guards of pass probability $p=3/4$ on the edges and one independent bit of probability $s=8/9$ at each terminal. A passing route must also pass its terminal bit. A guard acts as an AND connector. Initially expose all guards and no terminal bits. This is a test of the single missing group estimate with arbitrary initial exposures.

At every terminal and every branching vertex the probability of at least one opportunity equals $s$ since $1-(1-ps)^2=s$. A depth-first evaluator tries a guard and, if it passes, its subtree. It tries the second branch if the first fails. Thus $A_0=1$ and $A_{d+1}=(2-ps)(1+pA_d)=A_d+4/3$. On every success it selects one opportunity. Only the guards' continuation links contribute to the passage cost and all are retained. Therefore
$$
\frac{\mathbb E[(D')^2]}{A_d}
=\frac{(8/9)d^2\ln^2(4/3)}{1+4d/3}
\longrightarrow\infty .
$$
So (11) would be false if it charged the entire path without separating the counts. This calculation uses the cost of the specified adaptive procedure as in the lemma.

## Finite checks

The [script](scripts/full.py) and [record](evidence/full.json) use synthetic data. The partition check takes all 1,618 ordered binary AND/OR expressions on two through six leaves in a fixed left-to-right order. Across 19,218 choices of expression, optional parameter and small group cutoff, recomposition preserves 1,124,296 truth-table entries. This check uses deliberately small cutoffs so that partitioning is exercised.

In 191 settings of 17 grouped formulas, the program enumerates 69,820 full assignments. It compares propagation along open links with 434,840 direct group completions. Integer masses and rational exponential enclosures give 778 checks of (3) and 909 of (4). On a link with exponent $z\in[0,1)$ it upper-bounds $e^z$ by $1/(1-z)$, and on the right uses $e^{-z}\ge1-z$. Logarithms and auxiliary numerical inequalities use floating point.

Adaptive probes include late entries to siblings and parameter choices made after inspecting some tests. The selected path crosses a power-of-two range on 919 links with a positive retained passage cost. A connector and its child simultaneously provide opportunities in 552 cases. Among 1,778 checks of independence of first entry from the target subtree, one contrast is important. In an OR of two tests, expose the first test, which passes with probability $63/64$. Probe it first and probe the second only on failure. The link to the second is then certainly open when probed, though its unconditional open probability is $1/64$. The proof uses independence from the child itself and handles the known sibling information separately.

Six further formulas use exact independent random subsets optimized within one- and two-test groups on five budgets. Omitting the deterministic lists and the rule to expose all small groups keeps these finite experiments active. The check evaluates 2,880 pairs of exposure and whole-group sampling masks and verifies the multiple-miss accounting in (13) and the singleton bound before the exponential relaxation. In five cases the final chance of missing the answer is strictly smaller because several groups can resolve the formula together.

The binary example above has a separate stress calculation. Conditional on success both branches succeed with probability $1/2$. Hence moving up the selected path adds either zero or an independent copy of the successful sibling count, each with probability $1/2$. The script propagates this law and the time spent in each of the first seven ranges through depth 512. Counts only increase, so discarding values at least 128 does not affect smaller coefficients. It checks the recurrence against 1,040 full assignments at depths one and two. At depth 512 the unseparated ratio is about 28.21 while each of these seven individual ratios is below 0.001. Deep recurrences and grid stress checks use floating point. They illustrate the proof, without estimating a sharp constant.
