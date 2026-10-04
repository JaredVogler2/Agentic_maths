# F01 Openness gate: GPU value iteration already solved 2 of the 36 m = 5 settings, under a different capacity rule

Opportunity: PS-L064 · Date found: 2026-10-04 · Label: `PARTIAL_PRIOR_ART` · Track(s): P, O

## Claim
(Literature identification, from reading.) Farrington, Li, Wong and Utley (arXiv:2303.10672v1, Sec. 6 "Scenario C",
Table 6, Appendix C Tables 12-14) computed value-iteration policies for **two** m = 5 settings of the
Mirjalili (2022) / Abouee-Mehrizi et al. platelet model. Both have C_f = 10, C_h = 1, C_s = 20, C_w = 5. One is
exogenous (c0 = 1.6, 2.6, 2.8, 1.6); the other is baseline endogenous (c0 = 1.9, 3.1, 3.1, 2.5; c1 = -0.03, -0.06,
-0.03, -0.09). Their model differs from the authors' code: "maximum capacity of A_max for stock of each age ... excess
units are not accepted at delivery", |S| = 1,361,367, orders 0..20 in every state. The runs took 178,078 s and
178,023 s (49.5 h) on a GPU. They compared only with (s,S) heuristics (gaps 0.34% and 1.22%), not with the ADP policy
or the information-relaxation bound of S1, and reported m = 8 as infeasible. Any claim of "first exact m = 5 solution"
for these instances is therefore false. What remains open, to the depth of the audit in deep_dive.md §2:
the other 34 settings, the true gaps of the published ADP, Myopic and IR numbers, and the authors' own code model
(post-order stock <= 20).

## Evidence
`literature/SOURCES.md` S3 (full text arXiv v1 HTML, sha256 in `literature/hashes.txt`); S1, S2 and S4 for the
original claims.

## Verification
Single reader (agent). The quotes were checked against the downloaded HTML. The Annals of OR version was not opened
(owner task T4).

## Novelty
Novelty class (§10): literature identification.

## Caveats and open questions
The citing works of S1 itself could not be listed (API failure; owner task T3). The two 2026 blood-bank papers that cite
S3 were not opened (T2).

## Provenance
Run claude/jolly-faraday-7vsbpx, 2026-10-04. Agent reading; no owner decision yet.

## Promotion
Not promoted.
