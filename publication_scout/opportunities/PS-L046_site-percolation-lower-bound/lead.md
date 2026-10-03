# PS-L046 lead record

Source: `publication_scout/RAW_LEADS.md` (PS-L046; scout `scout_tierC_sciences.jsonl` S5-04, tier C).
Title: "First improvement since 1996 of the rigorous lower bound 0.556 for square-lattice site percolation (and
tighter hexagonal/Archimedean site bounds) by exact finite computations".

Verification of the lead's facts (2026-10-03):
* Lower bound 0.556 (van den Berg–Ermakov 1996): confirmed from the full text. The method's exact value is
  0.5560829 (F02).
* Upper bound "0.666894 (Wierman–Oberly 2024)": the Oberly–Wierman 2024 Springer chapter exists (snippet). A search
  snippet also reports 0.662869 from a later Oberly–Wierman work. Values UNVERIFIED (paywalled).
* Hexagonal 0.656246 < p_c < 0.739695: not checked (UNVERIFIED).
* Lead route (a), the matching lattice: this is exactly the vdBE/Menshikov–Pelikh framework (Fisher's
  p_c(S) + p_c(S*) ≥ 1 with L ⊂ S*).
* Lead route (b), exact BBW boxes: infeasible (F03.3).
* Lead route (c), substitution: the Wierman group uses it for upper bounds only. Not explored here.

Outcome of the pilot: a certified small improvement (F01, 0.556788) obtained by removing vdBE's artificial
conditioning on the grandparent's state. Decision GO (queue); see `deep_dive.md`.
