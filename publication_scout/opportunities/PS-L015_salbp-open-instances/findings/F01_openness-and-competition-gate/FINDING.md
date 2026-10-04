# F01 Openness and competition gate for SALBP-1/2 Otto-benchmark closure

Opportunity: PS-L015 · Date found: 2026-10-04 · Label: `OPEN_CONFIRMED_AS_OF_20261004` · Track(s): P

## Claim
As of 2026-10-04, at aggregate-count level: (a) Otto-1000 SALBP-1: the best published proof count is 350/525 (BBR14,
3600 s, Morrison et al. 2014; and I-BDP20/I-BBR20/I-BBR20' of Li et al. 2020, 900 s), PrecPack 306/525 at 350 s, so
about 175 instances have no published optimality proof by any single reported method (the union across methods is not
published in the sources read and could be slightly larger than 350). (b) Otto-100: 523/525 proved by PrecPack
(350 s); BBR14 513, Li et al. up to 517; whether the 2 PrecPack failures are closed by another method is unknown.
(c) Kramer et al. (2017) n = 250/500/750 SALBP-1: PrecPack (75 s) proves 444/353/330 of 525; only CPLEX (300 s) was
run before. (d) SALBP-2 (Álvarez-Miranda, Pereira, Vilà 2024): lead quotes ~65.9% of very large instances solved;
UNVERIFIED (snippet only). (e) No public per-instance open list was reachable: the 2013 site files are stale (F03), the
PrecPack GitHub repository is blocked here (HTTP 403 egress policy), the 2014/2020/2024 supplements are paywalled.
(f) Competition is active: PrecPack (Wang, You, Baldacci, Mo, Qin, Wei, Xu; arXiv:2609.17368, 2026-09-15, MIT code)
explicitly names "the largest SALBP-I instances" as their next area for improvement.
Observed from reading, not proved.

**Red-team amendment (2026-10-04, `red_team/RED_TEAM_2026-10-04.md`):** read "about 175" as an upper bound ("at most
about 175 unproved by any single published method; at least one open"). Pereira (2015, IJPR 53(11):3327, abstract)
independently speaks of "the 175 open instances from the benchmark set" and raised the best lower bound on 104 of
them; whether any of those then closed is unknown. (d) is corrected: the 2024 SALBP-2 BBR abstract snippet gives
"over 90% of the large (100 tasks) and 76.5% of the very large (1000 tasks)"; the 65.9% figure appears tied to SALBP-1
in another snippet; both UNVERIFIED. (f) is strengthened: ZIB Report 26-03 (Kuroiwa, Shinano, Beck, April 2026,
full text) runs massively parallel DIDP (up to 49,152 cores) on the Otto SALBP-1 sets and claims no SALBP-1
closures, so openness stands and a second, HPC-scale competitor is active.

## Evidence
`literature/sources.md` S1 (full text, Table 3 and §4.3.3), S2 (data and xlsx, full), S4-S6 (snippets).
`deep_dive.md` §2.

## Verification
Red team 2026-10-04: aggregate counts re-read in PrecPack Table 3 (match); new sources above. Earlier: single agent; numbers transcribed from S1 Table 3 (pdftotext). Not cross-checked against the original 2014/2020
papers (paywalled).

## Novelty
Searches 2026-10-04: arXiv API newest 40 "assembly line balancing" (to 2026-08-25), web searches on Otto-1000 open
instances and SALBP-2 BBR 2024, Crossref metadata for S4. Novelty class (§10): literature identification (status of
the benchmark), not a result.

## Caveats and open questions
Per-instance identity of the open set is the main gap; the PrecPack repository (if it has per-instance CSVs) would
settle it in minutes. SALBP-2 status rests on a snippet.

## Provenance
claude/jolly-faraday-ydip6g, 2026-10-04, autonomous run. Private. Reproduce: read `literature/sources.md` S1 and
`pdftotext -layout` of https://arxiv.org/pdf/2609.17368, lines around "Table 3".

## Promotion
Not promoted.
