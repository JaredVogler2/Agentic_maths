# PS-L039 deep dive: does an election of Condorcet dimension >= 4 exist?

## 1. Frozen statement
Profile: n >= 1 voters, each with a strict ranking of m candidates (equivalently, by homogeneity, a probability
distribution x over the m! rankings; rational x <-> finite electorates). A set S is a Condorcet winning set (CWS) iff
for every y not in S, strictly more than half of the voters rank some member of S above y (Geist 2014: "|{i : exists
x in X, x R_i y}| > n/2"; Elkind-Lang-Saffidine 2015). Equivalently, y "overthrows" S iff at least half of the voters
rank y above every member of S (Epoch AI wording). Condorcet dimension = minimum size of a CWS.
Question (Geist 2014, attributing it to Elkind et al.; Epoch AI FrontierMath open problem): does there exist a profile
of Condorcet dimension >= 4, i.e. one in which every 3-set is overthrown by some outside candidate?
Solution: an explicit profile (checked over all C(m,3) triples) or a proof that size 3 always suffices.
Partial results: certified non-existence for m <= M; restricted classes; bounds on alpha*(m,3) =
max_x min_{|W|=3} max_{c not in W} P_x(c,W) (dimension >= 4 at m iff the max is attained with value >= 1/2).

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Elkind-Lang-Saffidine SCW 2015 (metadata, DOI via Crossref); Geist 2014 arXiv:1402.4303 (full text) | question raised by Elkind et al.; Geist: smallest dim-3 profile 6x6, "it remains open whether a preference profile of Condorcet dimension 4 exists" |
| strongest current work | yes | Song-Nguyen-Lin arXiv:2506.22133 (metadata) + exposition 2606.14666 (abstract, grep); Charikar et al. STOC 2025 (metadata) | size 5 always suffices; alpha >= 2/(k+1) lower bound |
| papers citing the strongest work | partial | Semantic Scholar citations of 2604.19851 (1: 2608.27653); arXiv search 2026 | no resolution |
| exact equations / distinctive numbers | yes | "Condorcet dimension 4", "four candidates suffice" web searches | only planar-metric size-4 (2608.27653) |
| equivalent formulations / older terminology | partial | "theta-winning sets", "alpha-undominated", "Condorcet dimension" | same literature |
| recent preprints (24 months) | yes | arXiv API newest-first, to 2026-09-28 | 2604.19851, 2606.14666, 2606.14144, 2608.27653, 2609.35186: none resolves |
| theses / dissertations | no | - | not checked (human item) |
| code and data repositories | no | - | 2604.19851 code not located |
| author pages / errata | partial | arXiv versions of 2604.19851 (v1 only) | no erratum |
| negative results | yes | 2604.19851 full text | MILP: exact alpha* for m<=6; m=7,k=3 interval [0.345,0.429] (timeout); subsampled search m=7..9 found nothing |
| source posing the question verbatim | yes | Geist 2014; Epoch AI page | quoted above |
| competition | yes (2026-10-03) | Epoch AI FrontierMath open problems page lists it "Unsolved" (AI-lab attention); 2609.35186 mentions AI-obtained proofs in the neighbouring area | strong competition |
| "assume it is already solved" | yes | 2604.19851 (full), 1402.4303 (full), 2608.27653 (substantial) | not solved |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003`.

What 2604.19851 covered: fractional (infinite-electorate) profiles; MILP over top-(m-k) prefix classes; symmetry
breaking by fixing W* and its challenger; exact values (Gurobi, floating point, 720 s) for m <= 6 and k = 2,3,4,
m = 7 k = 2 exact, m = 7 k = 3,4 intervals; infMILP (clone-cycle abstraction, different model) to m = 7/8; random
subsampling of 4000 rankings for m = 7, 8, 9 (incomplete). Left open: certified results, m >= 8 complete search,
a proof of the 2/k bound. Their §5 simplified-dual conjecture turns out trivial and non-implying (F03).

## 3. Feasibility pilot
- A1 `verification/cws_checker.py`: Geist profile has dimension 3 (F02).
- A2 `work/A2_dual_conjecture_lp/dual_lp.py`: u*_k(m) = 1/(k+1) for all 3<=m<=7 (F03), 2 s.
- A3 `work/A3_farkas_branch_search/search2.py`: certified dimension <= 3 for m <= 7 (F04; m=7 tree in 3.5 s, 529
  nodes); m = 8 run killed at ~30 CPU-min, 15000 nodes, no tree (F06). Positive control k=2 reproduces Geist at m=6.
- A4 `work/A4_cyclic_profiles/search_cyclic.py`: rotation-invariant profiles, m = 8, 9, 10 refuted in <= 20 s each;
  m = 7, k = 2 cyclic dimension-3 profile; m = 11 (604800 prefix orbits) produced no output (F05).
- A5 `work/A5_m8_orbit_pruning/knuth_orbit.py`: orbit pruning + Knuth estimator, m = 8 orbit-pruned tree ~2.4e4
  nodes vs ~1.45e5 plain (F06).

## 4. Scores (0–5)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | Open per Geist 2014, Epoch AI 2026, 2604.19851; m=8 certified search is not in print. |
| Significance | 5 (main) / 2 (stepping stones) | A dimension-4 election would disprove the Charikar et al. conjecture; certified small-m results are minor. |
| Agent comparative advantage | 2 | Exhaustive certified search is feasible to m=8 maybe; the real problem likely needs m far beyond reach (Charikar lower-bound constructions use many candidates) or a proof idea. |
| Verification strength | 5 | Exact integer Farkas certificates; candidates checkable over all triples in seconds. |
| Compute feasibility | 2 | m=7 trivial; m=8 ~10^4+ nodes at ~5 nodes/s single core; m=9 (60480 prefixes x 84 committees) needs better symmetry. |
| Data accessibility | 5 | synthetic. |
| Time to first falsifiable result | 5 | hours (done today). |
| Path to MPU | 2 | F03 (correction) is a short comment; certified m<=8 table is a workshop-level note at best. |
| Prior-art saturation risk | 3 | Small literature but crowded by strong theory groups and AI labs (Epoch listing). |
| Venue fit | 3 | COMSOC / EC workshops, GAIW, arXiv note. |
| Reproducibility | 5 | one command, seconds to minutes. |
| Human-expert dependency | 4 | definitions simple. |

Lead class: high-ceiling probe. Gates: comparative advantage 2 (< 3) -> fails the track-P GO gate for the main
question. EV: low P(success) for the main question (search space beyond reach; all evidence points to size 3
sufficing), modest value of stepping stones.

## 5. Decision
Gates: safety pass; no human data; no IP issues; licenses n/a.
High-ceiling test: significance 5 holds; comparative advantage and compute fail for the main question.
Update 2026-10-03 (continuation): the cyclic class (F05) ran out at m = 10 (the m = 11 run, 604800 prefix orbits, produced no output), so milestone M2
(structured class to m >= 12) is not met and that kill criterion is close to triggering. Orbit pruning (F06) makes the
m = 8 general certificate look affordable (~40 CPU-min, estimate), so milestone M1 is reachable in run 2. Neither
changes the outlook for the main question: all certified evidence (m <= 7 general, cyclic m <= 10) points to size 3
sufficing, and no agent advantage at the m where a counterexample could live.
**Decision: PARK.** Reason: openness confirmed; the cheap stepping stones are done (F02-F05), and F03 is a
red-team-confirmed correction for the owner to decide on; the main construction question has no visible agent
advantage, and the remaining computational step (m = 8 general, F06) is a ~1 CPU-hour job that adds one table row.
Kill criteria: kill if m = 8 and m = 9 are certified with no structural insight emerging, if no symmetry class reaches
m >= 12 in one further run, or if a resolution appears in print. Unpark trigger: owner wants the F04-F06 note, so the
split orbit-pruned m = 8 run is scheduled, or a new relaxation that makes m >= 9 certified search cheap.
