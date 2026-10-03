# PS-L044 lead record

Copied from `publication_scout/raw_leads.json` (lead_id PS-L044, file `scout_tierC_sciences.jsonl`) on 2026-10-03,
condensed. The full JSON record (sources, quotes) stays in `raw_leads.json`.

**Lead (as assigned 2026-10-03):** For N = 5 identical point vortices in the plane, list all relative equilibria up to
rotation, scaling and relabelling with a computer-assisted proof of completeness, and determine which are stable;
prove or refute Kim's Remark 1.5 conjecture (arXiv:2609.15090) that the two configurations found by Mayer (floating
magnets) are the only stable five-vortex configurations.

**Scout's strongest_known_result:** "N = 4 identical vortices: exactly three relative equilibria ... N >= 5: no complete
rigorous classification found; only special symmetric families ..." (scout, 2026-09-27).

**Scout's why_maybe_unresolved:** "The Sept 2026 paper on N = 4 explicitly poses the five-vortex stability statement as
a conjecture (Remark 1.5), which indicates no complete N = 5 classification exists. The central-configuration CAP
machinery (Moczurad-Zgliczynski) has, as far as the searches show, not been applied to the vortex (log) potential."

**Scout's minimal_publishable_improvement:** "Computer-assisted proof of the complete list of relative equilibria for
N = 5 identical vortices ... with rigorous eigenvalue enclosures proving which are linearly/nonlinearly stable; this
proves or refutes Kim's conjecture. N = 6 (and 7 if feasible) as extensions."

**Scout's reasons_to_reject_quickly:** "If an older complete numeric-plus-rigorous N = 5 list exists in the vortex
literature (e.g., in Aref's reviews) the novelty reduces to the stability conjecture ..."

**scout_promise:** 4 · **scout_confidence_open:** medium

## Comparative-advantage paragraph (§5), revised 2026-10-03 after the openness check

The scout's premise is false. The complete N = 5 identical-vortex classification is already published twice by
exact computer algebra: Faugère-Svartz (ISSAC 2012; N = 5, 6, 7 systems solved, N = 5: 2060 complex solutions
reduced to a 17-solution symmetric system) and, independently, J. Wang (arXiv:2610.00358, posted 2026-09-30,
Theorem 5.4 / Corollary 7.3: exactly five shapes: regular pentagon, centred square, collinear, and two
non-classical shapes E-, E+). Wang's exact SymPy verification script ran here in 6.4 s and reported "ALL EXACT CHECKS
PASSED". Stability then reduces to a Hessian sign check at five explicit algebraic configurations, because Roberts
(SIADS 2013, arXiv:1301.6194) proved that for positive circulations a relative equilibrium is linearly stable iff it
is a nondegenerate minimum of H on a level set of the angular impulse, and that linear stability then implies
nonlinear stability. An agent's interval/Krawczyk machinery therefore adds nothing that the field lacks: the
residual (certified Morse indices of five known points) is a few lines and a corollary, not a paper. Kim (2026-09-19)
and Wang (2026-09-30) did not cite each other; the only possibly new item is the explicit observation that the two
results plus Roberts 2013 settle Kim's Remark 1.5 (pentagon and centred square stable; E-, E+, collinear unstable,
float pilot only so far).
