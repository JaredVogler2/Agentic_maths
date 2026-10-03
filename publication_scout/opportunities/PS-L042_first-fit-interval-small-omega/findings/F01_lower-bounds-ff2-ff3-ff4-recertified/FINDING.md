# F01 Lower bounds FF(2) >= 4, FF(3) >= 7, FF(4) >= 11 re-certified by explicit interval certificates

Opportunity: PS-L042 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
There are interval graphs with clique number 2, 3, 4 and presentation orders on which First-Fit uses 4, 7, 11 colours
respectively. Hence FF(2) >= 4, FF(3) >= 7, FF(4) >= 11. Computationally certified (explicit certificates).

## Evidence
`verification/certs/w2k4.json` (8 intervals), `w3k7.json` (19), `w4k11.json` (4909), `w4k11_min.json` (118; support
closure of one colour-11 interval, produced by `work/A2_automaton/shrink_cert.py`). Certificates were produced by the
automaton search `work/A2_automaton/ffauto.cpp` (session 1) via the run-to-interval conversion of Lemma C ("<=").
sha256: w2k4 c9b2e145..., w3k7 8e223ad9..., w4k11 5d9f2ea8..., w4k11_min 0f9616cc....

## Verification
`verification/check_ff_certificate.py` (definition level, shares no code with the search): replays FF literally in
the given order with exact rationals, computes the clique number twice (endpoint sweep and networkx Bron-Kerbosch on the
explicit graph). Log: `verification/logs/cert_checks_20261003.log`. All four ACCEPT; pairs examined 28 / 171 /
12,046,686 / 6,903. Negative controls: w-1 and k+1 REJECT on all four; deleting the top interval REJECTs (w2k4, w3k7,
w4k11_min); 200 random mutations (delete / shrink / swap order) on w2k4, w3k7, w4k11_min rejected 172, 178, 158
(mutations need not all destroy a certificate). Random-mutation controls on the 4909-interval certificate were skipped
for runtime. Correlated-verification caveat: checker and search written by agents of the same model family.

## Novelty
FF(2) >= 4 and FF(3) >= 7: KST 2016 (arXiv:1506.00192) Figs. 3 and 5; Li-Wu 2012 slides 14-15. FF(4) >= 11: Li-Wu
2012 slide 16 ("FF(4) >= 16 - 5 = 11"), and their FF(k) >= 4k - 5. Novelty class (§10): rediscovery (with a
certified, machine-checkable form of the known constructions).

## Caveats and open questions
None for the lower bounds themselves.

## Provenance
Session 1 (2026-10-03, cut off) produced the certificates; session 2 (2026-10-03) re-ran the checks. Reproduce:
`python3 verification/check_ff_certificate.py --negative-controls verification/certs/w3k7.json`.

## Promotion
Not promoted (baseline for F02/F03).
