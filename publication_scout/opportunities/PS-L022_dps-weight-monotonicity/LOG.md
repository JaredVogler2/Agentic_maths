# PS-L022 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (claude/jolly-faraday-49ssgh)
- Did: repaired the folder stranded by the interrupted run claude/jolly-faraday-lg4yrx (checkpoint commit 0c45161a),
  which produced deep_dive.md, literature/, work/A0-A4, verification/ and findings F01-F06 but left
  opportunity.json (no findings, ladder 0), README.md, STATUS.md and LOG.md as stubs. Read every FINDING.md, PROOF.md
  and the logs/outputs. Wrote an independent re-check `verification/recheck_2026-10-03.py` (output
  `recheck_2026-10-03.out`; pure Python fractions, written from the DPS/FMI definitions, no project imports; exact
  derivatives by implicit differentiation, not the adjoint formula; own truncated CTMC; textbook preemptive-priority
  formula). Re-ran the project checkers that run without numpy/sympy/python-flint (none of these is installed here).
  Filled opportunity.json (6 findings), README.md, STATUS.md (frozen statement quoted from deep_dive.md/S2, kill
  criteria pre-registered now, next gate, level history 0 → 3).
- Found (what reproduces):
  - F01: own CTMC agrees with FMI (3 instances, 3.3e-11); Osipova Fig. 2 T^PS = 3.8752 and c-mu priority 3.7229;
    VAB Ex. 6.3 r = 200 values 7.106 / 5.642 / 6.038 with E[N] = 9 at r = 1 and monotone in r; M = 2 closed-form
    derivative exactly equal to the implicit derivative on 200 random rational instances. Not re-run:
    validate_fmi.py and ctmc_check.py (numpy missing). Discrepancy noted: the committed validate_fmi.out reports
    442 checks (V1-V6), FINDING.md says 532 including V7; the V7 run output is not in the folder.
  - F02: all three exact y_1 - y_2 values (-6/149, -29003/2214200, -30/1729) and positive derivatives reproduced
    exactly.
  - F03: check_m3_proof_steps.py PASSED (599 instances, 149 negative controls); Step-6 identity re-proved (64-point
    grid for a degree-3 identity). The proof logic itself was not red-teamed in this run.
  - F04: certificate logs show 0 negative coefficients for M = 3 (13 polynomials) and M = 4 (37) in both the
    sympy-ring and the python-flint implementation (so the "second CAS still to do" caveat in FINDING.md is stale
    for M = 3, 4); neither expansion could be re-run here (packages missing). check_certificate_consistency.py 3
    and 4 PASSED. M = 5 (the outcome FINDING.md says is recorded here): sympy-ring run killed after ~6 CPU-min while
    computing det; python-flint run reached 27 of the 81 polynomials (all with 0 negative coefficients) and then
    stopped without a final line, so M = 5 is NOT certified.
  - F05: grid_check.py 3 and 4 regenerate JSON identical to the committed files (same SHA-256 of values, 0
    violations); the independent re-check recomputed both grids (M = 3: 4,320 values, 7,200 comparisons; M = 4:
    37,500 values, 90,000 comparisons; 0 violations). Float searches not re-run.
  - F06: own float spot check of Conjecture R at M = 5 (300 instances, 24,000 values) found no negative value
    (minimum relative value 0.047; random sampler, not adversarial).
  - Exact random sign check: 300 / 150 / 40 instances (M = 3 / 4 / 5), 1,210 exact partial derivatives, all >= 0.
  - Labels: all six FINDING.md labels are supported by their artifacts; none lowered. `work/SEARCH_LEDGER.md`,
    referenced by F05, does not exist.
  - Correlated evidence: the re-check was written by the same model family (Claude) as the original work.
- Commits / CI: none by this agent (the orchestrator commits). No CI workflow.
- Next: owner reads S1/S4; separate red team of F03/F04 and the shared reduction; re-run the M = 4 expansions with
  sympy and python-flint installed; decide whether to finish M = 5 with python-flint (the partial run took about 6 minutes for 27 of 81 polynomials).

## 2026-10-03 — run claude/jolly-faraday-49ssgh (wave 2)
- Red team of PROOF.md Steps 1–6 (own exact checker with dual-number derivatives and no project imports; 9,000 cuts;
  negative controls): SURVIVES. Three wording issues, none load-bearing. M = 3, 4 certificates re-run with sympy and flint:
  logs identical. Report: `red_team/REDTEAM_PROOF_2026-10-03.md`.
- M = 5: 81/81 certificate polynomials non-negative (flint, 1,466 s) → new finding F07 (`PROOF_DRAFT`, one implementation).
- Openness audit (`literature/OPENNESS_AUDIT_2026-10-03.md`): S1 and S4 are closed access. S1 snippets say "Conjecture 1 is
  still open" and show no ordering of the weights, so S1 probably states the unordered variant (fidelity risk for F03/F04/F07).
  Process note: one Unpaywall call sent the owner's account e-mail as the `email` parameter; later calls used a placeholder.
- Level 3 → 4.
