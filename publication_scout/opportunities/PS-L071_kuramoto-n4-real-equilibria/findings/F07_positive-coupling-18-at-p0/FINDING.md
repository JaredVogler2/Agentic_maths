# F07 Positive couplings reach 18 real equilibria at zero injections (refutes A2's conjectured positive-coupling cap 16)

Opportunity: PS-L071 · Date found: 2026-10-03 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Track(s): P

## Claim
With all b_ik > 0 and P = 0, the K4 system can have 18 real equilibria (of 20 complex, all simple). Instances
(`pos18b_params.json`): b12 = 62091/10000, b13 = 6621/1250, b14 = 1547/10000, b23 = 2788/625, b24 = 6049/2000,
b34 = 3669/1250; and `pos18_params.json`. Computationally certified.

## Evidence
Red team A2 (`../../red_team/rt_A2/certify_pos18*.py/.out`): reduce.py (N_c = 5, N_h = 1), msolve on the full system,
msolve on the plane + arb, exact_count.py with 3 separating forms. Orchestrator re-run (2026-10-03 ~22:10 UTC):
exact_count.py gives D = 20, squarefree, 18 real for both instances.

## Verification
Four methods; correlated (agent-only).

## Novelty
Not separately audited. Lindberg et al. 2020 report 18 at P = 0 with signed sphere sampling, whose sign orthants
include ones switching-equivalent to positive couplings, so "positive 18" may be implicit there. Novelty class:
stronger or certified verification (pending audit). Superseded as a record by F05 (20, P ≠ 0); it supersedes F04
(positive 16) as the positive-coupling P = 0 record.

## Caveats and open questions
Refutes only the class-0/4 part of A2's Conjecture C; the conjectured P = 0 cap of 18 is untouched.

## Provenance
Found by the A2 red-team agent, workflow `wf_93f5e8bd-c26`, 2026-10-03. Disclosure status: private.

## Promotion
Not promoted.
