# PS-L015 status

Track(s): P · Ladder level: 2 · Label: `REPRODUCED_BASELINE` · Status: parked · Role: none · Lead class
(brief §5.1): benchmark closure in a crowded, actively engineered OR niche
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (n/a, track P)

**Frozen statement (quote the source's wording):** lead record: "Prove optimality for the remaining open SALBP-1
instances (mainly Otto-1000, also the Kramer et al. 2017 n = 250/500/750 extensions) and SALBP-2 instances of the Otto
sets". Definitions in `deep_dive.md` §1.

**Why an agent can win here (§5):** it cannot, on present evidence (comparative advantage 1/5; `lead.md`).

**Strongest prior art (with inspection level):** PrecPack, arXiv:2609.17368 (full_text); Morrison-Sewell-Jacobson
2014 and Li-Kucukkoc-Tang 2020 (via PrecPack Table 3, snippet); Álvarez-Miranda-Pereira-Vilà 2024 SALBP-2 (snippet); Pereira 2015 (abstract); Kuroiwa-Shinano-Beck ZIB 26-03, 2026 (full_text, red team).

**Attack strategies:** A1 CP-SAT + checker: done, weak beyond ~30 stations; A2 public BBR cross-check: done; A3 BBR
20 min on one Otto-1000 instance: done, no closure (F04). Explored regions: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-04):** K1: per-instance results (PrecPack repo or supplements) show that every
Otto-1000 / Kramer instance unproved by PrecPack is closed by another published method -> KILL. K2: a reopening pilot
with a new certified lower bound fails to raise the LB on >= 5 of 20 unproved Otto-1000 instances within 1 CPU-hour
each -> KILL. K3: PrecPack group (or others) publish Otto-1000 closures before any reopening -> KILL.

**High-ceiling budget and milestones:** n/a.

**High-value signal (brief §9.6):** none.

**Evidence so far:** F01-F04 under `findings/`; scripts under `work/A1_checker_cpsat`, `work/A2_bbr_crosscheck`,
`work/A3_bbr_open_attempt`; data fetched by `work/fetch_data.sh` (sha256 pinned, not committed).

**Next gate:** owner obtains the PrecPack per-instance results (GitHub repo blocked from the sandbox) and the
2014/2024 supplements; only then reconsider (see `deep_dive.md` §5).

**Human-only items:** see README "Owner tasks".

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | openness confirmed at aggregate level from PrecPack full text (F01) |
| 2026-10-04 | 1 → 2 | known optima reproduced on 20 Otto instances by two solvers + independent checker (F02) |
| 2026-10-04 | status active → parked | track-P gate fails (comparative advantage 1); active competitor; F04 no closure |
| 2026-10-04 | 2 → 2 (red team) | F01-F04 survive; F03 re-proved with an independent C DP on all 525 n=20 instances (1575/1575 negative controls rejected); F01 amended (upper-bound reading, SALBP-2 percentage, missed competitor ZIB 26-03); PARK stands (`red_team/RED_TEAM_2026-10-04.md`) |
