# PS-L033 — Wang–Cheng l-order conjecture (lr order of exponential parallel systems)

**Question.** Wang & Cheng (Comm. Statist. Theory Methods 51(19):6741–6759, 2022; doi:10.1080/03610926.2020.1866205)
conjecture that for parallel systems of independent exponential components with sorted hazard vectors,
`lam >=_l mu` (i.e. `mu - lam` is a nonnegative combination of *basic l-vectors*) implies `T(lam) >=_lr T(mu)`.
Proved for n <= 5 in the paper; open for n >= 6 (paper p.7; no citing work found, 2026-10-03).

**Layout**
* `lead.md` — lead record and the §5 comparative-advantage paragraph.
* `deep_dive.md` — frozen statement, prior-art audit, pilot, scores, decision.
* `literature/SOURCES.md` — sources with inspection levels; pdftotext of the author-posted full text.
* `work/A1_infinitesimal_search/` — exact reformulation + adversarial float64 search (search side); `search4.py` /
  `run_wide.sh` = 2026-10-03 continuation with a wider box.
* `work/A2_global_pairs/` — finite-step random pair screen (search side).
* `work/SEARCH_LEDGER.md` — searched regions and dead ends.
* `opportunity.json` — machine-readable card. Status: **parked** (deep-dive decision PARK, 2026-10-03).
* `verification/arb_certify_candidates.py` — ball-arithmetic disposal of float positives (run log `arb_certify_run.log`,
  report `arb_certify_report.json`).
* `verification/verify_lr_pair.py` — independent exact verifier (integer Wronskian polynomial in u = e^{-t},
  Sturm/real-root counting); `cases_published.json` = published positive cases + negative controls.
* `findings/` — F01 (reformulation, `PROOF_DRAFT`), F02 (no counterexample in the searched region n = 2..10,
  `OBSERVED_PATTERN`).
* Local full texts `literature/*_pdftotext.txt` are git-ignored (copyright); never add them.

Reproduce: `cd verification && python3 verify_lr_pair.py cases_published.json && python3 arb_certify_candidates.py`.

**Decision (2026-10-03): PARK** — open; no counterexample in the searched region; comparative-advantage gate fails.
Next gate: owner decision on A3 (n = 6 computer-assisted proof) or reopen when a citing work appears.
