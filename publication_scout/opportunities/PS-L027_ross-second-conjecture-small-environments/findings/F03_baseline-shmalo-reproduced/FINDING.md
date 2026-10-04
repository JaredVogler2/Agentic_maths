# F03 Shmalo's 64-state certificate numbers reproduced

Opportunity: PS-L027 · Date found: 2026-10-04 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
(1) The seven rational identities used in Shmalo (arXiv:2609.25084v1) Lemma 3.2, eq. (3.9), (3.11), the proof of
Thm 1.2 and Thm 5.1 hold exactly (363599/115776720 − 1/320 = 7187/463106880; 1/320 − 1/60000 − 30001/21000000 =
5879/3500000; 5879/3500000 − 1/600 = 137/10500000; 1/320 − 121/2100000 − 1/40000 − 1/1500 = 1663/700000;
1/40 − 1/96 − 1/60000 − 30001/21000000 = 275899/21000000; 1/20 − 10192775/205273088 − 1/100000 =
215083341/641478400000; −1/720 + 399·400/(720·401²)·23/7 = 363599/115776720). (2) d* = tan(π/64) + 1/2048 =
0.0496151310 < 10192775/205273088 and G(d*) = 0.0044081451157 > 1/320. (3) Our spectral formula for the second-order
coefficient, applied to the 64×64 generator Q_{64,1/2048} and g_64, gives A_1(3π) − A_1(2π) = G(d*) to 1.5e-15.

## Evidence
`work/A0_baseline/reproduce_shmalo.py` → `reproduce_shmalo.out`.

## Verification
Exact Fractions for (1); mpmath 40 digits for (2); float64 matrix computation vs closed form for (3) (two
different algorithms agree). Correlated (agent-written).

## Novelty
Novelty class: stronger verification of a known claim (reproduction only).

## Caveats and open questions
The analytic parts of Shmalo's proof (Thm 2.1 remainder bound, Lemma 3.3) were read, not re-proved. F04 relies on
Thm 2.1 / Cor 2.4 for the passage from Δ > 0 to a finite-traffic workload reversal.

## Red team
RT01 (`red_team/RT01_20261004.md`): consistent. The DFT closed form gives m = 64 Δ = 0.004397 > 1/320. No change.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04. `python3 work/A0_baseline/reproduce_shmalo.py`. Private.

## Promotion
Not promoted.
