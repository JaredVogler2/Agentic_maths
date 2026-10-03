# F01 Exact objective for exponential service; published S4 values reproduced

Opportunity: PS-L026 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
For one server, i.i.d. Exp(1) services and punctual customers, the objective
F = wW sum E W_i + wI sum E I_i + wO E(C_n - T)^+ is an explicit finite sum of polynomial-times-exp(-x) terms. It is
computed by the Poisson-depletion chain of the number in system (`work/A1_poisson_chain/chain.py`, with formulas in
the docstring). The implementation reproduces the scv = 1 column of Bekker-Bharti-Mandjes (arXiv:2312.02723v1,
Tables 1-3, omega = 0.5, "n = 40"):

| quantity | published | ours (41 clients) | ours (40 clients) |
|---|---|---|---|
| L(xEq(1.2)) | 34.53 | 34.5315 | 33.4682 |
| L(xEq(1.5)) | 23.40 | 23.3955 | 22.7881 |
| L(xEq(1.8)) | 23.19 | 23.1906 | 22.6079 |
| L(xBW(1.2)) | 36.17 | 36.1665 | 35.0925 |
| L(x*) (optimised) | 22.45 | 22.4457 | 21.8726 |

All five agree to the printed precision when the system has 41 clients (40 interarrival times). S4's "n = 40"
therefore counts interarrival times. This is our reading; S4 does not state it, and the indexing R_0, x_0 in its eq. (2)-(3)
supports it.

## Evidence
* `work/A1_poisson_chain/repro_bbm.py`, output `repro_bbm.out` (runtime a few seconds).

## Verification
* `verification/check_values.py`: the chain objective is compared with a symbolic Lindley-convolution closed form
  (`verification/lindley_symbolic.py`, sympy). That form uses a different algorithm, with no Poisson chain and no
  memorylessness shortcut. The comparison covers 46 random rational points with n = 3..5 and V1 and V2 weights; 0
  mismatches above 1e-40, and all 46 perturbed negative controls are rejected. A Monte Carlo sanity check (n = 6,
  2e6 replications) gives z = 0.21.
* Both code bases were written by one agent in one session, so the evidence is correlated.

## Novelty
Novelty class (§10): stronger or certified verification of a known claim. This is a reproduction only. The
Poisson-chain formulas are standard: Hassin-Mendel 2008 eq. (3)-(4) use the same chain.
Side remark: convexity of F in the appointment times follows pathwise from the Lindley recursion. Hassin-Mendel
(2008, Sec. 2.4) still called it unproved for the Pegden-Rosenshine objective. S4 cites it to Kuiper et al. (2015). We
treat it as known.

## Caveats and open questions
* Overtime formula: T - t_n >= 0 and T - t_n < 0 are separate branches. The first version of the code used the
  d >= 0 branch everywhere, and the early V2 sweep made with it is kept as
  `work/A2_float_sweep/sweep_V2_SUPERSEDED_overtime_branch_bug.jsonl` and is not used.

## Provenance
Discovery agent, run claude/jolly-faraday-hmxakl, 2026-10-03. Reproduce: `python3 work/A1_poisson_chain/repro_bbm.py 41`.
Disclosure status: private.

## Promotion
Not promoted (a baseline, not a publishable unit).
