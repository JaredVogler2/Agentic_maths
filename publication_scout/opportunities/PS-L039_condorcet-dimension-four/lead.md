# PS-L039 lead record

- **Lead id:** PS-L039 · **Created:** 2026-10-03 · **Origin:** lead (high-ceiling probe, brief §8.5)
- **Question:** Is there an election (strict rankings over m candidates, any number of voters) of Condorcet
  dimension >= 4, i.e. in which every 3-set S is overthrown by some y not in S (at least half of the voters rank y
  above every member of S)?
- **Sources:** Geist 2014 (arXiv:1402.4303, "it remains open whether a preference profile of Condorcet dimension 4
  exists"); Elkind-Lang-Saffidine, Social Choice and Welfare 44 (2015), doi:10.1007/s00355-014-0853-4; Epoch AI
  FrontierMath open problem "Condorcet Winning Sets" (Unsolved, fetched 2026-10-03); Zilberstein-Berker-Li-Martins
  arXiv:2604.19851 (GAIW-26).
- **Known:** dimension 3 attained (6x6 example); size 5 always suffices (Song-Nguyen-Lin arXiv:2506.22133);
  size 4 in planar l2 metric elections (arXiv:2608.27653).

## Comparative-advantage paragraph
An agent can quickly build exact, independently checkable certificates (Farkas trees) for small candidate numbers and
restricted symmetric classes, and can audit the analytical claims of recent computational papers (which found the
§5 dual-conjecture flaw, F03). It has no evident advantage on the main question: dimension-4 elections, if they exist,
probably need many candidates (the alpha >= 2/(k+1) lower-bound constructions of Charikar et al. use large m), where
exhaustive search is out of reach, and strong theory groups plus AI labs (Epoch AI listing) are already attacking it.
