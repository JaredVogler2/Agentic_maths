# PS-L063 lead record

Source: `publication_scout/raw_leads.json` / `RAW_LEADS.md`, PS-L063 (scout file `scout_tierC_biomed_healthops.jsonl`,
BHO-07; tier C; promise 3/5). Question (from the lead record): an exhaustive, certified classification of a next class
of bimolecular mass-action networks (e.g. (3,5,3) or (4,4,3)) for Hopf, Bautin and stable-cycle/stable-equilibrium
coexistence, or a treatment of the 19 (3,4,3) networks of Banaji-Boros Remark 4.8 ("will be examined further in future
work"). Competition (lead record, checked 2026-10-02): one active group (Banaji, Boros, Hofbauer) with papers 2024-2026,
latest arXiv:2609.07265 (Sep 2026); risk they are doing the next class now.

Correction found on salvage: the lead record's "54 supercritical" should read 57 supercritical / 54 subcritical
(`literature/SOURCES.md`).

## Comparative advantage (§5)
Class "blocked by tedium / the computation stopped early": the next classes have orders of magnitude more networks,
each needing symbolic Hopf conditions (Hurwitz determinants on the positive orthant) and first-Lyapunov-coefficient sign
analysis; the authors deferred them explicitly. An agent can enumerate networks, compute the conditions symbolically and
attach exact positivity certificates (sums of squares, as in the paper's det(J^2 + I) argument) at scale. The advantage
is throughput and patience, not insight, and it is temporary: the S1 group has the pipeline and is active. Verification
can be strong (exact witnesses for Hopf, exact positivity certificates for "no Hopf"), but certifying Lyapunov-coefficient
signs on semialgebraic sets is harder and may need human judgement. Not yet scored (no deep-dive evidence).
