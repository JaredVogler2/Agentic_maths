# PS-L074 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-04 (claude/jolly-faraday-q88f9i)
- Selection: randomized draw 2026-10-04T00:21Z, seed 6bd19ff748313cd5; first work block on this lead.
- Did:
  - Novelty gate first (00:59-01:10Z): S1 (KS JOGO 2025) read in full, S3 (Lecomte arXiv:2607.09555) read in full, S4
    and S6 (Vanaret thesis Ch. 7) read; citing works searched via OpenAlex and Semantic Scholar; six arXiv listing
    searches, WebSearch, GitHub repo/code search and Zenodo. deep_dive.md §1-2 and the kill criteria K1-K3 were written
    at 01:10Z, before the B&B compute.
  - Pilot: A0 local optimisation N = 3..8 and an exact diameter-bound re-derivation. A1 is a C depth-first interval B&B
    with a replayable certificate, an independent exact checker, and 9 negative controls. Runs: N = 5 (eps 0.5 ... 3e-4),
    N = 6 (eps 1, 0.5, 0.3), an N = 7 probe (eps 1), and ablations (subset bound, MV bound).
- Found:
  - Openness: no LJ7/LJ8 certificate anywhere; S3 (Jul 2026) states it explicitly.
  - Competition: Lecomte (3 LJ certification notes in Jul 2026, own interval B&B that fails at N = 6); ENAC/Durand
    (JOTA Aug 2026, heuristic); AI-assisted Lean proofs of Thomson N = 7, 8 (Sept 2026).
  - F01: CCD values reproduced.
  - F02: V*_5 >= -9.113852 exactly checked.
  - F03: ~500x growth per atom; N = 7 extrapolates to ~5,000 CPU-hours.
  - Audit note: Charibde's LJ5 domain [-1.2,1.2]^3 and "fourth atom in the first octant" gauge are not justified in
    thesis Ch. 7 (GECCO paper unread).
  - Decision: PARK (K2 fired).
- Compute: about 40 CPU-minutes in total, at most 2 cores.
- Commits / CI: none by this agent (the orchestrator commits).
- Next: none scheduled. Reopen conditions are in STATUS.md. Owner tasks: read the S7 GECCO 2014 paper for the
  domain-justification audit; optionally the AIChE 2022 abstract.

## 2026-10-04 (salvage by claude/jolly-faraday-yp0iq0)
- Run claude/jolly-faraday-q88f9i died mid-way; state recorded as found; no new research.
- Found: the discovery work (deep dive with decision PARK, F01-F03, verification suite, reproduction) is complete and
  consistent. A red-team pass had started but did not finish: `red_team/replication/rt.c` (independent checker written
  from SPEC.md) and `exact_sample.py` exist, with no output files and no report. It is not counted as verification.
- Did: recorded the unfinished red team in STATUS.md and README.md. No scripts re-run; no findings changed.
- Status: parked, ladder 2, `INFEASIBLE_WITH_CURRENT_RESOURCES` (unchanged).
- Next: if the lead is reopened, first finish the red-team pass (compile `rt.c`, run `rt check` on
  `findings/F02_lj5-eps001-certificate/cert_N5_eps0.01.bin.xz` with the SPEC parameters, then `exact_sample.py`), then the
  reopen conditions in STATUS.md.
