# P09 — Extremal Graph Counterexample Factory

> **Methods playbook (2026-10-02).** Scheduled runs follow `prompts/DAILY_DISCOVERY_PROGRAM.md`. Use this file as a
> lead-generation engine (brief §6) or as a method reference for high-ceiling probes and attacks (brief §8.5, §9.2). Its
> outputs become `PS-Lnnn` leads in `publication_scout/raw_leads.json`, scored by brief §8.2, or `Fnn` findings in an
> opportunity folder (brief §15.1). Do not use its output paths (`data/`, `verifiers/`, `prompts/generated/`), its
> scoring formula, or per-problem prompts. Any OEIS, MathOverflow or other public post is a public disclosure and needs
> the owner's authorization (brief §3.4).

## Mission
Create a reusable system that turns universal graph conjectures into optimization problems and searches for the smallest or strongest counterexample.

## Input contract
A target must be represented as:
- graph class C;
- hypotheses H(G);
- claimed relation R(G);
- exact verifier for H and R;
- known checked range / best bound.

## Search hierarchy
1. exhaustive nonisomorphic generation for small n;
2. SAT/CP-SAT feasibility at fixed n;
3. symmetry-breaking using degree ordering/canonical labeling;
4. local/evolutionary mutation;
5. constructive graph operations;
6. learned branching heuristics from failed instances.

For inequalities f(G)<=g(G), optimize violation f(G)-g(G). For existential structures, encode absence/presence exactly.

## Candidate sources
Mine current AIM graph/combinatorics problem lists, MathOverflow, recent survey "open problems" sections, and maintained problem databases. Prioritize conjectures where:
- existing verification stops at modest n;
- invariants are computable exactly;
- the graph class has a compact SAT/CP representation;
- a counterexample would be publishable.

## Certificates
A counterexample package must contain canonical graph encoding, exact invariant values, verifier, and minimality search if claimed. If SAT proves no counterexample at n, preserve proof artifacts where possible.

## Meta-learning
Record which encodings, symmetry breakers, graph mutations, and solver configurations work across targets. Use this to improve future search ordering.

Never manufacture a conjecture merely because it is easy to falsify; mathematical significance is part of target selection.
