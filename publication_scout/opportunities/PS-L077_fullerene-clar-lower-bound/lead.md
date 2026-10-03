# PS-L077 lead record

**Lead (from `raw_leads.json`, scout TCPE-07, tier C, tracks P/O):** Carr–Wang–Ye conjecture on the minimum Clar
number of fullerenes, C(G) ≥ (v−20)/10: exhaustive certified verification over all fullerene isomers to the largest
feasible v, extremal-structure classification, or a counterexample.

**Source of the question (full text read, 2026-10-03):** J. E. Graver, E. J. Hartung, "The Clar numbers of capped
nanotubes", MATCH Commun. Math. Comput. Chem. 87 (2022) 629–644, doi:10.46793/match.87-3.629G, Section 4:

> "In [4], Carr, Wang, and Ye proved that the Clar number of a fullerene on v vertices is bounded below by (v−380)/61.
> They further conjectured the following:
> Conjecture 2.6 [4]: Let G be a fullerene graph with v vertices. Then C(G) ≥ (v−20)/10 and equality holds if and only
> if G contains a non-trivial cyclic 5-edge-cut."

[4] = J. A. Carr, X. Wang, D. Ye, "Packing resonant hexagons in fullerenes", Discrete Optim. 13 (2014) 49–54,
doi:10.1016/j.disopt.2014.05.002 (paywalled; original wording NOT read; see owner actions).

**Second restatement (full text, 2026-10-03):** A. Slobodin, PhD thesis, U. Victoria 2025, Sec. 1.1.1: "Carr, Wang,
and Ye [10] … conjectured that C0(G) ≥ (n − 20)/10 for all fullerenes G on n vertices." The thesis attributes the proven
bound (n−380)/61 to Kardoš, Král', Miškuf, Sereni (for fullerenes without a non-trivial cyclic 5-edge-cut).
Graver–Hartung and Gao–Li–Zhang attribute it to CWY. This attribution question does not affect the conjecture.

**Comparative advantage (§5).** Classes 2 and 4 of §5 (blocked by tedium and scale; a conjecture stated in print whose
small cases can be checked exactly), with class 1 as a bonus (a counterexample is a single graph whose Clar number can
be certified in seconds). The Clar number of one fullerene is a small exact-cover problem. buckygen lists every isomer
up to v ≈ 120 in minutes. So an exhaustive check of the conjectured bound for every isomer up to v ≈ 110 takes
CPU-minutes to an hour with a C branch-and-bound plus incremental Edmonds matching. The proof community worked on
structural arguments (nanotube Clar chains). Meanwhile chemists published exhaustive Clar tables (Witek et al.;
Fowler et al.) without comparing them with the conjecture. An agent that reads both literatures and recomputes the
numbers can join them. This is what happened here: the published minimum Clar numbers already contradict the
conjecture at v = 44, 62, 68, 72, 74, 78, 80.

**Ambiguities noted at freeze time.**
1. Clar number: the maximum number of pairwise vertex-disjoint hexagonal faces H such that G − V(H) has a perfect
   matching. This is equivalent to "maximum number of independent resonant hexagons in a Kekulé structure" (Gao–Li–Zhang
   abstract wording). Hexagons are faces of the plane embedding; for fullerenes we also checked that no non-facial
   6-cycle exists in the counterexample 44:38.
2. Whether the bound is meant for all v ≥ 20 or only for large v. Graver–Hartung's wording has no restriction on v,
   and they call (v−20)/10 a "sharp lower bound". We test the wording as quoted.
3. Whether "(v−20)/10" might be meant as the floor. As printed it is not. Every counterexample with v ≢ 0 (mod 10)
   (v = 44, 62, 68, 72, 74, 78) has C = ⌊(v−20)/10⌋, so a floor version would survive these. C80 Ih has C = 4 < 6 =
   (80−20)/10, which violates any rounding.
4. The "non-trivial cyclic 5-edge-cut" condition in the equality clause. These fullerenes are exactly the (5,0)
   nanotubes (Graver–Hartung p. 643, citing [4]). We test it directly (dual 5-cycles), and the test finds exactly one
   such isomer for each v ∈ {30, 40, …, 100}.
