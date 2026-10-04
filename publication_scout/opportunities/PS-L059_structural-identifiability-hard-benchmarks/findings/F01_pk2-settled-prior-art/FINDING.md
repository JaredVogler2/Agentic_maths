# F01 PK 2, SI.jl / "Pharm" variant (7 parameters): already settled in the literature, all parameters globally identifiable (literature identification; scope restricted after red team)

Opportunity: PS-L059 · Date found: 2026-10-03 · Label: `PRIOR_ART_COLLISION` · Track(s): P

## Claim
Scope (corrected 2026-10-03 after red-team issue I1): this finding covers only the **SI.jl / SIAN-Julia / DAISY / EAR /
GenSSI variant** of the benchmark's PK 2 (`StructuralIdentifiability/PK2.jl`: 4 states, 7 parameters n, ka, kc, b1, b2,
a1, a2, output y1 = x0, no inputs, generic unknown initial conditions). For that variant:
1. In the 2023 benchmark (S1, Table 3) StructuralIdentifiability.jl finished PK 2 in 84.86 s with no "wrong" or
   "unclear" mark (SIAN Maple/Julia OoM, DAISY/ORC-DF/EAR timed out, GenSSI marked wrong).
2. Demin & Pogudin, arXiv:2602.10878 v4 (24 Sep 2026; full text read 2026-10-03), Table 4 and Appendix example 33
   "Pharm [32]", whose equations are character-identical to PK2.jl (via SI.jl `benchmarking/benchmarks.jl` @ v0.5.18,
   entry `:Pharm`), give identifiable-function generators n, ka, kc, b1, b2, a1, a2: every parameter is globally
   identifiable (probabilistic algorithm).
3. Reproduced here: SI.jl 0.5.34 `assess_identifiability` returns "globally" for all parameters and states (393 s),
   `find_identifiable_functions` returns the 7 parameters (378 s); our own mod-p local test gives rank 11/11; the red
   team's blind GF(p) jet test gives 11/11.

**Not covered:** the variant given to STRIKE-GOLDD (`z_create_PK_2.m`), ORC-DF, ObservabilityTest, SIAN (Maple) and the
SIAN webapp, where x2' = a1*(x1 - x2), so a2 does not occur (STRIKE-GOLDD and ORC-DF still list a2; ObservabilityTest
drops it). Red-team test on that variant: rank 10/11, a2 non-identifiable (trivially, it is absent), the other 6 locally
identifiable (probabilistic, `red_team/replication/rt_localid_pk2.out`). S1 Table 1 also lists PK 2 with 9 parameters
citing Verdiere et al. (2005), whereas the files cite Demignot-Domurado with 7 parameters. So the statement "PK 2 is not an
open hard case" holds only for the 7-parameter Pharm variant; the variant mismatch itself is recorded in F02.

## Evidence
`literature/arxiv_2602.10878.txt` (Table 4, Appendix ex. 33); `literature/SIjl_v0.5.18_benchmarks.jl` lines 33-47;
`literature/PMC9913045.txt` (Table 3 row "PK 2"); `work/models/PK2.jl` (sha256 in `work/models/SHA256SUMS.txt`);
`work/A1_SIjl_global/PK2.txt`; `work/A2_modp_local/PK2.json`; `reproduction/REPRODUCTION.md`;
`red_team/replication/rt_localid_pk2.out`.

## Verification
Equation identity checked by reading both files side by side (4 RHS, 1 output). Global verdict: SI.jl 0.5.34 (prob 0.99)
plus the source's own computation. Local verdict: two independently written agent implementations (correlated: same model
family). No certificate.

## Novelty
Novelty class (§10): literature identification (for the Pharm variant). Removes that variant from the lead's open list.

## Caveats and open questions
SI.jl/Demin-Pogudin results are probabilistic (Monte Carlo with a user-set probability bound), not certificates. The
a1-only variant has a trivially non-identifiable a2; whether the 2023 tools that received it reported a2 as
non-identifiable is not known from the repository.

## Provenance
PS-L059 deep-dive agent, 2026-10-03; scope corrected by the finalizer after red-team I1 (claude/jolly-faraday-03q2px).
Reproduce: `work/A1_SIjl_global/run_si.jl` on `work/models/PK2.jl`. Disclosure status: private.

## Promotion
Not promoted.
