# PS-L045 lead record

Source: `publication_scout/raw_leads.json`, lead_id PS-L045 (scout S5-03, tier C, file scout_tierC_sciences.jsonl).
Question (verbatim): "Improve the rigorous upper bound mu(Z^3) <= 4.73871 (Pönitz–Tittmann 2000) for the SAW
connective constant on the simple cubic lattice (numerical estimate about 4.684) by transplanting Couronné's 2022
modified Pönitz–Tittmann automaton (which lowered the Z^2 bound from 2.679192 to 2.662343) or Alm's matrix method to Z^3
(and similarly for the triangular lattice), and publish the bound with an exactly checkable Perron-root certificate."
Scout promise 3; confidence open: medium; selected by randomized draw 2026-10-03.

Correction to the lead: the cited source prints 4.7387 (Table 2, k = 14), not 4.73871; the 5-digit form is from
Kim–Pinna 2025. Both are valid (F02).

## Comparative advantage (§5)
The bound is a Perron root of a finite automaton whose size grows about 15x per +2 in loop length. The 2000 paper
stopped at k = 14 in Z^3 for hardware reasons; nobody has reported larger k for Z^3 since (F01). An agent with a
modern machine, a compact implementation and an exact certificate checker gets k = 16 in minutes (F03) and can make
the bound checkable independently of floating point, which neither PT nor Couronné provide. The advantage is
engineering and verification discipline, not new theory; it is therefore also easy for the competition (Couronné,
Kim–Pinna) to replicate, which argues for speed.
