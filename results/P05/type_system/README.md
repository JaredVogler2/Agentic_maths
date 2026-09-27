# Type-system lane-template search (P05 / MPS question (1))

Exploratory; see `research/P05_TYPE_SYSTEM_BARRIER_2026-09-27.md` for the statement, method and results.

| file | contents |
|---|---|
| `typesys.py` | types given by capped (v2, v3) patterns and a lower bound; CP-SAT template model |
| `typesys_q.py` | the same with residue cosets mod 5 |
| `exact_fixpoint.py` | sound greatest-fixed-point driver for `typesys` (drops only on INFEASIBLE) |
| `exact_fixpoint_gen.py` | the same driver, generic in the type module (`python3 exact_fixpoint_gen.py 12,36,72 typesys_q fpq5 10`) |
| `fp_exact.{log,txt,pkl}` | valuation library: drops with statuses; 14 survivors with templates |
| `fpq5.{log,txt,pkl}` | residue library: drops with statuses; 10 survivors with templates |
| `run_fixpoint.py`, `fp1.{log,txt,pkl}` | first run, which also dropped on timeouts (same survivors as `fp_exact`) |
| `check_templates.py` | CP-SAT-free re-check of every surviving template |
| `base.py` | small CP-SAT search for an IRDCS with a modulus predicate (spot checks only) |

Spot checks with `base.py` (30 s per n, not archived as certificates):
* IRDCS with every modulus ≡ ±1 (mod 5): INFEASIBLE for n ∈ {30, 40, 50, 60, 70}; UNKNOWN at 80, 90;
* IRDCS with every modulus ≡ ±2 (mod 5): the same pattern;
* IRDCS with no modulus divisible by 3 and none equal to 2: INFEASIBLE for n ≤ 35 (sampled every 3), SAT for sampled n in
  [38, 77], UNKNOWN at 100 and 130 (20 s).
