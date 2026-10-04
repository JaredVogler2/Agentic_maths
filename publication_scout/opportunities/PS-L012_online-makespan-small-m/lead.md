# PS-L012 lead record

Source: `publication_scout/raw_leads.json`, lead_id PS-L012 (scout S1-02, file scout_scheduling.jsonl), tier A,
scout promise 4, scout confidence open "medium".

**Title:** Deterministic online makespan on m = 4..7 identical machines (online-list P||Cmax): small-m
competitive-ratio gaps.

**Question (scout wording):** "Determine (or narrow) the optimal deterministic competitive ratio rho*(m) of online-list
makespan minimization on m identical machines for small m. Stated bounds: rho*(4) in [1.7321 (sqrt 3), 1.7333];
rho*(5) in [1.746, 1.770]; rho*(6) in [1.773, 1.8]; m -> infinity in [1.88, 1.9201]."

**Minimal publishable improvement (scout):** a certified improved lower bound for m = 5 or 6 (or m = 7..10), as an
explicit adversary tree with rational job sizes, independently checked.

**Correction after the 2026-10-04 deep dive:** the m = 5, 6 numbers are the 1994 Chen–van Vliet–Woeginger values as
tabulated by Sgall 1998 (1.7462, 1.7730; also m = 7: 1.7910 vs UB 1.8229), not 2013 computations (F01).

## Comparative advantage (§5)
Lever 1/2/3 (discovery expensive, verification cheap; the computation stopped early): the small-m lower bounds date
from 1994, before modern minimax/alpha-beta search with canonical hashing and memory-bounded tables, and an
adversary tree with exact OPT is checkable in seconds by an independent replayer (built and tested here, F02). Against
this: (i) the bin-stretching groups (Böhm, Lieskovský, Simon, Sgall; Lhomme et al.) own exactly this kind of
optimised search software and Coq checking, and PS-L007 showed a from-scratch agent solver hits a memory wall long
before their reach; (ii) this pilot's naive search walls out below 1.707 for m = 4 and 1.72 for m = 5 (F03), far from
the 1994 bounds; (iii) good adversaries here need irrational size ratios and many layers, so coarse integer grids are
structurally weak. Net: a credible but expensive lever (solver engineering, several runs), not a quick one.
