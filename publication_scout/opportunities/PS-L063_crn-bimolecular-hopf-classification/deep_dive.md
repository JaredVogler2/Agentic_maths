# PS-L063 deep dive — 2026-10-04

## Decision
**GO, narrowed.** First attack the explicitly unresolved residue in Banaji–Boros (2023), Remark 4.8: 19 dynamically inequivalent bimolecular (3,4,3) networks for which nondegenerate Hopf is ruled out but purely imaginary eigenvalues and degenerate periodic orbits can occur (15 nondegenerate networks, four degenerate). The paper states these will be examined in future work.

## Current novelty gate
Sources checked 2026-10-04: Banaji & Boros, Nonlinearity 36 (2023), Remark 4.8 and concluding inheritance counts; Banaji, Boros & Hofbauer, Journal of Nonlinear Science 35:72 (2025); Banaji, Boros & Hofbauer, Nonlinear Dynamics 112 (2024); Golnik et al., BiRNe preprint (2025); authors' public reaction_networks repository.

Bounded searches did not locate a later paper explicitly closing/classifying the 19-network Remark 4.8 residue. This is an openness signal, not a specialist-level exhaustive bibliography proof. The 2025 inheritance results reduce the novelty of merely enumerating inherited Hopf-positive larger networks, so the 19-network residue is the sharper target.

## Baseline reproduction
The authors publish Hopf_86_plus_1.csv: 87 rows, each 24 integers interpreted as four reactions with 3-component source and target complexes. Independent exact audit: 87 rows; 0 molecularity violations; 0 trivial reactions; 0 rank-deficient stoichiometric matrices.

## Falsifiable next milestone
Recover the exact 19 Remark-4.8 representatives from the published generation/classification pipeline (not by guessing), commit them as a canonical provenance-tracked dataset, and independently verify for every representative: (1) bimolecularity/rank 3; (2) positive-equilibrium parameterization with a nonzero imaginary pair; (3) the paper's obstruction to nondegenerate Hopf; (4) the 15/4 nondegenerate/degenerate split.

**Done criterion:** 19/19 identities recovered and two independent checkers agree on items 1–4. If public artifacts cannot reconstruct the 19, PARK pending source data rather than launching an uncontrolled larger enumeration.

## Publication path
If the milestone succeeds, classify the 19 residue by center/vertical-Hopf/degenerate-periodic-orbit mechanism and determine whether each admits isolated periodic orbits under mass action. A complete classification, or theorem covering a substantial subclass, directly resolves a source-stated deferred class.

No invention claim. No external contact.
