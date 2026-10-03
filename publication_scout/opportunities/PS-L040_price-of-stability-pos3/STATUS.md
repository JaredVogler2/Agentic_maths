# PS-L040 status

Track(s): P · Ladder level: 3 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Status: parked · Role: none · Lead class
(brief §5.1): small-parameter extremal instance search
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (AI-core)

**Frozen statement (quote the source's wording):** DFKM (TCS 562, 2015) §1: "already for k = 3 players, the exact
worst-case price of stability is unknown"; §4: PoS = 1769/1126 for the Fig. 2(b) instance. Full model and questions
Q1–Q3: `work/PS-A03_pos3/README.md` §1.

**Strongest prior art (with inspection level):** DFKM 2015 (full text, 2026-09-27); Bilò–Bove 2011 (metadata/snippet);
Lee–Ligett EC 2013 (title only); Bilò–Caragiannis–Fanelli–Monaco 2013 (snippet).

**Attack strategies:** A1 heuristic search + LP polish + integer rounding: done (n ≤ 6). A2 exhaustive pattern branch and
bound: done on K5 (partly), n = 6 sparse (partly). A3 exact parametric families: done (F02, F03). A4 k = 4, 5 tables: not
started. A5 upper bound: not started.

**Kill criteria (pre-registered 2026-09-27):** see `deep_dive.md`; criterion 2 met 2026-09-27.

**Evidence so far:** `work/PS-A03_pos3/certificates/`, four checkers, `verification/rerun_20261003/`.

**Next gate:** owner decision (unpark or keep archived).

**Human-only items:** decide whether a short note (k = 3 value + k = 4, 5 tables) is worth it; AGT expert confirmation
of model conventions; access to Bilò–Bove 2011.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-09-27 | 0 → (project, parked) | deep dive, baseline reproduced, certified improvement, kill criterion 2 met (earlier program; no ladder number recorded, MASTER_STATUS says "PARKED") |
| 2026-10-03 | → 3 (import) | 1 openness (dated 2026-09-27, residual risk), 2 `REPRODUCED_BASELINE`, 3 new signal (F01); level 4 (adversarial red team) never run, so 5–7 are not claimed despite four-checker agreement |
