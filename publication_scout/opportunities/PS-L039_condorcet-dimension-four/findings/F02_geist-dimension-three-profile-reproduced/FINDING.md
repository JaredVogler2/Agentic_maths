# F02 Definition-level checker reproduces Geist's 6x6 dimension-3 profile; search method rediscovers one

Opportunity: PS-L039 · Date found: 2026-10-03 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
(a) The profile of Geist (arXiv:1402.4303v2, Fig. 3; 6 voters, 6 candidates) has Condorcet dimension exactly 3:
all 15 pairs fail to be CWS and {0,1,2} is a CWS (exact integer check).
(b) Positive control of the A3 search method at k = 2: for m = 6 it finds a profile of dimension 3
(6 voters with weight 1/6 each: 0542|13, 1430|25, 2104|35, 3052|14, 4320|15, 5210|34, bottom two candidates
completed arbitrarily), confirmed by the checker; for m = 4, 5 it returns refutation trees (dimension <= 2 for every
profile on <= 5 candidates, any number of voters), accepted by the independent tree checker. This agrees with
Zilberstein et al. Table 3 (MILP value 0.467 < 1/2 at m = 5, k = 2; 0.500 at m = 6) and Geist's minimality claim.

## Evidence
`verification/cws_checker.py` (output `work/A1_definition_verifier/geist_check_output.txt`);
`work/A3_farkas_branch_search/k2_m6_candidate1.json`, `k2_m4.json`, `k2_m5.json`; `verification/check_tree.py`.

## Verification
Checker enumerates all subsets by size; negative controls: 187/200 random transpositions of the Geist profile drop the
dimension below 3; invalid rankings rejected; duplicated profile keeps dimension 3. Tree checker negative controls
20/20 rejected for k=2, m=4 and m=5.

## Novelty
Novelty class: rediscovery (baseline reproduction). The m <= 5, k = 2 certificate is a certified version of a known
computational value.

## Caveats and open questions
None for (a). Same-agent checker (correlated verification caveat).

## Provenance
2026-10-03 pilot. Reproduce: `python3 verification/cws_checker.py`.

## Promotion
Not promoted.
