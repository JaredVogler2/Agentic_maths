# P05 least lengths: an independent cross-check by exact LP probing

Scheduled run of 2026-10-02 (session on branch `claude/admiring-einstein-wrpla0`). This is a P05 side result, not part
of the frozen P05 theorem package (`a2b0b34`). No human review yet.

This run worked in parallel with the parity-cut run (`research/P05_PARITY_CUT_2026-10-02.md`, PR #116), which settled
the same open entries first. Its results are therefore a **second, independent proof**. The method is different, and
neither the code nor the certificates are shared. Notation as in `research/P05_MINMOD_LOWER_BOUND_2026-09-27.md` §B.

## Summary

| # | result | label |
|---|---|---|
| P1 | **Exact LP probing** (`probe_exact.py`). A non-existence certificate made only of weak-LP-duality steps, checkable in exact arithmetic without an LP solver. Independent checker: `audit/probe_check_independent.py`. | method; soundness argument below |
| P2 | **No IRDCS of [1, n] with all moduli ≥ M for (M, n) = (17, 64), (32, 122), (40, 153)**, by probing certificates. With the covers of length 123 and 154, this re-proves **L(32) = 123** and **L(40) = 154** independently of the parity cut. | `VERIFIED_FINITE_RESULT` (two checkers) |
| P3 | **L(M) for M = 42, 44, 45, 47, 48, 49, 50, 51 = 161, 169, 173, 181, 184, 188, 192, 196**, found independently by `sweep_probe.py`. All eight agree with the parity-cut table. The covers in `probe_crosscheck/certs/` are different from main's covers and were accepted by the Python and C verifiers. | `VERIFIED_FINITE_RESULT` (agreement of two independent runs) |
| P4 | The lower-bound steps n < LP threshold for M = 41..50 were re-checked by `audit/lp_recheck_independent.py`: 1,282 instances, all with a positive exact gap (`audit/lp_recheck_independent_41_50.jsonl`). This duplicates the parity-cut run's re-check of the same range. | `VERIFIED_FINITE_RESULT` |

## The probing certificate

Let A be a set of allowed classes. Initially A is every class (a, m) with M ≤ m and at least two points in [1, n].

* **Elimination step.** Fix c = (a, m) ∈ A. The *residual instance* has:
  * the points of [1, n] outside c;
  * the classes of A that are disjoint from c and have modulus ≠ m.

  Suppose its LP relaxation is infeasible, witnessed by rational weights w with
  Σ_x w(x) − Σ_m′ max(0, max over residual classes of modulus m′ of Σ_{x ∈ class} w(x)) > 0 (Lemma 1, weak duality).
  Or suppose some residual point lies in no residual class. Then no cover by classes of A contains c, so c can be
  removed from A.
* **Root step.** After a round of eliminations, if the LP over [1, n] and the remaining A is infeasible (the same kind
  of certificate), no cover exists.

The certificate is the ordered list of eliminations with their weight vectors, followed by the final vector.
`probe_exact.py --check` re-verifies it. `audit/probe_check_independent.py` re-derives the classes from the definition,
shares no code with the generator, and accepts all three certificates. It rejects a copy of the (17, 64) certificate
whose final vector was replaced by zeros. As a soundness smoke test, probing does **not** close the feasible instance
(17, 65): it makes 66 eliminations, then reaches a fixpoint.

| (M, n) | eliminations | classes left | time | certificate |
|---|---|---|---|---|
| (17, 64) | 738 | 150 | 12 s | `probe_N064_M017.json.gz` |
| (32, 122) | 2,406 | 819 | 205 s | `probe_N122_M032.json.gz` |
| (40, 153) | 4,957 | 115 | 284 s | `probe_N153_M040.json.gz` |
| (64, 246) | **not closed**: 4,911 in round 0, then 1 in round 1 (near fixpoint; 8,201 classes left) | | ~95 min, stopped | `probe_crosscheck/logs/probe_246_64.log` |

Each case closed after one round. For comparison:
* (17, 64) previously needed a 22,778-node branch-and-bound tree;
* at (32, 122) the plain branch-and-bound ran 409,063 nodes in one hour without finishing
  (`probe_crosscheck/logs/bb_122_32.log`), and CP-SAT (2 workers, 3600 s) returned UNKNOWN
  (`probe_crosscheck/logs/cpsat_122_32.log`).

The idea came from CP-SAT's log at (40, 153). With linearization level 2 and one worker, CP-SAT proves infeasibility
in 0.6 s with zero conflicts, i.e. by root probing plus cuts. Probing with LP (rather than propagation) is the exact,
checkable analogue.

**Relation to the parity cut.** The parity cut closes each of these instances with a single {0, ½}-Chvátal–Gomory
certificate, so it is shorter and more general. Probing is a different argument: it uses only LP duality and no parity.
Both methods close (17, 64), (32, 122) and (40, 153), so these three gaps are robust to the choice of exclusion
method. **At the fourth gap, (64, 246), probing fails.** One round removes 4,911 classes, and the second round removes
only 1. There, 245 of the GLOP solves returned `MPSOLVER_ABNORMAL`; these were treated as "no elimination", which is
sound. The parity cut closes it with one certificate. So the parity cut is strictly stronger here, and (64, 246) rests
on the parity certificate alone (`parity_N246_M064.json`, two checkers). An independent proof of it is still
wanted: a probing run with an exact or more robust LP solver, or SCIP + VIPR (`vipr_minmod.py`).

## The sweep (M = 41..52)

`sweep_probe.py` proceeds as follows for each M and each n from M + 1 upwards:
1. try an exact LP dual on the whole instance;
2. at and above the LP threshold, try probing (5 rounds);
3. then try `bb_progress.py` for 900 s as a cover search.

| M | 41 | 42 | 43 | 44 | 45 | 46 | 47 | 48 | 49 | 50 | 51 | 52 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LP threshold | 157 | 161 | 165 | 169 | 173 | 177 | 181 | 184 | 188 | 192 | 196 | 200 |
| this run | no cover found | **161** | no cover found | **169** | **173** | no cover found | **181** | **184** | **188** | **192** | **196** | no cover found |
| parity-cut run (main) | 157 | 161 | 165 | 169 | 173 | 177 | 181 | 184 | 188 | 192 | 196 | 200 |

Probing never closed a threshold instance in this range, which is consistent with main's finding that these are not
gap instances. Where this run found no cover, the plain branch-and-bound is a weaker construction heuristic than main's
`bb_parity.py`. So did `template_free.py` and the one-defect template (logs: `probe_crosscheck/logs/tf_open.log`,
`probe_crosscheck/template_defect_wrpla0.jsonl`).

## Artifacts (`results/P05/minmod_lower_bound/`)
* Tools: `probe_exact.py`, `audit/probe_check_independent.py`, `sweep_probe.py`, and `bb_parallel.py`. The last is a
  parallel, checkpointed driver for `bb_exact.py`; it reproduces the (17, 64) tree exactly (22,778 nodes, 18,850 LP
  leaves, 4 empty leaves).
* Certificates: `probe_N064_M017.json.gz`, `probe_N122_M032.json.gz`, `probe_N153_M040.json.gz`, and
  `probe_crosscheck/certs/` (covers).
* Data and logs: `sweep_probe.jsonl`, `sweep_probe.log`, `probe_crosscheck/logs/`, and
  `audit/lp_recheck_independent_41_50.jsonl`.

## Suggested use
For an expert reviewer of the least-length table, P2 gives a second, parity-free proof of every integrality gap
excluded so far. It needs only Lemma 1 (weak LP duality) and the elimination argument above.
