# F02 The equality clause of Conjecture 2.6 fails at every v = 40, 50, …, 100

Opportunity: PS-L077 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P, O

## Claim
Computationally certified (exact, exhaustive over all isomers). Conjecture 2.6 (as quoted by Graver–Hartung 2022) says
that equality C(G) = (v−20)/10 holds **iff** G has a non-trivial cyclic 5-edge-cut. For every v ∈ {40, 50, 60, 70,
80, 90, 100} there are fullerenes with C(G) = (v−20)/10 and no non-trivial cyclic 5-edge-cut. The complete list of
fullerenes attaining equality, 20 ≤ v ≤ 110:

| v | (v−20)/10 | isomers with C = (v−20)/10 (label n:p) | with non-trivial cyclic 5-cut |
|---|---|---|---|
| 20 | 0 | 20:1 (dodecahedron) | none (all cyclic 5-cuts trivial; GH treat it as the length-0 (5,0) tube) |
| 30 | 1 | 30:1 | 30:1 |
| 40 | 2 | 40:1, 40:8, 40:20 | 40:1 |
| 50 | 3 | 50:1, 50:6, 50:157, 50:242, 50:250, 50:254, 50:257, 50:258 | 50:1 |
| 60 | 4 | 60:1, 60:597, 60:806, 60:1461, 60:1794, 60:1796 | 60:1 |
| 70 | 5 | 70:1, 70:6108, 70:6938, 70:7838, 70:7852, 70:7853, 70:7854, 70:7867 | 70:1 |
| 80 | 6 | 80:1, 80:25785, 80:31870, 80:31906, 80:31907 | 80:1 |
| 90 | 7 | 90:1, 90:28280, 90:97124 | 90:1 |
| 100 | 8 | 100:1, 100:285913 | 100:1 |
| 110 | 9 | only the (5,0) tube (buckygen idx 713318, spiral 1 2 3 4 5 6 52 53 54 55 56 57) | it |

Spirals, buckygen indices, automorphism orders and pentagon-adjacency counts are in
`verification/describe_equality.out` and `work/results/case_labels.json`. In each row, the isomer with the cut is the
(5,0) nanotube (spiral 1 2 3 4 5 6 …), so the "if" direction (proved by Carr–Wang–Ye) is consistent with our data. The
number of non-tube equality cases goes 2, 7, 5, 7, 4, 2, 1, 0 for v = 40..110, so at v = 110 the equality clause holds, and 100:285913 has the same cap spiral
pattern (1 8 10 12 14 16 …) as C80 Ih.

## Evidence
`work/results/equality_cases.json` (from the sweep: for v ≡ 0 mod 10 the engine runs with cap (v−20)/10 + 1, so every
graph with C ≤ (v−20)/10 is listed with its exact value). `verification/describe_cases.py`: CP-SAT value, |Aut|,
non-trivial cyclic 5-edge-cut test.

## Verification
* CP-SAT agrees with the C engine on all 37 equality cases (`verification/describe_equality.out`).
* Definition-level verifier for v ≤ 80 (`verification/verify_equality_le80.out`): witness plus exhaustive resonant-set
  refutation.
* Cyclic 5-cut test (`verification/structure.py`): enumerate the 5-cycles of the dual; remove the 5 crossed edges;
  require two components that both contain cycles, neither being a pentagonal face. Control: it finds exactly one
  isomer for each v = 30, 40, …, 100, the (5,0) tube, as theory predicts (Kardoš–Škrekovski,
  UNVERIFIED_FROM_MEMORY).
* Caveat: restricting to dual 5-cycles (minimal cuts) is justified because fullerenes are cyclically 5-edge-connected,
  so a cyclic 5-cut cannot properly contain a smaller cyclic cut. This argument is stated, not formally checked. One
  agent did everything (correlated evidence).

## Novelty
For v ≤ 50 the equality cases can be read off Witek–Kang 2020 (per-isomer ZZ polynomials); for v ≤ 70 they can be read
from Witek–Podeszwa 2024 supplementary data (not opened). Fowler et al. 2026 give only ranges per n. No source found
discusses the equality clause. Novelty class: **literature identification** for v ≤ 70; **new result (finite
computation)** for v = 80, 90, 100.

## Caveats and open questions
Is 100:285913 the start of a family (C80 Ih caps joined by tubes) attaining equality for v = 100, 120, …? Does
equality without a cyclic 5-cut stop for large v? The sweep shows a decreasing count, and v = 120, 130, … are unchecked.

## Provenance
PS-L077 discovery agent, 2026-10-03. Reproduce: `python3 verification/describe_cases.py verification/claims_equality.json`.
Private.

## Promotion
Not promoted (part of the F01 note).
