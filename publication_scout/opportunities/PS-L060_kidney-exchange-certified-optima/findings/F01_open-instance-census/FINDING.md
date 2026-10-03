# F01 Census of the Barkel et al. (EJOR 2026) KEP benchmark: between 296 and 371 weighted instances lack a proven optimum; every unweighted group is fully solved by some method

Opportunity: PS-L060 · Date found: 2026-10-03 · Label: `OPEN_CONFIRMED_AS_OF_20261003` · Track(s): P, O

## Claim
Using the per-group "Number solved optimally" values of the public results app of S1 (all 48 individual method
cells shown for weighted groups: 35 cycle+chain combinations, EF-HYBRID, 6 RCVF variants, 6 third-party codes; DCD
appears for unweighted L = K only), for each of the 432 groups of 10 instances (|R|, |N|/|R|, K, L, weighted):
* **unweighted (2,160 instances):** every group has at least one method that solved all 10, so no unweighted
  instance is open;
* **weighted (2,160 instances):** the number of instances that no method solved within 3600 s is at least **296**
  (sum over groups of max(0, 10 - sum of per-method counts)) and at most **371** (sum over groups of 10 - best
  single-method count); 49 weighted groups contain possibly-open instances, all with |R| >= 500; 25 groups were
  solved by no method at all (250 instances certainly open). By |R|: 500: <= 36, 750: <= 135, 1000: <= 200.
  By |N|: 0.05|R|: <= 212, 0.10|R|: <= 154, 0.20|R|: <= 5. By K: 3: <= 29, 4: <= 93, 5: <= 118, 6: <= 131.
* the exact per-instance open list cannot be determined from public data (the app aggregates over 10 instances).
This is an observation about a published table (read programmatically), not a computation of ours.

## Evidence
`work/A0_benchmark_data/shiny_query.py` (websocket client), `crawl_opt.py`, `opt_groups.jsonl` (raw responses for 432
groups, retrieved 2026-10-03), `parse_shiny.py`, `analyze_open.py` -> `analyze_open.out`, `open_groups.csv` (copy here).
Consistent with S1 Table 10 (weighted PIEF+PIEF solves 321/360 at |R| = 500, 223/360 at 750, 148/360 at 1000) and
S1 Sec. 4.3 ("Some instances remain unsolved, in particular weighted instances with many RDPs, few NDDs and/or high
maximum cycle or chain length limits").

## Verification
**Red team (2026-10-03, `red_team/replication/rt_census.py`):**
* an independent re-count, using labelled heatmap cells and cross-checked against the a/10 strings, gives the same
  [296, 371], 49 groups and 25 groups in which nothing was solved;
* all 80 weighted S1 Table 10 margins (5 methods x |R|, \|N\|, K, L) equal the app sums exactly;
* the negative controls behave as expected.

Verdict: SURVIVES. Caveat added: "open" means that no single method proved optimality within 3600 s; instances
closed by combining bounds from different methods (LB from one, UB from another) in S1's private logs cannot be
excluded.

Discovery-side check: totals cross-checked against S1 Table 10 margins (same order of magnitude; Table 10 is per method, the census is over
methods). The parser counts only cells whose denominator is 10 (aggregate "ALL" cells excluded). Single agent;
the web app could change (a re-crawl is one command: `python3 crawl_opt.py opt_groups_new.jsonl opt`).

## Novelty
S1 itself does not publish an open-instance list or count; no later work found that re-solves the set (S11-S13).
Novelty class (§10): literature identification / data re-analysis (an instance-status census), not a new result.

## Caveats and open questions
Instances counted as unsolved by S1 include memory-limit and third-party "inconsistency" cases. The union of solved
instances across methods is not identifiable per instance; the authors (S1) have the per-instance logs.

## Provenance
claude/jolly-faraday-7qhvlh, 2026-10-03, deep-dive agent. Reproduce: `cd work/A0_benchmark_data && python3 analyze_open.py`.
Disclosure status: private.

## Promotion
Not promoted.
