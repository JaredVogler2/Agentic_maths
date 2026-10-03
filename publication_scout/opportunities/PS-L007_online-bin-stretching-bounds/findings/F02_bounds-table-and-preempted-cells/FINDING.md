# F02 Current bounds table (2026-10-03): lead record stale; cheapest stepping stones already claimed by a competitor

Opportunity: PS-L007 · Date found: 2026-10-03 · Label: `OPEN_CONFIRMED_AS_OF_20261003` · Track(s): P

## Claim
As of 2026-10-03 (read, not computed): s*(m) is open for every m ≥ 3. Published LBs: 56/41 (m = 3, Böhm–Simon, TCS
2022), 19/14 (m = 4, 5), 15/11 (m = 6, 7, 8; Lhomme–Romane–Catusse–Brauner arXiv:2207.04931), 4/3 (m ≥ 9). UBs: 11/8
(m = 3), 39/28, 31/22, 20/14 = 10/7, 16/11, 19/13 (m = 4..8, Lieskovský LATIN 2024; exact fractions quoted from the
secondary source Lhomme thesis §1.3 (S14), consistent with the decimals 1.393, 1.410, 1.429, 1.455, 1.462 tabulated in
arXiv:2407.08376; LATIN text itself unread; arXiv 2022 values 31/22, 23/16, 19/13 for m = 4..6), 3/2 (all m), 139/93 for sufficiently large m (arXiv:2407.08376). The lead record's
"19/14 for m = 3..5" is stale for m = 3. Böhm's public README (table dated 2023-06-29) claims **unpublished** 41/30 for
m = 3 (Coq-verified) and 19/14 for m = 9–12 (unverified), pre-empting the "m = 9 or 10" stepping stone. Sources
disagree on whether 15/11 for m = 8 is Coq-certified. Competition is current: the Grenoble group's PhD thesis (Lhomme,
UGA, defended 2025-12-08, HAL deposit 2026-08-31, S14) contains no new deterministic bound (its Table 2.1 equals
arXiv:2207.04931 Table 2) and states "The bin stretching problem is still open for 3 bins"; 2025 SSRN/HAL deposits of
the group's 2022–2025 preprints exist (S16).

## Evidence
`literature/sources.md` (S1–S16; S14 thesis added after the red team; full text of arXiv:2001.01125, 2207.04931, 2201.12393, 1404.5569, intro of
2407.08376, 2506.17271), `literature/binstretch_README_snapshot_20261003.md`, `lead.md` table.

## Verification
Two independent tabulations agree with our table: arXiv:2207.04931 Table 1 (2022) and arXiv:2407.08376 p. 3 (2024);
arXiv:2506.17271 (2025-06) confirms "the best known lower bound for 4 bins is 19/14". Index searches (OpenAlex,
Semantic Scholar, dblp) were blocked, so forward citations were covered through arXiv and (finalizer pass) the HAL API
and Crossref. The deep-dive pass missed S14; the red team (`red_team/RED_TEAM_2026-10-03.md`) found it and the
finalizer re-downloaded and re-checked the quoted passages (same SHA-256). Agent-only reading: correlated evidence.

## Novelty
Novelty class (§10): literature identification (a status update of the lead record, not a result).

## Caveats and open questions
LATIN 2024 exact fractions seen only through S14 (secondary; LATIN text paywalled). Commit dates of the competitor repositories unknown (GitHub API blocked).
Böhm's dissertation located (S15, dspace.cuni.cz) but not read; it predates S1/S2/S9.

## Provenance
PS-L007 deep-dive agent, run claude/jolly-faraday-rc4neg, 2026-10-03. Disclosure status: private.

## Promotion
Not promoted.
