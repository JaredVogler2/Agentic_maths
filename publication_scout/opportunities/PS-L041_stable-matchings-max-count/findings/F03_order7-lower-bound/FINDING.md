# F03 An order-7 stable marriage instance with 85 stable matchings (published best: 81)

Opportunity: PS-L041 · Date found: 2026-10-03 · Label: `CANDIDATE_CONSTRUCTION` · Track(s): P

## Claim
The instance in `instance_n7_85.txt` (7 men, 7 women, complete strict preference lists) has exactly 85 stable
matchings. Hence M(7) >= 85, where M(n) is the maximum number of stable matchings of a stable marriage instance of
order n (OEIS A357269). The best lower bound we found published is 81 (Ong, Ang, Ho, Eilers, Marks, Buzi 2025, OEIS
A357271 linked file a357271_1.txt, improving Thurber's 71). Computationally certified (exhaustive count over all
5040 perfect matchings); not yet red-teamed.

## Evidence
* Instance: `instance_n7_85.txt` (plain text; men's lists then women's lists, 1-indexed, best first).
* The 85 stable matchings: `instance_n7_85_stable_matchings.txt` (man i -> woman, one matching per line).
* A second, different witness with 83: `instance_n7_83_superseded.txt` (+ `_stable_matchings.txt`).
* Found by `work/A1_backtrack_sa/sa.c` (simulated annealing over profiles, score = #stable + 0.1 * #matchings with
  exactly one blocking pair). 85: run `./sa 7 702 2000000 6 0.1 2 0.2 runs/n7_b`, restart 2, random start, seed 702
  (log `work/A1_backtrack_sa/runs/n7_b.log`; snapshot `runs/n7_b_best_85_snapshot.txt`). 83: run
  `./sa 7 701 2000000 10 0.1 2 0.2 runs/n7_l0.1`, restart 0. All 18 random-start restarts of 2-3M moves (three runs)
  ended at 74-85: 83,75,74,75,82,78,81 / 78,82,85,81,82,82 / 79,81,77,82; plus 82 in a 200k-move calibration run.
  So 85 is a rare outcome and better instances likely exist.
* Structure: the instances are not Latin (neither ranking table is a Latin square). For the 83 instance the
  man-optimal and woman-optimal matchings differ by a single 7-cycle (as in the Ong et al. 81 instance).

## Verification
* `python3 verification/check_claims.py`: a brute force written inside the checker (all 5040 permutations, every
  man-woman pair tested against the definition) gives 85 (and 83 for the second witness); the rotation-lattice counter `verification/smp.py`
  (Gale-Shapley + rotation elimination, each reached matching re-checked) gives the same.
* `python3 verification/verify_all.py`: the two counters agree on 923 random instances and on all published instances
  (81 for Ong n=7, 61 for the A351413 Latin n=7, ...); planted blocking pairs are detected (400/400); malformed
  instances rejected.
* The search used a third, compiled backtracking counter (C), which also reported 85 / 83.
* Caveat: all three counters were written by the same AI agent in one session (correlated evidence). Counting the
  stable matchings of a 7x7 instance is elementary, so the residual risk is mainly in instance transcription and the
  reading of the definition (complete lists, strict preferences, no ties: same as OEIS A357269).

## Novelty
§9.6 openness check, 2026-10-03, in the discovery's terms: OEIS searches "1,2,3,10,16,48,82", "48,83,268",
"16,48,85", "48,85,268", "stable matchings 85",
"83,268,388", "stable matchings 83" found nothing; A357271 revision history (#23, May 2025) shows the Ong et al. file
as the latest change and a reviewer's suggestion to create a new "improved bounds" sequence (none found under
"48,81,268,365" or "81,268,365,1000,1690"); web search for order-7 / 7 men maxima found no value above 81. arXiv API
searches for "number of stable matchings" (newest: Ishida 2026, arXiv:2607.10306, group templates) show no small-n
records. Not checked: the Ong et al. poster (JSTOR), Eilers' unpublished manuscript, Thurber 2002 full text,
private communications. Novelty class (§10): new result (an improved lower bound), pending red team and expert /
bibliographic confirmation; a lower-bound improvement of 4 is minor on its own.

## Caveats and open questions
A short annealing run found it, so better order-7 instances likely exist; the true M(7) is unknown. The value is a
lower bound only. An OEIS-style improvement is a public action and needs owner authorization (§3.4).

## Provenance
PS-L041 probe agent (Claude, AI), 2026-10-03, branch claude/jolly-faraday-hmxakl. Reproduce: `python3
verification/check_claims.py`. Provenance class: AI-core (search designed and run by the agent). Disclosure status:
private.

## Promotion
Not promoted. Together with F04 it may form one small contribution ("improved lower bounds for odd orders by
annealing with a near-stability tie-breaker"); decide after the red team.

## Red team note (2026-10-03)
Independent recount by the red team, with code in red_team/ (DFS with blocking-pair pruning, plus C brute force over all n! matchings): the count is confirmed. Statement fidelity checked against A357269. No prior collision found. Labels unchanged. See red_team/RED_TEAM_REPORT_2026-10-03.md.
