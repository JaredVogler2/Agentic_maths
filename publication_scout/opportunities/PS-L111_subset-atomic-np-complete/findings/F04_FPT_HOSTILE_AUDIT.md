# F04 — hostile audit of species-parameter FPT theorem

Claim audited: SUBSET-ATOMIC is FPT in number s of species.

F01 gives existence of a singleton atom witness. For candidate atom A, any valid decomposition has d_A=1 and d_S>=2 for S!=A. Set d_S=2+y_S. Reaction conservation gives a linear integer system in exactly s-1 unknown y_S>=0. Candidate A ranges over s choices.

Encoding audit:
- Stoichiometric coefficients and molecule counts are binary-encoded integers/rationals after clearing denominators.
- Number of constraints (reactions) may grow with input size; fixed-dimensional ILP permits arbitrary polynomially encoded constraint count.
- Variable dimension is s-1, independent of number of reactions.
- The retained-atom and nontrivial-molecule requirements are built into d_A=1,d_S>=2.
- Trying s candidates multiplies runtime by s and remains f(s)poly(L).

Conclusion: theorem SURVIVES the parameter/encoding audit. The result is a genuine FPT upper bound conditional only on F01, not merely XP. It does not imply ordinary P because s is part of the input.
