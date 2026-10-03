# F02 The 2023 benchmark gave the tools different models: JAK-STAT 2 (SIAN / SI.jl / SIAN-webapp text differs structurally from the STRIKE-GOLDD / RORC-DF reference, which matches the curated Bachmann 2011 SBML) and PK 2 (two inequivalent variants)

Opportunity: PS-L059 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P, O

## Claim
In Benchmarking_files (commit 914ab262, 2024-08-02), the JAK-STAT 2 (Bachmann et al. 2011) input shared verbatim by
`SIAN/JAKSTAT_2.mpl`, `SIAN julia/JAKSTAT2.jl`, `SIAN webapp/JAKSTAT_2.txt` and `StructuralIdentifiability/JAKSTAT2.jl`
is NOT the model in `StrikeGoldd/z_create_JAKSTAT2.m` (identical to `ORC DF/JAKSTAT2_orcdf.m`). Under the natural
name map (states x1..x25 and parameters t1..t27 in the STRIKE-GOLDD order), exact symbolic comparison gives:
* structural differences in 3 state equations: x5' lacks the term +3*t7*x3/((t8*x6+1)(t17*x25/t15+1)); in x9' the
  CIS-inhibition denominator is x18*t3/(t1+1) instead of x18*t3/t1+1; in x10' the STAT5ActJAK2 term is multiplied by
  (t17*x25/t15+1) instead of divided by it;
* 6 of the 14 outputs differ: 2*sum*t25 and 16*sum*t25 instead of /t25; x18*t1 instead of x18/t1; x25/t14 instead of
  x25/t15; x10*t27 instead of x10/t27; (x7+x8)(1+u4*t27)/t26 instead of (1+u4*t14);
* numeric-only differences (nuc = 1/4 instead of 0.275) in x9', x11', x17', x24' (structurally irrelevant).
Further, `ObservabilityTest/JAKSTAT2.mpl` fixes init_STAT5 = 914745 (26 instead of 27 unknown parameters), the EAR input
is a third variant (x5' term present, x9' denominator correct, x10' and outputs as in the SI.jl text), and
`DAISY/JAKSTAT 2.txt` is a different 10-state model altogether.
Consequence (non-identifiable sets proved by exact symmetries; local identifiability of the rest probabilistic): with
generic **time-varying** known inputs the non-identifiable set is {t8, t9, t12, t21, t22, t25} for the SI.jl/SIAN text but
{t8, t25} for the STRIKE-GOLDD reference. **Input assumption (red-team I2):** with **constant** inputs (STRIKE-GOLDD
comments them as "(constant) inputs"; StrikePy uses nnzDerU = [1]) the reference set becomes {t8, t11, t14, t25, t26}
(rank 48/52, probabilistic, no symmetry proof yet); the SI.jl-text set is unchanged. S1 Table 1 lists no known inputs for
JAK-STAT 2, so the paper's convention is not stated.
Hence the tools were at least partly answering different questions when S1 (Sec. 3.3.1) reported "no clear majority"
for JAK-STAT 2. That the mismatch **caused** the lack of consensus is plausible but NOT demonstrated: the tools also differ
in input handling, and per-tool per-parameter outputs are not in the repository.

**Which text is faithful (kill criterion K2, resolved by the red team):** in the curated Bachmann 2011 SBML
(Benchmark-Models-PEtab, `problems/Bachmann_MSB2011/v1/`, commit fcbddf1b, full text, copies in `red_team/sources/`), the
p1 -> p12 reaction (the missing x5' term) exists, STAT5 activation is divided by the SOCS3 factor, the CIS factor is
CIS*CISInh/CISEqc + 1, and the observables divide by init/Eqc. The STRIKE-GOLDD text is faithful on every disputed point.
The SI.jl text is also internally inconsistent (receptor conservation d/dt(x1+...+x5) = 0 fails; the x9/x10 activation
fluxes do not cancel). Caveat: PEtab curation, not the 2011 paper itself; it also carries details simplified in all
benchmark versions.

**Second instance, PK 2 (red-team I1):** STRIKE-GOLDD `z_create_PK_2.m`, ORC-DF, ObservabilityTest, SIAN (Maple) and the
SIAN webapp use x2' = a1*(x1 - x2) (a2 absent); SI.jl, SIAN-Julia, DAISY, EAR and GenSSI use a2. The a1-only variant has
a2 non-identifiable (rank 10/11); the a2 variant is fully identifiable (F01). So inputs differ across tools for at least
two of the 25 benchmark cases.

## Evidence
`work/A3_transcription_audit/diff_models.py` (output `diff_output.txt`): parses the STRIKE-GOLDD .m file directly,
confirms the hand re-transcription `work/models/JAKSTAT2_reference_from_STRIKEGOLDD.jl` matches it (0 mismatches in
25 RHS + 14 outputs), then diffs the SI.jl text (12 differences listed). Source files and sha256 in `work/models/SHA256SUMS.txt`.
Local verdicts: `work/A2_modp_local/JAKSTAT2_benchmarkSI.json`, `JAKSTAT2_reference.json`.

## Verification
Two independent exact implementations: the discovery diff (sympy, hand re-transcription cross-checked against the .m
file) and the red team's blind `red_team/replication/rt_diff_jakstat2.py` (parses the .m by vector position, nuc/cyt
symbolic; 43 objects checked; same 3 RHS differences and same 6 unmatched outputs y1, y2, y3, y4, y6, y14). Fresh clone of
Benchmarking_files 914ab262: all sha256 match. Symmetries re-verified blind (`rt_symmetries.py`, 9/9 incl. 3 negative
controls rejected). Primary-source faithfulness check against the Bachmann SBML (above). Correlated-verification caveat:
both implementations were written by agents of the same model family. Not re-verified: the ObservabilityTest
(init_STAT5 fixed) and EAR third-variant statements; STRIKE-GOLDD `known_ics(9) = 1` may add a further setting difference.

## Novelty
Searched: S1 full text (says only "no clear majority"), repository README, Demin-Pogudin 2026 (uses JAK-STAT 1 only),
SI.jl benchmarks.jl; red team: different-term searches (Bachmann JAK2/STAT5 symmetries, benchmark transcription
inconsistency) and about 45 citers of btad065 from 2024-2026 (titles, Semantic Scholar). The IEEE Access 2023 SLING paper's
model collection lists JAKSTAT1 only (README of Local-Global-Models), so it does not obviously cover this; its full text
could not be fetched (ieeexplore returns HTTP 418, retried 2026-10-03). No report of either input mismatch found as of
2026-10-03 (searched, not exhaustive). Novelty class (§10): correction of a published claim (the JAK-STAT 2 "no clear
majority" compared at least partly different models), pending a fuller audit.

## Caveats and open questions
The authors may have intended model variants; the paper does not say so. Per-parameter outputs of the 2023 tools are not
in the repository or main text, so we cannot say which tool reported which set.

## Provenance
PS-L059 deep-dive agent, 2026-10-03; amended by the finalizer after red-team I1, I2, K2 check. Reproduce: `cd work && python3 A3_transcription_audit/diff_models.py`.
Disclosure status: private. Contact nobody (owner decides whether to notify the benchmark authors).

## Promotion
Not promoted (part of the PS-L059 ground-truth table unit).
