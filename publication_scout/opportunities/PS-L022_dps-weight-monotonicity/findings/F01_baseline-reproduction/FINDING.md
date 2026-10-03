# F01 Baseline reproduced: exact FMI solver validated; published M = 2 theorem and published figures reproduced

Opportunity: PS-L022 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
1. The Fayolle-Mitrani-Iasnogorodski (1980) linear system for exponential DPS, as printed in Osipova (2008, eq. (1)),
   implemented in exact rational arithmetic (`work/A1_exact_fmi/fmi.py`), reproduces the stationary class means of
   the DPS Markov chain written from the definition.
2. Published numbers are reproduced: Osipova 2008 Fig. 2 (lambda_i = 1, mu = (3.5, 3.2, 3.1), rho = 0.9208):
   T^PS = 3.8752, T^DPS(g(x)) non-increasing on 37 grid points of x in [1, 10], T(x = 10) = 3.7349,
   T^opt (c mu priority) = 3.7229 (figure: ~3.88 down to ~3.72); Fig. 1 (mu = (160, 14, 1.2)): T^PS = 3.4125,
   T^opt = 3.1703; Verloop-Ayesta-Borst 2010 Example 6.3 (mu = (2, 1, 0.5), rho = 0.9, five load splits):
   E[N] = 9 at r = 1 (PS) and non-increasing in r up to 200, reaching 5.64-7.11 (figure axis 5.5-9).
3. M = 2 closed form (sympy, `work/A1_exact_fmi/m2_symbolic.py`), with g = g_2/g_1:
   dE[N]/dg = lambda1 lambda2 (mu1 - mu2)(lambda1 + lambda2 - mu1 - mu2) /
              ((lambda1 mu2 + lambda2 mu1 - mu1 mu2) ((mu1 - lambda1) + g (mu2 - lambda2))^2),
   which is >= 0 for every g in (0, inf) iff mu1 >= mu2 (both other factors are negative when rho < 1). This
   reproduces the published M = 2 theorem (VAB 2010, Prop. 6.1 eq. (19) with c = 1; derivable from FMI 1980).

## Evidence
`work/A1_exact_fmi/validate_fmi.py` (532 checks: PS formula exactly on 100 instances; equal service rates give
rho/(1-rho) for every weight vector, 80 instances; strict-priority limit, 30 instances, rel. error 1.5e-7 at
e = 1e-9 and shrinking; published figures; analytic derivative vs exact finite differences, 120 partials, worst
1.4e-13; scale invariance, 30; Lemma 4 K-form and theta-form, 90 cuts) - output `validate_fmi.out` (earlier run;
current script adds V7). `verification/ctmc_check.py` (output `ctmc_check.out`): 7 instances (M = 2, 3, 4, one with
unordered weights), truncated CTMC (direct sparse solve or power iteration), boundary mass <= 1e-21, per-class E[N_k]
agree with exact FMI to 2.4e-15 relative.

## Verification
CTMC and FMI are different algorithms (balance equations vs mean-value system) and share no code except the final
comparison. The M = 2 closed form agrees with the general adjoint formula (F03 Remark 1).

## Novelty
Reproduction only. Novelty class: not a contribution (baseline); the M = 2 statement is a rediscovery of
VAB 2010 Prop. 6.1 (closed-form derivative possibly not printed there; not claimed).

## Caveats and open questions
Exponential service only. Fig. 1/2 values compared by eye with the plotted curves (no printed numbers in S2).

## Provenance
PS-L022 agent run, 2026-10-03. Reproduce: `python3 work/A1_exact_fmi/validate_fmi.py`;
`python3 verification/ctmc_check.py`.

## Promotion
Not promoted.
