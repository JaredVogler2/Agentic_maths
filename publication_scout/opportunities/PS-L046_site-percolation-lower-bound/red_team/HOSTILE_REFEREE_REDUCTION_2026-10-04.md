# PS-L046 hostile referee of the full reduction

Date: 2026-10-04  
Target: `findings/F01_full-history-bound-0556788/PROOF_reduction.md` and the exact certificate semantics.  
Claim under review: `p_c^{site}(Z^2) >= 0.556788`.  
Verdict: **SURVIVES_WITH_FIXES.** I found two rigor/presentation defects in the written proof and no defect in the claimed bound. Both defects are fixed on this branch.

## What was attacked

| item | attack | verdict |
|---|---|---|
| R1 | Does the auxiliary two-layer lattice really embed as a spanning subgraph of the square matching lattice? | survives. The explicit parity bijection maps every listed edge to an S* edge. The earlier independent checker also exhaustively tested a finite window. |
| R2 | Does an infinite eta-connected S path imply an infinite open L path, despite possibly using different copies of an intermediate S vertex? | survives. If the incoming and outgoing witnesses use different copies, both copies are open and the vertical L edge joins them. |
| R3 | Is Fisher's matching-lattice inequality used in the correct direction? | survives. The proof needs only p_c(S)+p_c(S*) >= 1. If p_c(S)<q and theta_S(q)>0 implies theta_S*(p)>0, then p_c(S*)<=p and the sum is < q+p=1. |
| R4 | Is the threshold-infimum step justified merely from monotonicity? | **fix required and applied.** The text now explicitly chooses r<q with theta_S(r)>0 from p_c(S)<q, then uses monotonicity. |
| R5 | Can the adaptive exploration reveal information about an unexamined child's epsilon-state through the choice of processing order? | survives. Conditional on a fixed history, every tested eta edge has both endpoints in the examined set; selection identities and omega values add only functions of already recorded xi plus independent V-randomness. Unexamined epsilon variables retain independent prior law pi. |
| R6 | Is the tested-edge factor graph really a tree? | survives. Every newly examined vertex gets exactly one parent/tested edge, and tested edges are added only when that vertex first enters the examined set. |
| R7 | Does conditioning on omega alter the epsilon posterior beyond the tested xi values? | survives. For a fixed history, the Strassen kernel and V-regions depend on the already fixed history/xi vector; they introduce a multiplicative factor independent of the underlying epsilon assignment once those xi observations are fixed. |
| R8 | Is belief propagation exact rather than approximate? | survives. The posterior factor graph is the finite tested-edge tree, so sum-product is an identity. No loopy-BP approximation is used. |
| R9 | Are absent physical neighbors incorrectly treated as independent messages? | survives. An already examined but untested physical neighbor contributes no factor in the tested-edge posterior tree. The absent option is therefore multiplicative identity 1. |
| R10 | Does checking a virtual 3-child law cover vertices with 0–2 actual children? | survives. Actual offspring laws are marginals of the virtual law; stochastic domination is preserved under coordinate projection. |
| R11 | Does the adaptive Strassen construction actually produce a globally i.i.d. Bernoulli(q) omega-field? | **fix required and applied.** The old proof described a sibling-by-sibling martingale, which can be misleading because conditioning on the latent xi-vector need not preserve sibling independence. The revised proof exposes each K_n as one block. Conditional on the pre-step history, the *integrated* omega-vector has exactly product law pi_q^{⊗K_n}; a block martingale then gives all finite-dimensional product marginals. Never-examined sites are completed with independent zeta coins. |
| R12 | Is fairness of the processing order needed to contain the omega cluster? | survives. If exploration never dies, accepted set is already infinite. If it dies, every neighbor of every accepted vertex is examined, so an omega-open path from the root inductively stays inside the accepted set. |
| R13 | Could an accepted vertex fail to be eta-connected to the root because it was accepted by a different neighbor? | survives. Its unique parent edge is exactly the edge that assigned xi=1, so parent recursion gives an eta-path. |
| R14 | Are U-boxes valid for processed accepted descendants of arbitrary depth? | survives. Induction on finite tested-tree height is well-founded; accepted child messages use the child's opposite parent-slot U-box, rejected children are leaves, absent slots contribute identity. |
| R15 | Are D/DR cavity-box indices oriented correctly? | survives. For b_{c\v}, the target child slot at c is the opposite of the parent-slot type at v; C3/C5 use exactly this bar operation. |
| R16 | Is the ratio-coordinate representation safe when normalizing by state 11? | survives. Every relevant belief/message has strictly positive 11 component; the proof gives a direct reason for prior, accepted-edge and rejected-edge messages. |
| R17 | Is "corners suffice" valid for the message maps? | survives. Each ratio coordinate is linear-fractional with positive denominator, and its partial derivative sign is independent of the coordinate being varied. Coordinate extrema therefore occur at box corners. |
| R18 | Does corner checking suffice for the stochastic-domination inequalities in C5? | survives. After multiplying by the positive normalizer, each up-set probability difference is affine in the normalized cavity ratios; positivity on every box corner implies positivity throughout the box. |
| R19 | Are all increasing events checked? | survives. The certificate checks all nontrivial up-sets: 18 for 3 bits and 166 for 4 bits, matching Dedekind counts minus the empty/full events. |
| R20 | Could the invariant-box model omit a reachable geometric configuration? | survives as a sufficient over-approximation. C1–C4 allow more option combinations and parent boxes than geometry permits, not fewer. Enlarging the admissible belief set can only make certification harder. |
| R21 | Is the endpoint 0.556788 overstated as strict? | survives with scope discipline. The exact certificate proves p_c >= 0.556788. The note should not silently change this to p_c > 0.556788 without an explicit continuity/slack argument. |
| R22 | Does the tiny 1.6e-7 minimum slack create a numerical soundness problem? | no. The checker uses exact rational arithmetic and an independent certifier reproduced the sign. It is a robustness/presentation issue, not a rigor issue. |
| R23 | Could the novelty be only a re-expression of the 1996 finite conditioning window? | no. The new step is the invariant family of full-history cavity-belief boxes. vdBE explicitly noted that carrying more history could improve the bound but declined the extra work; this construction makes arbitrary-depth history finite and exactly checkable. |
| R24 | Is there evidence of a later rigorous Z^2 site lower bound already above 0.556? | no collision found. The 2024 Oberly–Wierman work explicitly states the lower bound had not improved since 1996 while improving the upper bound. A 2026-10-04 targeted search found no later lower-bound claim. See `literature/NOVELTY_AUDIT_2026-10-04.md`. |

## Independent reconstruction of the logical chain

At auxiliary occupation p=0.443212, set q=1-p=0.556788.

1. The exact certificate C1–C4 traps every reachable cavity/subtree posterior of the adaptive growth exploration inside a finite family of ratio boxes.
2. C5 and C6 check every increasing event of the relevant Boolean offspring cube, proving each conditional offspring vector stochastically dominates independent Bernoulli(q) children.
3. Finite Strassen couplings therefore attach, at each adaptive exploration step, a product Bernoulli(q) omega block below the xi/eta offspring block.
4. The revised blockwise argument proves the entire omega field has the law of i.i.d. Bernoulli(q) site percolation on S.
5. An infinite omega cluster forces the accepted eta cluster to be infinite; the latter lifts to an infinite open cluster in L and hence in S* at parameter p.
6. Thus theta_S(q)>0 implies theta_S*(p)>0. Fisher's inequality for the matching pair then rules out p_c(S)<q.

No step above requires a numerical approximation once the rational certificate is supplied.

## Remaining publication risks

- The proof and both implementations are still AI-mediated. A probabilist should independently read Lemmas 2.1, 4.2 and 5.4.
- Primary-source checks for Strassen/Fisher are classical but should be completed in the expert packet.
- The novelty search establishes "no collision found," not a theorem of absence. MathSciNet/zbMATH/Google-Scholar citation-chain review remains a human bibliography gate.
- For presentation, 0.55678 has much larger slack, but 0.556788 is exact and currently survives.

**Promotion recommendation:** mathematical ladder **5 -> 7** is justified internally: the full proof exists, the exact computation was independently reimplemented, and the complete written reduction has now received a hostile line-by-line review with its identified defects repaired. This is not yet `EXPERT_REVIEW_READY`.
