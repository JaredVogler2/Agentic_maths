# F02 Baseline reproduced: ternary densities of all 164 cases, the 9 binary densities, the case-73 counterexample

Opportunity: PS-L075 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
From the triangle counts and minimal polynomials in `cases.csv`, the ternary triangulated density of every one of
the 164 cases agrees with the authors' '3 discs density' to 1.5e-6. Examples: proven case 53 gives 0.9093065016,
against 0.909307 in thesis Table 3.1. Proven case 66 gives 0.9123660319 (0.912366). Refuted case 73 gives 0.9205649053
(0.920565). The ported binary flows reproduce the 9 triangulated binary densities: b1 0.910683, b2 0.911627,
b3 0.914179, b4 0.920151, b5 0.920063, b6 0.924649, b7 0.931901, b8 0.950308, b9 0.962430. They also reproduce the
published competitor of case 73: δ ≥ 0.924545 (thesis Fig. 3.16), rebuilt as an exact certificate and accepted
(δ ≥ 0.9245447 > 0.9205649).
The sweep of these flows recovers all 45 published counterexamples and all 16 binary-optimal cases, in the sense that
some flow density exceeds δ_T in each of them. It does not beat δ_T in any of the 16 ternary-proven cases.

## Evidence
`work/A1_binary_flow_competitors/compare.py` → `compare_out.txt`, `compare_out.json`; `verification/verify_packing.py`
on `control_case73_r8-r7.json`.

## Verification
Two densities were computed two ways: the Heron form in the search code, and √(abc(a+b+c)) in arb in the verifier.
These are floating-point reproductions of published floating values, except for the case-73 certificate, which is exact.

## Novelty
Novelty class (§10): not a result. This is a baseline reproduction (stronger, certified verification of a known claim for case 73).

## Caveats and open questions
Red team 2026-10-03: an independent recomputation with the per-triangle sector formula agrees with the csv except for
cases 49, 147, 152, whose csv triangle counts are inconsistent with the disc counts (case 49: 38 triangles for 20 discs,
violating T = 2V). The disc-count formula used here reproduces the csv column but inherits that data error. The flow-sweep
recovery claim was not re-implemented by the red team (UNCHECKED). See `red_team/REDTEAM_2026-10-03.md`.
The flows r6<->1 and rx<->r5 of Fernique 2022 are implicit, and they were not ported. A naive reading of the r6<->1
system gave overlapping configurations (`work/A3_b6_flow/`), so the sweep is weaker near ratios 0.35-1 for those families.

## Provenance
claude/jolly-faraday-7qhvlh, 2026-10-03. `python3 work/A1_binary_flow_competitors/compare.py`.

## Promotion
Not promoted.
