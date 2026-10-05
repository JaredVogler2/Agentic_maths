# F01 Current bounds for m = 4..7 and openness gate

Opportunity: PS-L012 · Date found: 2026-10-04 · Label: `OPEN_CONFIRMED_AS_OF_20261004` · Track(s): P

## Claim
As far as a 2026-10-04 search at the stated inspection levels shows, the best published bounds on the optimal
deterministic competitive ratio rho*(m) of online-list P||Cmax (non-preemptive, identical machines) are:

| m | lower bound | source of LB | upper bound | source of UB |
|---|---|---|---|---|
| 4 | sqrt3 ≈ 1.7321 | Rudin–Chandrasekaran 2003 (asymptotic version: Braun–Chung–Graham 2025) | 1.7333 | Chen–van Vliet–Woeginger 1994 |
| 5 | 1.7462 | CvVW 1994 (via Sgall 1998, Table 1) | 1.7708 | CvVW 1994 / Galambos–Woeginger (Sgall [37,17]) |
| 6 | 1.7730 | CvVW 1994 (via Sgall 1998) | 1.8000 | same |
| 7 | 1.7910 | CvVW 1994 (via Sgall 1998) | 1.8229 | same |

The m = 5, 6 values quoted by Megow–Wiese 2013 are the same 1994 values (rounded); no later improvement for m = 5..7
was found. The lead's "2013-tabulated" numbers are therefore 1994 numbers, still current. Upper bounds for m = 4..6
reportedly coincide with Tan–Li's (2015) "pseudo lower bounds" (snippet level), so better algorithms need analysis
beyond the three standard OPT lower bounds.

## Evidence
`literature/sources.md` (S1–S13). Sgall 1998 Table 1 read in full text; Megow–Wiese, Dwibedy–Mohanty, Chen–Ye–Zhang,
Huang et al. read in full text (arXiv); Braun–Chung–Graham abstract + reference list; Semantic Scholar list of 108
works citing Rudin–Chandrasekaran 2003 scanned by title.

## Verification
Literature finding only. Two independent secondary sources (Sgall 1998 full text; Megow–Wiese 2013 full text) give the
same m = 5, 6 values. The primary source (CvVW 1994) was NOT read (ScienceDirect 403): the attribution of the m = 5..7
LBs to CvVW rests on Sgall's sentence "The other lower bounds for small m are due to [17]".

## Novelty
Novelty class (§10): literature identification (status of known bounds; no new result). Competition: no 2023–2026
computational work on deterministic small-m P||Cmax online-list found; Braun–Chung–Graham 2025 is analytic and only
m = 4; bin-stretching groups (Böhm/Lieskovský/Simon; Lhomme et al.) have the tools but no paper on this problem found.

## Caveats and open questions
Not read: CvVW 1994 full text (how the 1.7462/1.7730/1.7910 adversaries were constructed), Rudin's 2001 thesis
(might contain m = 5..7 improvements), Tan–Li 2015 full text, Gormley et al. SODA 2000 (2 pages). Any of these could
change the table; see owner tasks in STATUS.md.

## Provenance
Run claude/jolly-faraday-yp0iq0, 2026-10-04 (agent). Re-check: re-run the searches listed in `literature/sources.md`.
Disclosure status: private.

## Promotion
Not promoted.
