# F06 Negative result: StructuralIdentifiability.jl 0.5.34 global step is infeasible on a 14 GB machine for NFkB 1, the JAK-STAT 2 reference and the A. thaliana lift

Opportunity: PS-L059 · Date found: 2026-10-03 · Label: `INFEASIBLE_WITH_CURRENT_RESOURCES` · Track(s): P

## Claim
Observed (not a mathematical claim): with SI.jl 0.5.34 on Julia 1.11.7, prob_threshold 0.99, 1 thread, on this machine
(memory cgroup, about 14 GB usable), `assess_identifiability` did not finish the global step for:
* NFkB 1 (`work/models/NFKB1.jl`): OOM-killed three times: anon-rss 6.9 GB (with a second job running), 13.9 GB alone after
  about 2.5 min, and 13.9 GB on the symmetry-quotiented model `NFKB1_quotient.jl` (x15 and c_*c removed, c4 = 1) after about
  3 min. Quotienting the 5 known symmetry directions did not make the global step fit.
* JAK-STAT 2 reference (`JAKSTAT2_reference_from_STRIKEGOLDD.jl`): OOM-killed at anon-rss 12.6 GB.
* A. thaliana rational lift (`Arabidopsis_transformed.jl`): timed out at the 20 min wall limit at 10.6 GB resident.
* JAK-STAT 2 SI.jl text: stopped manually to free memory (not a resource verdict).
In every OOM case the local step completed and agreed with the mod-p test. So the global (SGI vs SLING) status of the
locally identifiable complements in F03/F05 remains open on this hardware.

## Evidence
`work/A1_SIjl_global/NFKB1_run1_OOM.txt`, `NFKB1_run2_solo_OOM.txt`, `NFKB1_quotient_OOM.txt`,
`JAKSTAT2_reference_run1_OOM.txt`, `Arabidopsis_transformed.txt`, `JAKSTAT2_killed_manually.txt` (+ `.log` files); dmesg
OOM lines quoted in LOG.md (e.g. "Killed process 5302 (julia) ... anon-rss:12634328kB").

## Verification
Resource observation from logs and kernel messages; one tool, one version. Not evidence about the mathematics.

## Novelty
Novelty class (§10): none (negative engineering result). It is consistent with S1 (2023), where SI.jl was OoM on NFkB 1.

## Caveats and open questions
Untested alternatives: a runner with >= 32 GB RAM; SIAN-Julia; removing further structure (e.g. fixing t8 = t25 = 1 in
JAK-STAT 2) before the global step. Kill criterion K4 (4 CPU-hours at 2 threads plus a SIAN attempt) has not yet fired:
SIAN was not tried.

## Provenance
PS-L059 deep-dive agent, 2026-10-03 (runs); recorded as a finding by the finalizer (claude/jolly-faraday-03q2px).
Disclosure status: private.

## Promotion
Not promoted.
