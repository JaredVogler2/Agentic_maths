# PS-L068 status

Track(s): P, O · Ladder level: 1 · Label: `OPEN_CONFIRMED_AS_OF_20261004` · Status: active · Role: none · Lead class
(brief §5.1): exact re-checks of published claims (rank 1 class), biomedical field (human-expert dependency)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (not track I)

**Frozen statement (quote the source's wording):** lead record PS-L068: "Sample (by a pre-registered, random rule)
recent (2023-2026) published FAERS disproportionality papers that report specific drug-event ROR/PRR/IC values;
re-compute every reported signal from the public FAERS quarterly files under two or more independent, documented
pipelines ...; quantify agreement (case counts, ROR ratios, threshold crossings) and identify which undocumented
analytic choices drive divergence. This is a reproducibility study, not a safety assessment of any drug."

**Deviations of the pilot from the frozen statement (disclosed after red_team/RT01 C4):** (1) the sampling frame is
2025 only, not 2023–2026; (2) the headline paper-vs-pipeline comparison uses P1 (openFDA), not the quarterly files.
P2 (quarterly files) was compared with a paper for 5 signals only (exploratory, Amendment 2). v2 must fix both.

**Why an agent can win here (§5):** levers 2 and 4; see `lead.md`.

**Strongest prior art (with inspection level):** READUS-PV 2024 (metadata/snippet); Hammad et al. 2025 (full text via
fetch summary); Khouri et al. 2021 reporting audit (quoted by Hammad; not read); faers R package preprint 2026
(fetch summary; replicates 2 studies). None recomputes a sample of papers. See `literature/sources.md`.

**Attack strategies:** A1 pre-registered sampling + extraction: done for 5 screened / 3 included papers; A2 P1 openFDA
counts: done (15 signals, 2 drug-match variants); A3 agreement metrics + implied-2x2 inference: done; A4 P2 FAERS
ASCII with FDA dedup (DuckDB): done on 4-quarter sub-windows for all 3 papers and on the full 19-quarter window of
paper 40008128 (exploratory, Amendment 2). Not yet: IC/EBGM recomputation, negative controls, v2 protocol, full
2004–2025 build. Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-04):**
* K1 a published or preprinted multi-paper (≥ 10 papers) recomputation audit of FAERS disproportionality signals is
  found → PRIOR_ART_COLLISION; KILL or reframe as an extension.
* K2 under the v2 protocol, fewer than 1 in 4 screened papers is includable, or fewer than 60% of extracted signals can
  be run under P2 → PARK.
* K3 the owner declines to seek a pharmacovigilance co-author → PARK for track P (track O pipeline release only).
* K4 a full-window P2 (2004Q1–latest) cannot be built within 2 runs on this machine → PARK.

**High-value signal (brief §9.6):** none.

**Red team:** RT01 (`red_team/RT01_20261004.md`): SURVIVES_WITH_CORRECTIONS. 0 numeric mismatches (awk P2 55/55, awk stats
32/32, openFDA re-query 9/9, sample redraw identical). Corrections C1–C5 applied by the integrator
(`red_team/INTEGRATOR_RESPONSE_20261004.md`). No label inflated; ladder 1 kept.

**Evidence so far:** findings F01–F08 (F07 pre-registered M5, F08 restated pilot outcome); `work/PREREGISTRATION.md` + `.sha256`; `verification/verify_p2_streaming.out`
(48 integers, 0 mismatches), `verification/verify_p2_full_indication.out` (40 integers, 0 mismatches after the
deleted-list whitespace fix), `verification/verify_stats_scipy.out` (32 rows, 0 mismatches), `verification/integrator/m5_exact_interval.out` (100 M5 evaluations, exact rationals),
`verification/red_team_RT01/` (independent awk re-derivations).

**Next gate (falsifiable):**
(1) Finish §12 step 11: read the full text of Khouri 2021 (J Clin Epidemiol) and the faers preprint's replication
section; chase forward citations of READUS-PV and Jiao 2025; read the openFDA-accuracy paper (L21). If step 11 is not
finished in the next run, F01 becomes OPENNESS_UNCONFIRMED and the ladder returns to 0. K1 decides on collision.
(2) Cheapest test, no FAERS download: pre-register M5 (PRR and CI form, exact rationals) on the v2 sample. The
row-unit hypothesis (F03/F07) is falsified if fewer than 1/3 of the papers that print margins are inconsistent with
them.
(3) Write PREREGISTRATION v2: 2023–2026 frame, salt- and combination-aware matching, random PT-row sampling,
NOT_EVALUABLE / EXPOSURE_MISMATCH class, P2 primary, N = 30. Then build the full-window P2.
Done criterion: v2 hash recorded, M5 run on the v2 sample, and P2 built for 2004Q1–2025Q4.

**Human-only items:** owner decision on a pharmacovigilance co-author (§3.2); any contact with audited authors is a
public action and needs authorization (§3.4).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | openness gate F01 (search + abstract level, dated); pilot F03–F06 gives observations, not a reproduced baseline (only 1/15 signals within the strict tolerance) |
| 2026-10-04 | 1 → 1 (kept) | red_team/RT01 corroborated the openness gate with an independent search (no collision); the headline was restated (F08), so there is still no reproduced baseline and level 2 is not reached |
