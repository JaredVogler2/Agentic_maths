# PS-L038 MMS impossibility for three agents (10-12 items)

Can a 3-agent additive instance with 10-12 goods force some agent below 39/40 of her maximin share (or, for chores,
above 44/43), beating Feige-Sapir-Tauber (arXiv:2104.04977)? Status: **parked**, ladder level 2,
`REPRODUCED_BASELINE`.

- Openness (F01, 2026-10-03): no work found beating 39/40 or 44/43 for n = 3; Ezra-Garbuz (Sept 2026) beat the
  universal bound with n = 4 (20/21, 31/30), so an n = 3 result would only narrow δ3.
- Baseline (F02): both FST 9-item instances reproduced exactly (`verification/mms_exact.py`).
- Pilot (F03, F04): generic annealing and a big-M lazy-cut MILP both failed to rediscover the known 1/40 gap; the FST
  instance is isolated (every tested single-entry perturbation admits an MMS allocation).
- Next: an FST-style per-class LP or CP-SAT method, calibrated at m = 9 first (STATUS.md K1).

Files: `deep_dive.md`, `lead.md`, `STATUS.md`, `LOG.md`, `reproduction/REPRODUCTION.md`, `verification/`,
`work/SEARCH_LEDGER.md`, `work/A1_soft_annealing/`, `work/A2_milp_cutgen/`, `findings/F01-F04`.
