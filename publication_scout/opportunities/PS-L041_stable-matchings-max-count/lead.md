# PS-L041 lead record

Source: `publication_scout/raw_leads.json`, lead_id PS-L041 (scout S4-05, tier B, accessed by the scout 2026-09-27).

Title (as recorded): "Maximum number of stable matchings for 6 men and 6 women (Knuth's problem, OEIS A357269:
1, 2, 3, 10, 16, ?)".

Question (as recorded): "Determine M(6), the maximum number of stable matchings of a stable marriage instance with 6
men and 6 women (exact values known: M(1..5) = 1, 2, 3, 10, 16; M(5) = 16 found in 2022 with a MiniZinc model). The
composition/Latin constructions give M(6) >= 48 (OEIS A357271 / A351413 lower-bound sequences)."

Minimal publishable improvement (as recorded): (a) an explicit 6x6 instance with more than 48 stable matchings;
(b) exact M(6) via a rotation-poset search; (c) better lower bounds for n = 7..10 "beating 71, 268, 330, 1000".

**Corrections made on 2026-10-03 (re-reading OEIS):** the n = 7 and n = 9 bounds 71 and 330 are stale; Ong, Ang, Ho,
Eilers, Marks, Buzi (2025, OEIS A357271 linked file) give 81 and 365 (and 1690, 7123, 27059 for n = 11, 13, 15). The
3.55^n upper bound is Palmer-Pálvölgyi (arXiv:2011.00915), not Karlin-Oveis Gharan-Weber (arXiv:1711.01032, c^n).
A357271 says "a(6), a(8), a(10), a(12), and a(16) are also conjectured to be exact."

## Comparative advantage (§5)

Verification is trivially cheap (count the stable matchings of an explicit 6x6 instance: 720 matchings), so the lower-
bound half is a pure "discovery expensive, verification cheap" problem (lever 1), and the exact-value half is "blocked
by scale" (lever 2): M(5) took a MiniZinc enumeration over ~2e17 reduced instances, and order 6 is ~1e13 times larger.
An agent can (i) run fast compiled local search and symmetry-restricted exhaustive searches at n = 6..8 in minutes,
and (ii) transfer a SAT/CP formulation with lattice-based symmetry breaking ("at least K stable matchings" with the
man-optimal and woman-optimal matchings fixed) that the Eilers line (enumerating instances) did not use. The honest
weakness: a hill-climbing team with Eilers already attacked these bounds in 2024-2025 and improved only odd n, which
is evidence that n = 6 (and 8, 10, 12) sit at structured Latin optima that local search does not beat; and the exact
M(6) via SAT needs an UNSAT proof for K = 49 that is likely far beyond a 100-minute budget.
