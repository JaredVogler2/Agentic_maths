# F01 Openness and competition gate for delta_3 (three-agent MMS gap), as of 2026-10-03

Opportunity: PS-L038 · Date found: 2026-10-03 · Label: `OPEN_CONFIRMED_AS_OF_20261003` · Track(s): P

## Claim
No work found (search level, 2026-10-03) reports a 3-agent additive instance with MMS gap > 1/40 (goods) or > 1/43
(chores) for any number of items. FST (arXiv:2104.04977v2 §7, full text) pose determining δ3 as open, with
1/40 ≤ δ3 ≤ 1/9 at the time; Feige-Norkin (arXiv:2205.05363, abstract) improved the upper bound to δ3 ≤ 1/12.
Ezra-Garbuz (arXiv:2609.15085, 14 Sep 2026, full text via HTML summary; red team re-read the full PDF 2026-10-04 and confirmed it
has no n = 3 analysis) improve the universal bound with n = 4 (20/21, 31/30)
and do not analyse n = 3. Consequence for framing: a 3-agent result would narrow δ3 only, not the universal constant.

## Evidence
`deep_dive.md` §2; `literature/s2_citing_fst.txt` (114 Semantic Scholar citers, titles); `literature/arxiv_q.xml`
(arXiv API, 40 newest "maximin share" + three + agents); abstracts of 2302.00264 (Hummel), 2609.08954 (Gölz, PMMS),
2609.15841 (Gupta-Seetharaman, complexity), 2608.30267 (Qin).

## Verification
Search-based only. Not done: theses (Sapir, Tauber, Hummel), Feige's home page, GitHub code search, MathOverflow.

## Novelty
Novelty class (§10): literature identification (openness check only).

## Caveats and open questions
Competition is real: two Sept 2026 groups (Ezra-Garbuz; Gölz) used exhaustive computer checks on n = 3/4 instances.

## Provenance
Run claude/jolly-faraday-tnc5k0, 2026-10-03. Private.

## Promotion
Not promoted.
