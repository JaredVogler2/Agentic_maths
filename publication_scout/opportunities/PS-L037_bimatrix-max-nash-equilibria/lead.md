# PS-L037 lead record

Source: `publication_scout/raw_leads.json`, lead_id PS-L037 (scout S4-01, tier B, file scout_tierB_adjacent.jsonl).
Question (verbatim): "What is the maximum number of Nash equilibria of a nondegenerate m x n bimatrix game for the
smallest open sizes (4 x 6, 5 x 6, 6 x 6, 4 x n)? The square case is settled for n <= 5 (Quint-Shubik bound 2^n - 1
holds; 5x5 settled 2024/25) and 4x5 is settled (17) in Sept 2026; 6x6 is known to exceed 2^6-1 (von Stengel's 1999
construction) but its exact maximum is open."
Scout promise 2; confidence open: high; competition: high (Ickstadt–Theobald–von Stengel).
Lead's open item resolved by reading: the "76 equilibria in a 6 x 6 game" of S1 includes the artificial equilibrium
(S1's convention, cf. "4 × 5 games have at most 18 equilibria"), i.e. 75 Nash equilibria (reproduced, F02).
Correction to the lead's "minimal publishable improvement": for 4 x 6 the 6-polytope data are not needed, because
the 4-polytope side alone gives the tight bound (F03).

## Comparative advantage (§5)
Class 2/3 (blocked by tedium; the computation stopped early): S1 settles 4 x 5 by running the stable-set bound over
Firsching's 1142 polytopes and then a 9!-labelling search; the next size needs the 162,004-type list, which is public,
and an exact max-two-stable-sets solver, which CP-SAT/SAT provide off the shelf. An agent runs it in minutes and
cross-checks it with independent code. The advantage is speed and availability, not insight; the S1 group has the
same pipeline, so the advantage is temporary (priority risk). Larger sizes (4x7, 5x6, 6x6) lack polytope
classifications, so there the agent has no advantage beyond constructions/search.
