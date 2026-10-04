# PS-L072 status

Track(s): P, O · Ladder level: 2 · Label: `REPRODUCED_BASELINE` · Status: parked · Role: none · Lead class
(brief §5.1): open benchmark instances (pattern 5) with tedium (pattern 2)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** "Raise the best known lower (dual) bound of any PESPlib instance
(R1L1..R4L4, BL1..BL4, R1L1v..R4L4v and the other set-01..03 instances), ideally the bus instances BL1-BL4 whose dual
bounds have received the least attention, with a bound that is independently checkable." (lead TCPE-02). Objective:
weighted slack sum_a W_a (x_a - L_a), period 60 (PESPlib page, "We seek to minimize the weighted slack"). Comparison
target: the best literature bound, not the page's stale column (deep_dive.md §1-2).

**Why an agent can win here (§5):** only on certification and audit (exact checkers, certificate format); not on the
bound itself. Comparative advantage 1/5 (track P), 3/5 (track O).

**Strongest prior art (with inspection level):** Lindner & Masing, arXiv:2306.02746 (full text, 2026-10-03):
split = flip closure, BL1-BL4 and R4L4v bounds, Tables 3-4. Masing, Lindner & Ebert 2023 forward cycle bases (railway
bounds, as cited in Table 4; original not re-read). Riedmüller & Lindner arXiv:2510.12466 (full text): column
generation, best LP only on small R1L1 sub-instances. PESPlib page (full, 2026-10-03).

**Attack strategies:** A1 Lagrangian decomposition over a fundamental cycle basis: weak (F03). A2 cutting-plane LP with
simple cycle inequalities + exact certificate: done, below literature (F04). A3 flip-inequality separation by residue
DP: implemented, 40 s test certified; not run long. Not tried: exact multi-cycle sub-PESPs (decomposition beyond
rank-1 splits), branch-and-bound on the cycle formulation. Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03, for any unpark):**
- K1: if a 2-core, <= 4 h certified run (flip cuts plus any strengthening) does not reach the split-closure value
  4,252,778 on BL1 -> KILL track P.
- K2: if ZIB or the PESPlib page posts dual bounds beyond the split closure for BL1-BL4 -> KILL track P for them.
- K3: if no exact multi-cycle sub-PESP on a real BL1 subnetwork beats its own split closure within one work block ->
  drop the decomposition idea.

**High-value signal (brief §9.6):** none. No certified bound exceeds any best literature bound.

**Evidence so far:** F01-F04; checkers `verification/check_solution.py` (-> `check_solution.out`),
`verification/check_lb_certificate.py`, `verification/test_lb_verifier.py` (-> `test_lb_verifier.out`),
`verification/test_solution_checker.py`; official verifier outputs `work/A0_official_verifier/`;
`reproduction/REPRODUCTION.md`. All checks agent-written (correlated), no human review.

**Next gate:** see README (owner decision for track O; K1 for track P).

**Human-only items:** whether to send the PESPlib maintainers a note on the stale LB column and the omitted-activity
convention in the BL solution files (public contact, owner approval required).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness/competition gate (F01, deep_dive.md §2) |
| 2026-10-03 | 1 → 2 | published primal values reproduced exactly (objectives by two checkers; BL feasibility after completing omitted zero-weight activities, red-team confirmed 2026-10-03c) (F02); published dual bounds NOT reproduced (own certified bounds reach 70-86% of them, F04) |
