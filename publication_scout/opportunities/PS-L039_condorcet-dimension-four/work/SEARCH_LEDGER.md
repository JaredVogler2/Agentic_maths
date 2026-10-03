# PS-L039 search ledger

## Literature queries (2026-10-03)
- arXiv API: `all:"Condorcet winning set" OR all:"Condorcet dimension"`, sorted by submittedDate desc, 30 results -> 10 hits, newest 2609.35186 (2026-09-28).
- arXiv API id_list: 2604.19851, 2608.27653, 2609.35186, 2606.14666, 2606.14144, 2602.16289, 1402.4303 (abstracts read).
- Full text (pdftotext, scratch only): 2604.19851v1 (complete), 1402.4303v2 (complete), 2608.27653v1 (intro, related work, conclusion via grep), 2606.14666v2 (grep for open/four/conjecture: nothing relevant).
- Semantic Scholar citations of arXiv:2604.19851 -> 1 (2608.27653).
- Crossref: Elkind-Lang-Saffidine "Condorcet winning sets" DOI 10.1007/s00355-014-0853-4.
- WebSearch (extended): `Condorcet winning set size four suffice OR "Condorcet dimension 4" 2026`.
- WebSearch: `"Condorcet" "winning set" four candidates open problem AI OR AlphaEvolve OR "GPT-5" 2026` -> Epoch AI FrontierMath open problem page (status Unsolved).

## Computational regions explored
| attack | region | status | files |
|---|---|---|---|
| A1 definition-level checker | Geist 6x6 profile, 3-cycle, 200 mutations | done | verification/cws_checker.py |
| A2 simplified dual LP (2604.19851 §5.3) | 3<=m<=7, 1<=k<m, exact certificates | done: u* = 1/(k+1) | work/A2_dual_conjecture_lp |
| A3 v1 branch-and-Farkas (scipy, no relaxation rows) | k=3, m=5,6,7 | superseded (m=7: 1413 nodes) | work/A3_farkas_branch_search/search.py, tree_m*.json |
| A3 v2 (HiGHS warm start, aggregated rows, iso cache) | k=3, m=5,6,7 | refuted, certified | tree2_m*.json |
| A3 v2 positive control | k=2, m=4,5 (refuted), m=6 (dimension-3 profile found) | done | k2_m*.json |
| A3 v2 | k=3, m=8 general | killed by agent at ~30 CPU-min (15000 nodes, 11994 certificate leaves, depth 6-13, no tree written) -> F06 | work/A3_farkas_branch_search/run_m8.log |
| A4 cyclic (rotation-invariant) | k=2: m=5,6 refuted; m=7 dimension-3 profile found. k=3: m=8,9,10 refuted (trees checked by v1 and v2 checkers) | done -> F05 | work/A4_cyclic_profiles, verification/check_cyclic_tree_v2.py |
| A4 cyclic | k=3, m=11 | started, no output beyond header (15 committee orbits, 604800 prefix orbits); incomplete | work/A4_cyclic_profiles/run_m11.log |
| A5 orbit pruning + Knuth estimator | m=7 calibration (2007 probes, 60 s); m=8 (25 CPU-min) | done -> F06 | work/A5_m8_orbit_pruning |

## Dead approaches / notes
- pynauty pip build failed (no compiler deps); replaced by brute-force canonical form over all m! relabellings (numpy).
- Without the aggregated relaxation rows the tree is ~30x larger (m=6: 1798 vs 49 nodes).
- Iso cache hits are rare (exact map equality only); a stronger symmetry reduction (orbit pruning at shallow depth) is the obvious next speed-up for m=8.
- 2026-10-03 (continuation): v1 cyclic checker's negative-control generator could draw a no-op mutation (truncating a
  one-row certificate); fixed in v2 (mutations guaranteed to change the tree; full-ranking domain for all m <= 10).
- The A3 v2 isomorphism cache already acts as sibling orbit pruning, but only after the first sibling's subtree is
  finished; at m = 8 the first depth-1 subtree had not finished after 10000 nodes, so iso hits were ~0.
