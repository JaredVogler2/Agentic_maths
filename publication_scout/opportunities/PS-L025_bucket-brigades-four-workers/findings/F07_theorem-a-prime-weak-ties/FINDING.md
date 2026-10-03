# F07 Theorem A′: weakly decreasing speeds v1 > v2 ≥ v3 ≥ v4, v2 > v4

Opportunity: PS-L025 · Date found: 2026-10-03 · Label: `PROOF_DRAFT` · Track(s): P

## Claim
Same model as Theorem A (ADLM 2026, Sec. 1.2, n = 4). Suppose v1 > v2 ≥ v3 ≥ v4 and v2 > v4. Then every orbit lands,
after finitely many resets, exactly on the standard 4-cycle or on one of the exceptional orbits. There are four of them
when v3 > v4. There are three when v3 = v4: the adjacent-zero-gap orbit then collapses onto the standard cycle, and by
Corollary 5 no separate adjacent orbit exists. In the remaining tie case of ADLM's hypothesis class, v2 = v3 = v4, the
dichotomy fails: a neutral family of periodic orbits exists for every v1, shown by hand substitution. This is
consistent with F05.
Proved in the write-up (`manuscript/THEOREM_A_WRITEUP.md`, Sec. 8A). Lemma E_4 is re-proved under the weaker
hypotheses.

## Evidence
`manuscript/THEOREM_A_WRITEUP.md` §8A. `verification/theorem_a_certificates.py` stage C4T: Lemma E_4 quantities and
the closed-form orbit gaps at v2 = v3 and v3 = v4, 70 strictly positive checks; exactly the 4 predicted O_adj gaps
vanish at v3 = v4. Stage C5T: 21 tie speed vectors, 74 exceptional orbits checked with the exact true map, 0 failures.
Log: `verification/logs/theorem_a_certificates_20261003.log` (PASS).

## Verification
Written by the agent that applied the referee's fixes. **Not yet refereed separately.** The referee only sketched this
case and ran observed checks. One model family throughout, so the evidence is correlated.

## Novelty
ADLM treat n = 3 only, and their Thm 1.3 allows ties. No n ≥ 4 work was found (`literature/FORWARD_CITATIONS_2026-10-03.md`).
Novelty class (§10): new result, part of the Theorem A note.

## Caveats and open questions
Still open: v1 = v2; the other 23 speed orderings; n ≥ 5; basin measure; landing-time bounds.

## Provenance
Run `claude/jolly-faraday-v7iv3b`, 2026-10-03 (referee-fix agent, from the referee's sketch). Private.

## Promotion
Not promoted: it belongs to the Theorem A note.
