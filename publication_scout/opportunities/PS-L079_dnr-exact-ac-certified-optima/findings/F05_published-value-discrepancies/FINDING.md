# F05 Published 33/69-bus loss values are mutually inconsistent at the data-variant level

Opportunity: PS-L079 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P, O

## Claim
(a) Gautam et al. (arXiv:2008.07908, full text) report 139.1 kW for {7,9,14,32,37} (and attribute the same to HSA) and
a base loss of 202.3 kW; on MATPOWER data the certified loss of that configuration is 139.5513 kW (F03) and the base is
202.6771 kW, so their numbers are below the certified optimum for this data and cannot come from the MATPOWER variant
with an exact load flow. The cause may be a different data variant, a different model, or a reporting or solver error
(wording softened after red team). Red-team data-variant attack (`red_team/replication/rt_variants.py`, float): none of
r(7-8) = 1.7114 ohm (139.551 / 210.42 kW), Vslack = 1.001 (139.245 / 202.209), Vslack = 1.002 (138.940 / 201.742) or
Vbase = 12.7 kV (138.587 / 201.204) reproduces 139.1 and 202.3 kW together (negative result). Their "heuristic" {7,10,14,28,32} 140.5 kW vs ours 140.7058 kW.
(b) S1 Table 1 values (139.552 / 139.976 / 140.279 / 146.832 / 202.670) match ours to 0.001-0.007 kW: consistent up
to a small unexplained difference.
(c) For the 69-bus, S3 reports 96.20 kW for {14,57,61,69,70} and 99.59 kW for {14,56,61,69,70}, and 99.35 kW for
{13,18,56,61,69}. Not checked by us (no verified tie-line data). All configurations above are radial in the 33-bus graph.
Observation from reading and computing; it does not establish which papers are in error (data variants may explain it).

## Evidence
`verification/published_configs33.log` (50-digit BFS values and radiality/rank check), `literature/sources.md` S1, S3.

## Verification
Values recomputed with three implementations (F02). The discrepancy attribution is unverified.

## Novelty
S1 footnote 3 already notes data inconsistencies in the 33-bus literature. Novelty class (§10): correction of a
published claim (potential, not yet established: needs the authors' data variant).

## Caveats and open questions
Only 2 papers audited; a systematic audit needs a catalogue of dozens of claims with their stated data sources.

## Provenance
PS-L079 deep-dive agent, run claude/jolly-faraday-03q2px, 2026-10-03. Disclosure status: private.

## Promotion
Not promoted.
