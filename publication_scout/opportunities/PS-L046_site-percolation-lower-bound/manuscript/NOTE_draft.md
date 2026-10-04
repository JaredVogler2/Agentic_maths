# A certified improvement to the rigorous lower bound for square-lattice site percolation

**Private draft — candidate computer-assisted theorem pending independent human expert review and specialist bibliography.**

## Abstract

Let \(p_c^{site}(\mathbb Z^2)\) denote the critical probability for independent nearest-neighbor site percolation on the square lattice. Van den Berg and Ermakov proved in 1996 that \(p_c^{site}(\mathbb Z^2)>0.556\). We give an exact computer-assisted extension of their growth-process comparison which certifies

\[
p_c^{site}(\mathbb Z^2)\ge 0.556788.
\]

The finite certificate uses exact rational arithmetic. Its main additional ingredient is to retain the entire adaptive exploration history. The tested-edge history is a tree, making the selected vertex's posterior an exact belief-propagation marginal. A finite invariant family of ratio boxes contains every reachable cavity belief at arbitrary depth, reducing the global comparison to finitely many exact containment and stochastic-domination inequalities.

## 1. The theorem

**Theorem.** For independent nearest-neighbor site percolation on \(\mathbb Z^2\),

\[
p_c^{site}(\mathbb Z^2)\ge \frac{139197}{250000}=0.556788.
\]

Equivalently, at the auxiliary-lattice parameter
\(p=110803/250000=0.443212\), the comparison process described below dominates independent Bernoulli-\(q\) offspring with \(q=1-p\).

The statement is deliberately non-strict. The stored exact certificate proves the displayed rational endpoint. We do not infer a stronger decimal without a separately recorded continuity/slack calculation.

## 2. Relation to van den Berg–Ermakov

The published 1996 proof uses:
- the Menshikov–Pelikh auxiliary two-layer lattice \(L\), embedded in the matching lattice \(S^*\);
- a growth exploration whose local offspring variables are dependent through the hidden state of the processed vertex;
- stochastic domination and a global coupling;
- a finite local conditioning window.

The present argument keeps the same global architecture. The new finite reduction replaces the fixed local conditioning window by the **entire tested-edge history**.

For any finite exploration history:
1. every first examination creates one tested parent edge, so the tested-edge graph is a tree;
2. conditioned on the history, unexamined site states remain fresh independent priors;
3. the posterior of the next processed site's hidden state is therefore an exact tree sum-product marginal;
4. all possible arbitrary-depth cavity marginals are enclosed by a finite post-fixed family of rational ratio boxes.

This converts the unbounded history problem into an exact finite certificate.

## 3. Finite certificate

The certificate file is

\`findings/F01_full-history-bound-0556788/certified_boxes_0556788.json\`.

The stand-alone checker

\`verification/check_boxes_exact.py\`

verifies in exact rational arithmetic:
- 218 box-containment conditions closing the invariant family;
- 599 stochastic-domination inequalities, including every nontrivial increasing event of the three-child Boolean cube and every nontrivial increasing event of the four-child root cube;
- the root domination condition.

The minimum non-root slack at the headline endpoint is approximately \(1.62\times10^{-7}\), but its sign is established exactly, not by floating-point rounding. A separately written red-team implementation reproduces certification at 0.556788 and fails at 0.556789.

## 4. Global reduction

Let \(\xi\) denote acceptance in the auxiliary \(\eta\)-growth process. At each step, conditional on the pre-step history, the exact offspring law \(\mu_h\) stochastically dominates product Bernoulli(\(q\)).

Finite Strassen coupling gives a coupled vector \(\omega_{K_n}\le \xi_{K_n}\) whose **integrated conditional law is product Bernoulli(\(q\))**. The proof treats every child set \(K_n\) as a block; this avoids incorrectly conditioning sibling independence on the latent \(\xi\)-vector. A blockwise martingale argument shows that the full \(\omega\)-field is i.i.d. Bernoulli(\(q\)) on the square lattice.

If the \(\omega\)-cluster of the origin is infinite, the accepted \(\eta\)-cluster is infinite. An infinite \(\eta\)-path lifts to an infinite open path in \(L\), and the explicit embedding \(L\hookrightarrow S^*\) gives percolation of the matching lattice at parameter \(p\). Thus

\[
\theta_S(q)>0\Longrightarrow \theta_{S^*}(p)>0.
\]

Fisher's matching-lattice inequality \(p_c(S)+p_c(S^*)\ge1\), together with \(p+q=1\), yields \(p_c(S)\ge q\).

A complete proof, including the adaptive filtration and invariant-box induction, is in
\`findings/F01_full-history-bound-0556788/PROOF_reduction.md\`.

## 5. Verification status

Evidence currently present:
- exact stand-alone certificate checker;
- independent red-team exact certifier written without the discovery checker;
- explicit finite-window test of \(L\hookrightarrow S^*\);
- large-history and adversarial-history consistency tests;
- hostile line-by-line referee of the complete reduction on 2026-10-04.

The hostile referee found two write-up defects and no counterexample:
1. the threshold-infimum step needed an explicit \(r<q\) witness rather than saying monotonicity alone;
2. the product-law proof needed blockwise rather than latent-\(\xi\)-conditioned sibling revelation.

Both are repaired in the current proof.

## 6. Novelty and scope

A 2024 bounds paper by Oberly and Wierman describes the 0.556 van den Berg–Ermakov lower bound as unchanged since 1996 while improving the upper bound. A targeted 2026-10-04 search found no later rigorous lower bound above 0.556. The separate novelty memo records the search and remaining gaps.

The appropriate claim before specialist bibliography is therefore:

> This candidate computer-assisted theorem apparently improves the published rigorous lower bound for square-lattice site percolation from 0.556 to at least 0.556788; no later rigorous lower-bound improvement was found in our search.

We do **not** claim:
- an exact value of \(p_c\);
- a new general stochastic-domination theorem;
- that belief propagation itself is novel;
- that the value 0.556788 is the optimal result of every possible extension of the growth-process method.

## 7. Remaining gate

Before external circulation:
1. independent probabilist review of the adaptive-history lemma, blockwise global coupling, and cavity-box induction;
2. primary-source / citation-chain review (Menshikov–Pelikh, Fisher/Strassen, full van den Berg–Ermakov forward citations, Yu–Wierman growth-process work);
3. authorship and AI-disclosure decision;
4. clean reproducibility CI when GitHub Actions is functioning.

No public disclosure is authorized by this draft.
