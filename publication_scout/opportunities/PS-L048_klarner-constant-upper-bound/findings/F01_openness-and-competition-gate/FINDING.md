# F01 Openness and competition gate for the rigorous upper bound on Klarner's constant

Opportunity: PS-L048 · Date found: 2026-10-04 · Label: `OPEN_CONFIRMED_AS_OF_20261004` · Track(s): P

## Claim
As of 2026-10-04 the best rigorous upper bound on Klarner's constant lambda (growth constant of fixed polyominoes)
found in the literature is lambda <= 4.5238 (V. Bui, arXiv:2511.00461 v2, 6 May 2026; 17 neighbourhood types,
convolution recurrences, rational certificate), improving lambda <= 4.5252 (Barequet-Shalah, arXiv:1906.11447 /
Algorithmica 2022, twigs with 21 dead cells). No later version of 2511.00461 (no v3) and no later improvement were
found. Observed, not proved: a literature search can miss things.

## Evidence
`literature/sources.md` (S1-S9), `literature/arxiv_search_20261004.txt` (arXiv API queries sorted by date, newest
polyomino paper 2026-09-24), web searches for "4.5238" and "Klarner's constant upper bound 2026". `deep_dive.md` §2.

## Verification
Single agent, correlated. Not done: Semantic Scholar / Google Scholar citation list of S1, M. Shalah's thesis, GitHub
(not searched), Bui's FU Berlin page document "klarner-recur.pdf" (not opened).

## Novelty
Novelty class (§10): literature identification of the state of the art (not a result).
Competition: HIGH. Bui has posted three papers on this programme in 13 months (2412.20143, 2510.06806 polyiamonds,
2511.00461 v1+v2) and the v1 abstract says "The framework can be extended, with modest computational assistance, to
further tighten the bound". AI competition: arXiv shows AI-agent papers using polyomino *packing* benchmarks
(2609.21032, 2609.15309) but zero AI-credited Klarner-constant results; the §5 park rule is not triggered.
Prior art for the *idea* used in F04 (exact counts inside a dominating recurrence): Barequet-Rote-Shalah polyiamond
bound (Acta Math. Univ. Comenianae 2019) used counts up to n = 75 with a composition recurrence; their 2015 polyomino
analogue was reported erroneous.

## Caveats and open questions
Bui could post an improved v3 at any time.

## Provenance
claude/jolly-faraday-koc9k0, 2026-10-04, autonomous run. Private.

## Promotion
Not promoted.

## Red team
RT01 (`red_team/RT01_20261004.md`, 2026-10-04): label supported. Independent collision search with different terms (arXiv API abs:polyominoes
newest, au:"Bui Vuong", "growth constant" AND "upper bound"; web searches; Bui polyiamond TeX 2510.06806v2) found no
collision; arXiv:2511.00461 still has only v1/v2. Bui's FU Berlin homepage and klarner-recur.pdf now redirect (302)
and the cmup.fc.up.pt seminar page "New bounds on Klarner's constant" returned HTTP 500: both unread (gap). Note:
4.5238 is itself an unrefereed preprint; the best peer-reviewed bound is 4.5252 (Barequet-Shalah).
