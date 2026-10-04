# F02 The 2-state case is already settled in the literature (all traffic levels)

Opportunity: PS-L027 · Date found: 2026-10-04 · Label: `PRIOR_ART_COLLISION` · Track(s): P

## Claim
For every 2-state Markov environment the ordering c1 ≤ c2 ⇒ w(c1) ≥ w(c2) holds, at every stable traffic level and
for every IID service law. Sources (as described by Leskelä 2022, full text read): Chang–Chao–Pinedo (1991) proved (1)
for finite CTMCs with q_ij = α_i for all i ≠ j — every 2-state chain has this form; Bäuerle–Rolski (1998) proved it
when Q and its time reversal are stochastically monotone, and Leskelä states the consequence "(1) holds whenever the
baseline intensity λ(t) is a reversible and stochastically monotone CTMC, such as a two-state CTMC, or a birth-and-death
process." At second order in light traffic the same follows for every reversible chain from Shmalo Cor. 7.4 (and, by
F06, for every service law).

## Evidence
Leskelä 2022 §3 (full text). CCP 1991 and Bäuerle–Rolski 1998: abstract/metadata only — the exact hypotheses
(e.g. whether CCP need the q_ij = α_i form with distinct intensities) are UNVERIFIED beyond Leskelä's description.
Own check: every 2-state generator [[−α1, α1],[α2, −α2]] has q_12 = α1, q_21 = α2 (CCP form) and is reversible and
stochastically monotone for either ordering of the two intensity values.

## Verification
Reading only; correlated single-agent reading. CCP and BR full texts not read.

## Novelty
Novelty class (§10): literature identification. The lead's option (a) ("a proof that the monotonicity holds for all
2-state Markov environments") is not available as a contribution.

## Caveats and open questions
3-state environments: not covered by CCP/BR unless of the α_i form or (reversible and monotone). Open (see F05, F07).

## Red team
RT01 (`red_team/RT01_20261004.md`): label correct; no change.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04. Private.

## Promotion
Not promoted.
