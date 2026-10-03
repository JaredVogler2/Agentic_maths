# F01 Published instances and small exact values reproduced with two independent counters

Opportunity: PS-L041 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
Every explicit instance published for this problem that we could obtain has exactly the published number of stable
matchings: OEIS A351413 Latin examples of orders 2-7 (2, 3, 10, 9, 48, 61), Ong et al. 2025 instances of orders 7, 9,
11, 13, 15 (81, 365, 1690, 7123, 27059), and the power-of-2 Latin G(8) (268). Order-4 instances with 10 and order-5
instances with 16 stable matchings are re-found by search. CP-SAT reports INFEASIBLE for "order 3, >= 4" and
"order 4, >= 11" (re-derivations of the known M(3) = 3 and M(4) = 10; solver output, no proof log). Computationally
certified (counts); the INFEASIBLE answers are uncertified solver claims.

## Evidence
`reproduction/build_baselines.py` → `reproduction/build_baselines.out`; `reproduction/instances/*.txt`;
`work/A4_cpsat/*.out`.

## Verification
`verification/verify_all.py` stage V2 recounts each published instance with `count_lattice` and (n <= 7) `count_brute`.
Correlated-verification caveat: both counters were written by the same agent in one session.

## Novelty
Novelty class (§10): stronger or certified verification of a known claim (reproduction only; no new result).

## Caveats and open questions
Thurber 2002 instances for n = 10, 12 were not rebuilt (paper not read). The CP-SAT INFEASIBLE results carry no
DRAT/LRAT certificate.

## Provenance
Found by the PS-L041 probe agent, 2026-10-03, branch claude/jolly-faraday-hmxakl. Reproduce:
`python3 reproduction/build_baselines.py`. Disclosure status: private.

## Promotion
Not promoted.
