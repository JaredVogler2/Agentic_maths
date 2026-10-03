<!--
DRAFT (C10), written 2026-10-03 by an AI agent (Claude) from the PS-L062 folder. NOT reviewed by a human.
Status of the whole note: proposed new result pending independent expert review and bibliographic confirmation.
Do not circulate. Authorship, venue, the final disclosure wording and any contact with the conjecture's authors are
decisions for the responsible human (Jared Vogler).
-->

# A seven-unit example in which the generalized pairwise testing algorithm, in its best fixed order, is not an optimal nested group-testing procedure: a proposed counterexample to Malinovsky's Conjecture 2

*[Author(s): to be decided by the responsible human.]*

*Status: proposed new result pending independent expert review and bibliographic confirmation. Two things remain
unchecked. The published versions of [1] and [2] have not been read; the arXiv/self-archived texts were. No
group-testing expert has yet confirmed which reading of the conjecture its author intended (Section 3).*

**Claim labels.** Each claim is tagged with one of four labels.
* **[proved]**: a complete argument given here that can be checked by hand.
* **[computationally certified]**: exact rational computation, checked by a definition-level verifier and reproduced
  by separately written implementations.
* **[computer-assisted]**: a rigorous exact computation that covers a continuum of parameters.
* **[observed]**: finite computational evidence only.

All implementations were written by AI agents of one model family. Their agreement is correlated evidence, not
independent confirmation.

## Abstract

Malinovsky [1] conjectured (Conjecture 2) the following. When every defect probability lies in
$[1-1/\sqrt2,\,(3-\sqrt5)/2]$, the generalized pairwise testing algorithm (GPTA), run in a suitable fixed initial
order, is optimal among all nested (Sobel-Groll) procedures. Malinovsky and Skorniakov [2] proved the order-preserving
analogue (Conjecture 1) and wrote that Conjecture 2 "remains open".

We give an explicit instance with $N=7$ and $p=(3/10,3/10,3/10,3/10,3/8,3/8,3/8)$, in exact rational arithmetic.
Here an explicit nested procedure uses $33126821/5120000$ tests in expectation, and GPTA in every one of the $7!$
initial orders uses at least $33135893/5120000$. The gap is $567/320000$.

Computer-assisted, we extend this to every $p=(a,a,a,a,b,b,b)$ with $a<b$ in the range, where
$\mathrm{GPTA}^*-\mathrm{OPT}\ge a^2b(1-a)(b-a)$.

The conclusion depends on how "GPTA ... with respect to all possible testing orders" is read. We report three
readings:
* under the literal fixed-order reading the conjecture fails;
* with an order-preserving comparator it does not fail at our instance;
* under a reading that lets the next pair depend on the history, all our computations support it.

## 1. Setting and definitions (quoted from the sources)

Units $u_1,\dots,u_N$ are independently defective, $u_i$ with known probability $p_i$; write $q_i=1-p_i$. A group test
of a set is positive iff the set contains a defective unit. The goal is to classify every unit while minimising the
expected number of tests.

**Nested class.** We quote [1, arXiv v3, p.3], which itself restates Sobel and Groll (1959); we have not inspected
the original.

> "(a) At each stage t ... the set S is partitioned into disjoint sets B_t, C_t, and D_t, where set C_t is a set of
> classified units, set B_t is a binomial set, and set D_t is a defective set. ... If at any stage during the process
> |D_t| = 1, then ... this sole defective item should be moved from set D_t into set C_t.
> (b) At each stage t of the algorithm execution, if D_{t-1} is not empty, then a proper subset D'_{t-1} of D_{t-1}
> is tested. If the outcome of testing D'_{t-1} is positive, then C_t = C_{t-1}, D_t = D'_{t-1} and
> B_t = N - C_t - D_t ...; if the outcome of testing D'_{t-1} is negative, then C_t = C_{t-1} + D'_{t-1},
> D_t = D_{t-1} - D'_{t-1}, and B_t = B_{t-1}. Otherwise, if D_{t-1} is empty and B_{t-1} is not empty, then a subset
> B'_{t-1} of B_{t-1} is tested."

[Our paraphrase of the elided branch: if the test of $B'$ is positive, then $D_t=B'$ and $B_t=B_{t-1}-B'$; if it is
negative, $C_t=C_{t-1}+B'$.]

A nested procedure may choose each test as a function of the whole history; formally, it is a binary decision tree.
"Result 1" in [1] generalises Sobel-Groll. Given that a set $I$ is defective and a proper subset $I_1\subset I$ is
defective, the units of $I\setminus I_1$ have their prior distribution again.

**GPTA.** We quote [1, Definition 1, p.9].

> "Let u_1,...,u_N be the fixed initial order of units to test ... (a) Test the pair {u_1,u_2}. If the outcome is
> negative, then continue by testing the next pair unless only one unit is left, in which case we test that unit.
> (b) If the outcome is positive, then test the unit with the greater probability of being good ... If unit u_j1 is
> found to be good, then the other unit u_j2 ... is defective by deduction. Otherwise, if the tested unit u_j1 is
> defective, then ... units u_j2, u_3, ..., u_n remain to be tested. Continue with testing the next pair of units."

In this definition the returned unit $u_{j_2}$ goes to the *front* of the remaining order. Versions v1/v2 of [1]
state this explicitly ("forms a new testing order"; see [3, 4]). So does the recursion of [2, Lemma 1], which for
$p_1\le p_2$ reads

$$t_{1:n}=2-q_1q_2+p_1\,t_{2:n}+q_1\,t_{3:n}$$

(as transcribed by our red-team agent from [2]). A lone last unit is tested individually.

**Conjecture 2.** We quote [1, p.12].

> "For all integer positive values of N and all p_i, i = 1,...,N in the interval [1 - 1/sqrt2, (3 - sqrt5)/2], the
> generalized pairwise testing algorithm is the optimal nested procedure (at the boundary values, GPTA is an optimal
> nested algorithm); that is, within the class of nested procedures, this approach minimizes the expected total
> number of tests with respect to all possible testing orders."

[2, p.7] restates it as follows: "... the GPTA, when applied to the units u_1,...,u_n arranged in the (as-yet unknown)
optimal order, is an optimal nested procedure." [2, Comment 1(a)] says: "Conjecture 2 remains open."

*Transcription caveat.* These quotations were transcribed by AI agents from the arXiv/self-archived full texts listed
in the references. They must be re-checked against the published versions before submission.

**Operational form.** For $p$ in the range, define

$$\mathrm{OPT}(p)=\min_{\text{nested }T}\mathbb E[\#\text{tests}],\qquad \mathrm{GPTA}^*(p)=\min_{\sigma\in S_N}\mathbb E[\#\text{tests of GPTA in order }\sigma].$$

Under the literal reading, Conjecture 2 asserts $\mathrm{OPT}(p)=\mathrm{GPTA}^*(p)$.

## 2. The $N=7$ instance

Let $a=3/10$ and $b=3/8$. Both lie strictly inside the range. **[proved]** The check is by squaring:
$(7/10)^2=49/100\le 1/2$ gives $3/10\ge 1-1/\sqrt2$, and $(9/4)^2=81/16\ge 5$ gives $3/8\le(3-\sqrt5)/2$.

Units $u_0,\dots,u_3$ ("L") have $p=a$, and units $u_4,u_5,u_6$ ("H") have $p=b$.

**Proposition 1 [computationally certified].** For $p=(3/10^{\times4},3/8^{\times3})$:

1. $\mathrm{GPTA}^*(p)=33135893/5120000\approx 6.4718541$. The minimum is attained by the $288$ labelled orders with
   value patterns LHLHLLH and HLLHLLH.
2. The decision tree $T^\star$ of Section 2.1 is a legal nested procedure. It classifies all units correctly on all
   $2^7$ defect vectors and has $\mathbb E[\#\text{tests}]=33126821/5120000\approx 6.4700822$.
3. Therefore $\mathrm{OPT}(p)\le 33126821/5120000<\mathrm{GPTA}^*(p)$, and the gap is
   $\mathrm{GPTA}^*-\mathbb E_{T^\star}=567/320000=0.001771875$. Under the literal fixed-order reading, Conjecture 2
   fails for $N=7$.
4. In addition, $\mathrm{OPT}(p)=33126821/5120000$ exactly, so $T^\star$ is optimal. Four separately written dynamic
   programs agree on this value (Python bitmask, Python multiset, C with 128-bit integers, Node.js BigInt).

*How it was certified.* A definition-level checker (`verification/verify_counterexample.py`) works in two parts.

For the tree, it replays every root-to-leaf path on each of the 128 defect vectors and asserts three things:
* legality: a test is a proper subset of $D$ when $D\neq\emptyset$, and otherwise a subset of $B$;
* correct final classification;
* the exact expectation.

For GPTA, it simulates all $5040$ orders on all $128$ vectors.

Two further checks were written without reading the discovery code:
* a separate checker (`red_team/replication_2026-10-03/cert_check/`) adds a determinacy test that does not use the
  nested semantics, plus 8 + 200 negative controls;
* a blind replication in Node.js, from the written definitions only, built its own optimal tree and found the same
  three numbers.

GPTA* was recomputed by an exhaustive C simulation, by the recursion of [2, Lemma 1] over the 35 value-orders, and
again in this drafting step.

### 2.1 The certificate tree $T^\star$

$T^\star$ has 127 test nodes and 128 leaves, and every test has size 1 or 2. The number of tests along a path ranges
from 4 to 13. The depth histogram is {4:2, 5:9, 6:15, 7:23, 8:31, 9:20, 10:14, 11:11, 12:1, 13:2}. The full tree
is the machine-readable file `verification/cert_N7_A.json`, intended as a supplementary file.

Its first levels are as follows (L$_i$ has $p=a$, H$_i$ has $p=b$).

```
test {L3,H6}
  -: test {L2,H5}
       -: test {L0,L1}
            -: test {H4}            (no unit ever returned: pairs LH, LH, LL, then H alone)
            +: test {L1} ...
       +: test {L2} ...
  +: test {L3}                      (Result-2 rule: test the unit more likely to be good)
       -: (H6 defective by deduction) test {L2,H5} ...
       +: (H6 returned)            test {L2,H6}
            +: test {L2}
                 +: (H6 returned again) test {L1,H6}   <- returned H paired with a fresh L
                 ...
```

**Mechanism [observed; verified on this instance].** $T^\star$ always pairs a returned H unit with a *fresh L unit*.
On the branch where nothing has been returned, it pairs LH, LH, LL and tests the last H alone. Both best GPTA orders
also play LH, LH, LL, H on the no-return branch. After two consecutive returns, however, a fixed order is forced to
pair the returned H with the next H in the queue: for the order LHLHLLH, the queue after two returns is H, H, L, L,
H. A fixed initial order cannot make the partner depend on whether a unit was returned. The gap comes from exactly
this.

## 3. Three readings of "GPTA with respect to all possible testing orders"

Before relying on Proposition 1, a reader has to decide what object Conjecture 2 compares. We report three readings.

| reading | what GPTA* means | result at the $N=7$ instance | evidence label |
|---|---|---|---|
| (R1) **Literal**: one fixed initial order, chosen optimally; the returned unit goes to the front, as in Def. 1 of [1] and Lemma 1 of [2] | $\min_\sigma$ GPTA$(\sigma)$ | **violated**: OPT < GPTA* by 567/320000 | computationally certified |
| (R2) **Order-preserving comparator**: GPTA* compared with the best Kurtz-Sidi ordered nested procedure (ONP), not with all nested procedures | GPTA* vs ONP* | **not violated**: GPTA* = 33135893/5120000 < ONP* = 16621/2560 (difference 106107/5120000). A float screen found GPTA* > ONP* in 0 of 552 random instances, N = 3..7 | exact value at the instance (one implementation); screen observed |
| (R3) **Adaptive pairing**: pairs only, the Result-2 rule inside a positive pair, and the partner of a returned unit and the next fresh pair may depend on the history | optimum over this adaptive pairwise class | **supported**: equals OPT at the instance and in every instance computed (N <= 11) | observed (F03/F06) |

**Robustness of (R1) to where the returned unit goes [computationally certified, two implementations].** Two
alternative placements still violate: returned unit to the end of the queue (GPTA* $=33212123/5120000$), and
returned unit at position 2 or 3. Other changes also still violate: testing the less-likely-good unit, testing by
queue position, and a free choice of which unit to test. Only variants that let the insertion position or the
partner depend on the state reach OPT (variants V4, V5, V10, V12 in `red_team/redteam_minN_2026-10-03/out/variants.out`).
None of those is consistent with "units $u_{j_2},u_3,\dots,u_n$ remain to be tested".

Why we treat (R1) as the literal reading:
* every version of [1] says "fixed initial order";
* [2] says "arranged in the (as-yet unknown) optimal order";
* [2] separates the order-preserving class (Conjecture 1, proved there) from the unrestricted nested class
  (Conjecture 2).

The final word on intent belongs to the conjecture's author or another expert. If (R3) is what was meant, the
results here are a clarifying example, and the open question becomes Conjecture 3 below.

**Disclosure.** Version v1 (2018) of [1] stated that Conjecture 2 had been "empirically verified for N <= 10". The
sentence was removed in v2 and is absent from v3 and the published abstract [3, 4, 5]. Under (R1), our results
contradict it at N = 7..10. We do not know how the 2018 check was carried out. It may have used the comparator in
(R2), and the v1 Table 1 values were later corrected. Both explanations are our inference.

## 4. A two-valued family

**Theorem 2 [computer-assisted; draft, pending human check].** Let $N=7$ and $p=(a,a,a,a,b,b,b)$ with
$1-1/\sqrt2\le a<b\le(3-\sqrt5)/2$. Then

$$\mathrm{GPTA}^*(p)-\mathrm{OPT}(p)\;\ge\;\mathrm{GPTA}^*(p)-\mathbb E_{T^\star}(a,b)\;=\;a^2b(1-a)(b-a)\;>\;0 .$$

*Argument.* Applying the same tree $T^\star$ with symbolic $a,b$ gives a legal nested procedure for every $(a,b)$,
since legality does not depend on $p$. Its cost is

$$\mathbb E_{T^\star}(a,b)=-a^4b^3+6a^4b^2-11a^4b+4a^4-4a^3b^2+17a^3b-8a^3-9a^2b+6a^2+3ab+4a+2b+4 .$$

Units with equal $p$ are exchangeable, so $\mathrm{GPTA}^*$ is the minimum over the $35$ value-orders $o$ of
polynomials $G_o(a,b)$, given by the recursion of Section 1.

(i) **[computationally certified; polynomial identity, 3 implementations]** For $o\in\{\mathrm{LHLHLLH},\mathrm{HLLHLLH}\}$,
$$G_o-\mathbb E_{T^\star}=a^2b(1-a)(b-a)$$
identically.

(ii) **[computer-assisted; two independent exact methods]** For each of the other 33 orders, $G_o-\mathbb E_{T^\star}$ is
divisible by $(b-a)$. The quotient $R_o$ satisfies $R_o>a^2b(1-a)$ on the box $[0.29289,0.38197]^2$, which contains
the closed range. The bound is proved by exact rational interval arithmetic with subdivision
(`red_team/redteam_minN_2026-10-03/region_proof.py`). A second, independent exact proof expands each
$Q_o=R_o-a^2b(1-a)$ in the Bernstein basis on the single box $[29289/100000,\,38197/100000]^2$; all coefficients are
strictly positive for all 33 orders, and the exact minimum of $Q_o$ on the box is $\approx0.0557$
(`verification/f05_bernstein_2026-10-03/`). A third implementation (SymPy) confirmed divisibility on a $61\times61$
rational grid, and a red-team evaluation at 2000 exact rational points found no failure.

Hence $\mathrm{GPTA}^*=\min_oG_o=\mathbb E_{T^\star}+a^2b(1-a)(b-a)$ on the range when $a<b$, and the claim follows
from $\mathrm{OPT}\le\mathbb E_{T^\star}$. At $(a,b)=(3/10,3/8)$ the right side equals $567/320000$, which recovers
Proposition 1. $\square$

**Remarks.**
* *Is the bound sharp?* $\mathrm{OPT}=\mathbb E_{T^\star}$ was verified at all 15,753 points with $a<b$ of a
  step-0.0005 grid, so the bound is attained there **[observed]**. This is not proved between grid points, and the
  theorem does not need it.
* *What would remove the "computer-assisted" label.* Part (ii) needs either a human-readable positivity argument or a
  second independent rigorous certificate, for example a Positivstellensatz/Bernstein certificate produced with
  tooling outside this model family.

## 5. Small $N$ and larger $N$ (finite computational evidence only)

**Observation 3 [observed].** For $N\le6$, no instance satisfies $\mathrm{OPT}<\mathrm{GPTA}^*$ among
175,029,009 exact-arithmetic instances. The instances are:
* full rational grids of step $10^{-5}$ ($N=2$), $2.5\cdot10^{-4}$ ($N=3$), $5\cdot10^{-4}$ ($N=4$) and $10^{-3}$
  ($N=5$);
* at $N=6$, all multisets of $k/400$ and $k/500$ in the range, plus two- and three-valued vectors of step
  $5\cdot10^{-4}$;
* $10^6$ random rational vectors for each $N=3,\dots,6$.

This is evidence only, not a proof for all $p$ in the range. Minimality of $N=7$ is open.

**Observation 4 [observed].** At $N=7$, $\mathrm{OPT}<\mathrm{GPTA}^*$ held exactly when $p_{(4)}<p_{(5)}$ (order
statistics), in 357,539 instances with no exception. For two-valued vectors with $j$ low and $h=N-j$ high values,
$N=7,\dots,11$ on grids, a violation occurred iff $h\ge3$ and $j>h$. The smallest such $N$ is $4+3=7$.

Exact gaps at $(3/10,3/8)$ include the following:
* $2079/800000$ ($N=8$, $j=5$) and $100359/25600000$ ($N=9$, $j=5$). **[computationally certified]** C and Python
  agree exactly on OPT and GPTA*.
* $637497/128000000$ ($N=10$, $j=6$). **[computed; one implementation]**

**Conjecture 3 (proposed reformulation) [observed].** For all $p$ in the range, an optimal nested procedure can be
taken to be adaptive pairwise as in (R3).

Evidence: equality held on every instance computed, with $N\le 11$. This includes 5,205 exact grid and 1,400 exact
random instances for $N\le6$, and more than $4\times10^5$ instances in the red-team scans. It is consistent with
[2, Comment 1(a)], which says that in this range the optimal nested procedure never begins with more than two units.

## 6. Baseline reproduced

**[computationally certified, two implementations]** For Example 1 of [1] ($q=(0.62,0.62,0.65,0.68)$) we reproduced:
* all 12 GPTA values of Table 1, to the printed decimals;
* the Huffman lower bound $296698/78125=3.7977344$;
* $\mathrm{OPT}=\mathrm{GPTA}^*=2403067/625000=3.8449072$.

The homogeneous result attributed to Yao and Hwang (1990) in [1], which we did not inspect in the original, was also
reproduced for $N=2..9$.

Comment 1(e) of [1] quotes 3.8454 for the optimal orders, whereas Table 1 gives 3.8449. The value 3.8454 matches the
order-preserving (Kurtz-Sidi) column for those orders, so the text probably quotes the wrong column. This is a minor
observation, not a claim of error in the conclusions of [1].

## 7. Limitations

1. **Reading.** The counterexample holds under (R1) only. Under (R2) it is not one at our instance, and (R3) is
   supported by our data.
2. **Bibliographic confirmation pending.** We have not read the bodies of the published versions of [1] (ASMBI 2020)
   and [2] (IEEE TIT 2026), nor the full text of [6]. The publishers blocked automated access. The published wording
   of Conjecture 2 or Comment 1(a) may differ from the arXiv texts we quote. MathSciNet/zbMATH reviews were not
   checked.
3. **Correlated verification.** Every implementation was written by AI agents of one model family (Claude), some of
   them blind to the others' code. No human has yet checked the certificate or Theorem 2.
4. **Theorem 2.** Part (ii) rests on two independent exact methods (interval subdivision; Bernstein expansion), both written by agents of one model family.
5. **Observations 3-4 and Conjecture 3** are finite samples.
6. **Scope.** We work entirely inside the nested class. The fully general (non-nested) optimum was not computed.

## 8. Reproducibility statement

All results use exact rational arithmetic: Python `fractions.Fraction`, C `__int128` with a common denominator, and
Node.js `BigInt`. The headline check runs in about 3 s on one core with the Python standard library only:

```
cd verification && python3 verify_counterexample.py cert_N7_A.json      # prints VIOLATION CONFIRMED
cd verification && python3 negative_controls.py                          # 44/44 controls
cd red_team/redteam_minN_2026-10-03 && python3 region_proof.py           # Theorem 2(ii)
cd red_team/blind_node_2026-10-03 && node main.js && node tree_verify.js # blind replication
```

`verification/manifest.sha256` lists hashes of the verification files. The N <= 6 scans (`run_small_N.sh`, C code
`gscan.c`) take about 40 CPU-minutes on 2 cores.

## 9. Data and code availability

The certificate tree (JSON), all checkers and the scan outputs are in the project repository
(`publication_scout/opportunities/PS-L062_group-testing-malinovsky-conj2/`), which is currently private. *[Owner
decision: deposit a frozen archive, e.g. with a DOI, before submission; insert the identifier here.]*

## 10. Draft AI-use disclosure

*[Draft for the responsible human to edit.]* Most of this work was carried out by AI agents (Anthropic Claude
models) operating in an automated research workflow. That includes:
* the literature search;
* the exact dynamic programs and simulators;
* discovery of the counterexample;
* the red-team and blind replications;
* the computer-assisted proof of Theorem 2;
* the drafting of this note.

The agents' verifications are correlated, because they come from a single model family. *[Before submission: state
which steps a human checked by hand, who did so, and the venue's AI policy compliance; AI systems are not listed as
authors.]*

## Acknowledgements

*[To be completed by the owner.]*

## References

Only sources listed in the project's literature files are included. The bracket after each entry gives our inspection
level as of 2026-10-03. Bibliographic details are copied from `literature/SOURCES.md` and must be confirmed before
submission.

[1] Y. Malinovsky, "Conjectures on optimal nested generalized group testing algorithm", arXiv:1805.01345v3 (27 Feb
2020); Appl. Stoch. Models Bus. Ind. 36(6) (2020) 1029-1036, doi:10.1002/asmb.2555. *[arXiv v3 full text and an
identical UMBC MDSOAR copy (hdl 11603/36919) read; published version: abstract only.]*

[2] Y. Malinovsky, V. Skorniakov, "The Optimality of a Nested Generalized Pairwise Group Testing Procedure",
arXiv:2506.15797v1 (18 Jun 2025); IEEE Trans. Inf. Theory 72(2) (2026) 1142-1148, doi:10.1109/TIT.2025.3647637.
*[arXiv v1 full text and the MDSOAR copy (hdl 11603/39260, = arXiv v1 with an IEEE cover page) read; published
version: abstract only.]*

[3] Y. Malinovsky, arXiv:1805.01345v1 (3 May 2018). *[full text]*

[4] Y. Malinovsky, arXiv:1805.01345v2 (12 Sep 2018). *[full text]*

[5] Abstract of [1] as deposited with Crossref by the publisher. *[abstract only]*

[6] V. Skorniakov, "On the Optimal Nested Ordered Algorithm", Methodol. Comput. Appl. Probab. 27 (2025), article 83,
doi:10.1007/s11009-025-10211-4. *[abstract and publisher preview via a tool summary only; full text not read]*

[7] Y. Malinovsky, P. S. Albert, "Group Testing Procedures for Screening: Probabilistic Model", International
Encyclopedia of Statistical Science (2025) 1090-1095, doi:10.1007/978-3-662-69359-9_262. *[full text; no statement
on Conjecture 2]*

[8] U. Čižikovienė, "Investigations of Binomial Group Testing Models", PhD thesis, Vilnius University (2025),
doi:10.15388/vu.thesis.723. *[full text searched, passages read; calls the conjecture of [1] unresolved]*

[9] U. Čižikovienė, V. Skorniakov, "On the optimal pairwise group testing algorithm", Braz. J. Probab. Stat. 38 (2024)
253-265, arXiv:2207.10331. *[full text searched]*

[10] Y. Malinovsky, P. S. Albert, "Nested Group Testing Procedures for Screening", arXiv:2102.03652 (Wiley StatsRef
2021). *[full text searched; no statement on Conjecture 2]*

Works known to us only through their restatement in [1] and [2], whose originals we did not inspect and for which
the project holds no bibliographic details: Sobel and Groll (1959), Ungar (1960), Kurtz and Sidi (1988), and Yao
and Hwang (1990). They are cited in the text as "as cited in [1]" and must be looked up before submission.
