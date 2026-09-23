# P02 Research Dossier — Rational Diophantine Septuple
Status checked 2026-09-23: UNSOLVED.

## Exact target
Exhibit seven pairwise-distinct nonzero rationals a1,...,a7 such that ai*aj+1 is a rational square for all 21 pairs.

## Current state
Andrej Dujella's maintained material and a 2026 paper explicitly state that existence of a rational Diophantine septuple remains open. Infinitely many rational sextuples are known. A current external registry reports the first known rational sextuple (Gibbs, 1999) and a large published sextuple corpus.

Dujella's maintained page records useful "almost septuples": rational quintuples having two different sextuple extensions for which only the compatibility between the two extensions is missing. These are extremely valuable search seeds.

Example seed:
{243/560, 1147/5040, 1100/63, 7820/567, 95/112}
extensions 38269/6480 and 196/45.

Another:
{7657/420, 480/91, 441/260, 425/1092, 191840/273}
extensions 13/105 and 43953/39605.

## Computational formulation
Create a compatibility graph whose vertices are normalized nonzero rationals and where a~b iff ab+1 is an exact rational square. A septuple is K7. More targeted: generate multiple valid extensions of the same quintuple and seek a compatible pair.

Use Fraction/GMP exact arithmetic. Rational q=p/r is a square iff q>=0 and reduced numerator and denominator are integer squares.

## Literature clues
A 2026 paper proving infinitely many rational sextuples remarks that its Proposition-1 construction is unlikely to yield a septuple because a relevant point S' must have order 3, making the natural extension duplicate an existing element. Treat this as guidance to diversify away from that construction.

## Sources
- A. Dujella, "Open problems on Diophantine m-tuples and elliptic curves", March 28 2026: https://web.math.pmf.unizg.hr/~duje/pdf/open2.pdf
- Dujella et al., "There are infinitely many rational Diophantine sextuples" / current PDF: https://web.math.pmf.unizg.hr/~duje/pdf/infsextuples.pdf
- Dujella maintained rational tuple page: https://web.math.pmf.unizg.hr/~duje/ratio.html
