# PS-L083 status

Track(s): P · Ladder level: 1 · Label: `PRIOR_ART_COLLISION` · Status: killed · Role: exploratory (high-ceiling
probe) · Lead class (brief §5.1): exact finite determination by certified computation (computer-assisted proof)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (not used; track P)

**Frozen statement (quote the source's wording):** lead TCPE-13 (`raw_leads.json`): "Prove rigorously (with a
checkable certificate) that the pentagonal bipyramid uniquely minimizes the Coulomb (1/r) energy of 7 points on the
unit sphere." Openness in print: Schwartz, arXiv:1001.3702v5, p. 2: "There are certain values of n where the minimal
configuration is rigorously known for all the power laws" (n = 2, 3, 4, 6, 12); Kryvonos-Liehr-Taylor,
arXiv:2609.22077v1, Table 1 "Known globally minimizing configurations on S2" (N = 2, 3, 4, 5, 6, 12; no N = 7). No
source read poses N = 7 verbatim as an open problem. For the log energy, Armentano et al. (arXiv:2502.10152) state the
N = 7 conjecture.

**Why an agent can win here (§5):** it could not, because an agent team already did. See F01.

**Strongest prior art (with inspection level):** S4 `huwngtran/thomson-n7-lean` (README): full Lean proof of the
frozen statement, unrefereed. S6 (README): log and s = 2. S3 arXiv:2609.22077 (intro): the N = 8 method.

**Attack strategies:** V verifier: done (F02). A1 interval B&B cost probe: done, infeasible (F03). A2 certified local
convexity box: done, r = 1.2e-5. Explored regions: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** (1) a public proof of the frozen statement exists: **triggered** (S4).
(2) A brute B&B floor estimate for N = 7 above 1e12 boxes: **triggered** (about 2e13).

**High-ceiling budget and milestones (brief §8.5; campaigns only):** probe only; no campaign.

**High-value signal (brief §9.6):** none.

**Evidence so far:** `verification/energy_check.py` (41/41), `verification/crosscheck_fd.py` (2/2),
`work/A1_branch_and_bound/`, `work/A2_local_convexity/`, F01-F03.

**Next gate:** none (killed). Revive only if S4 is refuted or its Lean statement is found unfaithful. A residual
side question (the Riesz-s range of PBP optimality; F02 item 3) needs its own novelty gate before any work.

**Human-only items:** none.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | novelty gate written (deep_dive.md §2): PRIOR_ART_COLLISION with S4; killed the same day |
