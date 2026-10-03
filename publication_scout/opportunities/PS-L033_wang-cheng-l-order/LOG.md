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
