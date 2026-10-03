# F01 Existence of an election of Condorcet dimension >= 4 is open as of 2026-10-03

Opportunity: PS-L039 · Date found: 2026-10-03 · Label: `OPEN_CONFIRMED_AS_OF_20261003` · Track(s): P

## Claim
Literature identification. As of 2026-10-03 no source found claims (a) an election (strict rankings, any number of
voters) in which no 3-set is a Condorcet winning set, or (b) a proof that a Condorcet winning set of size 3 (or 4)
always exists. Best known general bounds: dimension 3 is attained (Elkind-Lang-Saffidine 2015; Geist 2014 smallest
example 6 voters x 6 candidates) and size 5 always suffices (Song-Nguyen-Lin, arXiv:2506.22133; exposition
arXiv:2606.14666). Restricted settings: size 4 suffices for planar l2 metric elections (arXiv:2608.27653, Aug 2026).

Definition used throughout (Geist 2014 §1, quoted: "|{i in N | exists x in X such that x R_i y}| > theta n" with
theta = 1/2; Epoch AI page: y overthrows S when "at least half the voters" rank y above all members of S): S is a CWS
iff for every y not in S strictly more than half of the voters rank some member of S above y.

## Evidence
See `literature/SOURCES.md` and `deep_dive.md` §2. Geist (arXiv:1402.4303v2) states verbatim "it remains open whether
a preference profile of Condorcet dimension 4 exists". Epoch AI FrontierMath open-problem page "Condorcet Winning Sets"
lists it as "Unsolved" (fetched 2026-10-03). Zilberstein et al. (arXiv:2604.19851v1, Apr 2026) found no dimension-4
election in MILP search (exact for m <= 6, timeouts / subsampling for m = 7..9).

## Verification
arXiv API keyword search (sorted by date, newest 2026-09-28), Semantic Scholar citations of 2604.19851 (one citing
paper: 2608.27653), two web searches (standard + extended). Not checked: MathSciNet/zbMATH, closed proceedings, theses.

## Novelty
Novelty class: literature identification.

## Caveats and open questions
Epoch AI listing implies AI labs and others are actively attempting it; a resolution could appear at any time.

## Provenance
Session of 2026-10-03 (automated PS-L039 pilot). Reproduce: rerun the queries in `work/SEARCH_LEDGER.md`.

## Promotion
Not promoted.
