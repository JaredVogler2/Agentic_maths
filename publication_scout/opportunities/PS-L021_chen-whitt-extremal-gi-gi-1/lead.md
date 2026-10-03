# PS-L021 lead record

Source: `../../raw_leads.json` (lead_id PS-L021, scout id S2-01) and `../../LITERATURE/scout_stochastic_manufacturing.md`
§S2-01 (scouted 2026-09-27). Tier A, scout promise 4/5.

Question (scout wording): for GI/GI/1 with bounded-support F, G and fixed first two moments, do the orderings of
Chen & Whitt (2021, QUESTA 97, Theorems 1–3; withdrawn to conjectures by the 2022 correction) hold for all
1 <= n <= ∞ and k >= 2?

## Why an agent can win here (§5)
For finite-support rational F and G, E[W_n^k] is an exact rational number computable by a few lines of code, and the
search space (support points and weights of 2–3-point laws) is small enough for a float screen followed by exact
confirmation; the steady state of a lattice walk admits rigorous two-sided enclosures by monotone iteration. The
field has essentially one group working on it, and the authors' own tools were Tchebycheff-system proofs and
simulation, not exhaustive exact search. A counterexample is checkable by anyone in seconds.
