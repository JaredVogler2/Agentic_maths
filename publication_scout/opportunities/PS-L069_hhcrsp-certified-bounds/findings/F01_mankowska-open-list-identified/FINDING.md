# F01 Mankowska benchmark: which instances lack proven optima (as far as readable on 2026-10-03)

Opportunity: PS-L069 · Date found: 2026-10-03 · Label: `OPENNESS_UNCONFIRMED` · Track(s): P, O
(Corrected 2026-10-03 by the finalizer after red-team issues I1, I2, I3.)

## Claim
Literature identification. Montemanni, Ceschia and Schaerf, EJCO 13 (2025) 100101, Tables 3-4 (S1), is the most recent
full text we could read that reports per-instance bounds on the Mankowska et al. (2014) 70-instance benchmark. Its
bounds come from CP-SAT with 12 threads for 1 h, combined with Kummer et al.'s CPLEX 2 h LBs. In S1, the instances
without a proven optimum are:
- B6 (best LB 405.6 / best UB 440.9, gap 8.0 %);
- B9 (330.3 / 402.7, gap 18.0 %);
- B10 (421.0 / 462.7, gap 9.0 %);
- all 50 instances of sets C-G (50-300 patients).

For C-G, gaps are computed as (best UB - best LB)/best UB, with best LB = max(MILP, CP-SAT LB) and best UB = min over
the UB columns. They range from **14.0 % (C8: 403.3 / 469.0) and 15.6 % (C4: 417.9 / 495.2) up to 61.6 % (G6)**. Per set:
C 14.0-53.0 %, D 24.4-54.4 %, E 30.7-54.4 %, F 44.1-57.5 %, G 50.5-61.6 %. The earlier "35-60 %" range was wrong and is
corrected here.

Set A (10 patients) is closed: Mankowska et al. 2014 per Kummer et al. arXiv:2206.14347, and see F02. B1-B5, B7 and B8
are closed in S1.

Ceschia et al., ITOR 33(1) 2026 (S3), states that 3/10 of group B have unknown optimality. S3 shares two authors and the
research group with S1, so it is a second source from the same group, not an independent confirmation.

Reula et al., EJOR 327(3) 2025 (S4), claims "a larger number of optimal solutions and stronger lower bounds" and cites
S1, but its tables could not be read. So the status of B6/B9/B10 (and C4/C8) after S4 is **unknown**.

## Evidence
- `literature/SOURCES.md` (S1-S4, S11-S16) and `lead.md` corrections 1-3.
- S1 Table 3 rows are quoted in `deep_dive.md` §2.
- The red team's independent parse of S1 Tables 3-4 (same PDF sha256) is in `red_team/replication/s1_gap_table.txt`.

## Verification
- **S1 transcription.** The B6/B9/B10 numbers were checked twice: by the discovery agent, and by the red team parsing an
  independently downloaded copy of the PDF (same sha256). Both are agents of the same model family, so the two checks
  are correlated.
- **Group-B count.** S3 agrees with S1 on the count (3 open), but S3 comes from the same group.
- **S4.** No check was possible. Every full-text route was blocked twice (discovery and red team), including
  ScienceDirect, Elsevier API, Southampton eprints (behind an Anubis gate, deliberately not bypassed) and CORE.

## Novelty
Novelty class (§10): literature identification. Nothing new: this narrows the lead to 3 small instances plus 50 large
ones (C4 and C8 are the closest to closure). Missed prior art added by the red team (S11-S13) contains no Mankowska
closures.

## Caveats and open questions
- S4 may already close B6/B9/B10 and possibly C4/C8. Obtaining that PDF is the blocking human-only item.
- The bounds in S1 may refer to different instance versions (original vs IOLab 3-decimal distances, see F04). This
  does not matter at the printed precision.

## Provenance
claude/jolly-faraday-03q2px, 2026-10-03. Reproduce: read S1 Tables 3-4, or open `red_team/replication/s1_gap_table.txt`.

## Promotion
Not promoted.
