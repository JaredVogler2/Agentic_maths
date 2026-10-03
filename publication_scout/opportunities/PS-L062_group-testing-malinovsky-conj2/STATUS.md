# PS-L062 status

Track(s): P · Ladder level: 3 · Label: `CANDIDATE_COUNTEREXAMPLE` · Status: active · Role: secondary · Lead class
(brief §5.1): published small-community conjecture with an exactly checkable finite counterexample
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (not yet created)

**Frozen statement (quote the source's wording):** Malinovsky 2020 (arXiv:1805.01345v3, p.12), Conjecture 2: "For all
integer positive values of N and all p_i, i = 1,...,N in the interval [1 - 1/sqrt2, (3 - sqrt5)/2], the generalized
pairwise testing algorithm is the optimal nested procedure (at the boundary values, GPTA is an optimal nested
algorithm); that is, within the class of nested procedures, this approach minimizes the expected total number of
tests with respect to all possible testing orders." GPTA = Def. 1 (p.9) with a "fixed initial order". Full
definitions in `deep_dive.md` §1.

**Why an agent can win here (§5):** an order-free exact nested DP plus an exhaustive simulator settles each instance;
nobody had run it.

**Strongest prior art (with inspection level):** Malinovsky-Skorniakov arXiv:2506.15797v1 (full text): proves
Conjecture 1 and says Conjecture 2 is open. Published TIT 72 (2026) 1142-1148 text: metadata only.

**Attack strategies:** A1 exact DP over all nested procedures vs brute-force GPTA over orders: violation at N=7
(done). A2 independent exhaustive simulator on a decision-tree certificate: confirmed (done). A3 piecewise-polynomial
region of violation / minimal N proof: not started. A4 adaptive-pairwise reformulation (F03): observation only.

**Kill criteria (pre-registered 2026-10-03):** PRIOR_ART_COLLISION if a source already reports this; RETIRE_OR_REFRAME
if the conjecture's author confirms an adaptive-order reading of GPTA.

**High-value signal (brief §9.6):** 2026-10-03, F01 disproves a published conjecture (pending statement fidelity);
next milestone: novelty re-audit on the published text + red team.

**Evidence so far:** `verification/verify_cert_N7_A.out`, `verification/negative_controls.out` (44/44),
`verification/exact_grid_*.out`, `work/gpta_readings.out`, `work/repro_example1.out`, `verification/manifest.sha256`.

**Next gate:** read the published TIT 2026 text, MCAP 2025 and the 2025 encyclopedia entry, then write a
statement-fidelity memo.

**Human-only items:** MathSciNet/zbMATH check; expert confirmation of the fixed-order reading; any contact with the
authors (not authorised).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | Openness: M-S 2025 arXiv v1 "Conjecture 2 remains open"; searches (deep_dive.md §2) |
| 2026-10-03 | 1 → 2 | Table 1 of Malinovsky 2020 reproduced exactly (F04) |
| 2026-10-03 | 2 → 3 | Exact N=7 counterexample, checked independently (F01) |
