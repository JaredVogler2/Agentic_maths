# PS-A02 red-team replication: code and logs

Red-team replication, attack scripts and logs for PS-A02 (Chen and Whitt, display (1), k ≥ 2). The report is
`../PS-A02_RED_TEAM.md` and the novelty addendum is `../PS-A02_NOVELTY_ADDENDUM.md`.

**Status.** Nothing here is peer reviewed and no human has checked it.

**Isolation.**
* Project files were only read.
* Scripts that import project modules (to attack them, or to regenerate laws) run with `PYTHONDONTWRITEBYTECODE=1`.
* The GP verifier was run on copies in the session scratchpad.
* No git command that changes state was run.

**Software.** Python 3.11.15 (`fractions`), python-flint 0.9.0 (fmpz_poly, Arb), mpmath 1.3.0, numpy 2.4.6,
scipy 1.17.1 (HiGHS, only inside project routines used for screening), PARI/GP 2.15.4.

## Order of work

`rt_laws.py`, `rt_transient.py`, `rt_n2_claims.py`, `rt_steady_monotone.py` and `rt_steady_claims.py` were written from
the model statement in the task brief **before any project code was read** (Step 1). Everything else came after
reading the project (Steps 2–3).

## Files

| file | purpose | log / result |
|---|---|---|
| `rt_laws.py` | Exact laws (Fractions). F_0, F_u, G_0 and G_u from their definitions; exact class check P(mean, scv, [lo, hi]). | – |
| `rt_transient.py` | E[W_n^k] three independent exact ways: A, Lindley distribution iteration; B, pathwise recursion over all sample paths; C, max(0, S_1, …, S_n) over the increment law. `EWk(check=True)` asserts A = B = C. | – |
| `rt_n2_claims.py` | Step 1: the four n = 2, k = 2 claims, with class checks and exact values. | `rt_n2_claims.log`: **all four replicated exactly** |
| `rt_steady_monotone.py` | Root-free rigorous enclosure of E[W^k] (see "Root-free method" below). Self-tests: exact small-n agreement; three closed forms. | self-test PASSED |
| `rt_steady_claims.py` | Step 1: the two n = ∞ claims in the brief, certified with the root-free method. | `rt_steady_claims.log`: **both certified** (gaps 2.19292 and 9.34814e-5) |
| `rt_wh_attack.py` | Attack on the project's Wiener–Hopf code: 33 closed-form checks (±1 walks, periodic ±2 walks, a gcd-2 lattice in lattice units, a lazy walk, the {+1, −2} walk, k = 1..3) and 120 random lattice cases. For the random cases the Arb ball must lie inside the root-free enclosure. | `rt_wh_attack.log`: all pass |
| `rt_crosscheck_certs.py` | All 39 unique steady-state certificates and the 8 "does not persist" records. Checks: extremal laws rebuilt from the recorded parameters; class checks for every duplicate's parameters; the recorded Arb value lies inside the root-free enclosure; the ordering is certified root-free. | `rt_crosscheck_certs.log`: 47/47 class OK, 47/47 inside, 39/39 violations certified, 8/8 non-persistence certified |
| `rt_finite_certs_check.py` | All 17 finite-n certificates: extremal laws rebuilt; classes; three-method exact values; the refuted inequalities re-derived from the laws (not from the tag). | `rt_finite_certs_check.log`: 17/17 pass |
| `rt_gradient_check.py` | The project's gradient φ, ψ (float) against an exact per-step computation. Also exact identities: F·φ = nE, G·ψ = nE, and d/dt E((1−t)F + tQ) at 0 = Q·φ − nE. | `rt_gradient_check.log`: max rel. error 6e-15; identities exact |
| `rt_verifier_mutations.py` | Mutation tests of `verify/verify_cw.gp` on scratch copies. | `rt_verifier_mutations.log`: **2 gaps** (M3 extremal-law identity; M4 support bound). M5/M5b are rejected only incidentally ("no violation"). |
| `rt_k3_regen.py` | The three k = 3 steady-state claims that exist only as log lines (`cw_steady_upper.txt`, `cw_steady_lower.txt`). Laws regenerated with the project's deterministic procedure, then certified root-free. | `rt_k3_regen.log`: 3/3 certified |
| `rt_alower_k3_search.py` | Finite-n search for (a)-lower, k = 3 (the project has none). First-order LP at F_u with random G; exact confirmation. | `rt_alower_k3_search.log` (seeds 1–6): 21 exact violations at n = 2, 3, 4, 6 |
| `rt_alower_k3_steady.py` | The same at n = ∞. WH is used to screen and the root-free method to certify. | `rt_alower_k3_steady.log`: 28 certified steady-state (a)-lower k = 3 violations in seeds 2–31 |
| `rt_bupper_k3_search.py` | Finite-n search for (b)-upper, k = 3 (the project has none at finite n). | `rt_bupper_k3_search.log`: 115 exact violations at n = 2, 3, 4 |
| `rt_common_M.py` | Hypothesis attack: counterexamples to all six inequalities under a common support bound. R1: M_a = M_s. R2: M_a = ρM_s. `verify` mode re-checks each with the three exact methods. | `rt_common_M.log`, `rt_common_M_verify.log`: 11/12 found directly; the R2 (a)-lower example also satisfies R1 |
| `rt_cumulant_check.py` | Structural check via Spitzer's identity κ_j(W) = Σ_n E[(S_n^+)^j]/n. For every certificate: κ_2 and κ_3 are in the conjectured order, and the mean is violated in the same direction. | `rt_cumulant_check.log`: 45/45 κ_2 and κ_3 in order; no moment violation without a same-direction mean violation; 2 heavy records skipped |
| `rt_cupper_mean_quick.py` | The two (c)-upper steady-state certificates also violate case (c) **for the mean (k = 1)**. Certified by WH-Arb and by the root-free method. | `rt_cupper_mean_quick.log`; report F2 |
| `rt_c_mean_wh_crosscheck.py` | WH-Arb cross-check of three more case-(c) mean violations at n = ∞: the headline n = 2 (c)-upper laws, the n = 2 LG laws ((c)-lower), and lower-F. | `rt_c_mean_wh_crosscheck.log` |
| `rt_alower_k3_n2_verify.py` | Three-method exact verification of the n = 2 and n = 4, k = 3 (a)-lower counterexamples. | `rt_alower_k3_n2_verify.log` |
| `rt_spitzer_series.py` | Exact finite-n identity E[W_n] = Σ_{j≤n} E[S_j^+]/j (checked on 8 cases). Also a float Spitzer-series sanity check of κ_1..κ_3. | `rt_spitzer_series.log`: agrees with the rigorous values to 8–10 digits |
| `rt_k1_reproduction_check.py` | The manuscript's k = 1 claim (a three-point law beats F_0 given G_0 in steady state: 0.332019 vs 0.325694) certified root-free. For k = 2, 3 the same law does **not** beat F_0, as the manuscript says. | `rt_k1_reproduction_check.log` |

## Root-free method (`rt_steady_monotone.py`)

**Lattice.** All atoms are rational. So L·X is integer valued, with X = V − U and L the lcm of the denominators.

**Directed rounding.** Let p_n be the law of L·W_n. The code propagates an integer vector q_n ≤ 2^P p_n (pointwise)
through the Lindley operator:
* q_{n+1} = floor(trunc_K(collapse(q_n * a)) / D);
* a_j = D·P(LX = j) are integers;
* `collapse` moves negative mass to 0;
* `trunc_K` drops mass above K, which only lowers the vector.

**Bounds.**
* Lower bound: E[W^k] ≥ E[W_N^k] ≥ Σ q_N(i)(i/L)^k/2^P. This uses W_n ↑_st W, because W_n =_d max_{m≤n} S_m.
* Upper bound: E[W_N^k] + (missing mass)·(N·max X^+)^k + (k/(eθ))^k φ(θ)^{N+1} γ/(γ − θ).
* The last term bounds E[((sup_{m>N} S_m)^+)^k].
* It needs φ(γ) ≤ 1, which is certified in Arb.
* It uses Kingman's inequality P(W ≥ x) ≤ e^{−γx} (Doob's maximal inequality for the supermartingale e^{γS_m}).

**Arithmetic.** Integer and rational throughout, except exp in Arb balls.

## Reproduce

```
cd publication_scout/RED_TEAM/PS-A02_replication
python3 rt_n2_claims.py                  # < 1 s
python3 rt_steady_claims.py 3000 800     # ~2 min
PYTHONDONTWRITEBYTECODE=1 python3 rt_wh_attack.py          # ~1 min
python3 rt_crosscheck_certs.py           # ~25 min (two heavy records dominate)
python3 rt_finite_certs_check.py         # < 1 s
PYTHONDONTWRITEBYTECODE=1 python3 rt_gradient_check.py     # 2 s
python3 rt_verifier_mutations.py         # ~10 s
PYTHONDONTWRITEBYTECODE=1 python3 rt_k3_regen.py           # 4 s
PYTHONDONTWRITEBYTECODE=1 python3 rt_alower_k3_search.py 6 150 3
PYTHONDONTWRITEBYTECODE=1 python3 rt_alower_k3_steady.py 4 200
PYTHONDONTWRITEBYTECODE=1 python3 rt_bupper_k3_search.py 1 200
PYTHONDONTWRITEBYTECODE=1 python3 rt_common_M.py && PYTHONDONTWRITEBYTECODE=1 python3 rt_common_M.py verify
PYTHONDONTWRITEBYTECODE=1 python3 rt_cumulant_check.py     # ~30-60 min
```
