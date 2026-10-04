# F04 Local search over O4 integer instances (β* ≤ 8, n ≤ 7) finds nothing above 4/3 (negative)

Opportunity: PS-L005 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Negative search, exact domain: m = 4; integer matrices with entries in [0, B] and β* ≤ B; B = 7 with
n ∈ {4, 5, 6, 7} and B = 8 with n ∈ {4, 5, 6}; 2 seeds per (n, B), 14 runs, all complete (the planned sweep over B = 9..12 and n = 7 at B = 8 was
stopped at about 06:40 UTC to free the core for the exhaustive A2 run); 25,000 Metropolis iterations per run; score C*/β* + 0.03·(total work)/(4B);
20% of restarts from a scaled W(3) seed. 217,925 candidate evaluations in the completed runs. The best ratio
found is 4/3 (C* = 8, β* = 6, the W(3) structure with an idle or near-idle fourth machine). No instance with
C*/β* > 4/3 was found. Status: empirical (a heuristic search proves nothing about the domain; the B = 7 slice is
covered exhaustively by F03).

## Evidence
`work/A1_hillclimb/hillclimb.py`, `run_production.sh`, `runs/m4_*.jsonl` (per-run best trajectory and summary),
`verify_best_output.txt`.

## Verification
`verify_best.py`: the best instance of each of the 14 runs was re-checked: its stored CP-SAT schedule passes the
definition-level checker at the stored C*, β* is recomputed, and the independent DFS oracle confirms feasible at C*
and infeasible at C* − 1 ("instances certified: 14"). Validation on m = 3 (known ρ(3) = 4/3): the unseeded search
reached 4/3 in 1 of 3 runs at n = 4, B = 6 and only 11/9 in 2 runs at n = 5, B = 9, so the search is weak and its
failure to exceed 4/3 at m = 4 is weak evidence.

## Novelty
Novelty class: negative search (no new result). No published computational search for m = 4 was found (F01).

## Caveats and open questions
The seeded restarts bias the search towards W(3)-like instances. A stronger search (structured families, larger B,
real-valued parametrisations solved by LP over a fixed schedule skeleton) was not run.

## Provenance
Agent run 2026-10-04, branch claude/jolly-faraday-7vsbpx. Reproduce one run:
`cd work/A1_hillclimb && python3 hillclimb.py --m 4 --n 5 --B 8 --iters 25000 --seed 1 --restart 1500 --seedfrac 0.2 --out runs/x.jsonl`.

## Promotion
Not promoted.
