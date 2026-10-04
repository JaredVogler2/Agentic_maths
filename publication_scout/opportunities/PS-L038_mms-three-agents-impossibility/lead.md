# PS-L038 lead record

Source: `publication_scout/raw_leads.json`, lead_id PS-L038 (scout id S4-02, tier B, file scout_tierB_adjacent.jsonl).

Title: MMS impossibility for three agents with 10-12 items: beat Feige-Sapir-Tauber's 39/40 (goods) or 44/43
(chores), or certify them.

Question (lead record): "For three agents with additive valuations, what is the largest alpha such that an alpha-MMS
allocation always exists? Known: alpha in [11/12, 39/40] for goods and, for chores, the best factor lies in
[44/43, 19/18]. FST (2021) proved 39/40 is worst possible among instances with nine items; it is open whether 10, 11
or 12 items allow a larger gap for n = 3. For n = 4 the Sept 2026 bound is 20/21 (goods) and 31/30 (chores) with 11
items."

Scout: confidence open medium, promise 4; competition "moderate-high". Sources: FST arXiv:2104.04977; Feige-Norkin
arXiv:2205.05363; Ezra-Garbuz arXiv:2609.15085 (see `deep_dive.md` §2 for this run's inspection levels).

Correction to the lead record found this run: the lead calls 39/40 and 44/43 "universal" impossibility bounds that a
3-agent instance would beat; Ezra-Garbuz already lowered the universal bound to 20/21 (n = 4). A 3-agent improvement
now matters only for δ3 (the n = 3 constant), which FST pose as an open question in §7.

## Comparative advantage (§5)
An agent with compute can run exact exhaustive verification (3^12 = 531,441 allocations, milliseconds in C) inside a
search loop, and can mechanise FST's own method (fix the agents' MMS partitions, solve an optimisation for the
perturbation values) over many more combinatorial structures at m = 10-12 than a hand analysis would cover. Against
that: (i) negative examples are combinatorially rare and isolated (this run: every single ±1/±2 perturbation of the
FST instance destroys the negative example, and random-start annealing at m = 9 never found one), so generic local
search has weak traction; (ii) the field's experts (Feige's group; Ezra-Garbuz, Sept 2026) have the same tools and an
evident head start, and EG's discovery method for n = 4 is undisclosed. Advantage: moderate (score 3), conditional on
a structure-enumerating exact method rather than black-box local search.
