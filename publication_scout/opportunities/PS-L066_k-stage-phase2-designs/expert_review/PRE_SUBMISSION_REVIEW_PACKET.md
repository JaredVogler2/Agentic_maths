# PS-L066 pre-submission review packet

Status: internal Level-5 computational candidate; not peer reviewed.

## Fastest claims to audit

1. **F04 internal consistency:** At five K=5 minimax rows, insert one vacuous look into the paper's own K=4 minimax design. Verify that the resulting K=5 design is admissible and has the same operating characteristics, then compare it with Table S2.
2. **F03 corrections:** Pick several of the 35 rows and independently evaluate the published and replacement designs in exact arithmetic.
3. **Independent search:** Check that the second implementation truly reproduces the optimum/tie set rather than merely verifying supplied candidates.

## Main source-fidelity question

The 2026 JCGS full text states the optimization problem over all possible K-stage designs, makes minimum stage-size/increment restrictions optional, and explicitly allows degenerate designs in the unconstrained results. It also describes K=4/5 reported optima as best configurations found through extensive PSO experiments.

Please verify that this reading is correct and that no table-specific restriction outside the inspected main text/supplement changes the admissible class.

## Key repository evidence

- `literature/MAIN_TEXT_AUDIT_2026-10-05.md`
- `red_team/INDEPENDENT_REPLICATION_2026-10-03.md`
- `findings/F03_pso-table-designs-improvable/`
- `findings/F04_table-s2-minimax-internal-inconsistency/`
- `verification/`
- `work/A3_independent/`

## Requested verdict

Assess separately:
- design-class fidelity;
- exact operating-characteristic evaluator;
- search completeness/pruning proof;
- independent replication;
- significance of the benchmark corrections.

The appropriate framing is “certified reanalysis / improved benchmark optima,” not a clinical-treatment recommendation.
