# PS-L077 log

## 2026-10-03 (discovery run, branch claude/jolly-faraday-jywcwv)
* 04:27 UTC: created the folder. Downloaded buckygen 1.1 from caagt.ugent.be and compiled it. Isomer counts for
  v = 20..80 match the published sequence (1, 1, 1, 2, 3, 6, 6, 15, 17, 40, …, 1812 at v = 60, 8149 at v = 70, 31924 at
  v = 80).
* Novelty gate, first pass: read Graver–Hartung 2022 in full (quoted Conjecture 2.6), Gao–Li–Zhang (full reference of
  CWY), and Witek–Podeszwa 2024 Table 1 (HTML).
* A1 CP-SAT over all isomers v ≤ 70 (≈ 6 CPU-min): violations at v = 44 (one isomer, C = 2), 62 (C = 4) and 68
  (C = 4). The histograms equal Witek–Podeszwa Table 1 for n = 52..70.
* Brute force (independent code, networkx) agrees with A1 on all 2 753 isomers v ≤ 56.
* Witek–Kang 2020 lists 44:38 with ZZ = 765 + 888x + 267x² + x³ (C = 3). Our exhaustive check found 76 disjoint
  triples, all with 0 perfect matchings: ZZ = 765 + 888x + 267x². That entry is wrong (F04). A scan of all 810 parsed
  entries for n ≤ 50 found no other mismatch.
* A2 C engine (DFS over resonant sets + incremental Edmonds). Exact mode agrees with A1 on 11 620 graphs. The capped
  sweep v = 20..110 found new violations at v = 72, 74 (×2), 78 and 80 (C80 Ih, C = 4 < 6), and none for v ≥ 82
  through the current range.
* Prior-art collision check: Fowler, Myrvold, Vandenberg, Hartung, Graver, ADAM 9 (2026) #P1.02 (online Aug 2025),
  read in full. Table 1 already gives these minima for every n ≤ 84, but the paper does not cite CWY or mention the
  conjecture. Ahmadi et al. 2016 (full) had wrong minima, and only sampled v ≥ 72. Conclusion: a literature
  identification plus certified verification; the range v = 86..110 is new.
* Independent verifier (`verification/verify_clar_value.py`, witness plus exhaustive resonant-set refutation): 8/8
  violators verified. Controls: 36 checks passed.
* Canonical spirals in C (`work/A3_spiral/spiralc.c`). Labels: 44:38 matches Fowler et al. and Witek–Kang;
  C80 Ih = 80:31924.
* Equality clause: 37 equality cases for v ≤ 100; only the (5,0) tubes have a non-trivial cyclic 5-cut, so the "only
  if" direction fails at v = 40..100 (F02).
* Witness pass (clarbound `-w` plus independent Python checker) queued for v = 20..110, then v = 112..120. Status at
  the end of the run is recorded in STATUS.md.
* 05:10–06:01: first witness pass aborted at v = 44 because the checker (correctly) rejected the violator 44:38's
  2-hexagon witness. Changed the checker to accept k < T only for graphs listed in `claims_violators.json` (certified
  separately). The re-run is complete for v = 20..110: 4 032 334 graphs, every witness valid, and the only k < T graphs
  are the 8 listed violators. Witness-checker negative controls: 3/3 corrupted files rejected.
* CP-SAT confirms the exact value of all 650 low-Clar graphs (C ≤ T) listed by the C engine for v = 72..104
  (`work/A1_cpsat/confirm_low_cases.out`). The definition-level verifier confirms all 32 equality cases with v ≤ 80.
* Further reading: Slobodin's 2025 PhD thesis (UVic, Myrvold group) restates the CWY conjecture as open; it attributes
  (n−380)/61 to Kardoš–Král'–Miškuf–Sereni.
* v = 110: the single graph with C = 9 is the (5,0) tube (spiral 1 2 3 4 5 6 52 … 57), so the equality clause holds at
  v = 110.
* Removed downloaded PDFs (copyright, size); kept CC-BY text extracts and short excerpts.
* 06:01: started v = 112 (T = 10) with the witness pass; see STATUS for whether it finished.
* 06:28: v = 112 finished. 860 161 graphs, min C = 10 = T (7 graphs), no violators, all witnesses checked (27 min).
  Stopped the chain before v = 114 because of the time budget. F03 renamed to 82-to-112.

## 2026-10-03 (orchestrator, claude/jolly-faraday-jywcwv, ~09:00 UTC)
* Independent replicator/red team (separate agent, no access to discovery code): all 8 F01 counterexamples CONFIRMED (own spiral windup, Edmonds enumeration + SAT, negative controls). Report: red_team/RED_TEAM_2026-10-03.md. Ladder 3 → 5.
* Statement fidelity still PROVISIONAL: CWY 2014 full text blocked (403); secondary quotes (Graver–Hartung 2022, Slobodin 2025) contain no restriction on v; C80 Ih fails under every rounding and under IPR restriction.
* High-value signal recorded (§9.6); owner FYI sent.

## 2026-10-03 (claude/jolly-faraday-4236np, integration only)
- Did: merged the stranded branch `claude/jolly-faraday-9dbplb` (last push 13:06, no PR) into main via this run's PR; listed its
  finding folders F05, F06, F08 in opportunity.json so the index validates. No research on PS-L077 in this run; the
  findings' labels are as their authors wrote them and have not been re-reviewed (next run on PS-L077: red-team them and
  reconcile with the work/A4_families outputs).

## 2026-10-05 — randomized source-fidelity block
* Draw: PS-L077, PS-L106, PS-L056, PS-L066; selected PS-L077; no redraw. Seed SHA-256 `1a7e5116240ef333583b625d32060d785d7990e96a8daedd0bf02e46b01175b3`.
* Accessible 2014 abstract confirms the proved special-family formula and general lower bound but does not print the conjecture. Graver-Hartung 2022 explicitly attributes the sharp lower-bound conjecture to Carr-Wang-Ye, consistent with the frozen statement. No indexed explicit refutation found in bounded search.
* Level stays 5. Strict next gate remains verbatim inspection of the 2014 article body; then specialist review of the C80 certificate.
