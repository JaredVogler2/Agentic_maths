# PS-L068 log

Append-only. One dated entry for every run that touched this folder: what was done, what was found (including
negative results), commits, CI runs, and what is next.

## 2026-10-04 (claude/jolly-faraday-koc9k0, run started 04:21 UTC)
- Did: created the folder. Ran the novelty/competition gate (web + 3 structured PubMed queries + an author search of
  the Khouri/Raschi group; 04:22–04:28 UTC, then topped up later in the run). Wrote `work/PREREGISTRATION.md` and froze it
  (sha256 32df0b1f…8a0e53, mtime 04:29:36, recorded 04:29:41Z) BEFORE drawing the sample and before any recomputation.
  Amendment 1 (sha256 c6d045db…81cfee, mtime 04:34:03) was written after screening and extraction but before any
  openFDA drug/event query or FAERS file was opened; the first outcome query is logged at 04:34:59Z
  (`work/A2_P1_openfda/p1_queries.jsonl`), and every outcome file has a later mtime than both versions of the plan.
  Amendment 2 (exploratory full-window P2 for one paper, sha256 c0c36c57…f45d409, 04:55:17Z) was written after the
  sub-window results had been seen and is labelled exploratory. Drew the sample (484 PMIDs, seed 20261004),
  screened 5 papers and included 3, extracted 15 signals. Ran P1 (openFDA, 2 drug-match variants plus 1 exploratory)
  and P2 (FAERS ASCII; 21 quarters downloaded to /tmp/claude-0/faers, about 1.4 GB zipped, hashed, kept out of the
  repo) on 4-quarter sub-windows for all 3 papers, and on the full 19-quarter window for PMID 40008128. Computed the
  agreement metrics in exact rationals, inferred the papers' implied 2x2 tables, and compared pipelines. Wrote the
  verifiers: a streaming re-implementation of P2 and a scipy cross-check.
- Found: F01 the gap is open at search level (`OPEN_CONFIRMED_AS_OF_20261004`; step 11 still open); F02 the
  pre-registered exact drug-name rules fail on salts and combinations, and the first-5-rows rule makes threshold
  agreement uninformative; F03–F05: 1/15 signals REPRODUCED, 14/15 QUALITATIVELY_REPRODUCED, with magnitude
  divergences traced to the counting unit (report–PT rows), an indication restriction, and drug naming and role
  coding; F06: openFDA and ASCII agree closely for single-ingredient drugs and diverge for levodopa combinations.
  Verification: the independent full-window verifier found a real P2 bug (tab-suffixed CASEIDs in the 2020Q1
  deleted-case list were not stripped, so one deleted case was kept). P2 was fixed, all P2 runs and downstream tables
  were regenerated (only N changed: 7,162,249 → 7,162,248), and the verifiers were re-run: 48/48 (4-quarter, 2 drugs,
  negative control detected) and 40/40 (19-quarter, paper 40008128) integers match; 32/32 ROR/CI rows match scipy.
- Compute: well under 1 CPU-hour in total (P2 runs 15–116 s on 2 threads; the verifiers take a few minutes on 1 core).
- Commits / CI: none by this agent (the orchestrator commits). `python3 publication_scout/tools/build_index.py` run.
- Decision: KEEP_SCOUTING (see deep_dive.md §5). Ladder 0 → 1.
- Next: §12 step 11 full texts and citation chase; PREREGISTRATION v2; full-window P2 build; owner decision on a
  pharmacovigilance co-author.
- Integrator (same run, after red team RT01, ~06:25 UTC):
  - RT01 verdict was SURVIVES_WITH_CORRECTIONS. It found 0 numeric mismatches: awk P2 55/55, stats 32/32, openFDA
    9/9, sample redraw identical. Its independent search found no collision.
  - Applied C1: verified Table 4 of 40115262 in the PMC XML and corrected the screening log. No numeric change.
  - Applied C2: computed the pre-registered M5 independently in exact rationals
    (`verification/integrator/m5_exact_interval.py`, 100 evaluations). The result is new finding F07. Osilodrostat:
    D = 1,078 is compatible 0/20, D = 3,744 is compatible 20/20 (PRR form). Upadacitinib's own margins are compatible
    0/5. Added calibration ratios ×1.018, ×1.075 and ×1.56 to F05.
  - Applied C3: restated the pilot headline as new finding F08. S3.2 and S3.4 are now NOT_EVALUABLE.
  - Applied C4: disclosed the deviations from the lead statement.
  - Applied C5: fixed stale caveats and the significance evidence. Added sources L20–L23.
  - Added "## Red team" notes to F01–F06. Wrote `red_team/INTEGRATOR_RESPONSE_20261004.md`.
  - Labels unchanged. Ladder stays 1. A downgrade of F01 is pre-committed if step 11 is not done next run.
  - Final decision: KEEP_SCOUTING. build_index.py reports OK.
