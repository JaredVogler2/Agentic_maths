# Forecast robustness, learning and minimax control

These notes accompany [Theorems A and B](ROBUST.md), [Theorem C](LEARNING.md) and [Theorems D and E](MINIMAX.md). The closest results found in a selective search are listed below. This is a priority screen through January 1, 2027. It cannot exclude competing working papers, later revisions or equivalent results under different terminology.

## Direct precedents

**Distributional stability and learning.** [Shilin Yuan, *Sample Complexity of Optimal Policy Learning for Inventory Systems*, September 2026](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7475899) is directly relevant. Theorem 1 gives Wasserstein transfer for an optimal policy with a prescribed average-cost selection. Section 4.3, Proposition 3 and Theorem 6 apply it to precisely the positive deterministic lead and lost-sales timing used here. That application imposes a post-order position capacity $S$, demand in $[0,B]$ and a known positive lower bound $\underline\mu$ on mean demand. In our notation the common coefficient on continuation variation in equation (39) is
$$
 p+h\left(2L+1+\frac{S+B}{\underline\mu}\right).
$$
Equations (41)–(42) give the high-probability bound for a mean-corrected empirical estimator. Appendix EC.3.2 controls the time needed to clear a stock discrepancy while withholding future nonnegative orders. Yuan also treats finite horizons, discounted costs and initial states beyond the empty start.

We therefore claim no novelty for a Wasserstein policy-transfer argument, a DKW guarantee, training against the unrestricted benchmark or the order of sample size in Theorem C. The proposed distinctions are the exact directional coefficients for value and deployment, the integrated distribution-function range in the regret estimate, and a signed auxiliary comparison that removes the dependence on a positive mean floor and allows unbounded finite-mean demand for the average-cost result. The grid interpolation specifies how to use a finite table at real-valued states. Our stationary policy is certified from empty. The finite-horizon comparison carries an explicit boundary term, and the signed nine-period example explains why a direct replacement of the physical finite-horizon problem would be unsafe.

Related general results include [Zhou, Song and Yüksel, Theorems 2.7 and 2.9](https://arxiv.org/abs/2410.14116v6) on Wasserstein regular Markov decision processes. Their vanishing-discount approach uses uniform value regularity and compactness conditions. [Qin, Simchi-Levi and Zhu](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4652347) study offline multistage control including censored observations. The lost-sales recursion in their Section 2 uses current replenishment. [Agrawal and Jia](https://arxiv.org/abs/1905.04337) and [Amiri, Sinclair and Udenio](https://arxiv.org/abs/2602.05799v2) study online settings with base-stock benchmarks. Their data and comparison policies differ from the offline experiment in Theorem C.

**Structure and inventory position.** [Morton](https://doi.org/10.1137/1011090) and [Zipkin](https://doi.org/10.1287/opre.1070.0482) are structural precedents. Zipkin already establishes the effect of greater demand variability on optimal cost. The [November 2026 paper of Ou, Bi and Li](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7711960) is especially close. Its Theorems 1–3 give a directed distance condition, structural results for discounted policies and an average-optimal nested capped base-stock representation for integer demand and orders. Its Lemma 4 also bounds ordering by comparing the saving of holding with a possible lost sale. In suffix coordinates the distance used in (A10) is the same one. The order in (M2) is a single layer of the form in their Definition 2. Their Section 3.3 exhibits an integer-order instance at lead three on $\{0,1,4\}$ where policies based on a single fixed projection cannot replicate the optimal orders. Our proposed distinction in (M4)–(M6) is a quantitative, real-order, average-cost separation that permits misspecification and exogenous parameter changes. We do not claim the distance condition, order form, basic stock bound or qualitative possibility of projection suboptimality.

[Janakiraman and Seshadri](https://doi.org/10.1111/poms.12636) find zero value of costless returns to the slower supplier in a dual-sourcing backorder model. Our signed orders are an algebraic device with a specific penalty even at negative stock. They are not physical returns. [Chen, Dawande and Janakiraman](https://doi.org/10.1111/poms.12104) study integrality in several stochastic inventory models. Integrality and dependent rounding are established ideas. Here one common offset preserves cumulative sales and receipts on every integer-demand path. The algorithm also needs the least-action selection and a change of offset after a real sale to preserve reachability of certified grid states.

**Projection policies.** [Van Jaarsveld and Arts](https://arxiv.org/abs/2101.07519v4) give the projection rule, feasibility and target-convexity results. Their Lemma 9 and Theorem 5 are central to interpreting the [state supplement](POSITION.md). [Yuan, Guan and Jiang](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7442398) compare a projection and a matched constant-order rule at the same demand law, using a squared transportation distance in Lemma 6. In Theorem A the perturbation changes the demand law. The shifted-target comparison concerns reoptimization after this change. We use the [one-dimensional Wasserstein identity](https://doi.org/10.1137/1118101) and [Massart's DKW inequality](https://doi.org/10.1214/aop/1176990746).

## High penalties and the full-service criterion

[Huh et al.](https://doi.org/10.1287/mnsc.1080.0945) establish large-penalty asymptotic optimality of order-up-to policies under stated conditions. [Dai, December 2026](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7829962), Proposition 3, gives a finite-mean high-penalty limit. Dai's selected-interval lower bound in Section 3.1 is directly relevant to the sufficiency side of (A12). In fact its unrestricted average-cost bound can recover the same inequality.

To see the connection, take disjoint $N$-date windows containing only maximum demands. Within each long block scan backwards, selecting the first such window and continuing immediately before it. The waiting time to a run of $N$ maxima has expectation $R=\sum_{j=1}^N r^{-j}$ for $r>0$, by first-step recursion on the current run length. On disjoint continuation blocks the successive waiting times are independent copies. Thus the mean number selected per date tends to $1/R$. Averaging over block shifts gives admissible weights in Dai's equations (4)–(5), since the decision to select a window uses only that window and later demands. With mean holding $z$ and mean lost units $\ell$, the resulting inequality is
$$
 [N(m-\mu+\ell)-z]^+/R\le\ell.
$$
This is the time-average form of (A14). The proof in Theorem B instead conditions on a single window and yields explicit initial and discounted terms. The perturbation of the base-stock position gives the converse, including the no-atom case. The proposed use of this threshold in the sharpness proof concerns both optimized benchmarks and selected deployed policies. No priority claim is made for the waiting-time identity or the unrestricted average lower bound.

## Ambiguity sets

[Li, Liang, Tao, Teo and Fu](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5368371) study lost sales with positive lead, independent demand, known mean and variance and their price restriction (3.1). Their Propositions 1–2 describe a specific worst two-point law and a base-stock policy with the same equilibrium behavior as a PIL rule. Our assumptions differ in the information given to nature. Even with a two-point extremal law, the fixed conditional mean, bounded support and possible Wasserstein constraint in Theorem D need not yield such equivalence. The contrast in Theorem E does not contradict their propositions.

[Xin and Goldberg](https://arxiv.org/abs/1511.09437v2) consider distributionally robust inventory when demand itself is a martingale. A common conditional mean in Theorem D places a different restriction on dependence. See also [their time-consistency study](https://arxiv.org/abs/1304.3074) for the distinction between static and sequential uncertainty. [Carlsson and Wang](https://doi.org/10.1007/s40305-018-00238-5) study maximum spread under Wasserstein constraints. Formula (M1) uses the standard integrated-quantile characterization of convex order. We give a proof because the simultaneous fixed mean, support and radius matter. We have not established priority for the extremal-law construction itself. The proposed use is its combination with a positive-lead lost-sales policy valid under all allowed conditional processes.

## Reproduction

Only the Python standard library is required, with Python 3.10 or later and assertions enabled.

~~~sh
python3 scripts/robust.py
python3 scripts/learning.py
python3 scripts/minimax.py
~~~

Compare with [robust.json](evidence/robust.json), [learning.json](evidence/learning.json) and [minimax.json](evidence/minimax.json). The analytical distributions are constructed. No commercial records or third-party article files are inputs to the checks. The scripts test finite identities and examples. They do not independently certify all functional limits in the proofs.

