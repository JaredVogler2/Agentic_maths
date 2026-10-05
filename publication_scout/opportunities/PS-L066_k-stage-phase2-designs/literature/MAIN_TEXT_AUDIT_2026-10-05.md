# PS-L066 JCGS main-text audit — 2026-10-05

Source: Chen, Fang, Chen, Zhou, Lee and Wong, *Swarm-Based Search Procedure for Finding Optimal Multi-Stage Designs for Phase II Clinical Trials*, Journal of Computational and Graphical Statistics 35(3):1291–1304 (2026), DOI 10.1080/10618600.2025.2612633.

The full article became readable through the publisher/search index on 2026-10-05. This closes the largest source-fidelity gap recorded in STATUS.

## Design class

The paper defines optimal and minimax K-stage designs under the Type-I/II error constraints and states that the optimization is over **all possible K-stage designs** in its design representation.

The discussion of exhaustive search says candidate sample-size/cutoff combinations are enumerated subject to stage-size and boundary constraints. Minimum stage sizes are configurable constraints rather than part of the mathematical definition of optimality.

The ratio reparameterization likewise treats minimum stage sizes (m_k) and incremental-boundary restrictions (q_k) as optional/user-specified constraints.

Crucially, the paper states that the default (q_k) setup is zero and separately describes a positive-increment choice for users who specifically want a non-degenerate design.

## Degenerate stages are explicitly allowed

Section 4.2 expressly discusses four- and five-stage designs that degenerate to fewer stages because adjacent cumulative critical values are equal. The paper treats these as legitimate unconstrained optimal/minimax solutions and only imposes strict critical-value increments as an optional practical variant.

This directly supports PS-L066 F04's use of an embedded four-stage design with one vacuous fifth look. The embedding is in the same unconstrained design class discussed by the paper.

## Meaning of “optimal” in the four-/five-stage numerical results

The paper uses global optimal/minimax terminology in the problem formulation, but its performance section later states that for four- and five-stage designs it **defines the reported optimal/minimax designs by the overall best configurations identified in extensive numerical experiments**.

It also reports non-unit success rates for recovering the best found designs and recommends repeated random PSO runs.

Therefore PS-L066 should distinguish two statements:

1. **Exact mathematical result:** the repository certifies optima/minimax solutions in the stated class for the completed benchmark points.
2. **Published-table reanalysis:** 35 reported PSO designs are strictly dominated by exact feasible alternatives; this corrects/improves the numerical benchmark table, but should not imply that the authors claimed to possess exhaustive certificates for K=4/5.

## Consequence for prior kill criterion K2

The main text does **not** reveal a hidden design-class restriction that explains the five F04 internal-dominance cases.

For F03, the global design problem is stated over all possible K-stage designs; algorithmic search-window parameters do not redefine the mathematical class. Two improving optimal rows use a larger terminal N than the published design, so a paper should explicitly distinguish “better in the stated global design problem” from “inside every finite PSO search window used for a particular run.”

The five F04 cases are especially robust because they use designs already printed by the same article at the same parameter settings, embedded through a degeneracy that the main text explicitly allows.

## Main-text novelty/context statements

The paper says:
- traditional exhaustive search becomes impractical at four or more stages;
- no systematically efficient method existed for generating multistage designs as of writing;
- PSO is proposed as a practical heuristic;
- for K=4/5 the reported best designs come from repeated numerical experiments, not an exhaustive proof.

This makes a certified exact-search / benchmark-correction paper methodologically distinct rather than a duplicate.

## Updated source verdict

**K2 is not triggered.** No hidden main-text restriction was found that rescues the F04 inconsistencies or invalidates the class-C interpretation used by the exact search.

The appropriate wording is not “the authors falsely proved these designs optimal.” The appropriate wording is:

> The reported PSO benchmark designs are not globally optimal/minimax in the stated unconstrained K-stage design class at 35 benchmark rows; exact search supplies certified replacements.

This source audit supports advancement once the independent-search gate is also satisfied.
