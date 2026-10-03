# PS-L033 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-03 (claude/jolly-faraday-jywcwv; discovery agent)
- Did: created the folder. Found and read the full text of the source (author-posted PDF
  http://www.columbia.edu/~bc2159/LR5.pdf, sha256 56c967de62a279003d103c02a4a4ea99b01ccfba3a3d3d4450f2a2e5994bb735,
  located via a Google Scholar [PDF] link; publisher page and ResearchGate returned 403). Pinned the definition of
  basic l-vector / l-order and the conjecture verbatim (deep_dive §1). Novelty gate: Google Scholar, OpenAlex and
  Crossref show 0 citing works; web searches found no resolution → OPEN_CONFIRMED_AS_OF_20261003.
  Wrote the exact verifier (integer Wronskian polynomial in u = e^{-t}, Sturm/real-root counting) and checked it on
  published n = 2, 3, 5 cases plus negative controls (11/11). Derived the exact infinitesimal reformulation (F01) and
  ran adversarial searches A1 (n = 2..10, all basic directions and balanced-only), A1b (clustered multiple-outlier
  configurations, n = 3..14) and A2 (finite-step random pairs, n = 6..8).
- Found: see F02 (no counterexample anywhere in the searched region) and F01 (reformulation). Side observation: the
  #(+1) >= #(-1) condition cannot be dropped (lam = (2,4,6), mu = (3,3,5) fails lr; exact).
- Commits / CI: none by this agent (orchestrator commits).
- Next: parked; reopen only for an owner-approved n = 6 computer-assisted proof attempt (A3) or if a citing paper
  appears.

## 2026-10-03 (continuation agent; the first run was cut off by a usage limit)
- Did: read the whole folder. Re-downloaded the source PDF to the scratchpad (not the repo; sha256 56c967de...4bb735,
  matches the entry above) and re-read pages 2–3 from rendered images: definition of basic l-vector / l-order and
  eq. (2) confirmed with minus signs; fixed a hash typo in `literature/SOURCES.md`. Completed the novelty gate
  (GS cited-by page: no citing articles; Crossref 0; OpenAlex 0, cites: query rate-limited; Semantic Scholar: not
  found; extended web searches and arXiv API queries for 2023–2026: no resolution; Masoumifard 2025 ASMB seen as
  snippet only). Ran A1-wide (`work/A1_infinitesimal_search/search4.py`, `run_wide.sh`: n = 6, 7, 8, 10 and balanced
  n = 6, 8, gaps [1e-7, e^8], 200 s each, about 20 CPU-min). Wrote `verification/arb_certify_candidates.py` (arb,
  sympy derivatives, independent of the search code) and ran it (27 points, 3 pairs x 2 grids, 5/5 negative and
  positive controls; about 100 s). Re-ran `verify_lr_pair.py` (11/11), `check_phi_identity.py` (9.8e-16),
  `check_greedy.py` (24000/0). Wrote `opportunity.json`, `work/SEARCH_LEDGER.md`, F02; completed `deep_dive.md`
  §3–§5; updated README, STATUS, F01 (novelty note: the source itself uses an l-direction monotonicity device).
- Found: no counterexample. Four float positives (A1b ~1e-17 at ties, A2 drops 1e-6..1e-7, A1-wide n = 10 Omega = +1
  from cancellation, a smoke-test value in the float64 underflow regime) were all disposed of by ball arithmetic or
  excluded as numerically invalid (kill criterion 3). Kill criterion 2 met.
- Decision: PARK (comparative-advantage gate fails). Level stays 1; label `OPEN_CONFIRMED_AS_OF_20261003`.
- Commits / CI: none (orchestrator commits).
- Next: owner decision on A3 (n = 6 computer-assisted proof, 4 CPU-hour kill); optional owner fetch of Masoumifard
  2025 (doi:10.1002/asmb.70008) and Kochar 2022 chapter to close the residual novelty risk.
