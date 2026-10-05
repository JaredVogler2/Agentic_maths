# PS-L066 status

Track(s): P · Ladder level: 5 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Status: active · Role: secondary · Lead class
(brief §5.1): verification-cheap computational correction / certification
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (provenance class AI-core; owner
directed the program, not this specific search)

Computational biostatistics only (§3.2): operating characteristics of designs; no data, no clinical recommendation.

**Frozen statement (quote the source's wording):** Chen et al. 2026 (JCGS) abstract: "Traditional exhaustive search
methods lack scalability and quickly become computationally infeasible when the number of stages is three or more."
Question: are the PSO designs in its supplementary Tables S1 (K = 4) and S2 (K = 5) optimal / minimax in the stated
class (supplement §S1: incremental critical values 0 <= r_k <= n_k, t1e <= alpha, t2e <= beta, minimise E(N|H0), or
N then E(N|H0))? Full definitions: `deep_dive.md` §1.

**Why an agent can win here (§5):** discovery-expensive, verification-cheap; an OR-style branch-and-bound with a
Neyman–Pearson power bound makes the "infeasible" search take seconds to minutes per point (`lead.md`).

**Strongest prior art (with inspection level):** Chen et al. 2026 JCGS main article, supplement and code now read; main text explicitly formulates the objective over all possible K-stage designs, permits degenerate stages in the unconstrained problem, and characterizes K=4/5 reported solutions as best PSO configurations from numerical experiments. Chen 1997 Stat Med remains secondary via PASS; Simon 1989 via Qin et al. 2020. No certified K>=4 optima found (`OPEN_CONFIRMED_AS_OF_20261005`).

**Attack strategies:** A1 exact branch-and-bound + rational certification: done for 96 K = 3, 96 K = 4, 12/16 K = 5
searches; A2 exact re-check of the 112 published designs: done (all feasible); A3 internal-consistency check
Table S2 vs S1: done (F04). Explored regions and dead approaches: `work/SEARCH_LEDGER.md`.

**Kill criteria (registered 2026-10-03 by the second session, after the class-C batch had finished; the first session recorded none, so these are not pre-registered for today's results and bind future work):**
1. The JCGS main text, an erratum, or another source already reports exhaustive/certified K >= 4 results or these
   corrections → `PRIOR_ART_COLLISION` (F03/F04) / PARK.
2. Search restrictions stated in the JCGS main text (N range, minimum first stage) explain every F03 and F04
   discrepancy → reframe as "optimal under restrictions"; PARK unless the unrestricted certified tables are wanted.
3. Any certified design fails the independent exact re-check, or an independently written second search disagrees
   with any certified optimum → suspend F02/F03 until resolved.
4. A pruning rule is shown invalid and the affected rows cannot be re-run → downgrade those rows to
   `EXPERIMENTAL_SIGNAL`.
Outcome updated 2026-10-05: 1 not triggered; 2 not triggered by the now-readable main text (`literature/MAIN_TEXT_AUDIT_2026-10-05.md`); 3 not triggered and its replication gate is met by the separately written A3 search (`red_team/INDEPENDENT_REPLICATION_2026-10-03.md`: 52/52 exact agreement, including all 35 F03 correction rows);
4: one tolerance gap (P4) found by self-review, closed by `kstage_p4.c`; audited rows all identical (see evidence).

**High-value signal (brief §9.6):** none (modest significance).

**Evidence so far:**
- `verification/test_exact_eval.out` (312 objects), `compare_bruteforce.out` (6 instances, K <= 4, tie sets agree),
  `verify_results_C.out` (108 rows, 278 designs, 2150 mutants, 5 negative controls), `verify_results_K3.out` (96 rows,
  1112 mutants, 6 published matches), `internal_consistency.out` (16 Table S2 rows, 5 inconsistencies).
- `work/A1_exact_bnb/results_C.jsonl`, `timeouts_C.jsonl`, `summary_C.md`, `corrections.out`, `results_K3_grid.jsonl`,
  `audit_p4.jsonl` (P4-gap audit; P4 audit: all 4 Simon rows, all 96 K = 3 rows and 100/108 class-C rows re-run with `kstage_p4`, all identical (status, exact EN, N, design set); 14 near-boundary events occurred (7 rows), none changed a result; NOT audited (certified modulo the P4 gap): K = 4 minimax (0.35, 0.05, 0.1), (0.5, 0.05, 0.1), (0.7, 0.05, 0.1); K = 4 optimal (0.45, 0.05, 0.1), (0.5, 0.05, 0.1); K = 5 optimal p0 = 0.3; K = 5 minimax p0 = 0.4, 0.7).
- `work/A2_published_check/check_published.out` (112/112 exactly feasible, EN0 matches print).

**2026-10-05 promotion:** level 4 -> 5. The main-text design-class gate is now audited and the independent second-search gate is met: A3 reproduced 52/52 tested points, including all 35 F03 correction rows, with exact agreement in terminal N, rational EN0 and tie sets. The second search also covers every row previously omitted from the primary P4 tolerance audit.

**Next gate:** package a clean reproducibility gate and obtain specialist biostatistical review; optionally finish the four remaining K=5 searches. Class-U/additional grids are extensions, not prerequisites for the already certified 108-row result or the 35-row correction set.

**Human-only items:** specialist review of the design-class interpretation; decide whether a comment/reanalysis paper or author contact is wanted; decide repository handling of the local CC BY-NC-ND supplement.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-02 | — → 0 | lead PS-L066 created by scout BHO-10 |
| 2026-10-03 | 0 → 1 | openness audit: no certified K >= 4 Simon-class optima found (`literature/LITERATURE_NOTES.md`) |
| 2026-10-03 | 1 → 2 | Simon 1989, Chen 1997 (2 designs) and JCGS S4 example reproduced exactly (F01) |
| 2026-10-03 | 2 → 3 | first strictly better designs than published PSO designs (F03) |
| 2026-10-03 | 3 → 4 | survived self-attack: independent integer verifier, mutation negative controls, unpruned brute force; pruning-proof review found the P4 tolerance gap, closed and audited with identical results; F04 confirms corrections without any search |


## Level history update
| 2026-10-05 | 4 -> 5 | Main article audited; no hidden class restriction rescues F04. Independent A3 search reproduces 52/52 benchmark points incl. all 35 F03 correction rows and all previously P4-unaudited correction rows. |
