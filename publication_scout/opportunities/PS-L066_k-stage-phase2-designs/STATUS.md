# PS-L066 status

Track(s): P · Ladder level: 4 · Label: `VERIFIED_FINITE_RESULT` · Status: active · Role: secondary · Lead class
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

**Strongest prior art (with inspection level):** Chen et al. 2026 JCGS (supplement + code read in full; main text
NOT read, HTTP 403 twice); Chen 1997 Stat Med (via PASS ch.130 only); Simon 1989 (via Qin et al. 2020); K <= 3
exhaustive tools (PASS, tsdf, MetricGate; doc level). No certified K >= 4 optima found (`OPEN_CONFIRMED_AS_OF_20261003`).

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
Outcome on 2026-10-03: 1 not triggered (search, see `literature/`); 2 open (main text unread); 3 not triggered
(independent integer verifier: 108 rows + 96 K = 3 rows ALL OK; second independent search not yet written);
4: one tolerance gap (P4) found by self-review, closed by `kstage_p4.c`; audited rows all identical (see evidence).

**High-value signal (brief §9.6):** none (modest significance).

**Evidence so far:**
- `verification/test_exact_eval.out` (312 objects), `compare_bruteforce.out` (6 instances, K <= 4, tie sets agree),
  `verify_results_C.out` (108 rows, 278 designs, 2150 mutants, 5 negative controls), `verify_results_K3.out` (96 rows,
  1112 mutants, 6 published matches), `internal_consistency.out` (16 Table S2 rows, 5 inconsistencies).
- `work/A1_exact_bnb/results_C.jsonl`, `timeouts_C.jsonl`, `summary_C.md`, `corrections.out`, `results_K3_grid.jsonl`,
  `audit_p4.jsonl` (P4-gap audit; P4 audit: all 4 Simon rows, all 96 K = 3 rows and 100/108 class-C rows re-run with `kstage_p4`, all identical (status, exact EN, N, design set); 14 near-boundary events occurred (7 rows), none changed a result; NOT audited (certified modulo the P4 gap): K = 4 minimax (0.35, 0.05, 0.1), (0.5, 0.05, 0.1), (0.7, 0.05, 0.1); K = 4 optimal (0.45, 0.05, 0.1), (0.5, 0.05, 0.1); K = 5 optimal p0 = 0.3; K = 5 minimax p0 = 0.4, 0.7).
- `work/A2_published_check/check_published.out` (112/112 exactly feasible, EN0 matches print).

**Next gate:** (a) obtain and read the JCGS main text (owner/library) and record its search restrictions and its
K = 3 vs Chen 1997 comparison; (b) write an independent second search (e.g. ILP or a separately coded B&B by a
referee agent) and reproduce the certified optima on >= 20 sampled points incl. all F03 rows → level 5; (c) finish
the four uncertified K = 5 searches (longer timeout) and class U for K = 4/5; (d) complete the P4 audit for the
remaining slow rows.

**Human-only items:** obtain the JCGS main text; decide whether a comment/letter to JCGS (or contacting the authors)
is wanted; decide whether the local copy of the CC BY-NC-ND supplement (`literature/sources/`, untracked) may stay.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-02 | — → 0 | lead PS-L066 created by scout BHO-10 |
| 2026-10-03 | 0 → 1 | openness audit: no certified K >= 4 Simon-class optima found (`literature/LITERATURE_NOTES.md`) |
| 2026-10-03 | 1 → 2 | Simon 1989, Chen 1997 (2 designs) and JCGS S4 example reproduced exactly (F01) |
| 2026-10-03 | 2 → 3 | first strictly better designs than published PSO designs (F03) |
| 2026-10-03 | 3 → 4 | survived self-attack: independent integer verifier, mutation negative controls, unpruned brute force; pruning-proof review found the P4 tolerance gap, closed and audited with identical results; F04 confirms corrections without any search |
