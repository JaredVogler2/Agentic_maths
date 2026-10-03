# P08 — Graph-Invariant Conjecture Discovery + Falsification Engine

> **Methods playbook (2026-10-02).** Scheduled runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md`. Use this file as a
> lead-generation engine (brief §6) or as a method reference for high-ceiling probes and attacks (brief §8.5, §9.2). Its
> outputs become `PS-Lnnn` leads in `publication_scout/raw_leads.json`, scored by brief §8.2, or `Fnn` findings in an
> opportunity folder (brief §15.1). Do not use its output paths (`data/`, `verifiers/`, `prompts/generated/`), its
> scoring formula, or per-problem prompts. Any OEIS, MathOverflow or other public post is a public disclosure and needs
> the owner's authorization (brief §3.4).

## Mission
Discover nontrivial relationships among graph invariants, then immediately attempt to destroy them. Promote only relationships that survive exhaustive small-graph testing, targeted extremal search, and literature review.

## Corpus
Generate nonisomorphic graphs using nauty/Traces or equivalent, stratified by connectedness and graph families. Add targeted random and adversarial families beyond exhaustive n.

## Invariants
Compute exact or certified values where feasible:
order, size, degree sequence, diameter/radius/girth, connectivity, edge connectivity, independence/clique/chromatic numbers, domination, matching, vertex cover, treewidth approximations/exact small-n, Laplacian/signless/adjacency spectra, spectral radius, algebraic connectivity, spanning-tree count, Wiener-type metrics, assortativity, centrality summaries, planarity/genus flags, automorphism group size, community-related structural quantities where mathematically stable.

## Discovery
Search symbolic low-complexity inequalities/equalities conditioned on natural graph classes. Penalize formula complexity. Hold out entire graph families, not random rows.

## Counterexample agent
Translate each candidate inequality into an optimization objective maximizing violation. Use:
- graph mutation/local search;
- simulated annealing/evolutionary search;
- CP-SAT/MILP/SAT when invariants permit;
- constructive adversarial families;
- graph products, joins, subdivisions, blowups, complements, line graphs.

## Promotion criteria
A candidate conjecture must:
1. not be a known theorem under trivial restatement;
2. survive exhaustive nonisomorphic graphs through a documented n where feasible;
3. survive targeted families;
4. have a structural reason to be plausible;
5. be stated with exact hypotheses;
6. have a proof attack plan.

## Research objective
The preferred output is either a genuinely new theorem/conjecture with proof, or a counterexample to a documented existing conjecture. Correlation alone is not mathematics.
