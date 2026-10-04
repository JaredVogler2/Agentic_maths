# F06 Second-order reversals: the service law is without loss of generality deterministic

Opportunity: PS-L027 · Date found: 2026-10-04 · Label: `PROOF_DRAFT` · Track(s): P

## Claim
Let F be a bounded, mean-square-continuous stationary environment with covariance spectral measure μ, and
Φ_B(c) := ∫ H_B(cω) μ(dω), H_B(s) = E(1 − cos sB)/s² (Shmalo eq. (1.10), (6.2): A_B(c) = a²b1b2/2 + b1 Φ_B(c)).
Then there exist a service law B (finite second moment) and c1 < c2 with A_B(c2) > A_B(c1) **iff** there exist
c1' < c2' with A_1(c2') > A_1(c1') for unit deterministic service, i.e. iff c ↦ Var(F̄_c) is not nonincreasing
(Shmalo Prop. 7.1).

## Proof sketch
(⇐) take B ≡ 1. (⇒) The a²b1b2/2 term does not depend on c and b1 > 0, so A_B(c2) > A_B(c1) iff
Φ_B(c2) > Φ_B(c1). For fixed s, H_B(s) = ∫ H_b(s) P_B(db) with H_b(s) = (1 − cos sb)/s² ≥ 0 (and H_0 ≡ 0), and Fubini
(μ finite, H_b ≤ b²/2, E B² < ∞) gives Φ_B(c) = ∫ Φ_b(c) P_B(db). If Φ_b(c2) ≤ Φ_b(c1) for every b > 0 the integral
inequality would fail, so some b > 0 has Φ_b(c2) > Φ_b(c1). Finally H_b(s) = b² H_1(bs), hence Φ_b(c) = b² Φ_1(bc):
the pair (bc1, bc2) works for unit service. ∎
Consequence: the smallest number of environment states admitting a light-traffic (second-order) counterexample with
*some* service law equals the smallest n for which some n-state chain has Var(F̄_c) non-monotone in c. Combined with
Shmalo Cor. 7.4 (reversible ⇒ nonincreasing) — and since a reversible chain's covariance is a positive mixture of
decaying exponentials, for which A_B is nonincreasing for every B directly from (1.8) — no reversible environment of
any size gives a second-order reversal for any service law.

## Verification
Written argument only; checked against Shmalo's Lemma 6.1 notation. Needs an independent read.

## Novelty
Elementary and very likely implicit in Shmalo's Theorem 6.2 proof (which uses the converse direction for a fixed
service law); not checked against older light-traffic literature. Novelty class: probably *new proof/remark of a
known-type fact*; not claimed as new.

## Caveats and open questions
Second order only; says nothing about moderate/heavy traffic.

## Red team
RT01 (`red_team/RT01_20261004.md`): correct, though probably implicit in Shmalo Thm 6.2 and §7 (F06 already says so). No change.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04. Private.

## Promotion
Not promoted.
