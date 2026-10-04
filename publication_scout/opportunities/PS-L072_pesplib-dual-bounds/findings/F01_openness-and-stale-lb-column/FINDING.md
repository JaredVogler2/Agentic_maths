# F01 Openness gate: PESPlib dual bounds open; the page's lower-bound column is stale

Opportunity: PS-L072 · Date found: 2026-10-03 · Label: `OPEN_CONFIRMED_AS_OF_20261003` · Track(s): P, O

## Claim
(a) As of 2026-10-03 no PESPlib instance is proven optimal, and the best published dual bounds found leave gaps of
about 30-50% (BL1 4,252,778 vs primal 6,134,104, 30.7%; R4L4v 38,307,814 vs 60,097,211, 36.3%; R4L4 17,961,400 vs
35,799,285, 49.8%) [red team 2026-10-03c: was "about 30-36%"; per-instance table in
`red_team/rt_2026-10-03c/gaps.out`]. (b) The "Best lower bound" column of
the PESPlib page (https://timpasslib.aalto.fi/pesplib.html, read in full 2026-10-03) is stale: it lists BL1 3,668,148,
BL2 3,943,811, BL3 3,571,976, BL4 3,131,491, R4L4v 32,296,041, while Lindner & Masing (arXiv:2306.02746 v1, Tables 3-4,
full text read 2026-10-03) report 4,252,778, 4,299,517, 4,290,946, 3,923,974 and 38,307,814, and also cite higher
railway bounds from Masing et al. (2023) (e.g. R1L2 19,886,799 vs page 19,414,800) and N. Lindner et al. (2021) for
R1L1 (20,901,883 vs page 20,230,655). The page itself says "Lower bounds are not verified." (c) The lead's premise
that the bus instances received the least dual-bound attention is stale: the 2023 split-closure paper improved
exactly BL1-BL4.

Red-team note (2026-10-03c): the split-closure values are the best known dual bounds only for BL1-BL4 and R4L4v;
for R1L1-R4L3 the best are the Masing et al. (2023) / N. Lindner et al. (2021) values cited in Table 4, and for
R4L4 and R1L1v the page value. The page column is below the literature for 20 of the 22 instances.

## Evidence
`literature/pesplib.html`, `literature/pesplib_text_20261003.txt`, `literature/lm2306.txt` (lines ~1810-1890),
`literature/rl2510.txt`, `literature/arxiv_abs_*_20261003.xml`; table in `deep_dive.md` §2.

## Verification
Reading only. The "N. Lindner et al. (2021)" and "Masing et al. (2023)" values are as cited in arXiv:2306.02746, not
re-read in the original sources (UNVERIFIED_FROM_MEMORY status does not apply: they were read in the citing table).
FU Berlin repository items (likely a Masing dissertation) returned HTTP 429: blocked, not passed; a newer bound
there is possible.

## Novelty
Novelty class (§10): literature identification (openness check, plus a stale-table observation useful for track O).

## Caveats and open questions
The page's primal entries are current (Ramos, Aug 2026), so the stale LB column is a maintenance gap, not an error in
any paper. Reporting it to the maintainers would be a public action requiring owner approval.

## Provenance
Run claude/jolly-faraday-tnc5k0, 2026-10-03. Private.

## Promotion
Not promoted.
