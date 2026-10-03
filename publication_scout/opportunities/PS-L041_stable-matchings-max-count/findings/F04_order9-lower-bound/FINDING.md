# F04 An order-9 stable marriage instance with 388 stable matchings (published best: 365)

Opportunity: PS-L041 · Date found: 2026-10-03 · Label: `CANDIDATE_CONSTRUCTION` · Track(s): P

## Claim
The instance in `instance_n9.txt` (9 men, 9 women, complete strict lists) has exactly 388 stable matchings, so
M(9) >= 388. The best published lower bound we found is 365 (Ong et al. 2025, OEIS A357271 file; previously 330,
Thurber 2002 via A357271). Computationally certified (exhaustive over all 362880 perfect matchings); not yet
red-teamed.

## Evidence
* Instance `instance_n9.txt`; its 388 stable matchings `instance_n9_stable_matchings.txt`.
* Found by `work/A1_backtrack_sa/sa.c`, run `./sa 9 901 600000 1 0.05 1.0 0.2 runs/n9_fromong
  ../../reproduction/instances/ong2025_n9.txt` (annealing started from the published 365 instance; seed 901); log
  `work/A1_backtrack_sa/runs/n9_fromong.log`. So it is a local modification of the Ong et al. instance, not an
  independent construction.

## Verification
As for F03: `python3 verification/check_claims.py` (independent brute force over 9! matchings: 388; lattice counter:
388; C search counter: 388). `verification/verify_all.py` PASS (negative controls, cross-checks). Correlated-evidence
caveat as in F03.

## Novelty
Same §9.6 check as F03 (2026-10-03): OEIS "83,268,388", "268,388", "stable matchings 388": nothing relevant.
Novelty class (§10): new result (improved lower bound), pending red team and bibliographic confirmation. It is derived
from the published 365 instance, which must be credited.

## Caveats and open questions
Lower bound only; derived by local search from a published seed. A longer run would probably improve it.

## Provenance
PS-L041 probe agent, 2026-10-03, branch claude/jolly-faraday-hmxakl. Reproduce: `python3 verification/check_claims.py`.
Provenance class: AI-core. Disclosure status: private.

## Promotion
Not promoted (see F03).

## Red team note (2026-10-03)
Independent recount by the red team, with code in red_team/ (DFS with blocking-pair pruning, plus C brute force over all n! matchings): the count is confirmed. Statement fidelity checked against A357269. No prior collision found. Labels unchanged. See red_team/RED_TEAM_REPORT_2026-10-03.md.
