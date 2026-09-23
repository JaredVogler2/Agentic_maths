# P04 exploratory runs (orchestrator, 2026-09-23)

Quick, un-reviewed experiments run while the production tooling was being built.
They motivated the later work but are NOT the certified results; see
`results/P04/ledger.jsonl` and the final report for reviewed numbers.

| file | what it is | outcome |
|---|---|---|
| `quick_cpsat.py`, `sweep3.txt`, `sweep_81.txt` | plain CP-SAT exact-cover model, >=3 hits | INFEASIBLE for every n=5..81 (n<=36 in presolve); UNKNOWN at n=81+ beyond time limits |
| `probe.py`, `probe1.txt` | CP-SAT feasibility, 180 s, n=120,160 | UNKNOWN (neither solution nor proof) |
| `lp_probe.py` | LP relaxation (GLOP) | feasible for all n>=15 tested (15..300): obstruction is integral |
| `ucore.py` | deletion-minimal infeasible point sets | only points near both ends, e.g. n=20: {1,5,6,15,16,20} |
| `endsonly.py` | exact cover only on first/last thirds | still infeasible n=50..74 (slower to prove than full model) |
| `sym_probe.py` | reflection-symmetric covers | none exist even for >=2 hits (provable: n even forces modulus 1) |
| `core_probe.py`, `core_screen.py`, `core_diag.py`, `core1.txt`, `screen1.txt` | fix a Z-disjoint small-modulus core, complete by CP-SAT at n=150..300 | all tried cores infeasible almost instantly (first core isolates the lane 6 mod 8) |
| `deficit.py`, `nearsol.py`, `deficit.txt` | max packing (>=3 hits, distinct moduli) | deficit 2..4, always via the dyadic system 2,4,8,16 + a missing class of repeated modulus 16 |
| `min2hit.py`, `min2hit.txt` | over >=2-hit covers, minimise # of 2-hit classes | optimum 3..5 for every n=17..39 (never <=2); n=40 timed out |
