# F01 — Current lead statement collides with benchmark definitions

Label: PRIOR_ART_COLLISION
Date: 2026-10-05
Run: research/run-2026-10-05-0018-psl067

## Claim tested

The lead proposed settling “the residual 19 Eterna100 targets under ViennaRNA 2,” based on a reported set of 19 heuristic failures and a separate result proving 18 Eterna100 structures undesignable.

## Evidence

- Koodli et al. (bioRxiv v2, DOI 10.1101/2021.08.26.457839) distinguishes the original Eterna100-V1 benchmark from 19 modified Eterna100-V2 puzzles designed for ViennaRNA 2.
- The public benchmark README fixes V1 as ViennaRNA 1.8.5 / Turner 1999 / dangles=1 and V2 as ViennaRNA 2.1.9 or 2.6.4 / Turner 2004 / dangles=2.
- Zhou et al. (arXiv:2402.17206) report formal undesignability results for 18 Eterna100 puzzles and 24 minimal motifs; this is not the same object as the 19 V2 redesigns.
- 2026 primary preprints report strong Eterna100 results for FastDesign and Montparnasse and probabilistic bounds for Eterna100/ArchiveII.

## Result

The current lead does not define one open finite problem. It conflates benchmark versions and criteria. Compute was correctly stopped at the novelty/statement-fidelity gate.

## Reopen condition

A future run may reopen only after creating a source-backed target table with exact IDs, structures, engine/version, energy parameters, dangles, temperature, and criterion. The first check must be a contradiction audit against the public V2 benchmark files, not a blind design search.

## Caveat

This is a kill of the current lead formulation, not a claim that all RNA designability questions are solved.
