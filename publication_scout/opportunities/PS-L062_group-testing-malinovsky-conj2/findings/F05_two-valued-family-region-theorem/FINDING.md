# F05 Conjecture 2 fails on the whole two-valued family p = (a,a,a,a,b,b,b), a < b, at N = 7

Opportunity: PS-L062 · Date found: 2026-10-03 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Track(s): P

## Claim
For N = 7 and p = (a,a,a,a,b,b,b) with 1 - 1/sqrt2 <= a < b <= (3 - sqrt5)/2 (boundary values included),
GPTA*(p) - OPT_nested(p) >= a^2 b (1-a) (b-a) > 0. So the N = 7 counterexample of F01 is not an isolated point: every
such vector with a < b violates Conjecture 2 under the literal (fixed-order) reading of GPTA.
Status (updated 2026-10-03): computer-assisted proof, two independent exact methods (rational interval subdivision;
Bernstein-basis positivity), not reviewed by a human. Originally: one implementation, exact rational interval
arithmetic with subdivision.

## Evidence
* The legal certificate tree `verification/cert_N7_A.json` has expected cost E_tree(a,b) = -a^4b^3 + 6a^4b^2 - 11a^4b
  + 4a^4 - 4a^3b^2 + 17a^3b - 8a^3 - 9a^2b + 6a^2 + 3ab + 4a + 2b + 4 (`red_team/redteam_minN_2026-10-03/symbolic_gap.py`).
* For each of the 35 value-orders o, E[GPTA,o] - E_tree is divisible by (b - a); exact interval bounds prove
  R_o = (E[GPTA,o] - E_tree)/(b - a) >= a^2 b (1-a) on [0.29289, 0.38197]^2, with equality only for orders LHLHLLH and
  HLLHLLH (`red_team/redteam_minN_2026-10-03/region_proof.py`, output `out/region_proof.out`).
* Since OPT_nested <= E_tree, the bound on GPTA* - OPT follows. On a step-0.0005 grid (15753 points) OPT = E_tree, so the
  bound is attained there (not proved off the grid; not needed for the claim).

## Verification
Two implementations. (1) Red-team agent: exact rational interval subdivision (`region_proof.py`). (2) Orchestrator,
independent code (`verification/f05_sympy_2026-10-03/f05_sympy_check.py`, output `.out`): GPTA cost re-derived in
SymPy from the Malinovsky-Skorniakov Lemma-1 recursion, E_tree checked against the F01 value; for all 35 value-orders
(E_o - E_tree) is exactly divisible by (b - a); for LHLHLLH and HLLHLLH, R_o = a^2 b (1-a) holds as a polynomial
identity, so GPTA* - E_tree = a^2 b (1-a)(b - a) exactly on the whole range; for the other 33 orders
R_o - a^2 b (1-a) > 0.28 on a 61 x 61 rational grid (64,050 point checks; the rigorous all-points bound for these 33
orders rests on implementation (1) only); GPTA*(3/10,3/8) = 33135893/5120000 reproduced. Correlated-evidence caveat:
both by the same model family; a human check is still needed.

2026-10-03 (second rigorous certificate, Bernstein basis; `verification/f05_bernstein_2026-10-03/`, script
`f05_bernstein.py`, log `f05_bernstein.out`, README). The code is standard-library Python with exact Fractions and
shares no code with (1) or (2).
- GPTA was re-derived from Malinovsky 2020 Def. 1 for all 35 value-orders. A brute-force check over all 5040 unit
  orders at (3/10,3/8) gives GPTA* = 33135893/5120000.
- E_tree was evaluated from the tree definition by walking all 128 defect patterns through `cert_N7_A.json`. On
  128/128 paths every test is Sobel-Groll nested-legal and the leaf classifies all units correctly. The result equals
  the polynomial above and the F01 value 33126821/5120000.
- (E_o - E_tree) is exactly divisible by (b-a) for 35/35 orders.
- Q_o = R_o - a^2 b(1-a) is identically 0 for exactly LHLHLLH and HLLHLLH.
- For the other 33/33 orders, all tensor Bernstein coefficients of Q_o on the single box [29289/100000,
  38197/100000]^2 are strictly positive, with no subdivision needed. This box provably contains
  [1-1/sqrt2, (3-sqrt5)/2]^2 (exact squaring checks), so Q_o > 0 there for both a < b and a >= b.
- Negative controls: 10/10 rejected. They include Q_LLHLLHH - 3/10, Q_o - (min + 1/100) for all 33 orders, and three
  wrong E_tree polynomials.
- Result: computer-assisted proof, two independent exact methods (interval subdivision + Bernstein basis).
- Correction: the "> 0.28" above is wrong. The exact minimum of Q_o on the box over the 33 orders is about 0.0557
  (orders LHLLHLH/HLLLHLH at a = b = 38197/100000), and the 61 x 61 grid run in (2) itself reports 0.056. The theorem
  is unaffected.
- Correlated-evidence caveat: all three implementations come from one model family and use the same reading of
  Def. 1 (the returned unit goes to the front), so a human check is still needed.

## Novelty
Same audit as F01 (`literature/NOVELTY_REAUDIT_2026-10-03.md`, `red_team/STATEMENT_FIDELITY_2026-10-03.md`): no prior
report of any violation. Novelty class (§10): correction of a published claim (strengthens F01 to a family).

## Caveats and open questions
Holds under the literal fixed-order reading only; under the adaptive pairwise reading the conjecture is supported (F03).

## Provenance
Red-team agent, run claude/jolly-faraday-k2ueab, 2026-10-03; no owner direction. Reproduce:
`cd red_team/redteam_minN_2026-10-03 && python3 region_proof.py`. Disclosure status: private.

## Promotion
Not promoted (part of the PS-L062 headline).
