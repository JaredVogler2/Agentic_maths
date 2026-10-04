# Status — PS-L073

- Decision: **GO**
- Ladder: **1**
- Label: `OPEN_CONFIRMED_AS_OF_20261004`
- Last worked: 2026-10-04 20:40 UTC
- Work blocks / selections: 1 / 1

## Evidence
Current-literature refresh found no global closure of foss_poly_1, Pescara, or Modena. March-2026 work materially changes the numerical baseline and therefore supersedes the intake card's 2020 bounds.

## Kill / park rules
K1: PARK if the March-2026 foss_poly_1 baseline cannot be reproduced under an identical benchmark definition with public artifacts.
K2: KILL if a current source is found proving global optimality at or better than the target bound.
K3: after one exact-method block, PARK if no lower-bound improvement or reproducible strengthening mechanism is obtained.

## Next gate
Independent foss_poly_1 baseline reproduction and certificate-oriented lower-bound pilot.

## F02 checkpoint
A public apparent objective 20,290.996 was adversarially checked and rejected: hydraulic con2 residual 0.68126928 on arc (29,30). Current benchmark UB remains 27,051.

## 2026-10-04 F04 promotion
Ladder **1 -> 4**; label **VERIFIED_FINITE_RESULT**. Exact fixed-design recovery rejects all six low-cost MINLPLib points and accepts p4 positive control. Next gate: independent implementation/red team plus CVD-27,051 design recovery.

## Hostile numerical referee
**SURVIVES_WITH_SCOPE_LIMITS; ladder 4 -> 5.** Equation checksum reproduces MINLPLib p7 residual; p4 positive control passes; two nonlinear algorithms agree; 10 perturbed starts agree; p7 Jacobian condition number ~1.41e8. Still requires uncorrelated implementation/interval certificate before stronger promotion.

## F06 current dual baseline
MINLPLib now displays SCIP dual 26,582.03556, stronger than March-2026 BARON 25,709. Nominal gap to CVD 27,051 is ~1.73% conditional on primal certification. Next lower-bound gate is reproduction/certification of 26,582.03556, not 25,709.
