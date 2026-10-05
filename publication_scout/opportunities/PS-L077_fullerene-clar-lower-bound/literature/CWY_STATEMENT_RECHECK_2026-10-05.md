# PS-L077 Carr–Wang–Ye statement recheck — 2026-10-05

Purpose: reduce the remaining K1 statement-fidelity risk while preserving the distinction between the unread original body and later exact quotations.

## Original 2014 paper

Carr, Wang and Ye, *Packing resonant hexagons in fullerenes*, Discrete Optimization 13 (2014) 49–54, DOI 10.1016/j.disopt.2014.05.002.

The publisher abstract confirms the same fullerene/resonant-set/Clar-number definitions used by this project. It also states:
- exact Clar number ((n-20)/10) for fullerenes with a non-trivial cyclic 5-edge-cut;
- the universal proved lower bound ((n-380)/61);
- additional leapfrog/forcing results.

The original article body remains inaccessible to this automated environment, so the exact original wording/numbering of the conjecture is still not directly inspected.

## Exact later peer-reviewed quotation

Graver and Hartung, *The Clar numbers of capped nanotubes*, MATCH Commun. Math. Comput. Chem. 87 (2022), p. 641, explicitly attribute the following conjecture to Carr–Wang–Ye:

> Let G be a fullerene graph with v vertices. Then C(G) >= (v-20)/10 and equality holds if and only if G contains a non-trivial cyclic 5-edge-cut.

Later 2025 work by Graver–Hartung again calls ((v-20)/10) the conjectured sharp lower bound, and Slobodin's 2025 dissertation states that Carr–Wang–Ye conjectured the inequality for all fullerenes.

No checked later source supplies a vertex-range restriction or floor convention. The C80 Ih counterexample has C=4 while ((80-20)/10=6), so it defeats floor/ceiling variants as well.

## Prior printed contradictory data

The numerical counterexample phenomenon predates this project:
- Alrowaili's 2017 dissertation prints minimum Clar(C44)=2, already below 2.4.
- Fowler et al. 2026 print the relevant minimum Clar values through n<=84.

Neither checked source connects those minima to a refutation of the Carr–Wang–Ye conjecture. Later papers continued to state/treat the conjecture as open.

## Current novelty classification

The defensible publication contribution is therefore:

**literature identification + certified correction**, not discovery of the numerical minima themselves.

The repository contributes:
1. an explicit identification of eight fullerene isomers violating the quoted conjecture;
2. independent exact recomputation/certificates for those Clar numbers;
3. a documented explanation that the contradiction was already latent in published tables;
4. optional finite follow-up data on where the inequality resumes.

## Remaining strict K1 gate

Before submission, a human should open the original 2014 article body and confirm there is no qualifier omitted by the later quotations. Given the agreement of multiple later sources and the C80 Ih case, residual statement-fidelity risk is low but not zero.

Do not describe the result as a newly discovered Clar minimum. Describe it as a proposed correction to an apparently still-open conjectural interpretation, pending direct original-text confirmation.
