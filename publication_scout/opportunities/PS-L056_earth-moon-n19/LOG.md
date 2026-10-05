# PS-L056 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-02 (claude/admiring-einstein-q6xsvj; folder created)
- **Did:** attacked P03 leaf 16.
  - A five-line lemma gives α(J) ≤ 3.
  - Exact pipeline: 1,522 α = 2 bases (geng); 500,000 12-vertex cores (SMS, and separately geng + C over
    5.4 × 10^9 graphs); 42 α = 3 bases; exact attachment of the last triple.
  - Independent referee agent.
- **Found:**
  - F01: leaf 16 has no counterexample (0 extensions of 1,564 bases).
  - Sensitivity: without K9-freeness, every α = 3 base extends.
- **Negative results:**
  - Plain SMS on 18 vertices, the packing case split and the direct α = 3 SMS all stalled.
  - Leaf-11 SMS (fixed K6 ∨ C5, strong counting constraints) gave no answer after 5 h.
- **Commits:** cd1aaa9 … (branch `claude/admiring-einstein-q6xsvj`).
- **Next:** leaf 11 by exact colouring clauses over fixed G[W ∪ I] (plan in `research/P03_LEAF16_ALPHA3_2026-10-02.md`).

## 2026-10-03 (claude/jolly-faraday-jywcwv; finish-and-primary run on leaf 11)
- **Did:**
  - Novelty refresh (15 min): Szeider arXiv:2609.28102 still v1 (α <= 2 only), EpsilonPhoenix still <= 18, Epoch AI
    open-problem page lists only 9 <= χ <= 12; no 19-vertex claim (`literature/novelty_refresh_20261003.md`).
  - A4 on leaf 11 (`work/A4_leaf11_exact/`): counting gives G[W ∪ I] = K8 − I-triangle − M, |M| <= 5; 299 orbits
    under S5 × S3; one exact SAT instance per orbit (5 rigid colourings of K6 ∨ C5 × colourings of G[W]).
  - Cross-checks: independent CEGAR code (`verification/leaf11_cegar_verify.py`), DRAT proofs (CaDiCaL + drat-trim),
    orbit coverage by generator closure, setup facts by brute force, positive and negative controls.
- **Found:** F02: **all 299 cases UNSAT** (3,914 CPU-s). CEGAR re-run: 200 cases, all UNSAT; DRAT: 299
  proofs verified. Leaf 11 is empty, so both finite leaves of the order-19 reduction are closed (conditional).
- **Negative results / notes:**
  - Without twin-row symmetry breaking case 0 took 132 s (23 s with it); the CEGAR code without row symmetry did
    not finish case 0 in 12 min (restarted with row symmetry, descending order).
  - A DRAT "negative control" that deleted 2,000 colouring clauses still verified: the proof does not use those
    clauses (the formula stays UNSAT); replaced by the deletion of all colouring clauses, which is rejected.
  - Two `pkill -f` calls killed the calling shell; the affected shard process kept running and its output was
    complete (overlap checked by `collate.py`).
- **CPU:** about 1.1 h (A4) + 1.2 h (DRAT, 299 cases) + 1.4 h (CEGAR, 200 cases) + small checks, on <= 2 cores.
- **Commits:** none by this agent (the orchestrator commits).
- **Next:** see STATUS.md "Next gate" (referee of leaf 11, CEGAR on the remaining 99 cases, t = 12/15
  audit, n <= 18 and α <= 2 inputs, assembled write-up).

## 2026-10-03 (orchestrator, claude/jolly-faraday-jywcwv, 08:30–09:35 UTC)
* Resumed the independent CEGAR cross-check (`verification/run_cegar.sh cegar_results.jsonl`, descending order): 223 of 299
  leaf-11 orbits now have two agreeing code bases (all UNSAT); cases 1–76 (|M| ≤ 4) remain for the second code base
  (each takes ~2–5 CPU-min). All 299 have DRAT-checked UNSAT from the first code base. Resume with the same command.
* No referee agent yet for leaf 11 (usage cap); still correlated agent evidence only.

* 2026-10-03 run claude/jolly-faraday-v7iv3b: referee audit of research/P03_N19_T12_T15_PROOF_DRAFT.md (red_team/T12_T15_AUDIT_2026-10-03.md): REPAIRABLE_GAP (wording only, G1–G4 + citation N1; repairs written), both hand proofs correct; independent SAT encoding UNSAT for K2 ∨ DG(7)_1..3 and all 10 SMS bases with positive/negative encoding controls. CEGAR cross-check of leaf-11 cases 1–76 run in two shards (see STATUS).
* 2026-10-03 run claude/jolly-faraday-v7iv3b (later): CEGAR cross-check completed for all 299 leaf-11 cases (0 SAT, 0 disagreements; 300 records, 1 duplicate consistent). Repaired t=12/15 proof written as manuscript/T12_T15_PROOF_v2.md (G1–G4, N1; new exact g4_check.py). No ladder change (chain still has unaudited inputs: n<=18 claim, alpha<=2, human audit).

## 2026-10-05 — randomized second audit
- Seed: `2026-10-05T03:52:10Z|PS-L021,PS-L056,PS-L077`; SHA-256 `bb676212634e85a7edcd0e6e28d7ec710038181d29f7079fa65c3481031c1f15`. Draw set: PS-L021, PS-L056, PS-L077. Selected PS-L056; no redraw.
- Re-audited repaired T12/T15 v2 against the four prior repair items: PASS; no new gap in repaired scope.
- Fresh source check: Szeider arXiv:2609.28102 (2026-09-23) supplies the independence-number dependency and has a Lean/certificate package on Zenodo.
- Ladder 5 -> 6. Next: clean-checkout verifier and end-to-end n<=18 dependency audit.
