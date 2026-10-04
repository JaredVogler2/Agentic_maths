# F04 Exactly certified cycle-inequality LP bounds stay below the published dual bounds (negative)

Opportunity: PS-L072 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P, O

## Claim
Computationally certified (exact rational check of an LP dual certificate; validity proof in `verification/SPEC.md`):
the optimum weighted slack of each instance is at least the value below. Each bound comes from simple cycle
inequalities (60-r) sum_{C+} s + r sum_{C-} s >= r(60-r), separated on minimum-spanning-tree fundamental cycles of the
current LP slack and solved by HiGHS 1.15.1 (2 threads, seed 1, wall time as listed).

| instance | wall time | certified LB | page LB (2026-10-03) | best literature LB (F01) | certified / literature |
|---|---|---|---|---|---|
| BL1 | 1,080 s | 3,636,152 | 3,668,148 | 4,252,778 | 85.5% |
| BL2 | 480 s | 3,495,468 | 3,943,811 | 4,299,517 | 81.3% |
| BL3 | 480 s | 3,131,082 | 3,571,976 | 4,290,946 | 73.0% |
| BL4 | 480 s | 2,825,542 | 3,131,491 | 3,923,974 | 72.0% |
| R1L1 | 840 s | 14,568,537 | 20,230,655 | 20,901,883 | 69.7% |

No certified value exceeds the best literature bound; this is a negative result for the "beat the published LB" goal,
and a positive result only as an independently checkable reproduction of nontrivial bounds of the right order.
All certified values are also below the stale page column (BL1 is closest: 99.1% of the page's 3,668,148 from
Borndörfer, Lindner and Roth 2020; BL2 88.6%, BL3 87.7%, BL4 90.2%, R1L1 72.0%).
The BL1 LP was still rising when stopped (3.15 M at 312 s, 3.40 M at 597 s, 3.64 M at 1,080 s; 343 new cuts in the
last round), so these are budget-limited values, not the simple-cycle closure.

## Evidence
`work/A2_cycle_cut_lp/` (`cut_lp.py`, run logs, certificates `*_cert_*.json`, exact checks `*.verify.txt`).
A 40 s run of the flip-inequality variant (`work/A3_flip_cut_lp/`) certified 1,774,163 on BL1 (301 of 1,173 active
cuts with flipped arcs), confirming the verifier handles flip cuts on real data.

## Verification
* `verification/check_lb_certificate.py` (written separately from the search code: re-reads the instance, re-derives
  each residue, checks closed walks and arc multiplicity, exact `Fraction` arithmetic, penalty repair of dual
  infeasibility). Each run prints the number of cuts and activities checked (BL1: 1,557 cuts on 3,633 activities).
* Claiming 3,668,148 with the BL1 certificate is rejected (`BL1_cert_1080s.verify.txt`).
* `verification/test_lb_verifier.py` (`test_lb_verifier.out`): on 60 feasible random 4-event instances every certified
  bound (simple and flip cuts, all simple cycles) is <= the brute-force optimum over all 216,000 potentials; flip LB
  equals the optimum on 59 of 60; 5/5 mutated BL1 certificates rejected.
* Correlated-verification caveat: verifier, tests and search are agent-written in the same session; the validity
  argument is a short written proof (SPEC.md), not externally reviewed.

## Novelty
Cycle inequalities are classical (Odijk 1994; flip/split closure Lindner & Masing arXiv:2306.02746). Novelty class
(§10): stronger or certified verification of a known claim, at most (the bounds themselves are weaker than published
ones). The only new element is an exact, independently checkable certificate format, which the PESPlib page lacks
("Lower bounds are not verified").

## Caveats and open questions
Separation used only MST fundamental cycles; better cycle selection and flip cuts would raise the values, but the
source paper shows even the full split closure needs ~4 h per instance and stops at 31-55% gaps.

## Provenance
Run claude/jolly-faraday-tnc5k0, 2026-10-03. Reproduce: `python3 verification/check_lb_certificate.py data/BL1.txt
work/A2_cycle_cut_lp/BL1_cert_1080s.json 3636152`. Private.

## Promotion
Not promoted.
