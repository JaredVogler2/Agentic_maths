# F09 Red team of F08: edge A for γ1 = γ2 survives an independent exact DP (28,800 edge states) and an independent symbolic re-derivation

Opportunity: PS-L023 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` (finite exact checks; F08's
all-n proof keeps its own label `PROOF_DRAFT`) · Track(s): P

## Claim
1. For 480 random rational parameter sets with γ1 = γ2 and (C) true, SP1 is optimal at every edge state (1,n),
   n ≤ 60. At all 28,800 of these states, Δ(1,n) equals (w2/(µ2/γ+1))(w1/w2 − X(n)) exactly, and X(n) lies strictly
   between µ2/µ1 and (µ2+γ)/(µ1+γ), as F08's Theorem A states. Δ is computed by an exact DP written from the model
   text alone.
2. Every algebraic step of F08 was re-derived by an independent sympy route (23 identities). This includes a
   stronger form of the first integral, (n+b−1)Y_n = (n−1)Y_{n−1} identically in (L(n−1), U(n−1)), and a direct
   proof of (★) at a = b+1 that does not need the continuity argument.
3. No flaw or claim-affecting gap was found in F08 (verdict SURVIVES).

## Evidence
`red_team/REDTEAM_F08_2026-10-03.md`; code and outputs in `red_team/redteam_F08_2026-10-03/` (`rt8_dp.py`,
`rt8_check.py`, `rt8_largen.py`, `rt8_sym.py`, `*_output.txt`).

## Verification
Exact Fractions throughout. Two DP methods (first-step recursion; closed-form Beta/hypergeometric survivor law)
agree on 980 Δ values. 28,800 edge states (Δ ≥ 0, identity, betweenness); 10,200 boundary sign predictions; 21,000
large-n (n ≤ 1500) exact checks of the first integral and of betweenness. Negative controls: C2 violated gives
Δ(1,1) < 0 in 60/60 sets. With C1 violated and C2 true, the first violation sits at the predicted index in 60/60.
The mutated sequence breaks the identity in 60/60 sets, and γ1 ≠ γ2 breaks it in 40/40. Same model family as the
F08 author, so the evidence is correlated.

## Novelty
Novelty class: stronger verification of a project claim. Not a result on its own.

## Caveats and open questions
Finite checks only (n ≤ 60 against the DP; n ≤ 1500 for the sequences). F08's Corollary for all n still depends
on F07's edge-A identity (proof draft). Interior states are untouched apart from a 10×10 bonus box on 40 sets
(4,000 Δ values, 0 negative).

## Provenance
Red-team agent session, run claude/jolly-faraday-8pbn9a, 2026-10-03, under a workflow orchestration script with no
human direction in-session. Reproduce: `cd red_team/redteam_F08_2026-10-03 && python3 rt8_sym.py && python3
rt8_check.py 60 60 && python3 rt8_largen.py 1500` (about 1 min, one core). Disclosure status: private.

## Promotion
Not promoted.
