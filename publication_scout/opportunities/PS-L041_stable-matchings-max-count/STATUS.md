# PS-L041 status

Track(s): P · Ladder level: 4 · Label: `CANDIDATE_CONSTRUCTION` · Status: active · Role: exploratory (high-ceiling probe)
· Lead class (brief §5.1): discovery expensive, verification cheap (explicit instances); exact value blocked by scale
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** OEIS A357269: "Maximum number of stable matchings in the stable
marriage problem of order n." DATA 1, 2, 3, 10, 16. "Finding a(n) (denoted f(n) in the literature) is a research
problem posed by Knuth in 1976 and reiterated by Gusfield and Irving in 1989." Lower bounds: OEIS A357271 ("Lower
bounds ... based on composing smaller instances"; "a(6), a(8), a(10), a(12), and a(16) are also conjectured to be
exact") and the Ong et al. 2025 file (lb(7)=81, lb(9)=365, lb(11)=1690, lb(13)=7123, lb(15)=27059). Standard model:
n men, n women, complete strict lists, stability = no blocking pair.

**Why an agent can win here (§5):** explicit instances are verified in seconds (lever 1); a compiled annealer with a
near-stability tie-breaker beat the published odd-order bounds within minutes (F03, F04).

**Strongest prior art (with inspection level):** OEIS A357269/A357271/A351413/A368419 (full text, 2026-10-03); Ong et
al. 2025 instance file (full text); Thurber 2002 (metadata); Ishida 2026 arXiv:2607.10306 (abstract).

**Attack strategies:** A1 simulated annealing (C): done for n = 4..9, 11; A2 regular-group exhaustive: n <= 7 done;
A3 composition: only reproduced (G(8) = 268); A4 CP-SAT ">= K stable matchings": calibrated n <= 5, n = 6 K = 49
UNKNOWN at 600 s. Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** (1) KILL the lower-bound line if a source dated before 2026-10-03 gives
order-7 >= 85 or order-9 >= 388 (rediscovery); (2) FALSIFIED if the red team's independent count of F03/F04 differs;
(3) PARK the M(6) line after one more run if neither the rotation-poset reformulation nor a proof-logged M(5) = 16
SAT run succeeds; (4) the lower-bound line on its own is a minor contribution: if a further run does not either push
odd orders substantially (e.g. n = 11, 13) or find structure (a family), PARK it as an OEIS-update item for the owner.

**High-ceiling budget and milestones (brief §8.5; campaigns only):** not a campaign (probe).

**High-value signal (brief §9.6):** 2026-10-03, F03 (order 7: 85 > 81) and F04 (order 9: 388 > 365); next milestone:
red-team recount + statement fidelity, then a search for a family (n = 11, 13, 15) or an exact method for M(6).
(Signal of the "certified object beats the best known value" type; the improvements themselves are small, significance
about 3; M(6) itself remains untouched.) MASTER_STATUS.md / daily report lines are left to the orchestrator.

**Evidence so far (files in this folder, checkers, CI runs):** `verification/check_claims.py` (3 claims, OK; output `verification/check_claims.out`);
`verification/verify_all.py` (V1-V4 PASS, outputs `verification/verify_all.out`); `reproduction/build_baselines.out`.
No CI.

**Next gate (wave 2, supersedes the one below):** red team recounts F06 (1790, 8048, 35525, 666498) with its own
code and checks statement fidelity; a written proof that the explicit schedule S_k realises H(2k^2; k, k+1) for every
k; done when both are in this folder.

**Previous next gate (done by the red team, 2026-10-03):** red team recounts `findings/F03_order7-lower-bound/instance_n7_85.txt` (85) and
`findings/F04_order9-lower-bound/instance_n9.txt` (388) with independent code and searches for prior instances >= these
values; done when a written report confirms or refutes both counts.

**Human-only items:** any OEIS edit or contact with Eilers / the Biola group is a public action needing owner
authorization (§3.4).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness: A357269 has 5 terms (keyword more); A357271 history to May 2025; arXiv/web searches found no M(6) (deep_dive §2) |
| 2026-10-03 | 1 → 2 | baselines reproduced: all published instances (48, 61, 81, 365, 1690, 7123, 27059, 268) recounted by two counters (F01) |
| 2026-10-03 | 2 → 3 | new signal: certified order-7 instance with 85 (and a second with 83) and order-9 instance with 388 stable matchings (F03, F04) |
| 2026-10-03 | 3 → 4 | red team SURVIVES: independent DFS + C brute-force recount gives 85/83/388; controls, statement fidelity vs A357269 (red_team/RED_TEAM_REPORT_2026-10-03.md) |

## Orchestrator update 2026-10-03 ~16:20 UTC (claude/jolly-faraday-hmxakl)
Red team (separate agent, own counter/solver written without reading the discovery code; see
`red_team/RED_TEAM_REPORT_2026-10-03.md`): **SURVIVES**. Ladder 3 → 4 (survived adversarial attack). Level 5 is not
claimed: the replication was done by the same model family (correlated verification); an uncorrelated check is the
next gate.

## Wave 2 update 2026-10-03 (run claude/jolly-faraday-hmxakl wave 2, follow-up agent)
Kill criterion 4 is NOT triggered: odd orders were pushed (n = 11: 1790 > 1690; n = 13: 8048 > 7123; also n = 15:
35525 > 27059 and n = 19: 666498 > 637336) AND a family was found: the explicit "helix" swap schedule S_k
(F06), whose rotation poset is H(2k^2; k, k+1); it contains M(3), M(5), Ong's 81 and our 388. **Decision: CONTINUE**
with the concrete hypothesis "S_k realises H(2k^2; k, k+1) for all k" (verified k <= 9; proof to write) plus defect
moves (the order-7 85 is not a helix and beats it). Caveat for significance: the family's growth (about 2.07 per order
at k = 10) is below 2.28, so it improves only small odd orders (n = 9..15, 19); it does not touch the asymptotic
question or M(6). Ladder stays 4 (this agent's own checks cannot raise it; F06 is a new level-3 signal pending red team).

High-value signal: 2026-10-03, F06 (helix family; certified 1790 / 8048 / 35525 / 666498 above published bounds),
next milestone: red-team recount + proof of the family. MASTER_STATUS.md / report lines are left to the orchestrator.

## Wave 3 update 2026-10-03 (Daily Discovery run, boundary-defect task)
F09 (`findings/F09_swap-schedule-search/`, CANDIDATE_CONSTRUCTION): swap-schedule reformulation + annealing gives
certified 420 (n = 9), 1855 (n = 11), 9936 (n = 13), 37622 (n = 15), all above F04/F06 and the published bounds
(`verification/check_f09.py`: smp lattice + red-team DFS + red-team brute force for n <= 11, PASS). Boundary gadgets
on a frozen helix gave no gain (negative, recorded in F09). Pending: red-team recount (next gate).
