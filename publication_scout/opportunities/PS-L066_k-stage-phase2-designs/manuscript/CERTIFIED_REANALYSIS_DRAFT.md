# Exact certification and reanalysis of K-stage single-arm Phase II futility designs

**Private working draft — computational biostatistics; no clinical recommendation.**

## Abstract

A recent particle-swarm-optimization approach extends Simon-type single-arm Phase II designs to four and five stages, where exhaustive enumeration was described as computationally prohibitive. We develop an exact certificate-producing search for the same K-stage futility-design problem and independently verify the resulting candidates with exact arithmetic. At the published benchmark points we certify 108 of 112 four-/five-stage optimization problems, including all 96 four-stage cases and 12 of 16 five-stage cases. Thirty-five PSO benchmark designs are strictly dominated in the stated unconstrained design class. A particularly simple consistency check shows that five of eight published five-stage minimax designs are beaten by the paper's own four-stage minimax designs after insertion of a vacuous look, a form of degeneracy explicitly allowed by the source formulation. A separately written second search reproduces all 35 corrected rows and every tested optimum exactly. These results provide certified benchmark solutions and demonstrate that exact search remains practical for a substantial K=4/5 test suite.

## 1. Scope and design class

We study the same binary-response, single-arm, futility-only multistage class used in Chen et al. (2026).

For fixed (K), a design specifies cumulative sample sizes and stopping boundaries. It controls Type-I error at (p_0) and power at (p_1).

The optimal criterion minimizes expected sample size under (H_0). The minimax criterion first minimizes terminal sample size and then expected sample size among ties.

The source main text explicitly formulates these criteria over all possible K-stage designs. Minimum stage sizes and strict incremental-boundary constraints are optional/user-set restrictions rather than intrinsic to the unconstrained problem. Degenerate designs with vacuous looks are explicitly discussed as legitimate solutions.

## 2. Exact search

The primary solver is a branch-and-bound enumeration using conservative lower bounds to prune prefixes while preserving every candidate that could beat the incumbent.

Every reported optimum is then evaluated in exact rational arithmetic. Floating point may guide search but does not decide feasibility, objective ordering, or equality.

The verification suite includes:
- two exact operating-characteristic evaluators;
- unpruned exhaustive cross-checks on small instances;
- literature baselines for K=2/3;
- mutation/negative controls;
- exact re-evaluation of every published and replacement design.

A second independently written branch-and-bound implementation uses different bookkeeping and additional lower bounds and does not use the primary solver code.

## 3. Independent replication

The second search was run on 52 benchmark points:
- all 35 rows where the primary search found a strict improvement over the published PSO design;
- eight rows where the published design was certified optimal;
- every primary-search row previously left outside the pruning-tolerance audit;
- K=2/3 literature controls.

It agreed **52/52** with the primary solver on terminal N, exact expected sample size, and the complete optimal tie set.

Thus every one of the 35 correction rows has been independently re-derived by a second exact-search implementation.

## 4. Main benchmark result

The current certified batch closes 108 of 112 published K=4/5 benchmark problems:
- K=4: 96/96;
- K=5: 12/16.

At 73 of those points, the published PSO design is one of the certified optima. At 35 points it is strictly improvable.

The largest expected-sample-size improvement in the current correction table is about 7.42 patients. At K=5, (p_0=0.8), the published minimax design uses terminal N=31 whereas a feasible and certified minimax design exists with N=30.

The complete replacement table belongs in the reproducibility supplement rather than in the narrative proof.

## 5. Search-free internal consistency result

At five of the eight K=5 minimax parameter settings in Supplementary Table S2, the published five-stage design is dominated by the same article's published four-stage minimax solution at the identical ((p_0,p_1,alpha,eta)), after adding a vacuous look.

This check does not depend on the branch-and-bound search.

The source main text explicitly allows degenerate solutions in the unconstrained problem and discusses equal adjacent critical values as a reduction to fewer effective stages. Therefore the embedded design is admissible under the paper's stated unconstrained formulation.

## 6. Interpretation of the correction

The source paper does not provide exhaustive K=4/5 certificates. Its performance section characterizes the reported K=4/5 optima/minimax designs as the best configurations identified in extensive PSO experiments and reports stochastic success rates.

Accordingly, the scientifically accurate conclusion is:

- not that an exhaustive proof in the source paper was mathematically wrong;
- but that the published PSO benchmark tables are not globally optimal at 35 rows in the stated design class, and exact search can certify better solutions.

This is both a benchmark correction and a methods result about tractability of exact K-stage search.

## 7. Remaining work

Four K=5 benchmark problems remain uncertified by the primary batch and should be reported transparently as open computational rows unless completed before submission.

Class-U and additional parameter grids are optional extensions.

Before submission:
1. specialist biostatistical review of the design-class interpretation;
2. independent reproduction on a clean environment;
3. current literature/erratum search;
4. decide whether the paper is best positioned as a research note, reproducibility/correction article, or computational-method paper.

## 8. Provenance

The work was produced in an AI-assisted research workflow directed by Jared Vogler. AI systems contributed search design, software, validation, adversarial review and drafting. No patient-level data are used. Final authorship and AI disclosure must follow actual contributions and venue policy.
