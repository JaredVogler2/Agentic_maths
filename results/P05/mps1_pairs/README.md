# {2,3}-covers: IRDCS whose classes all have 2 or 3 points (P05 side work, MPS question (1))

Write-up: `research/P05_MPS1_EXPLORATION_2026-10-02.md` §5. A class with h points and modulus d has
(h + 1)d ≥ n + 1, so every {2,3}-cover of [1, n] has minimum modulus ≥ (n + 1)/4.

| file | purpose |
|---|---|
| `pairs.py` | CP-SAT model: exact cover of [1, n] by classes of 2 (or, with `h3`, 2 or 3) points, distinct moduli ≥ M |
| `scan23.py` | scan over n with `pairs.solve(n, 2, h3=True)`; output `scan23_*.jsonl` (one JSON line per n, cover included) |
| `rerun.py` | longer reruns with other seeds for the scan's UNKNOWN cases; output `rerun_*.jsonl` |
| `mintrip.py` | minimise the number of triples (exploratory; not used for any claim) |
| `lp23.py` | LP relaxation of the {2,3} model (HiGHS via SciPy; status 2 = infeasible) |
| `dfs23.c` | independent exhaustive search in C (smallest uncovered point is a first point); log `dfs23_3_40.log` |
| `export_verify.py` | exports every found cover to `certs/nNNN.json` (`[residue, modulus]` format) and checks it against the literal definition |
| `linsearch.py`, `runsearch.py` | searches for covers with linear structure (negative, exploratory) |

Verification of `certs/`: `python3 export_verify.py`, then
`python3 ../../../verifiers/p05_verify.py --min-modulus 2 certs/nNNN.json` and the C verifier
`verifiers/p05_verify.c` on every file. All accepted.

Status (2026-10-02): a {2,3}-cover exists for every 65 ≤ n ≤ 202 (170 covers in `certs/`; the n = 161..240 scan was stopped at n = 202,
to bound the run). None exists for n ≤ 64 with n ≡ 0 (mod 4) or for n ≤ 33 with n ≡ 0, 1 (mod 4), or for
n ∈ {4..10, 14, 15} (CP-SAT; `dfs23.c` confirms every n ≤ 35 independently).
