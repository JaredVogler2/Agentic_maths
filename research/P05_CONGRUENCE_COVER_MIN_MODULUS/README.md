# P05 Research Dossier — exact congruence covers with minimum modulus >=3
Status checked 2026-09-23: the current MathOverflow answer still presents this as its second unresolved question.
Re-checked 2026-09-25 (`research/PRIOR_ART_AUDIT_2026-09-25.md`): still unresolved on MathOverflow, whose answer was last
edited 2026-08-17. The primary sources (MPS 2007/2009, Emanuel 2011) contain no statement of it.

## Exact question
Using the same IRDCS definition as P04 (distinct increasing moduli; exact partition of [1,n]; every congruence hits at least two interval elements), is it true that for EVERY n>=17 there is a cover with smallest modulus m1>=3?

## Correct computational strategy
This is universal, so merely finding covers for many n is not a proof. Use computation to discover a finite set of recursive extension gadgets/templates:
1. generate canonical exact covers for a long range of n;
2. mine periodicity/templates in n mod q;
3. infer local replacement/extension lemmas;
4. prove the extension lemmas;
5. verify finitely many base cases.

A counterexample at some n requires exact nonexistence proof, preferably SAT/CP-SAT proof artifact plus independent exhaustive solver.

## Primary sources
- MathOverflow current question: https://mathoverflow.net/questions/462981/open-problems-which-might-benefit-from-computational-experiments
- Myerson, Poon & Simpson (2009), Discrete Mathematics 309, 4428–4434, DOI 10.1016/j.disc.2009.02.002.
