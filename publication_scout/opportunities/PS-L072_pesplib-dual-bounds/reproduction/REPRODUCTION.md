# PS-L072 reproduction record (brief §9.1)

Date: 2026-10-03 · Run: claude/jolly-faraday-tnc5k0 · Hardware: Intel Xeon @ 2.10 GHz, at most 2 cores used ·
Python 3.11.15, numpy 2.4.6, highspy 1.15.1, g++ 13.3.0 (official verifier compiled with `-std=c++98`).

## Sources and versions
* Instances: `set-01.tar.gz`, `set-02.tar.gz`, `set-03.tar.gz` from https://timpasslib.aalto.fi/data/pesplib/,
  downloaded 2026-10-03; SHA-256 in `data_manifest.sha256` (tarballs then deleted; the five used instance files are
  kept in `data/`, hashes in `data_extracted_manifest.sha256`). No license text on the page (redistribution not checked;
  the files are kept only in this private folder).
* Solutions: BL1-6134104, BL1-6205768, BL2-6282830, BL3-6337431, BL4-5775151, R1L1-29824049 (`.sol`, same site).
* Published dual bounds: PESPlib page column (2026-10-03) and Lindner & Masing arXiv:2306.02746 v1 Tables 3-4.

## What was reproduced
1. **Primal values (exact, integer arithmetic):** all six solution files give exactly the claimed weighted slack
   (F02), with two independent checkers (own BFS-potential checker; official Kruskal/fundamental-cycle checker for
   R1L1, which also reproduces the BL1 objective but flags the omitted zero-weight activities).
2. **Dual side:** a certified lower bound from simple cycle inequalities separated on minimum-spanning-tree
   fundamental cycles (A2), checked by an exact rational verifier written separately (`verification/`); values in
   F04 (BL1 3,636,152 ... R1L1 14,568,537). The published nontrivial dual bounds are NOT reproduced: ours reach
   70-86% of the best literature values and 72-99% of the stale page column.

## Exact-arithmetic policy
Feasibility/objective: Python integers. Lower bounds: the LP is solved in floating point (HiGHS), but acceptance is
decided only by `check_lb_certificate.py`, which converts every multiplier to an exact `Fraction`, re-derives each
cycle residue from the instance, and repairs any dual infeasibility by the penalty term sum mu_a cap_a (SPEC.md).
The certified integer bound is the ceiling of the exact rational value.

## Discrepancies
* PESPlib LB column stale vs literature (F01).
* BL solution files omit zero-weight activities; the official verifier then reports infeasibility (F02).
* Page activity counts BL1 7,988 / R1L1 6,386 vs 7,985 / 6,385 lines in the instance files (F02).

## Trust
Strong enough to trust the checkers as track-O artifacts (negative controls and brute-force soundness tests pass).
Not a reproduction of the split-closure dual bounds.
