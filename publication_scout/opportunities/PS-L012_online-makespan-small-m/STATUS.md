# PS-L012 status

Track(s): P · Ladder level: 2 · Label: `REPRODUCED_BASELINE` · Status: parked · Role: none · Lead class
(brief §5.1): computer-assisted finite certificates (levers 1, 3)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** Megow–Wiese (arXiv:1303.1912, §1.1): "The currently best known
bounds on the optimal competitive ratio ρ∗(m) for some particular values of m are ρ∗(4) ∈ [1.732, 1.733],
ρ∗(5) ∈ [1.770, 1.746], ρ∗(6) ∈ [1.8, 1.773]". Goal: a certified lower bound above 1.7462 (m = 5), 1.7730 (m = 6) or
1.7910 (m = 7) for deterministic online-list P||Cmax (Sgall 1998, Table 1 values).

**Why an agent can win here (§5):** weakly: certificates are cheap to check and the small-m lower bounds are from 1994
(pre-modern search), but a naive agent solver walls out far below them (F03); see `lead.md`.

**Strongest prior art (with inspection level):** Sgall 1998 survey Table 1 (full text); Megow–Wiese 2013 (full text);
Chen–van Vliet–Woeginger 1994 (metadata/abstract; origin of m = 5..7 LBs); Rudin–Chandrasekaran 2003 (metadata);
Braun–Chung–Graham 2025 (abstract + references); Tan–Li 2015 (snippet). `literature/sources.md`.

**Attack strategies:** A1 exact discretised adversary minimax + independent tree checker: baselines reproduced (F02),
restricted-search wall (F03). Explored regions and dead approaches: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-04):**
- K1 (by 2027-04-04 or at unpark): if CvVW 1994, Rudin's 2001 thesis or any 2026–2027 paper is found to contain
  lower bounds for m = 5, 6, 7 above the Sgall 1998 values, re-baseline; if the improved values came from an
  exhaustive computer search at the scale reachable here → KILL.
- K2 (first unpark run): if an engineered solver (canonical hashing, fixed-size tables, scaled two-size grids)
  cannot reproduce 1.7310 for m = 4 or 1.7462 for m = 5 with a VALID tree within 25 min on 2 cores → KILL.
- K3 (any time): if a bin-stretching group (Böhm/Lieskovský/Simon; Lhomme et al.) or an AI-agent effort posts
  computer-assisted small-m bounds for online-list P||Cmax → KILL (competition).

**High-value signal (brief §9.6):** none.

**Evidence so far (files in this folder, checkers, CI runs):** `work/A1_minimax/` (solver, trees, `runs.out`,
`check_tree.py` → `check_tree.out`: 4 trees VALID, 2 negative controls rejected, `manifest.sha256`),
`reproduction/REPRODUCTION.md`, findings F01–F03. Agent-only checks; no CI.

**Next gate:** owner tasks (retrieve CvVW 1994, Rudin 2001 thesis, Tan–Li 2015); then, only if unparked, K2.

**Human-only items:** (1) download CvVW 1994 ORL 16:221–230 (doi:10.1016/0167-6377(94)90071-X) and note how the
1.7462/1.7730/1.7910 adversaries were built (≤10 min); (2) check whether Rudin's 2001 UT Dallas thesis (ProQuest)
states bounds for m = 5..7 (≤10 min); (3) read the Tan–Li 2015 ORL 43:489–494 abstract/intro to confirm the
"pseudo lower bound = current UB for m = 4,5,6" statement (≤10 min); (4) the Braun–Chung–Graham 2025 open-access PDF
was bot-blocked: save its introduction's literature paragraph (≤5 min).

**Red-team correction 2026-10-04:** red team verdicts F01 SURVIVES, F02 SURVIVES, F03 SURVIVES_WITH_CORRECTIONS
(the claim "does not reach 1.72 for m = 5, N <= 13" was tested only at N = 11; red team ran N = 13 → ALGORITHM_SURVIVES,
so it now holds). Level, label and decision unchanged. See `red_team/RED_TEAM_2026-10-04.md`.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | Openness gate: m = 5..7 bounds unchanged since 1994 per Sgall 1998 / Megow–Wiese 2013 full texts and citation scan (F01) |
| 2026-10-04 | 1 → 2 | 3/2, 5/3 and the FKT structure (1.70 for m = 4, 5) reproduced with VALID independently checked trees (F02); decision PARK (F03) |
