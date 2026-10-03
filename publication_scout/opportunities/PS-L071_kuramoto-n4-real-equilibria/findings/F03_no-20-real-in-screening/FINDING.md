# F03 Null screening result: no K4 instance with 20 (or, for positive couplings, more than 16) real equilibria found

Opportunity: PS-L071 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Observed (not proved): in about 40 CPU-minutes of numerical screening (hill-climbing on the real-solution count,
~170 000 parameter-homotopy evaluations, 49 restart endpoints), the best counts reached were
signed couplings with P = 0: 18 (2 endpoints); signed couplings with free P: 16; positive couplings with free P: 16
(4 endpoints); positive couplings with P = 0: 14. No instance with 20 real (or 18 real with positive couplings)
was seen. At the 18-real endpoints the remaining conjugate pair stayed far from the real torus (max |Im theta|
about 5 in the angle metric), i.e. hill-climbing showed no sign of the last pair approaching the real locus.

## Evidence
work/search.py, work/homotopy.py; run logs work/runs/*.jsonl, summaries work/runs/batch1.summary, batch2.summary,
endpoint tally work/runs/restart_endpoint_counts.txt. Screener cross-checked against the exact counter on 12 random
rational instances (12/12 agree, work/test_screen.out); every record claimed elsewhere was re-certified exactly.

## Verification
Screening only. A null search is weak evidence: the objective is piecewise constant, the search is local, the
budget was small, and the parameter homotopy occasionally fails at the start (then the point is skipped).

## Novelty
Consistent with Lindberg et al. 2020 (max 18 found in >= 1.4 million samples at P = 0) and MNMH 2016. Novelty class:
none (supporting observation).

## Caveats and open questions
What a better attack needs: (1) a discriminant-aware objective (distance to the real discriminant locus, e.g. via
the routing-function / pseudo-witness-set machinery of Breiding et al. arXiv:2601.04383) instead of count + min |Im|;
(2) exploit MNMH's P = 0 sextic reduction exactly (count positive roots of a sextic: decide whether 6 positive roots
are possible — this is a 5-parameter real-algebraic question that may admit a proof that P = 0 caps at 18);
(3) for P != 0, continuation from the 18-real P = 0 instances along P-directions that split the fold;
(4) a compiled homotopy solver (HomotopyContinuation.jl) for ~10^7 evaluations.

## Provenance
2026-10-03, research agent, branch claude/jolly-faraday-w0hui6. Reproduce one run:
`python3 work/search.py signedP0 1 120 /tmp/out.jsonl`. Disclosure status: private.

## Promotion
Not promoted.
