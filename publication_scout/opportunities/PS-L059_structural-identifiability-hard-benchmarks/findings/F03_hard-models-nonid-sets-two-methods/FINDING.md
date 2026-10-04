# F03 Exact non-identifiable parameter sets for NFkB 1 and JAK-STAT 2 (both input variants), with the complement locally identifiable by two independent methods; global status of the complement open (SI.jl out of memory)

Opportunity: PS-L059 · Date found: 2026-10-03 · Label: `EXPERIMENTAL_SIGNAL` · Track(s): P

## Claim
Generic unknown initial conditions, generic known **time-varying** inputs (see the constant-input row below), models as in `work/models/` (hashes in SHA256SUMS.txt):
| model | params | non-identifiable (proved by explicit symmetry, exact) | remaining params |
|---|---|---|---|
| NFkB 1 (`NFKB1.jl`, benchmark SI.jl input) | 29 | c4, k2 (x8 -> L x8, c4 -> L c4, k2 -> k2/L); c_1c, c_2c, c_3c (x15 unobserved, feeds nothing) | 24 locally identifiable (A2 + SI.jl local agree); global: not determined (SI.jl 0.5.34 OOM-killed three times: 6.9 GB with 2 jobs, 13.9 GB alone, 13.9 GB on the symmetry-quotiented model `NFKB1_quotient.jl`, which is fully locally identifiable: rank 39/39) |
| JAK-STAT 2 reference (STRIKE-GOLDD/RORC-DF text) | 27 | t8 (x6 -> L x6, t8 -> t8/L); t25 (x1..x5 -> L x, t25 -> L t25) | 25 locally identifiable (A2 + SI.jl local agree); global: not determined (SI.jl OOM at 12.6 GB) |
| JAK-STAT 2 SIAN/SI.jl text | 27 | t8; t25, t9, t12, t22, t21 (x1..x5 -> x/L, t25 -> L t25, t9, t12, t22 -> L^2, t21 -> L^4) | 21 locally identifiable (A2, 5 runs; red-team test rank 50/52 agrees); global: not run to completion |
| JAK-STAT 2 reference, **constant** inputs (red-team I2) | 27 | {t8, t11, t14, t25, t26} non-identifiable by generic rank only (rank 48/52, probabilistic; t11, t14, t26 have no symmetry proof yet) | 22 locally identifiable (probabilistic, red-team implementation only) |
The non-identifiability statements in the first three rows are exact (sympy verification of the symmetry). The NFkB 1 and SI.jl-text sets do not change under constant inputs; the reference set does (row 4). The local identifiability of the
remaining parameters is a probabilistic generic-rank statement (two independent implementations; 5 (seed, prime) runs of A2
and one SI.jl run with prob 0.99 for NFkB 1 and the JAK-STAT 2 reference); hence EXPERIMENTAL_SIGNAL. Local non-
identifiability implies global non-identifiability, so the "non-identifiable" column is also a global verdict.

## Evidence
`verification/nfkb1_jakstat2_symmetries.py` (+ `.out`); `work/A2_modp_local/{NFKB1,JAKSTAT2_reference,JAKSTAT2_benchmarkSI}.json`,
`rerun_3primes.txt`; `work/A1_SIjl_global/NFKB1_run1_OOM.txt`, `JAKSTAT2_reference_run1_OOM.txt` (local sections complete),
dmesg OOM lines quoted in LOG.md; `python3 verification/verdict_table.py` (0 inconsistencies over all parameters checked).

## Verification
Two different algorithms for local identifiability (SI.jl power-series rank test vs our own dual-number mod-p
implementation, separately written, separate parser) agree on every parameter where both ran. Controls (`controls/`)
behave as expected. Third, blind implementation by the red team (`red_team/replication/rt_localid.py`, GF(p) jets, p < 2^24,
explicit no-overflow bound, N = 30/60/64, 3 primes): JAK-STAT 2 reference rank 49/52 {t8, t25}; SI.jl text 50/52; NFkB 1
39/44 {c4, k2, c_1c, c_2c, c_3c}; all agree, so the int64-overflow / N-sufficiency / parser attacks on `local_id_modp.py`
cannot change these verdicts. `verification/verdict_table.py` runs as committed: 124 parameter verdicts, 0 inconsistencies.
Symmetries re-verified blind (`rt_symmetries.py`, 9/9 incl. 3 negative controls). Correlated-verification caveat: all are
generic-rank tests at random points, written by agents of the same model family.

## Novelty
S1 reports SI.jl only local ("L") for JAK-STAT 2 and OoM for NFkB 1 in 2023, no per-parameter lists in the main text.
Not found in S3/S4/S5. **Likely partial collision (red-team I4):** Rey Barreiro & Villaverde, IEEE Access 11:65457 (2023),
doi 10.1109/ACCESS.2023.3288998 (abstract only, Semantic Scholar/DOAJ/OpenAlex, 2026-10-03; gold OA but the PDF returns
HTTP 418 here) classifies 763 parameters as SGI / SLING / non-identifiable, and its model collection includes NFKB1 (also
PK2, Competition). It probably already gives per-parameter global verdicts for NFkB 1; kill criterion K1 is not cleared.
Its collection lists JAKSTAT1, not JAK-STAT 2. Novelty class (§10): stronger verification of a known claim at best for
NFkB 1 (rediscovery if S7 has the same sets); for JAK-STAT 2 (reference, both input conventions) OPENNESS_UNCONFIRMED.

## Caveats and open questions
Global (SLING vs globally identifiable) for the remaining 24 / 25 parameters is the actual open part; needs > 15 GB RAM
or a lighter algorithm (SIAN-Julia with prob 0.99; ODE reductions by removing the symmetries first, e.g. fix t8 = 1,
t25 = 1, which SI.jl may then handle).

## Provenance
PS-L059 deep-dive agent, 2026-10-03. Disclosure: private.

## Promotion
Not promoted.
