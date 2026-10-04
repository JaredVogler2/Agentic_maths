# PS-L005 status

Track(s): P · Ladder level: 2 · Label: `REPRODUCED_BASELINE` · Status: parked · Role: none · Lead class
(brief §5.1): rank 1 on the lower-bound side (finite certifiable instances), rank 5-like on the proof side (named
open problem, needs a new reduction)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** Woeginger 2018 (STACS, LIPIcs 96, p. 4:8): "Open problem 10.
Prove that any instance of Om‖Cmax satisfies Cmax* ≤ 3β*/2." β* = max(Lmax, pmax) = max(max machine load, max job
length). Case frozen here: m = 4. Known: ρ(3) = 4/3 (Sevastianov–Tchernykh 1998); ρ(4) ≥ 4/3 (W(3) + empty
machine); ρ(4) ≤ 2. Full statement and ambiguity notes: `deep_dive.md` §1.

**Why an agent can win here (§5):** `lead.md`. Lower-bound side: candidates are certified in milliseconds.
Proof side: no computational lever found (needs a reduction of real-valued O4 instances to finitely many cases).

**Strongest prior art (with inspection level):** Woeginger 2018 and EoS Ch. 11 (full text, 2026-10-04);
Chernykh–Krivonogova 2020 (abstract + snippet: O4 interval "still unknown"); Sevastianov–Tchernykh 1998
(metadata only). `literature/SOURCES.md`.

**Attack strategies:** A0 reproduction: done (F02). A1 local search over integer O4 instances: done, negative (F04).
A2 exhaustive M(4, B) via reductions R1–R3: done for B ≤ 7: M(4, B) = ⌊4B/3⌋ (F03, `VERIFIED_FINITE_RESULT` after red team). Red team C enumeration also gives M(4, 8) = 10 (single implementation). Explored regions: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-04, before the A2 B = 7 result was seen):**
- K1 (PRIOR_ART_COLLISION, by 2026-10-18): the owner tasks O1–O3 (forward citations of Woeginger 2018 and
  Sevastianov–Tchernykh 1998; EJOR 2021 survey; J. Sched. dense-schedule paper) show that ρ(4) is determined, or that
  an O4 instance with ratio > 4/3 or an O4 upper bound < 3/2 is published → reframe or KILL.
- K2 (KILL the lower-bound line, by the 2nd run on this folder after unparking; progress: red team C port reached B = 8, nothing above 4/3): a C port of A2 reaching B = 9 and a
  structured search (≥ 4 CPU-hours, real-valued skeleton LPs) find no O4 instance with C*/β* > 4/3 → KILL the
  lower-bound line (record as negative finding) unless an upper-bound route exists.
- K3 (FALSIFIED, any time): any F03 value contradicted by an independent enumeration (different code, no shared
  reduction code) or any stored schedule failing the checker → F03 withdrawn until explained.

**High-ceiling budget and milestones:** not a campaign.

**High-value signal (brief §9.6):** none.

**Evidence so far:** `work/A0_tools/reproduce_output.txt`, `negative_controls_output.txt`,
`work/A1_hillclimb/verify_best_output.txt`, `work/A2_exhaustive/results/*.json`, brute cross-check
`work/A2_exhaustive/brute/`. Red team 2026-10-04 (`red_team/RED_TEAM_2026-10-04.md`): all of F01–F04 SURVIVE. An independent C
enumeration reproduces every F03 count and histogram, and a reduction-free check agrees up to (4,4) and (3,6). K3 not triggered.
Ladder stays 2: level 3 was never recorded, and the brief forbids skipping levels. No CI run.

**Next gate:** unpark only if (a) the owner obtains Sevastianov–Tchernykh 1998 and a reduction for m = 4 can be
written down, or (b) a red-team / C-port search finds an O4 instance with certified C*/β* > 4/3.

**Human-only items:** owner tasks O1–O4 in `literature/SOURCES.md`; expert opinion on whether ρ(4) = 4/3 is believed.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | openness: full text of Woeginger 2018 and EoS Ch. 11 + snippet-level 2019–2026 search (F01) |
| 2026-10-04 | 1 → 2 | baseline reproduced: W(m), m = 2..7, exact under two oracles + checker (F02) |
