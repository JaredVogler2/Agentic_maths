# When the successes and their resource records are not linked

Suppose a service releases its success count within each request class and a separate file of its quality or workload records. Which conclusions still hold without knowing which records belong to the successful requests? A scalar burden lets us put successes on the least favorable rows once for all decreasing credit rules, as in [the voice analysis](VOICE.md). Two incomparable burdens already defeat that argument. We give a different reason that optimizing the gate and finding the least favorable linkage can still commute. It also gives sharp limits on reusing a linkage for a whole sensitivity analysis.

## A game with incomplete information

Use the rules of [the paper](paper.md). Row labels and burden vectors are fixed. A success gets credit $g_t(r)\in[0,1]$ decreasing weakly in every burden. At the same burdens the credits for any two labels may differ by at most $\eta\in[0,1]$. The same rule applies to A and B. A failure gives zero. For the moment all burdens are resolved.

The possible sets of successful rows in A form a nonempty family $\mathcal A$ of $n$-element sets. In B the corresponding family $\mathcal B$ has sets of size $m$. Choose independently in the sense that **all** pairs $w=(X,Y)\in\mathcal A\times\mathcal B$ are feasible. There is no distributional assumption. Write $H(g,w)$ for the sum on $X$ minus the sum on $Y$, and define

$$
L(\eta)=\max_g\min_w H(g,w),\qquad
D^-(\eta)=\min_w D_w(\eta),\qquad
D^+(\eta)=\max_w D_w(\eta),
\qquad D_w(\eta)=\max_g H(g,w).
$$

The first value requires a gate before knowing the links. The second optimizes separately for each completion, then takes the least favorable result. The third asks how large a reversal *could* be. Always $L\le D^-\le D^+$. These quantities use all admissible credit probabilities. A rule with fractional credits gives an expected score.

A family is a matroid basis family if for $X,Y$ in the family and $x\in X\setminus Y$ there exists $y\in Y\setminus X$ with $X-x+y$ in the family. Fixing the number of successes in each cell is the partition matroid example. More generally, specify the eligible rows of each success slot, allow failure slots to use any remaining row, and assume all successes can be assigned. The possible sets of rows used by the success slots are the bases of a transversal matroid. Indeed, row sets matchable to slots are hereditary. Between a smaller and larger such set, comparing the two matchings gives an alternating augmenting path inserting a new row from the larger set. This shows the augmentation property. In this example the gate label belongs to the row. If assigning a success slot also changes the label used for scoring, the model needs an additional argument.

## A. An exact boundary for exchanging the optimizations

Draw all possible edges from an A row $i$ to a B row $j$ with $s_j\le r_i$ coordinatewise. Write $c_{ij}=1$ for unequal labels and zero otherwise. Call a matching extendible if its A endpoints are contained in some $X\in\mathcal A$ and its B endpoints in some $Y\in\mathcal B$. Write $c(M)$ for the sum of the edge indicators.

**Theorem A.** If both families are matroid basis families, then

$$
L(\eta)=D^-(\eta)=\min_{M\ {\rm extendible}}\{n-|M|+\eta c(M)\}.
\tag{A1}
$$

At each $\eta$ there exists a completion and an admissible credit rule forming a saddle point. Neither needs to be unique. When $\eta=p/q$ a rule with credits in multiples of $1/q$ suffices. Conversely, a fixed family in either arm gives $L=D^-$ against *every* fixed opponent and every choice of burdens only if it is a matroid basis family. This necessity already holds at $\eta=0$ with one label and two burdens.

For cell quotas (A1) is an ordinary flow computation. Use arcs from a source to A cells with their success quotas, unit arcs to the corresponding rows, the dominance edges priced at $c_{ij}$, and the reverse arrangement of unit and quota arcs from B rows to the sink. Keep the minimum cost for each flow size. This procedure never needs to guess a pairing of individual trial IDs with quality IDs.

**Proof of sufficiency.** The matching expression for $D^-$ holds for any two families by applying Theorem 1 of the paper to each completion and interchanging two minima. To obtain $L$, randomize the completion. This leaves the inner minimum at fixed $g$ unchanged. The rule can be restricted to finitely many observed vectors and labels, imposing the constraints on their Cartesian product. The maximum extension formula in Theorem 1 extends such values to all vectors. The resulting sets of rules and probability distributions are compact convex polytopes and the payoff is bilinear. Finite minimax exchanges the maximum and minimum.

The mixed completion affects expected payoffs only through inclusion probabilities $p_i$ on A and $q_j$ on B. For fixed marginals the maximum rule score is

$$
n-\max_{f\ge0}\sum_{ij}(1-\eta c_{ij}) f_{ij},\qquad
\sum_j f_{ij}\le p_i,\quad \sum_i f_{ij}\le q_j .
\tag{A2}
$$

Indeed the weighted matching dual has the same constraints on the potentials as in Theorem 1, with objective weighted by inclusion probabilities. The identical clipping and extension proof applies, since $\sum_i p_i=n$. Thus the adversary maximizes fractional matching weight over feasible marginals.

For each edge subset $F$ let $r_A(F)$ be the matroid rank of the A rows incident to $F$, and similarly $r_B(F)$. Each is an integer submodular rank on edges, obtained by making parallel copies of each row. Here rank is maximum independent set size, and independent sets are subsets of bases. To recall submodularity, extend a maximal independent subset of the intersection of two sets to a basis of the first set, then to one of their union. The last additions come from the second set and together with the initial subset are independent there. Every flow in (A2) satisfies

$$
f(F)\le r_A(F),\qquad f(F)\le r_B(F)
\quad\text{for every }F .
\tag{A3}
$$

For example the sum on $F$ cannot exceed the expected number of successful A endpoints incident to $F$, bounded by their rank.

The polytope (A3) with $f\ge0$ is integral by matroid intersection. For completeness, at any vertex the tight sets for each rank separately are closed under union and intersection by submodularity. Choose on each side a maximal chain of tight sets from the empty set to the union of all tight sets. Every tight set is a union of whole successive differences of that chain. Indeed for consecutive $P\subsetneq Q$ and any tight $F$, the set $P\cup(Q\cap F)$ is tight and cannot be strictly intermediate. Thus the chain incidence rows span the tight rows on that side. Take successive differences and negate the B rows. Ignoring zero-coordinate constraints, every column now has at most one $+1$ and one $-1$. Every square minor is $0$ or $\pm1$ by expansion in a sparse column or dependence of the rows when every column has both signs. Adding back zero-coordinate unit rows preserves this property. The tight system has full column rank and integer right sides, so the vertex is integral.

Integral points are exactly the extendible matchings. A repeated endpoint violates a rank-one constraint. For a matching, applying (A3) to its support forces its endpoints to be independent in both matroids. Conversely, extend both independent endpoint sets to bases and use the corresponding unmixed completion in (A2). Thus the relaxation loses nothing. This proves (A1) and the saddle conclusion by attainment.

For the grid assertion take an optimal rule. In A a greedy basis scanning increasing credits minimizes the total, because it achieves the largest possible count in every initial segment. In B use decreasing credits. These two bases remain worst for every common nondecreasing transformation of the credit values, since any new ties allow the original scan order. Round all values to $\lfloor qg+U\rfloor/q$ with one common uniform $U\in[0,1)$. This preserves monotonicity, the bound of $p$ grid steps and the expected value at each row. Hence some rounding preserves the optimal worst-case score. In particular at either endpoint a deterministic gate suffices. $\square$

**Proof of necessity.** Suppose exchange fails at $X,Y,x$ in A, with $d=|Y\setminus X|\ge2$. Give each row of $X\setminus\{x\}$ a separate type, and all rows of $Y\setminus X$ one more shared type. Give every other row a type unused by the opponent. Types are pairwise incomparable vectors $(i,T-i)$, so matches require equality. B has $n$ fixed successful rows, one per required type including the shared type. A full match would require the forbidden exchange. The set $X$ matches $n-1$ rows, so $D^-=1$. But mixing $X$ with probability $1-1/d$ and $Y$ with probability $1/d$ lets (A2) match

$$
(n-d)+(d-1)(1-1/d)+1=n-1+1/d .
$$

The shared type has total marginal mass one. Thus $L\le1-1/d<1$. Exchanging the roles of the uncertain and fixed arms gives the same matching counts and deficit for a violation in B. Extra failure slots can equalize opportunity counts. $\square$

The theorem characterizes uniform validity over opponents and burden assignments. Many particular nonmatroid instances can still give equality. Even under quotas, existence of a saddle point does not give a completion minimizing *every* gate. Assign a single success to one of two incomparable rows, and a gate can prefer either row.

## B. Moving the price with a single hidden linkage

Use extendible matchings in the definitions from the paper. Let $m_0$ be the maximum number matched at zero cost, $m_1$ the maximum size, and $C(k)$ the minimum cross-label cost at size $k$. Put $d=n-m_1$, $K=m_1-m_0$, $C_j=C(m_0+j)$ for $0\le j\le K$, and $S=C_K$. Under the assumptions of Theorem A the formula for the robust curve is

$$
D^-(\eta)=d+\sum_{j=1}^K \min(1,a_j\eta),\qquad a_j=C_j-C_{j-1}.
\tag{B1}
$$

Indeed truncating both matroids in (A3) to rank $k$ preserves integrality. Truncation permits only independent sets of size at most $k$ and replaces each rank $r$ by $\min(k,r)$. This function is still submodular, directly by checking whether neither, one or both sets reach the cap. The face of exact size $k$ therefore has integral vertices. The half-sum of incidence vectors at sizes $k-1,k+1$ satisfies (A3) and the size cap $k$, so $2C(k)\le C(k-1)+C(k+1)$. Thus the $a_j$ are nondecreasing positive integers with $S\le m_1$. Minimizing over the cardinality now proves (B1).

An auditor may want one physical completion for an entire price sweep. To measure how close a single completion can get, set

$$
R=\min_w\max_{0\le\eta\le1}(D_w(\eta)-D^-(\eta)),\quad
R_{\mathrm{mix}}=\min_\pi\max_{0\le\eta\le1}
(\mathbb E_{w\sim\pi}D_w(\eta)-D^-(\eta)).
$$

Here $\pi$ is selected before the price. The gate inside each $D_w$ may then be optimized with the realized linkage known. In (A2) the gate sees only the distribution. The two questions differ.

**Theorem B.** Let $G=\max_\eta[D^-(\eta)-d-K\eta]$ be the largest deviation from the straight line joining the endpoints. Then

$$
R_{\rm mix}\le G,\qquad
R\le \min_{0\le j\le K}\max\{K-j,C_j-j\}
=\lceil G\rceil\le\left\lfloor\frac{S+2}{4}\right\rfloor ,
\tag{B2}
$$

where $j$ ranges over integers. For *every* admissible $n,m,m_0,m_1$ and increment list, cell-quota examples with two burdens attain both $R_{\rm mix}= G$ and $R=\lceil G\rceil$ simultaneously. The last integer bound is sharp as a function of $S$.

**Proof.** Extend an optimal matching of size $m_0+j$ to any completion. Its $D_w$ is bounded above by the line $d+K-j+\eta C_j$. The difference of this line and the concave robust curve is convex, with endpoint values $K-j,C_j-j$. This proves the pure upper bound. It applies similarly to interpolations between adjacent choices if randomization is allowed.

For $K>0$, linearly interpolate the $C_j$ and take the unique $z\in[0,K]$ with $C_z=K$. The interpolated line at $z$ exceeds $d+K\eta$ by the constant $K-z$ and dominates $D^-$. It touches $D^-$ at $\eta=1/a_{\lceil z\rceil}$ because both adjacent cardinalities there are optimal. Thus $G=K-z$ and randomizing between the neighboring completions proves the mixed bound. The first endpoint difference decreases in $j$ and the second weakly increases. Taking $j=\lfloor z\rfloor$ gives an integer maximum $\lceil K-z\rceil$, and no integer choice can beat the continuous minimum. All claims are immediate for $K=0$.

For the sharper integer envelope, put $t=\lfloor(S+2)/4\rfloor$, so $S\le4t+1$. If $K\le t$ use $j=0$. Otherwise use $j=K-t$ and set $h_i=a_i-1$, so $C_j-j=\sum_{i\le j}h_i$. If $h_j\ge2$, the final $t$ entries contribute at least $2t$ to $S-K$, leaving at most $t$ in the prefix. If $h_j=0$ the prefix vanishes. If $h_j=1$ and $j\le t$, the prefix is at most $j$. In the remaining case $K\ge2t+1$ and the last $t$ entries contribute at least $t$, leaving at most $S-K-t\le t$.

**Attainment.** Use incomparable types as in Theorem A. Different blocks use distinct types and labels. For each $a=a_i\ge2$ take $a$ cells, with one success in two rows on each side of each cell. In B both rows in cell $j$ have type $j$. In A cell $j<a$ has rows of types $j$ and $j+1$, while cell $a$ has two type-1 rows. To match all $a$ successes, cell 1 must select type 2, forcing cell 2 to select type 3, and so on. All edges in this completion cross labels, giving $D_w=a\eta$. Every other completion misses a type, giving $D_w\ge1$ at every price. Choosing type $j$ in all cells $j<a$ attains $D_w=1$ throughout. Thus the block contributes $\min(1,a\eta)$ to $D^-$. For $a=1$ use a forced cross-label pair in two cells with the opposite slots failures. Add $m_1-S$ forced same-label pairs and any required unmatched successes with fresh types.

If exactly $j$ blocks are fully matched, counting all forced unit blocks, the excess at zero is at least $K-j$. At one it is at least $C_j-j$ because the $j$ chosen lengths sum to at least $C_j$. These endpoint constraints force the stated pure value. For randomization write $z'$ for the expected number fully matched. The endpoint lower bounds become $K-z'$ and at least $C_{z'}-z'$ by convexity, proving mixed attainment. Finally $2t-1$ copies of 2, supplemented with $S-(4t-2)$ ones when $t\ge1$, have $G=t-1/2$. The all-zero envelope when $t=0$ is immediate. $\square$

For example, one length-two block has $G=1/2$ and requires regret one for any fixed completion. A single ordered burden with cell quotas instead permits $R=0$ by the sorting argument in [VOICE.md](VOICE.md). The regret formula is a sharp upper envelope over panels with the specified spectrum. It does not predict the regret of every such panel.

## C. What can become computationally hard?

**Proposition C1.** Even under simple quotas, computing $D^+(\eta)$ is NP-hard for every fixed rational $\eta<1$. This holds with two burdens, two rows per cell per arm, and one success in each.

For a graph make one cell per edge and per vertex, with label equal to the cell. Use one incomparable type per vertex. In the A cell of an edge, the two rows have the types of its endpoints. In the B cell of each vertex both rows have its type. Fill all other A or B rows with two further types, one exclusive to each side. Every match crosses labels. The maximum matching size for a given linkage counts distinct vertices chosen by the edges. Its minimum is the vertex cover number $\tau$ because choosing an endpoint for every edge gives a cover and any cover permits such choices. Thus

$$
D^+(\eta)=|E|+|V|-(1-\eta)\tau.
$$

The decision problem of reaching a specified lead is in NP by a completion certificate and the fixed matching algorithm. At $\eta=1$ this edge construction gives no hardness.

**Proposition C2.** Restricting possible links of *both* successful and failed slots can destroy (A1). It is NP-hard to decide whether $D^-=L$, even with a fixed B, one label, two burdens and a disjoint union of even cycles for A's slot-to-row compatibility graph. With that cycle structure the difference $D^--L$ is at most $n/2$, sharply.

On a cycle index slots and rows cyclically so slot $i$ can use row $i$ or $i+1$. There are two perfect assignments, all staying or all shifting. With four slots alternating success and failure and rows of types $x,y,x,y$, A selects two $x$'s or two $y$'s. Give B one success of each type. Incomparable $x,y$ give $D^-=1$, whereas a half mixture makes the marginals cancel, so $L=0$. This attains $n/2$. In general let $F=n-L$ be the best mixed fractional weight in (A2). Independently choose uniform orientations on all cycles. Every row that can be successful has probability at least $1/2$ of being selected. Keeping only flows at selected A rows preserves at least $F/2$ in expectation. The restricted flow is feasible for the chosen pure completion because B is fixed and each row has unit capacity there. Some completion has an integral matching of at least that weight, giving $D^--L\le F/2\le n/2$.

For hardness take a formula of clauses with three literal occurrences each. For a variable with $d>0$ occurrences make $2d$ slots alternating success and failure on one cycle. A success slot can select either row in its own consecutive pair, corresponding to the two truth values. The cycle enforces consistency across occurrences. Give the satisfying row of each occurrence its clause type, the other an unused dummy type. B has one success per clause type. Use pairwise incomparable types as before. A linkage selects a truth assignment and matches exactly the number of clauses satisfied. To equalize success counts, add $n-\#\mathrm{clauses}$ B successes that can match any A row by using a vector below all the types, and pad with failures. Now $D^-$ is the minimum number of unsatisfied clauses. Mixing the two orientations equally gives each clause type marginal mass $3/2$, so all B successes can be fractionally matched and $L=0$. Equality is equivalent to satisfiability. $\square$

## D. A short list of linkages and a cubic error law

Suppose an audit can keep $h$ candidate linkages and use the best one for each price. This is a different question from Theorem A, which asks for a single gate before revealing the linkage. Let

$$
R_h=\min_{w_1,\ldots,w_h}\max_{\eta\in[0,1]}
\left[\min_{i\le h}D_{w_i}(\eta)-D^-(\eta)\right],\qquad h\ge1 .
$$

This quantity measures how much a limited list can overstate the guarantee. For the spectrum in (B1), define the lines $\ell_j(\eta)=d+K-j+\eta C_j$, $0\le j\le K$.

**Theorem D.** The largest $R_h$ among matroid panels with the specified spectrum and counts equals

$$
E_h=\min_{\substack{J\subseteq\{0,\ldots,K\}\\1\le |J|\le h}}\ 
\max_{0\le\eta\le1}\left\{\min_{j\in J}\ell_j(\eta)-D^-(\eta)\right\}.
\tag{D1}
$$

The quota construction of Theorem B attains this for every $h$ at once. A worst-case panel requires exactly one more linkage than the number of distinct increments greater than one for zero error. Over all spectra of total $S$, write $W_h(S)=\max E_h$. Then

$$
\begin{cases}
W_h(S)=0, & S<h(h+3)/2,\\[2pt]
\displaystyle \frac{S}{24h^3}\le W_h(S)\le\frac{27S}{4h^3},
& S\ge h(h+3)/2 .
\end{cases}
\tag{D2}
$$

Thus the worst error decreases on the order of $S/h^3$ up to an exact cutoff. The constants in (D2) are bounds. When $h=1$, Theorem B gives the exact integer answer.

**Proof.** For each chosen $j$, a completion extending a corresponding matching has $D_w\le\ell_j$. Conversely, in the tight construction of Theorem B, any completion with $j$ fully matched blocks satisfies $D_w\ge\ell_j$ at every price. This proves (D1). Each distinct $a_i>1$ creates a different interior kink at $1/a_i$. One line from the full list per linear segment suffices. Fewer cannot give exact equality since any line agreeing on a nonempty open interval must have the same slope there. To have $h$ kinks requires at least $2+3+\cdots+(h+1)=h(h+3)/2$ total.

There is a direct finite computation of (D1). For consecutive indices $p<q$ in increasing order in $J$, their lines switch at
$\tau=(q-p)/(C_q-C_p)$. These switch prices weakly decrease with the indices because the increments are sorted. Thus each switch is on the lower envelope, allowing coincident switches. Between switches the approximation error is convex. The two endpoint errors are $C_{\min J}-\min J$ and $K-\max J$. The error at a switch is

$$
e(p,q)=\sum_{p<i\le q}(1-a_i\tau)_+
      =\frac12\sum_{p<i\le q}a_i|1/a_i-\tau|.
\tag{D3}
$$

This follows from $1/a_i\ge\tau$ for indices up to $p$, $1/a_i\le\tau$ after $q$, and $\sum_{p<i\le q}(1-a_i\tau)=0$. Minimize the maximum of these costs along an increasing chain of at most $h$ indices. The initial cost at $j$ is $C_j-j$. For each additional index take the minimum over its predecessors of the larger of their preceding cost and the new $e(p,q)$. Finish by including $K-\max J$. Once edge costs are prepared this takes $O(h(K+1)^2)$ operations. Prefix sums and binary search for the last $a_i\le1/\tau$ give all edge costs in $O((K+1)^2\log(K+2))$ operations.

For the upper bound in (D2), $h=1,2$ follow from $E_h\le E_1\le S/2$ for $S>0$. Otherwise let $r=\lfloor h/3\rfloor$, $m=h-r$. Begin with index equal to the number of ones. Add an index after every distinct block of equal values from 2 through $r$. This costs at most $r$ indices and no error so far. The remaining reciprocals lie in $[0,\delta]$ with $\delta=1/(r+1)$. Partition them consecutively into groups and take an index at the end of each group.

In a group let $W$ be the sum of the increments and $b$ the width of the reciprocal interval. Its switch $\tau$ is the weighted mean of the reciprocals with weights $a_i$. Therefore (D3) is at most $Wb/4$. Indeed, mean absolute deviation from the mean is at most the standard deviation, bounded by $b/2$ by considering squared distances to the midpoint.

Greedily take the longest next group with $Wb/4\le S\delta/m^2$. A singleton always fits. There are at most $m$ groups. Otherwise pair up consecutive groups among the first $m+1$. Each union fails the threshold by maximality. For these disjoint unions Cauchy–Schwarz gives $\sum\sqrt{Wb}\le\sqrt{S\delta}$ because both masses and reciprocal widths sum to at most their respective totals. Yet at least $m/2$ unions each have $\sqrt{Wb}>2\sqrt{S\delta}/m$, a contradiction. The endpoint errors vanish and $S\delta/m^2\le27S/(4h^3)$. The extra factor $1/h$ comes from the shrinking interval left after taking the first reciprocal breakpoints exactly.

For the lower bound put $L=\lfloor 2S/(h(h+3))\rfloor\ge1$. Take $L$ copies of each value $2,\ldots,h+1$ and fill the remaining total with ones. In (D1) one can assume every selected index includes all ones, as adding them only improves its line. Test the endpoints $1,0$ and the $h-1$ prices $2/(2a+1)$ for $2\le a\le h$. The optimal numbers of included nonunit increments at these prices are exactly $0,L,\ldots,hL$. Including or missing an incorrect nonunit increment costs at least $1/(2h+1)$ at the corresponding test price. With $h$ indices for $h+1$ targets, one target has distance at least $L/2$ from every chosen count. Thus $E_h\ge L/(2(2h+1))\ge S/(24h^3)$, using $L\ge S/(h(h+3))$. $\square$

The [sharp coefficient supplement](LISTS.md) improves (D2) by giving a finite formula within one unit of $W_h(S)$ for **every** total. In the regime $h\to\infty$ and $S/h^3\to\infty$, the leading coefficient of $S/h^3$ is about 1.48424. It also gives the best coefficient for a list of randomized choices, including examples of equality.

## Checks

Run the following from the study directory with Python 3.10 or later, without optimization.

    python -B scripts/quotas.py
    python -B scripts/lists.py

The [first check](scripts/quotas.py) treats every nonempty family of fixed positive cardinality on one through five rows. Among 2,223 families, 492 pass exchange. For 162,046 combinations with antichain opponents, it compares completion deficiencies with direct enumeration of deterministic gates. All 1,731 exchange violations have the explicit fractional certificate showing a strict gap even with fractional gates. Separately it enumerates 10,000 two-cell panels on the two-bit square and compares all feasible grid rules with all success choices and pairings at five prices. Eighty panels need positive regret for a single completion.

The same script checks the reductions on 1,099 graphs and 1,770 small formulas, including 66 unsatisfiable ones, and tests the dynamic program on 2,714 spectra with $S\le20$. For the 195 spectra with $S\le11$ it also enumerates actual completions in the tight blocks and compares the menus of distinct undominated outcomes with the dynamic program. The [recorded results](evidence/quotas.json) include exact small worst-case values. The computations are finite controls on the proofs.

The [December application](UNLINKED.md) verifies an example with separate records and multiple quality dimensions. It includes a single nested choice of successful rows that attains two entire curves at once.

## Relation to prior work

* The fixed-law order dual follows from [Müller and Wiesel, Lemma 5.5](https://arxiv.org/abs/2607.28215). [Álvarez-Esteban and coauthors](https://doi.org/10.1007/s11749-016-0494-2) study a contamination model for stochastic order. The uncertainty here concerns discrete sets of admissible successful rows.
* Theorem A combines the classical [minimax theorem](https://doi.org/10.2140/pjm.1958.8.171) and [Edmonds's matroid intersection integrality](https://doi.org/10.1007/3-540-36478-1_2). For a fixed opponent whose distinct types partition the uncertain rows, the zero-price matching problem is a case of [Rado’s independent-transversal theorem](https://doi.org/10.1093/qmath/os-13.1.83). The converse tests exchange by constructing opponents on two-dimensional antichains. Its certificate also handles fractional rules. We make no priority claim for a general integrality characterization.
* The hardness sources are classical [3-SAT and vertex cover](https://doi.org/10.1007/978-1-4684-2001-2_9). The restrictions of interest here are the very small per-cell quotas and degree-two slot compatibility.
* [Matuschke, Skutella and Soto](https://arxiv.org/abs/1705.06631) fix a matching and compare its top $k$ edges against cardinality-constrained optima. [Kawase and Sumita](https://arxiv.org/abs/1805.07809) treat randomized choices under adversarial objectives. Here an entry fixes a linkage and permits complete matching reoptimization at the observed price.
* Selecting several alternatives before uncertainty resolves is established in [Buchheim and Kurtz](https://doi.org/10.1007/s10107-016-1053-z), [Crema on regret](https://doi.org/10.1007/s00186-020-00712-y) and [Kurtz on approximation guarantees](https://arxiv.org/abs/2106.03107). The latter preprint discusses the regret connection in its introduction. [Nanongkai and coauthors](https://doi.org/10.14778/1920841.1920980) consider representative tuples under a worst regret ratio. [Rote](https://doi.org/10.1007/BF02238642) studies sandwich approximation of univariate convex functions. [Guérin, Marcotte and Savard](https://doi.org/10.1007/s10957-013-0410-9) study approximation of univariate concave functions. The candidate contribution in Theorems B, D, E and F is the exact worst case over a **fixed matching spectrum**, together with the integer, reciprocal-breakpoint and total-increment consequences. A general regret model, supporting-line approximation and dynamic programming all precede this analysis.

The comparison uses the linked open preprints where available and bibliographic or abstract checks for other references. It is a starting point for a priority review, especially in the literature on representative sets and parametric optimization.
