# PS-L062 status

Track(s): P · Ladder level: 7 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Status: active · Role: secondary · Lead class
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
Conjecture 1 and says Conjecture 2 is open. 2026-10-05 public-source recheck: the **published ASMBI 2020 publisher abstract** confirms the two-conjecture split and the all-testing-orders wording, and says only the first conjecture was empirically verified; the **published IEEE 2026 abstract/record** scopes its theorem to the nondecreasing/order-preserving case. Published article bodies remain unread in this environment. See `literature/PRIMARY_SOURCE_RECHECK_2026-10-05.md`.

**Attack strategies:** A1 exact DP over all nested procedures vs brute-force GPTA over orders: violation at N=7
(done). A2 independent exhaustive simulator on a decision-tree certificate: confirmed (done). A3 piecewise-polynomial
region of violation / minimal N proof: not started. A4 adaptive-pairwise reformulation (F03): observation only.

**Kill criteria (pre-registered 2026-10-03):** PRIOR_ART_COLLISION if a source already reports this; RETIRE_OR_REFRAME
if the conjecture's author confirms an adaptive-order reading of GPTA.

**High-value signal (brief §9.6):** 2026-10-03, F01 disproves a published conjecture (pending statement fidelity);
next milestone: level 7 (correction note + second positivity certificate). Level 4 reached within 2 runs (time box met).

**Evidence so far:** `verification/verify_cert_N7_A.out`, `verification/negative_controls.out` (44/44),
`verification/exact_grid_*.out`, `work/gpta_readings.out`, `work/repro_example1.out`, `verification/manifest.sha256`.

**Statement fidelity (2026-10-03, k2ueab):** FAITHFUL_UNDER_LITERAL_READING_ONLY (`red_team/STATEMENT_FIDELITY_2026-10-03.md`).
Three readings must be reported: literal fixed order (violated, F01/F05), order-preserving comparator (not violated at
F01), adaptive pairing (supported, F03). The withdrawn v1 sentence "empirically verified for N <= 10" must be disclosed.

**Next gate:** level 8 remains a human/specialist source gate. The 2026-10-05 publisher-level abstract recheck reduced statement-fidelity risk but did not eliminate it. Read the published IEEE TIT 2026 / ASMBI 2020 bodies if obtainable, run MathSciNet/zbMATH / specialist citation-graph checks, and obtain independent confirmation of the literal fixed-order/all-orders reading. Work done ahead of it on 2026-10-03 (run 49ssgh):
F05 has a second exact certificate (Bernstein expansion, 33/33 orders positive, exact minimum ≈ 0.0557, which corrects the earlier "> 0.28"),
red team SURVIVES, F05 → `INDEPENDENTLY_VERIFIED_CANDIDATE`. Also: a clean-checkout gate (`verification/verify_publication.sh`, 8 stages, 201 s locally) with
`.github/workflows/ps-l062-publication.yml`, green in GitHub Actions on `018335d5` (runs 37135385957 push, 37135434671 pull_request), a correction-note draft (`manuscript/note.md`), `HARVEST.md` and `expert_review/AUTHOR_BRIEF.md`. Levels 9–10 are recorded
once level 8 is met (no skipping, §10).

**2026-10-05 source recheck:** the publisher-hosted ASMBI abstract independently supports the two-conjecture / all-testing-orders wording and says only the first conjecture was empirically verified. The published IEEE abstract remains consistent with an order-preserving result rather than a resolution of Conjecture 2. See `literature/PRIMARY_SOURCE_RECHECK_2026-10-05.md`. Level remains 7 because the full published bodies and specialist citation/interpretation check are still outstanding.

**Human-only items:** MathSciNet/zbMATH check; expert confirmation of the fixed-order reading; published-body inspection if accessible; any contact with the authors remains governed by the handoff policy.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | Openness: M-S 2025 arXiv v1 "Conjecture 2 remains open"; searches (deep_dive.md §2) |
| 2026-10-03 | 1 → 2 | Table 1 of Malinovsky 2020 reproduced exactly (F04) |
| 2026-10-03 | 2 → 3 | Exact N=7 counterexample, checked independently (F01) |
| 2026-10-03 | 3 → 4 | Hostile red team (4th OPT implementation in C, 13 GPTA variants, certificate legality): no flaw (k2ueab) |
| 2026-10-03 | 4 → 5 | Blind replication in Node.js from the written statement only: exact agreement (k2ueab) |
| 2026-10-03 | 5 → 6 | Mechanism stated precisely: F05 family theorem GPTA* - OPT >= a^2 b(1-a)(b-a) at N=7, polynomial identity for the two best orders confirmed by an independent SymPy derivation (k2ueab) |
| 2026-10-03 | 6 → 7 | Finite claim F01 meets §11: definition-level checker, second implementation in another language (Node) and algorithm (C, multiset DP), negative controls, boundary/range check, statement-fidelity check done (§9.6). F05 remains PROOF_DRAFT (k2ueab) |
