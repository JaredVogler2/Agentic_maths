# F03 Regimes where the optimal gaps never decline (monotone non-decreasing optimum)

Opportunity: PS-L026 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` (each instance certified; the pattern is
not proved) · Track(s): P

## Claim
Among the certified optima of F02, the largest gap is the **last** one, so the optimum is non-decreasing and has no
decline at the end, in these cases:
* V1, n = 3: all 15 omega values (x_1 < x_2 always; e.g. omega = 0.5: x = (0.8890, 1.0527));
* V1, n = 4 with omega in {0.95, 0.98, 0.99}; V1, n = 5 with omega = 0.99 (e.g. (0.0122, 0.1670, 0.3243, 0.3530));
* V2 (wW = 1): 131 of 384 instances. With wO = 25 this holds for every n = 3..10 at tau in {0.8, 1.0, 1.2} (wI in
  {0, 0.2}), and at most of the other wO = 25 settings too.

These optima are still dome-shaped in the weak sense (ties and a one-sided dome are allowed). They do contradict the
descriptive folklore "shorter allowances ... late in the session" (S3, S2) in these regimes. For n = 3 the end
decline never happens on the tested grid.

## Evidence
`work/A3_certify/cert_V1.jsonl`, `cert_V2.jsonl`; the extraction is the one-liner in LOG.md (peak index = last).

## Verification
As in F02 (certified boxes of radius 1e-40; for n <= 5 the symbolic cross-check applies).

## Novelty
Not searched specifically. It is plausibly visible in published figures with high overtime or idle weights (e.g.
Kaandorp-Koole 2007 Fig. 1, Hassin-Mendel 2008 Fig. 1 with large gamma). These figures were not re-read for this
point.
Novelty class (§10): likely rediscovery; not claimed.

## Caveats and open questions
Whether "the last gap is the largest" holds for all omega at n = 3 could be checked symbolically: two variables, an
explicit closed form. This is a cheap stepping stone toward any proof.

## Provenance
Discovery agent, run claude/jolly-faraday-hmxakl, 2026-10-03. Disclosure status: private.

## Promotion
Not promoted.
