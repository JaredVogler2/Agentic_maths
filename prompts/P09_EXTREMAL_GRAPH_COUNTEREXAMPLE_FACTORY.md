# P09 — Extremal Graph Counterexample Factory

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
