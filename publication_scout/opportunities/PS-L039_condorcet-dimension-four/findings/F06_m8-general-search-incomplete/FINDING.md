# F06 General m = 8 search: no certificate yet (run killed at ~30 CPU-min); orbit pruning estimated to cut the tree ~6x, to ~2.4e4 nodes

Opportunity: PS-L039 · Date found: 2026-10-03 · Label: `EXPERIMENTAL_SIGNAL` · Track(s): P

## Claim
Negative / incomplete result, plus an estimate. Nothing is certified about general profiles on 8 candidates.

(a) Incomplete search. The branch-and-Farkas search of F04 (`work/A3_farkas_branch_search/search2.py 8`), run on
one core, explored 15000 nodes (11994 certificate leaves, 1 isomorphism leaf, depths 6-13) in ~1726 s and was killed
by the agent at ~30 CPU-min to free budget. No tree was written, no candidate profile was found. Whether some profile
on 8 candidates has Condorcet dimension >= 4 is therefore **not decided** by this work.

(b) Estimate (not a proof). Knuth's random-probe estimator applied to the same node semantics (same LP, same
branching rule, root f({0,1,2}) = 3; prune iff LP value < 1/2, without producing certificates), 1000 probes:

| tree | estimated nodes (mean) | bootstrap 95% of the mean | median single-probe estimate |
|---|---|---|---|
| plain (no isomorph rejection) | 1.45e5 | [1.08e5, 1.90e5] | 1.95e4 |
| orbit-pruned (one child per Stab(f) ∩ Stab(W) orbit) | 2.39e4 | [1.84e4, 3.09e4] | 3.3e3 |

At 0.099 s per LP (measured, one core) this is roughly 4 CPU-hours for the plain tree and roughly 40 CPU-minutes
(interval ~30-51 min) for the orbit-pruned tree. The plain-tree estimate is consistent with the killed run (15000 of
~1.45e5 nodes after 30 min). Symmetry is concentrated at shallow depth: |Stab(f)| averages 144, 37, 4.6, 1.8, 1.2 at
branching levels 1-5 and the chosen child's orbit has average size 2.2, 2.4, 1.4, 1.1, 1.0. None of the 1000 probes
reached an LP-feasible full challenger map (weak evidence only; probes are a sample).

Calibration at m = 7 (2007 probes, 60 s): orbit-pruned estimate 580 [519, 649] nodes vs the actual F04 tree of 529
nodes (search2 with its isomorphism cache); plain estimate 1500.

## Evidence
`work/A3_farkas_branch_search/run_m8.log` (killed run). `work/A5_m8_orbit_pruning/knuth_orbit.py` (estimator),
`knuth_m8_seed1.json` / `knuth_m7_seed1.json` (all probes, seed 1), `summary_m8.txt`, `summary_m7.txt`
(`summarise.py`), `run_m8.log` (stopped by the agent after ~11.6 min wall clock, 1000 probes, once the s.e. was ~13%).
Orbit-pruning validity: if pi is a candidate relabelling with pi(f) = f and pi(W) = W, then f + {W -> c} and
f + {W -> pi(c)} are isomorphic challenger maps (pi maps one onto the other, and LP feasibility is invariant under
relabelling), so refuting one refutes the other; check_tree.py already accepts such 'iso' leaves (with sigma = pi)
when they reference an earlier validated sibling.

## Verification
(a) is a log of a killed run: nothing to verify beyond the log. (b) is a statistical estimate: unbiasedness of the
Knuth/importance-weighted estimator holds for both trees because the subtrees below equivalent children are
isomorphic; the m = 7 calibration matches the actual tree within ~10%. Caveats: (i) the estimator is heavy-tailed
(largest single-probe estimate 2.0e6 for the orbit tree), so the mean is more likely under- than over-estimated;
(ii) the LP optimum is not unique, so the branching committee chosen at isomorphic nodes may differ, which makes
"the tree" slightly solver-path dependent; (iii) pruning in probes uses the floating LP value; in the real search a
few nodes could need extra branching if the rounded certificate fails exact verification (none did at m <= 7).
Correlated-verification caveat: estimator and search written by agents of the same model family.

## Novelty
Not a mathematical result. Zilberstein et al. (arXiv:2604.19851v1) report only floating-point MILP intervals and
random-subsampling bounds at m = 8. Novelty class: none applicable beyond "stronger or certified verification" once
the m = 8 certificate exists; at present this is a planning estimate (negative result for the plain search).

## Caveats and open questions
* A complete orbit-pruned m = 8 run (~40 CPU-min estimated) exceeds the 20-minute per-solve limit of today's run; it
  can be split into independent jobs, one per depth-1 (or depth-2) orbit representative, each under 20 minutes, and
  the subtree files merged for check_tree.py. Not attempted today (budget).
* m = 9 general: 60480 prefix classes (9x the m = 8 LP size) and 84 committees; not estimated.

## Provenance
2026-10-03. (a) first PS-L039 agent (cut off by a usage limit); (b) continuation agent. Reproduce:
`python3 work/A5_m8_orbit_pruning/knuth_orbit.py 8 700 1 k8.json && python3 work/A5_m8_orbit_pruning/summarise.py k8.json`.
Disclosure status: private.

## Promotion
Not promoted.
