# PS-L071 red team 2026-10-03c: Part C (C4–C6), F05 headline, F08 secondary, F09

Independent red-team agent, run on 2026-10-04 and dated to the work block it reviews (2026-10-03c). No project code was
imported. All scripts are in `red_team/rt_2026-10-03c/`. The run used at most 2 cores and no git commands.

## Method (deliberately different from the minimal checker)

| step | minimal checker (under attack) | this red team |
|---|---|---|
| lower bound | RUR back-substitution mod chi + exact Sturm | multistart Newton in **angle** variables (mpmath, 60 digits) + **interval Krawczyk** (mpmath.iv) on a box of radius 1e-25 around each root, with pairwise box disjointness mod 2*pi (`rt_krawczyk_mp.py`) |
| upper bound | own fraction-free Buchberger, grevlex s1>c1>…; count of standard monomials | **sympy F5B** (`method='f5b'`) with variable order c1>s1>c2>s2>c3>s3; leading monomials taken from sympy and standard monomials counted by our own code (`rt_gb_f5b.py`) |
| system | built from SPEC §1 | rebuilt from the definition (P_i = sum_k b_ik sin(theta_i - theta_k), theta_4 = 0) in both scripts |

The argument: Krawczyk gives ≥ 20 distinct real nondegenerate equilibria. Distinct real angles mod 2*pi give distinct
points (s, c). D = dim_Q Q[x]/I = 20 gives ≤ 20 complex points, so the count is exactly 20, all real. Because the number
of points equals D, I is radical, so every solution is simple.

A first attempt with FLINT's C `buchberger_naive` over Z blew up in its coefficients on F05: 8.9 GB after 12 minutes. We
killed it. It gave no result either way, and the attempt is recorded here for honesty.

## Verdicts

### Claim 1: F05 has exactly 20 complex equilibria, all simple and all real. **SURVIVES**
- `rt_krawczyk_mp.py` (1500 random starts) found 20 distinct real roots. All 20 passed Krawczyk inclusion
  (K(X) is inside int X) and the boxes are pairwise disjoint. The smallest Jacobian singular value is 2.98e-5, which
  matches the SPEC's "~3e-5" near-fold warning.
- `rt_gb_f5b.py`: F5B basis of 19 elements, zero-dimensional (a pure power for each variable), **D = 20**, all inputs
  reduce to 0, in 0.8 s.
- All b_ik > 0 checked exactly from the JSON.
- The project command (`minimal_checker.py … --expect-real 20`) was rerun: exit 0, 20 real, 0 mismatches, 99.7 s. Output is in
  `rt_2026-10-03c/minimal_checker_rerun_F05.out`.
- Residual trust (stated, not a defect): neither the minimal checker nor sympy audits G ⊆ I. The minimal checker holds
  this "by construction", and sympy's `contains` checks only I ⊆ <G>. Two unrelated implementations, Buchberger and
  F5B with different variable orders, both give D = 20. This is the general Baillieul–Byrnes / BKK value, so a spurious
  basis element shrinking D is not plausible here. SPEC §2 already states the assumption.

### Claim 2: the bijection, the affine count and the dropped 4th equation. **SURVIVES**
- If s^2 + c^2 = 1 then (c + i s)(c - i s) = 1, so z = c + i s ≠ 0 and theta = -i log z exists. The map is a bijection
  mod 2*pi, so the count is affine with nothing at infinity, as SPEC §1 states.
- A symbolic sympy check with generic symbols b_ik, P_1..P_3 and P_4 = -(P_1+P_2+P_3) gives
  E_1 + E_2 + E_3 + E_4 = 0 identically.
- Gauge: fixing theta_4 = 0 is a section of the rotation action, also on complex angles. This is fine.

### Claim 3: F08 gives 20/20 real at N = 18, 20, 30 and 18 at N = 17, without proving the family. **SURVIVES**
- The frozen `family_N20.json` equals the formula at N = 20 (7860, 8140, 7840, 8140, 7860, 8160; P = (6, 9, -27)).
- Krawczyk certifies 20 distinct real equilibria at N = 18, 20 and 30, and 18 at N = 17. F5B gives D = 20 for all four.
  So N = 18, 20, 30 are exactly 20 real.
- For N = 17 our exact part gives only "≥ 18 real, ≤ 20 total". Complex multistart Newton (`rt_complex_N17.py`, not
  certified) finds all 20 points, 2 of them non-real, which agrees with 18. The folder already states that the
  "not a proof for all N >= 18" caveat is honest.

### Claim 4: the one-command gate passed locally (678 s, stages S0–S8). **SURVIVES (log and script inspected; full gate not re-run)**
- The log ends with `PS_L071_PUBLICATION_VERIFY_PASS` after stages S0–S8, 678 s in total. The per-stage counts match
  the claims: controls 16/18/16/14, b12 doubled 10, tamper drop_gb and rur rejected, family 18/20/20.
- `sha256sum -c verification/manifest.sha256` from the repo root gives 17/17 OK.
- `verify_publication.sh` uses `set -euo pipefail` and deletes stale evidence first. S0 aborts when a pinned dependency
  is missing, and PASS is written only at the end. The workflow pins its actions by SHA, pins the dependencies and is
  path-filtered.
- `minimal_checker.py` imports only argparse, itertools, json, math, sys, time and fractions.
- The CI run on GitHub has **not** been observed. The folder says this correctly, and level 9 is not claimed.

### F09 label `VERIFIED_FINITE_RESULT`. **SURVIVES**
F09 is a verification artifact and claims no new mathematics. Our independent route confirms its F05 and F08 numbers.
One small inconsistency, not corrected: F09 and STATUS quote "~106 s" for F05, while the gate log shows 99.35 s. These
are different runs and the difference is immaterial.

## Honesty and ladder
- The level stays at 7, which is justified. Level 8 needs the owner's bibliographic checks and level 9 needs CI green on
  GitHub, and neither is claimed.
- Label `INDEPENDENTLY_VERIFIED_CANDIDATE`, signal = true and the deep_dive decision are all consistent with the evidence.
- Literature check (WebSearch, 2026-10-04): the only recent hit is arXiv:2603.05673, an RL search for power-flow instances
  with many solutions. Its abstract gives no 18- or 20-real K4 instance, and it is already covered in
  `literature/NOVELTY_AUDIT_2026-10-03b.md` and `red_team/REDTEAM_2026-10-03b_NOV.md`. We found no new collision.
  MNMH (≤ 16 conjecture) and Lindberg et al. (18, 20 open) are unchanged.

## Corrections applied
None needed. We only appended a red-team entry to LOG.md and a pointer in STATUS.md.

## Reproduce
```
cd red_team/rt_2026-10-03c
python3 rt_krawczyk_mp.py ../../findings/F05_twenty-real-positive-coupling/certificate_params.json 1500   # ~8 s
python3 rt_gb_f5b.py ../../findings/F05_twenty-real-positive-coupling/certificate_params.json              # ~1 s
for n in 17 18 20 30; do python3 rt_krawczyk_mp.py N=$n 1500; python3 rt_gb_f5b.py N=$n; done
python3 rt_complex_N17.py
```
