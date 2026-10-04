# F02 Baseline reproduced: 70 best-known solutions verified exactly (IOLab instance version); set A optima reproduced

Opportunity: PS-L069 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P, O
(Corrected 2026-10-03 by the finalizer after red-team issues I4, I5, I6 and I8.)

## Claim
All statements here are about the **IOLab JSON instance version** (github.com/iolab-uniud/hhcrsp commit d4b8e9b), in
which the distances are rounded to 3 decimals. That version is not the original Mankowska data; see F04.

(a) All 70 IOLab best-known solutions are feasible for the definition in Montemanni et al. (2025) Sec. 3 on the IOLab
instances. Their costs, recomputed exactly in rational arithmetic, agree with the published MN-SA values to the printed
0.1. Under the original Mankowska distances, all 40 A-D best-known solutions violate some travel-time constraint, each
by less than 0.0005 (F04).

(b) For all 10 set-A instances (10 patients), CP-SAT, HiGHS and SCIP report the same optimum, equal to the IOLab
solution cost. Two formulations were used: a circuit-based CP model and a big-M arc MILP.
- These are solver-reported optima, not certified ones.
- The two formulations share the data loader `load()`, so a loader bug would not be caught by their agreement.
- Checks independent of the loader: the IOLab costs, the official validator, and the red team's separately written
  CP-SAT model and checker.

## Evidence
- Data and solutions: `work/data/iolab_solutions_checked.txt`; `work/A1_cpsat_compact/results_A_mip.jsonl`;
  `work/A1_cpsat_compact/sols/`.
- Re-check command: `bash verification/verify_all.sh`. Output from the finalizer's re-run is in
  `verification/verify_all_output.txt`: 84 solutions checked, 84 feasible; 158 mutants tested, 158 rejected.

## Verification
- **Discovery checker.** `verification/check_solution.py` is standard library only, uses exact rationals and shares no
  code with the models.
  - The red team found that the original version accepted the same caregiver in two routes (adversarial case M9) and
    did not check `departure_time` (case M6).
  - The finalizer added both checks on 2026-10-03, plus a duplicate-caregiver mutant class. The mutation suite now
    rejects 158 of 158 mutants of the 20 A/B solutions (it was 138 of 138 before the new class).
  - The red team's 14 adversarial cases are now all judged correctly; they were 12 of 14 before
    (`verification/adversarial_rerun_after_fix.txt`).
  - All 84 committed solutions still pass.
- **Official validator.** The IOLab validator (commit d4b8e9b) accepts the 10 CP-SAT set-A solutions with the same
  total_cost to 1e-12.
- **Red-team replication (blind).**
  - `red_team/replication/rt_check.py` is an independent exact checker. It finds 70/70 IOLab best-known solutions
    feasible with costs equal to 6 decimals, and 14/14 of the discovery's CP-SAT solutions feasible.
  - `rt_cpsat.py` is an independently written CP-SAT model. It gives identical scaled set-A optima (e.g. A1 654596).
- **Correlated-verification caveat.** Every implementation here was written by agents of the same model family. The
  three solvers are independent codes, but two of them share one formulation and loader. The red-team CP-SAT model is
  the same solver family and model family as the discovery's.
- **Model exactness** (`work/A1_cpsat_compact/hhc_model.py` docstring).
  - The TU argument for integer times holds, including the negative dmax arcs.
  - The original horizon proof was flawed. It has been replaced by the valid bound "start <= max l + 3*UB_BKS <= H",
    which holds on 70/70 instances (`red_team/replication/horizon_check.txt`).

## Novelty
Novelty class (§10): rediscovery. These are known values; no novelty is claimed.

## Caveats and open questions
- There is no optimality certificate (VIPR or proof log) for (b).
- Set A is trivial: every solver solves each instance in under 6 s.
- The "x1000 scaling is exact" check (1,531,354 numbers) is exact only for the IOLab rounded data.

## Provenance
claude/jolly-faraday-03q2px, 2026-10-03. Reproduce: `bash verification/verify_all.sh`.

## Promotion
Not promoted.
