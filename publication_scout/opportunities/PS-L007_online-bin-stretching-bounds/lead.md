# PS-L007 lead record

Source: `publication_scout/raw_leads.json` (lead_id PS-L007, scout O-07, tier A, file orchestrator_leads.jsonl,
recorded 2026-09-27 at snippet level). Title: "Online bin stretching: close gaps for 3..8 bins by certified game-tree
search". Question as recorded: "Tight stretching factor for online bin stretching with m bins; for m = 3 the gap is
[19/14, 11/8]; for m = 6..8 lower bound 15/11 (Coq-verified)." Strongest known result as recorded: "LB 19/14
(m = 3..5), 15/11 (m = 6..8); UB 11/8 for m = 3 (and computer-found algorithms, arXiv:2201.12393)". Competition:
"HIGH (two groups with specialised code and cluster compute)". Scout promise 1.

## Corrections to the lead record (verified 2026-10-03, see `literature/sources.md`)
1. **m = 3 lower bound is stale in the record.** It is 112/82 = 56/41 ≈ 1.3659 (Böhm–Simon, arXiv:2001.01125, TCS
   2022, Coq-certified), not 19/14; before that 45/33 (Böhm–Sgall–van Stee–Veselý 2014/2017). Böhm's binstretch
   README (table dated 2023-06-29) further claims an **unpublished** 41/30 ≈ 1.3667 (granularity 164/120, "verified by
   Coq"). The m = 3 gap is therefore [56/41, 11/8] published, [41/30, 11/8] claimed: width ≤ 0.0092.
2. **Upper bounds for m = 4..8 have moved.** arXiv:2201.12393 gives 31/22, 23/16, 19/13 for m = 4, 5, 6; the LATIN 2024
   version (as tabulated in arXiv:2407.08376, p. 3) gives ≈ 1.393, 1.410, 1.429, 1.455, 1.462 for m = 4..8 ; exact
   fractions 39/28, 31/22, 20/14 = 10/7, 16/11, 19/13, quoted from the secondary source Lhomme thesis §1.3 (S14);
   LATIN text itself paywalled and unread).
3. **General m:** UB 139/93 < 1.495 for sufficiently large m (Böhm, Lieskovský, Schmitt, Sgall, van Stee,
   arXiv:2407.08376, 2024); 3/2 for every m (2017).
4. **m = 9..12:** published LB is still 4/3, but Böhm's README claims an unpublished, unverified 19/14 for m = 9–12. The
   "uncovered cell m = 9 or 10" stepping stone in the task brief is therefore already claimed by a competitor.
5. **Coq status of 15/11 for m = 8** is inconsistent between sources: Böhm's README says "verified by Coq
   independently" (6–8); Lhomme's repository README says the 8-bin certificate "is being certified right now". The Lhomme thesis (S14) does not resolve this.
6. **Competition is more recent than the deep-dive pass recorded** (added after the red team): the Grenoble group's
   PhD thesis (Lhomme, Univ. Grenoble Alpes, defended 2025-12-08, HAL tel-05732592 deposited 2026-08-31) has no new
   deterministic bound but confirms the group's activity within the last 12 months; SSRN (2025-06/07) and HAL
   (2025-06, 2025-10) deposits of S2, S5, S6 also exist (S16).

## Current bounds table (as of 2026-10-03)

| m | lower bound (published) | source | upper bound | source |
|---|---|---|---|---|
| 2 | 4/3 | Kellerer et al. 1997 | 4/3 (tight) | Kellerer et al. 1997 |
| 3 | 56/41 ≈ 1.3659 (41/30 ≈ 1.3667 claimed unpublished) | Böhm–Simon 2022 (Böhm README 2023) | 11/8 = 1.375 | Böhm et al. 2017 |
| 4 | 19/14 ≈ 1.3571 | Gabay–Brauner–Kotov 2017; Böhm et al. 2017 | 39/28 ≈ 1.393 (LATIN 2024, via S14); 31/22 ≈ 1.409 (arXiv 2022) | Lieskovský |
| 5 | 19/14 | Böhm et al. 2017 | 31/22 ≈ 1.409 (LATIN, via S14); 23/16 (arXiv) | Lieskovský |
| 6 | 15/11 ≈ 1.3636 | Lhomme et al. arXiv 2022 | 20/14 = 10/7 ≈ 1.429 (LATIN, via S14); 19/13 (arXiv) | Lieskovský |
| 7 | 15/11 | Lhomme et al. 2022 | 16/11 ≈ 1.455 (via S14) | Lieskovský (LATIN) |
| 8 | 15/11 | Lhomme et al. 2022 | 19/13 ≈ 1.462 (via S14) | Lieskovský (LATIN) |
| 9–12 | 4/3 (19/14 claimed unpublished, unverified) | Azar–Regev 2001 (Böhm README) | 3/2 | Böhm et al. 2017 |
| large m | 4/3 | Azar–Regev 2001 | 139/93 < 1.495 for sufficiently large m | Böhm et al. arXiv 2024 |

Remaining gaps: every m ≥ 3 is open. The non-monotone pattern LB(4,5) = 19/14 < 15/11 = LB(6..8) is a visible
anomaly; Lhomme et al. showed 30/22 and 34/25 are NOT reached at those granularities for m = 4, and Böhm–Simon found
45/33 not reached for m = 4 (64 threads, 1 h).

## Comparative-advantage paragraph (§5)
The lever is §5 class 1/2 (discovery expensive, verification cheap; blocked by scale): an adversary tree is checkable
in seconds by a short definition-level checker. But the field already owns this lever: two groups (Prague/Wrocław:
Böhm, Lieskovský, Sgall, van Stee; Grenoble: Lhomme, Catusse, Brauner) have spent a decade on specialised, parallel
C++/OpenMPI minimax code with problem-specific pruning ("good situations", monotonicity, sparse DP, propagation of
pruned states), plus a Coq certification pipeline. Their edge is software, not hardware: Lhomme et al. proved 15/11 for
m = 6, 7, 8 on a 16 GB i5-4690 desktop (14 s, 1 min 52 s, 1 h; S2, S14), a machine comparable to ours. Every remaining cell (m = 4, 5
above 19/14; m = 3 above 41/30; m ≥ 9 above 4/3 or 19/14; better UBs) is exactly the next run of their codes, and at
least one (m = 9–12) has been claimed already. An agent with 2 cores and a from-scratch solver has no edge (pilot
F03: our solver reproduces 19/14 for m = 3 and 4, but is slower than Lhomme et al.'s code (0.83 s vs < 0.1 s for 19/14
at m = 3, 40 s vs 0.1 s at m = 4; it is faster than Böhm–Simon's reported 2 s at m = 3), its state count grows about
1.7–1.8× per unit of granularity, and it runs out of memory where the published codes need 10–18 s). Matching them
would mean re-implementing their pruning, i.e. re-creating their tools. No credible comparative advantage (score 1;
2026-10-03 red team agreed: 1–2 < 3).
