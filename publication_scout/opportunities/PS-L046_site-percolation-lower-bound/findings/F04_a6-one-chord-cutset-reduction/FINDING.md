# F04 — A6 exact multi-parent feasibility reduction

Date: 2026-10-05
Opportunity: PS-L046
Status: PROOF_DRAFT / method reduction, not a new percolation bound

## Question

F01 is exact because the tested-edge observation graph is a tree: each newly examined vertex receives one parent edge. A6 proposes retaining more local information ("multi-parent / adaptive exploration"). Does the exact belief-propagation reduction survive, and what is the smallest exact extension worth implementing?

## Result

A naive multi-parent extension does **not** preserve the tree factorisation used by F01. Every extra tested edge joining two vertices already connected in the tested-edge tree adds a pairwise factor and creates a cycle. Ordinary tree BP is then no longer an exact posterior algorithm.

However, the first nontrivial extension is still exactly tractable.

### Proposition (one-chord exact reduction)

Let the current F01 tested-edge graph be a finite tree T on examined vertices, with the same four-state variables epsilon(v), unary priors, and 0/1 edge-observation factors as in F01. Add one additional observed edge e={a,b} whose endpoints are already in T. The resulting factor graph is unicyclic. For any queried vertex v, its exact posterior can be computed as a mixture of at most four ordinary tree-BP calculations.

### Proof

T contains a unique a-b path. Adding e creates exactly one cycle. Condition on epsilon(a)=s, where s ranges over the four states {00,10,01,11}. Once epsilon(a) is fixed, the extra factor on e becomes a unary factor on epsilon(b). Remove e from the pairwise graph and retain that induced unary factor. The remaining pairwise graph is exactly T, so the conditional partition function and every conditional marginal are given exactly by the sum-product recursion already proved in F01 Lemma 3.1. Summing the four conditional numerators and normalisers over s gives the unconditional marginal. Zero-mass states simply contribute zero. QED.

The same argument works by conditioning on b instead of a.

### Corollary (bounded feedback set)

If k added observations can all be made acyclic by conditioning a set S of r vertices, then exact inference is a mixture of at most 4^r tree-BP calculations. Thus the relevant A6 complexity parameter is not "number of parents" itself but a small cycle-cutset / separator size.

## Why this matters

This gives a safe executable A6 route without replacing exact certification by loopy-BP heuristics:

1. Preserve the F01 exploration and certificate semantics.
2. Admit only additional observed edges whose active observation graph has cycle-cutset size <= 1 for the first pilot.
3. For each candidate history class, condition one four-state separator vertex, run the existing exact tree recursion four times, and recombine exactly.
4. Build interval/rational invariant sets for the resulting separator-conditioned messages.
5. Ask the same finite stochastic-domination inequalities as F01 at q=0.5575 first (the preregistered K3 target), with q=0.556788 as a required positive-control regression.

A failure at cutset size 1 is informative but does not prove larger A6 variants fail. A success would need a new independent checker before any bound promotion.

## Adversarial checks

- The proposition does **not** assert that loopy BP is exact. It explicitly avoids that error by conditioning a cycle cutset.
- Conditioning changes the local unary weights but not the edge-factor semantics; therefore F01's tree sum-product proof applies verbatim to each conditional branch.
- Four branches are sufficient because epsilon(a) has exactly four states.
- The reduction is about inference exactness only. It does not establish invariant boxes, stochastic domination, or any improved p_c bound.
- F01 itself is unchanged: it uses no chord and remains the r=0 case.

## Literature/priority note

A fresh bounded search on 2026-10-05 again found van den Berg-Ermakov's 0.556 lower bound as the historical rigorous lower-bound source and modern Wierman/Yu growth-process work using stochastic ordering, but no accessible source in that search supplied this exact A6 certificate or a stronger rigorous square-site lower bound. This is only a search note, not a priority claim.

## Next falsifiable step

Implement the **one-chord, cutset-size-1 pilot** in exact rational arithmetic. Pre-register q=0.5575 as the target and q=0.556788 as the regression control. The pilot passes only if (i) all reachable separator-conditioned message sets are enclosed by a finite invariant family, (ii) all resulting domination inequalities certify exactly, and (iii) an independent implementation agrees. Otherwise count one A6 work block toward K3 and record the obstruction.
