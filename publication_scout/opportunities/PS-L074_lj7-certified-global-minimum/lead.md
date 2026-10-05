# PS-L074 lead record

Source: `publication_scout/raw_leads.json` (lead_id PS-L074, scout_id TCPE-04, file scout_tierC_physical_energy.jsonl),
copied in substance on 2026-10-04.

**Title (scout):** "Certified global minimum of the 7-atom (and 8-atom) Lennard-Jones cluster by rigorous interval
branch-and-bound (deterministic proofs currently stop at N = 6)".

**Field:** Chemical physics / computational chemistry; cluster global optimisation; interval arithmetic; deterministic
global optimisation. Tier C. Tracks P, O. Scout promise 3. Safety screen PASS. IP: none.

**Question (scout wording):** "Prove, with a machine-checkable certificate, that the pentagonal bipyramid
(E = -16.505384 in reduced units, Cambridge Cluster Database value UNVERIFIED_FROM_MEMORY) is the global minimum of the
LJ_7 cluster; then LJ_8. Also analogous small-N Morse clusters." (The value was confirmed on 2026-10-04 from the
Doye/Wales table, S10, and by local optimisation, F01.)

**Scout's strongest known result:** "Rigorous global optimality known for LJ_N, N <= 6 (Kuznetsov-Sahinidis 2025, using
BARON-type solver)."

**Scout's compute estimate:** "Medium-high and uncertain: could be 1e9-1e11 boxes for N = 7; must pilot with N = 5, 6
reproduction first."

**Scout's reasons to reject quickly:** "Box count may explode beyond the 4-CPU + Actions budget; the Sahinidis group may
already have N = 7 in preparation; a 'proof by solver' result may be seen as incremental unless N = 7/8 is reached
cleanly."

**Scout sources (2026-10-02):** S1 (abstract, Crossref); arXiv:2511.15008 (abstract); Vanaret arXiv:2001.11465 (snippet).
All three were re-read on 2026-10-04 (S1 full text, S6 Ch. 7 full text, S5 abstract), see `literature/SOURCES.md`.

## Comparative-advantage paragraph (§5)

Why could a coding agent with 4 shared CPUs make progress the field has not? The lead fits pattern 3 ("the computation
stopped early": the theory is classical, and certification stops at N = 6) and pattern 6 (interval/branch-and-bound
transfer). Its verification asymmetry is also attractive: a bisection-tree certificate can be replayed and checked
exactly by a short independent program.

Against this, the pilot (deep_dive.md §3) and the literature give no reason to expect an agent to win:
- The obstacle is not tedium but bound strength. Two expert groups with working rigorous codes stopped at N = 5-6:
  BARON plus custom convex envelopes took 31.7 h for N = 6 (S1); Lecomte's interval B&B "exhausts memory" at N = 6
  (S3). Our own prototype reproduces that wall.
- Measured N = 5 -> 6 growth is about 500x at equal eps. Extrapolated, N = 7 at a meaningful eps costs on the order of
  1e4 CPU-hours with pair-interval bounds, far beyond this program's budget.
- Closing the gap needs a genuinely better relaxation, for example distance-geometry (Cayley-Menger) constraints,
  recursive subset bounds, or a convex-envelope LP per node, plus a convexity/Krawczyk neighbourhood argument. That is
  research-level algorithm design in a field where at least three groups are active in 2025-2026 (Sahinidis, Lecomte,
  ENAC/Durand), and AI-assisted teams are machine-proving neighbouring small-N energy problems (S13).

The agent advantage is therefore weak (score 2), and the honest answer is "not at this budget".
