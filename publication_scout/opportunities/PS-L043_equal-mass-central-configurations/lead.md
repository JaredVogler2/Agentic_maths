# PS-L043 lead record

Source: `publication_scout/raw_leads.json`, lead_id PS-L043 (scout_id S5-01, tier C, file scout_tierC_sciences.jsonl).

- Title: Rigorous full listing of central configurations of 8 equal masses in the plane (or 7 in space)
- Field: Celestial mechanics; central configurations; interval Krawczyk computer-assisted proofs
- Question (verbatim from the lead): "Give a computer-assisted proof of the complete list (count up to
  similarity/symmetry) of central configurations (CCs) of the planar Newtonian n-body problem with n = 8 equal masses
  (and/or the spatial problem with n = 7 equal masses). Weaker unit: the complete rigorous list of reflection-symmetric
  planar CCs for n = 8, 9, 10."
- Strongest known result (lead): rigorous planar listing n = 5, 6, 7 (Moczurad–Zgliczyński 2019); spatial n = 5, 6 (2020);
  existence only of asymmetric CCs for n = 8, 9, 10; non-rigorous listings (Moeckel n <= 8, Ferrario n <= 10).
- Lead's compute estimate: naive extension ~10^6 CPU-hours; symmetric-only "plausibly days on 4 CPUs".
- Scout confidence open: high; promise 3; competition medium-high (incumbent group active 2026).

## Comparative advantage (§5)

An agent's advantage here is engineering plus compute plus certificates: the Krawczyk/interval machinery is standard
and re-implementable from the definition (done in this run with python-flint arb in under an hour), the
reflection-symmetric subproblem cuts the search dimension from 2n-3 = 13 (MZ's reduced planar system for n = 8) to
n = 8 per symmetry subclass, which by MZ's own Table 4 scaling (about 14x per added dimension) moves it from the
infeasible to the "CPU-days in C++" regime. What an agent does not have is a new idea for the full n = 8 exclusion
(the field's stated obstacle is the curse of dimensionality: about 4e4 more boxes per body); without one the full
listing is not within reach, and the symmetric-only listing is a modest unit whose natural authors (MZ) own the
code and could do it quickly. So the advantage is real for the weaker unit and weak for the headline question.
