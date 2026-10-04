# Exact initial terms improve the rigorous upper bound on Klarner's constant

## Abstract
Using exact initial occurrence counts in the 17-type convolution system of Bui, we obtain a machine-checkable certificate for the conditional bound lambda <= 4.4922 for Klarner's polyomino growth constant, improving the 4.5238 bound reported in Bui's 2026 preprint. The recurrence certificate is exact rational arithmetic. The result currently remains conditional on the correctness and applicability of Bui's hand-proved Lemma 'full'; that dependency must be independently audited before submission.

## 1. Contribution
Bui's recurrence framework is a dominating system. Instead of initializing the dominating sequences from the first term, we inject exact type-occurrence counts through N=20. The resulting finite inequalities certify lambda <= 4.4922.

This is a methodological refinement of Bui's framework, not a new independent proof architecture.

## 2. Evidence
- Bui's earlier bounds, including 4.5238, are reproduced.
- Fixed-polyomino counts agree with A001168 through the checked range.
- The N=18 certificate gives lambda <= 4.4980.
- The N=20 certificate gives lambda <= 4.4922.
- The certificate uses exact rational arithmetic.
- A hostile red team re-derived the N=18 argument and independently reproduced all type counts through n=18.
- Eleven negative controls behaved as expected.
- Bui's Lemma 'full' was computationally checked on all tested finite instances through n=20, but finite checking is not a proof of the lemma.

## 3. Dependency boundary
The paper must state explicitly:
**The numerical certificate is rigorous conditional on Bui's Lemma 'full'.**
Until that lemma is independently proved or line-by-line audited, the result should not be presented as an unconditional new upper bound.

The recurrence-to-growth implication and exact certificate can be reviewed separately from the lemma.

## 4. Publication strategy
The shortest route is:
1. independent proof audit of Lemma 'full';
2. independent second enumeration for n=19,20;
3. freeze a one-command exact verifier and manifest;
4. refresh novelty against any Bui revision;
5. submit a short note emphasizing exact-initial-term strengthening of convolution bounds.

Counts beyond N=20 may improve the constant, but are not required to establish publishability if 4.4922 survives the dependency audit.

## 5. Claim discipline
Do not describe 4.4922 as the current rigorous record until the hand-proof dependency and current-prior-art gates close. If Lemma 'full' fails, F04/F06 fail with it.
