# PS-L004 lead record

Source: `publication_scout/raw_leads.json` entry `lead_id: PS-L004` (scout id O-04, tier A, scout promise 4/5,
initial status `OPEN_CONFIRMED_AS_OF_2026-09-27`). Scout notes: `publication_scout/LITERATURE/openshop_normality_sources.md`,
`publication_scout/LITERATURE/scout_scheduling.md`.

**Question (as recorded by the scout).** eta(m) = Nor(m) is the infimum of x such that every instance of Om||Cmax with
Lmax >= x * omax is normal (optimal makespan = max(Lmax, dmax)). Known: 2m-2 <= eta(m) <= m^2-1+1/(m-1)
(Sevastyanov 1995); for m = 3 the upper bound is 7 (Sevastianov 1998, as reported in Sevastyanov 2019, S3 of the
scout notes), so 4 <= eta(3) <= 7.

**Comparative advantage (§5).** Normality of one integer instance is a finite feasibility question that an exact
solver decides in milliseconds, and normality is certified by an explicit schedule. Exhaustive enumeration of
small-integer classes (hundreds of millions of instances, filtered by a certified fast screen) is cheap for an agent
with a C compiler and CP-SAT, and tedious for a human. Such enumeration can find a counterexample to eta(3) = 4
(a new lower bound), or give finite evidence and structure (extremal shapes) for an upper-bound proof. The upper
bound side needs a proof idea. An agent supplies data, not the idea, so the human-expert dependency is real.
