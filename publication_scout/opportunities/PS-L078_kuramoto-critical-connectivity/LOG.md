# PS-L078 log

Append-only. One dated entry for every run that touched this folder.

## 2026-10-03 (run claude/jolly-faraday-7qhvlh, deep-dive agent)
- Did: high-ceiling probe (§8.5). Created the folder. Read S1 (Lepsveridze-Zhang 2026) intro and S2 (Canale 2022)
  in full, skimmed S3/S4, read Randomstrasse101 Conjecture 5; forward citations via Semantic Scholar; web searches.
  Wrote the novelty gate (deep_dive.md §2). Built a template (step-graphon) model and an inner convex problem
  (LP + LMI in the block densities for fixed phases and masses), an outer Nelder-Mead search, and two
  definition-level rigorous verifiers (finite graph: arb + a posteriori Cholesky + Kantorovich; template: mpmath
  Newton + arb LDL^T + Kantorovich), with 19 controlled cases.
- Found: (F01) a public, apparently AI-agent-produced GitHub catalog (S7) already claims certified witnesses above
  11/16, up to 0.691553760567. (F02) Canale's family and S7's best weighted template certified by our verifiers;
  S2's "k = 34 exceeds 0.6838" holds only under the (δ+1)/n normalisation. (F03) Template search, about 45 CPU-min:
  no template with margin ≥ 1e−6 at µ0 = 0.6916; the calibration run did not rediscover S7's basin (search too
  weak to support a negative conclusion). First outer-search attempt was buggy (soft penalty traded negative gap
  for degree; full-space LMI never strictly feasible); runs discarded into work/A1_template/old_buggy/.
- Compute: one core; about 50 CPU-minutes total (one ~10-minute overlap of two processes while verifiers ran).
- Commits / CI: none (orchestrator commits).
- Next: parked; see STATUS.md next gate.

## 2026-10-03 (red team)
- **Did:** red-team and independent-replication pass (§9.4).
  - Re-downloaded S1 and S2 (sha256 match) and S7's top graph_spec.json (sha256 match).
  - Wrote independent verifiers in `red_team/replication/` without importing the discovery code. Finite graphs: an
    exact integer torque check, a Z_k block-circulant diagonalisation with interval Cholesky, and an exact rational
    LDL^T for k <= 10. Rings: closed-form circulant spectrum. Templates: Krawczyk interval Newton plus interval
    Cholesky. Search outputs: a float re-evaluation of all 60 committed configurations and an own SDP at S7's point.
  - Re-ran the discovery `verify_all.sh` in a scratch copy (14/14 and 5/5 pass).
  - Novelty attack (about 30 min): arXiv API, Semantic Scholar citations, web, GitHub search.
- **Found:**
  - No finding refuted; no label downgraded.
  - F02's remark on Canale's "first k = 34" corrected: odd k is allowed, giving first k = 29 under delta/(n-1) and
    17 under (delta+1)/n. Odd k = 11, 17, 29 were certified.
  - New competition: the S7 author created `kuramoto-block-limit` and `kuramoto-step-graphon-persistence` on
    2026-10-03, covering the block optimisation, the blow-up theorems and six-block optimality near 0.691553760598.
  - Missing source added: Bramburger-Holzer-Williams, arXiv:2402.09276.
  - Score recommendations: novelty 2 -> 1, advantage -> 1-2, significance -> 3-4. PARK reaffirmed, leaning toward
    KILL.
- **Edits:** FINDING.md notes for F01-F03, SOURCES.md S11-S14, the deep_dive.md addendum, and STATUS, README,
  opportunity.json next_gate.
- **Compute:** one core, under 5 CPU-minutes.
- **Evidence:** correlated (same model family).
