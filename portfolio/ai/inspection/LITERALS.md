# Counting literal occurrences

This supplement to the [inspection paper](paper.md) measures the size of a monotone disjunctive normal form (DNF) by counting literal occurrences. A label used in five distinct terms consumes five units. Repeated copies within a term are removed. The inputs are independent fair bits and tests have unit cost. The adaptive optimum $A$ may choose each query from earlier answers. The fixed optimum $F$ must test the prefix of a permutation through certification. Logarithms are base two except $\ln$.

The proof uses the term-count results of Theorems 4 and 4a, in particular the conditional estimates (A)–(C), the marking rule and the two lower constructions. The number of relevant variables matters. At $N=n$ the theorem below allows fewer than $n$ relevant variables. Requiring all $n$ variables to be relevant at that budget forces one occurrence per variable, so the construction need not apply.

**Theorem 4b.** Let $n$ tend to infinity, $N\ge n$, $L=\log n$, $\ell=\log L$, $u=\log(N/n)$ and $V=\min\{n,N\ell/L\}$. Among nonconstant positive DNFs on **at most** $n$ variables with at most $N$ literal occurrences, the sharp worst ratio $F/A$ is
$$
\Theta\left(\frac{V}{L}\min\left\{1,\frac{\ell+u}{\sqrt L}\right\}\right).
$$
The constants are absolute. In particular, allowing arbitrarily many variables with at most $N$ literal occurrences gives sharp worst ratio
$$
\Theta\left(\frac{N(\log\log N)^2}{(\log N)^{5/2}}\right).
$$
Every variable in the lower examples is relevant, but they may have fewer than $n$ variables. If $N\ge(1+\eta)n$ for fixed $\eta>0$, one can also require exactly $n$ relevant variables, with constants depending on $\eta$.

## Lower bounds and large budgets

For $u\le 16\ell$, take the linear-construction proof of Theorem 4 on $n'=\lfloor V/4\rfloor$ variables, so that $\log n'=L+O(\ell)$. Its block width is $(1+o(1))\ell$, terms number at most $(1+o(1))n'/\ell$ and each term has at most $(1+o(1))L$ literals. The total fits the budget and the ratio is $\Omega(V\ell/L^{3/2})$. If all labels are required when $N\ge(1+\eta)n$, use $n'=\lfloor \eta V/[4(1+\eta)]\rfloor$ and add the conjunction of all remaining labels as a new term. This fits since $N-n\ge\eta N/(1+\eta)$. On the independent event that this last conjunction fails, revealing its bits for free leaves the original fixed-sheet problem. Its adaptive evaluation adds at most two tests in expectation. All variables are relevant.

For $u>16\ell$ the larger-budget construction of Theorem 4 with $d=\lfloor\min(u,\sqrt L)/4\rfloor$ already fits, since there are at most $n2^{3d}$ terms of width $O(L)$ and $L2^{3d-u}\le L^{-3}$. For the upper bound when $V=n$, use Theorem 4 directly, since at most $N$ terms are possible. The general decision-tree upper bound and the proof of Theorem 4 also apply to instances with fewer than $n$ variables by adding irrelevant ones. The unrestricted-variable statement follows on setting $n=N$, since no more than $N$ labels can occur.

## Upper bound for $N<nL/\ell$

It suffices to give expected fixed cost $O(AN\ell^2/L^{5/2})$. A list of $O(\ell)$ labels per term, as in Theorem 4a, would be too costly on short terms. We treat the shortest ones with a separate deterministic prefix. Terms of intermediate width are sampled more slowly than long ones and receive a second sampling stage. Their smaller designated sets let us replace the shifted comparison by the direct short-transcript lemma in this second stage.

Set $w=\lfloor\sqrt L/4\rfloor$ and $b=\lfloor L/32\rfloor$. A term is tiny if its total width is at most $w$, medium if its width is in $(w,b]$ and long otherwise. There are at most $N/(w+1)$ medium and $N/(b+1)$ long terms.

### Resolving the tiny terms

We first give a fixed set of at most $n^{1/4}$ labels whose values certify the OR of the tiny terms except with probability $O(n^{-2})$. A node in the construction consists of a family of tiny terms containing a common core. Start with the empty core and all tiny terms, omitting empty families. Keep the labels of the core at each node. If a term equals the core, stop there. Otherwise form a maximal collection of pairwise disjoint remainders after removing the core, stopping as soon as $R=\lceil4L2^w\rceil$ have been found.

If there are $R$ disjoint remainders, keep all their labels and stop at this node. If a core label fails the whole node fails. If all pass, any entirely passing retained remainder proves success. The exceptional probability that all retained remainders fail is at most $(1-2^{-w})^R\le e^{-4L}$. If there are fewer than $R$, the union of these remainders hits every remainder by maximality. Assign each term to a label in its intersection with that union. Make one child for each assigned label by enlarging the core by that label. Thus there are at most $Rw$ children and depth at most $w$. The union of retained labels over the **whole** construction is fixed before seeing the input. Both the number of nodes and number of retained labels are at most $(2Rw)^{w+2}=2^{w^2+O(w\ell)}\le n^{1/4}$ for large $n$. A union bound over terminal nodes proves the stated claim. Outside the exceptional event, every false tiny term displays a zero or the tiny subformula has a certified true term.

### Lists and initial tests

Use the parameters of Theorem 4 with $u$ there set to zero and $z=\ell$. In particular $h=\lfloor L/128\rfloor$, $D=\lceil L^6\rceil$, $r=\lceil20\ell\rceil$ and $J=\lceil2\ell\rceil$. Put in the control set $H$ the tiny-term prefix, all labels in the first $h$ adaptive levels and all labels occurring in more than $D$ terms. The number is at most $n^{1/4}+2^h+N/D=O(N/L^5)$. Every data label occurs in at most $D$ terms. The adaptive tree continues to evaluate the full formula. Conditioning on a continuing path of length $h$ fixes only its path labels, all controls.

For each medium or long term take its first $r$ data labels in a fixed order, or all of them if fewer. Write $U_M,U_L$ for the respective unions of these lists, with
$$
|U_M|=O(N\ell/\sqrt L),\qquad |U_L|=O(N\ell/L).
$$
A term is live when all its controls pass. A witness below always means a successful medium or long term with at most $r$ data labels. Two unconditional exceptions suffice throughout.

* On a false input the number of live medium and long terms is at most $D$ times the adaptive cost, since each needs a tested data zero. Conditional on the controls, forcing a full list of $r$ data labels to pass can only decrease the chance of a false answer. Summing over live terms shows that a false input with some live full list passing has probability at most $DA2^{-r}$.
* The chance the original adaptive tree touches any data of a successful medium or long term with more than $r$ data labels is at most $DA2^{-r}$. At a first data touch, those labels remain independently fair. Each query is a first data touch for at most $D$ terms. Likewise given a continuing path prefix, under the downward experiment of Theorem 4 the same event within $T$ continuation tests has probability at most $DT2^{-r}$.

Use the marking rule of Theorem 4 for all medium and long terms, with touches anywhere in the data, at every scale $j=1,\ldots,J$ and every continuing path, for the fair and downward laws. Also mark for the fair law at each of the longer horizons
$$
T'_j=\left\lceil\frac{L^2}{2^{24}(j+1)\ell}\right\rceil.
$$
Start with $H$ and the lists of all marked terms. As each queried data label touches at most $D$ terms, the number of additional labels is at most $3J\,2^h2^{L/2}D\lceil L^2\rceil r=o(n/L^3)$. These labels retain their data classification.

### First sampling stage

At threshold $\delta=2^{-j}$ take each label in $U_L$ with probability $\delta$ and each in $U_M$ with probability $\delta/\sqrt L$. Use independent uniform priorities for each set, including separate priorities for a label occurring in both. These schedules are nested. Stop this stage at $\delta=1$, so all long lists are then covered. Form the permutation before the input is observed by retaining only the first scheduled copy of each label. The number charged for each block is bounded above by counting both virtual schedules in full.

We show that the probability of being unresolved at threshold $2^{-j}$ is
$$
O\left(\frac{(j+1)\ell A}{L^{3/2}}+L^{-3}\right). \tag{1}
$$
As in Theorem 4 discard the exceptional event in (C), stopped prefixes, the tiny-term exception and the unconditional false-list exception. The shifted experiments always refer to the full formula. On false inputs the same reverse-coupling argument bounds high-control live terms by $DT(1+2\epsilon)^{-(b-h)}$ since at most $DT$ medium and long terms are live on $X^+$ when false with a quick certificate. For at most $b$ controls, use (A) on the fair continuation for unmarked live terms, with at most $K$ live medium and long terms. Marked live terms on a false input would already have shown a failed data label outside the exception.

For true inputs, count long witnesses and medium witnesses **separately**. If $X$ has more than $K=\lceil 2^{64(j+1)\ell}\rceil$ long witnesses, the disjoint-set argument of Theorem 4 exposes one except with probability at most $L^{-10}$. For medium witnesses use instead
$$
K_M=\left\lceil 2^{64(j+1+\ell)\ell}\right\rceil.
$$
The missed-witness probability when there are more than $K_M$ is at most
$$
\exp\{-K_M(\delta/\sqrt L)^r/(rD)\}\le L^{-10},
$$
with control-only witnesses already exposed. For $X^-$ the number of witnesses in either class is at most its number on $X$. Outside the discarded events a quick true certificate on $X^-$ needs a successful tested term. A successful tiny term would already certify truth on $X$. The first-touch bound excludes terms with more than $r$ data except with probability $DT2^{-r}$. A surviving marked witness is exposed in the initial lists. For long witnesses with more than $b$ controls use $K(1-2\epsilon)^{b-h}$ as in Theorem 4. Apply (A) to each remaining class separately, conditional on the path under the downward law. In each case the event says the term is a witness and the number of witnesses in its class is at most the corresponding cap. It is decreasing outside at most $b+r\le L/16$ labels. All medium terms have at most $b$ controls, so the larger cap $K_M$ is needed only in (A), never in the thinning estimate. We have
$$
(K_M+1)e^{-L^2/(8192 T)}\le L^{-10}
$$
for large $n$ since $L^2/T\ge \tfrac12\sqrt L(j+1)\ell$. This proves (1).

The deterministic prefix of controls and marks costs $o(N\ell^2/L^{5/2})$. The first priority block costs $O((|U_L|+|U_M|/\sqrt L)2^{-J})$ in expectation. Conditional on the input and the two sets of priorities through $\delta$, the expected next block costs at most $2\delta(|U_L|+|U_M|/\sqrt L)$. Summing (1) as in Theorem 4 gives expected stage cost $O(AN\ell^2/L^{5/2})$.

### Second sampling stage

For the next part of the permutation use a fresh independent uniform-priority schedule on $U_M$, removing any label already listed before observing the input. Use thresholds $\delta=2^{-j}$ through one. Upper-bound the unresolved event by ignoring all medium sampling from the first stage and retaining only $H$, all marked lists, all long lists and the new medium prefix. We claim that this event has probability
$$
O\left(\frac{(j+1)\ell A}{L^2}+L^{-3}\right). \tag{2}
$$
Work under the original fair law exclusively. The chance the adaptive tree reaches a continuing path and takes more than $T'_j$ further queries is at most $A/T'_j$. Discard this event and the three unconditional exceptions. On a false input all long terms and marked medium terms then display zeros. Any remaining live medium term must be touched quickly, and at most $DT'_j\le K$ medium terms are live. Apply (A) to the fair-law marks for $T'_j$. On a true input a tested successful term would already certify success except possibly for an unmarked medium witness. If there are more than $K$ medium witnesses, the usual sampling estimate with $\delta^r$ applies. Otherwise apply (A) to the medium witness events and the same fair-law marks. In both uses the designated labels are at most $b$ and
$$
(K+1)e^{-L^2/(8192T'_j)}\le L^{-10}
$$
for large $n$, since $L^2/(8192T'_j)\ge 1024(j+1)\ell$ and $\ln K\le45(j+1)\ell$. This proves (2). The stage costs $O(|U_M|A\ell/L^2)=O(AN\ell^2/L^{5/2})$ by the same block summation.

With every list tested, only the unconditional exceptions can leave an unresolved answer. Append any remaining labels in an arbitrary fixed order. They cost at most $n[O(n^{-2})+2DA2^{-r}]$ in expectation. This is negligible. Averaging the random schedules supplies a deterministic sheet and completes the proof. $\square$

## Checks and limits

The [literal-budget audit](scripts/literals.py) compares certificates for the tiny subformula on all four-variable nonconstant monotone functions at four cutoffs and on 400 seeded formulas on nine variables. The resulting 1,064 formula and cutoff combinations give 215,424 input cases. Every unresolved case belonged to at least one of the predicted exceptions. Within each of 548 retained families the remainders were disjoint. The probability calculation uses exact integer masses and rational products.

A separate calculation checks 16,640 choices of scale and priority index by comparing exponents, including the two witness caps and the longer continuation horizon. These are arithmetic checks of proof steps. They do not enumerate designs at the asymptotic sizes. The [evidence](evidence/literals.json) is included in the main [replay](replay.py). The underlying strategy classes and references are documented in the [source ledger](SOURCES.md).
