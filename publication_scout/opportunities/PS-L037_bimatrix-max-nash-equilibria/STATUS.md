# PS-L037 status

Track(s): P · Ladder level: 7 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Status: active · Role: secondary · Lead class
(brief §5.1): blocked by tedium/scale (exhaustive finite check with published data) + exact certificates
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md` (provenance class AI-core)

**Frozen statement (quote the source's wording):** Lead: "What is the maximum number of Nash equilibria of a
nondegenerate m x n bimatrix game for the smallest open sizes (4 x 6, 5 x 6, 6 x 6, 4 x n)?" Source S1
(arXiv:2609.24878, Conjecture 16): "Consider nondegenerate 𝑑 × 𝑛 games for any even 𝑑 and 𝑛. Then the maximum number
of equilibria is obtained for dual cyclic polytopes 𝑃 and 𝑄 with 𝑄 labeled with the swap permutation 𝜋 in (10)."
For (d,n) = (4,6) this predicts 2k^2+4k = 30 equilibria including the artificial one, i.e. 29 Nash equilibria (S1
(16)). Nondegenerate: "no mixed strategy has more pure best responses than the size of its support" (S1 §2.1).
Counting convention: "Nash equilibria" excludes the artificial equilibrium (0,0); S1's "equilibria" include it.

**Why an agent can win here (§5):** S1's own 4x5 proof method (stable-set bound over Firsching's public polytope
lists) reaches 4x6 with public data in about 10 minutes, and the P-side bound alone is already tight there; nobody
had run it (F03).

**Strongest prior art (with inspection level):** S1 Ickstadt–Theobald–von Stengel 2026 (full text); S2 same
authors MOR 2025 / arXiv:2411.12385v3 (full text, Thm 3); S3 Firsching 2017 (full text, classification statement).
`literature/sources.md`.

**Attack strategies:** A1 exact enumerators (support enumeration + vertex enumeration): done (F02). A2 stable-set
bound over all 162,004 simple 4-polytopes with 10 facets: done, max 30 -> 4x6 <= 29 (F03). A3 local search: not run (superseded). Not reachable now: 4x7 (no classification of 4-polytopes with 11
vertices), 5x6 and 6x6 (no classification of simple 5-polytopes with 11 facets / 6-polytopes with 12 facets).
`work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-04):** K1 the 4x6 maximum (29) is found stated in a source dated before
2026-10-04 -> PRIOR_ART_COLLISION. K2 red team finds a flaw in the reduction (F03 Argument steps 1-3), a missing or
duplicated type in the data, or a disagreement between the two stable-set computations -> FALSIFIED / back to level 2.
K3 the S1 authors post the 4x6 result first -> PARK as rediscovery (record honestly).

**High-ceiling budget and milestones (brief §8.5; campaigns only):** n/a.

**High-value signal (brief §9.6):** 2026-10-04, F03 (4x6 maximum = 29, the (4,6) case of S1 Conjecture 16), next
milestone: red team + statement-fidelity check (level 4), clean-environment rerun of verify_upper_bound.sh (level 5).
Priority risk: high (single active group, S1 posted 2026-09-21).

**Evidence so far:** `work/A1_exact_enumerator/` (nash.py, cyclic_games.py, validation_*.out);
`work/A2_stable_set_4x6/` (hulls.py, stableset.py, indep_sat_check.py, check_all_hulls.py, distinct_types.py,
outputs, data_manifest.sha256); `findings/F03_4x6-maximum-29/` (game_4x6_29eq.txt, verify_game.py,
verify_upper_bound.sh). All agent-written: correlated verification.

**Next gate:** level 8 requires the specialist bibliographic checks recorded in the novelty audit plus the owner priority/contact decision. A bounded 2026-10-05 priority recheck found no public source stating the 4x6 maximum and no public Ickstadt dissertation; the current Sep-2026 competing paper still headlines 4x5=17 rather than a 4x6 exact result. This reduces no formal gate because unpublished dissertation/material remains plausible; see `literature/PRIORITY_RECHECK_2026-10-05.md`. Level 6/7 are complete: `manuscript/THEOREM_PROOF.md` gives the self-contained reduction and `expert_review/HOSTILE_REFEREE_2026-10-04.md` returned `SURVIVES_WITH_FIXES`; all required fixes are incorporated. The publication verification wrapper/CI is added; GitHub Actions currently fails before runner startup repository-wide, so the executable wrapper should be rerun when service recovers. This infrastructure outage is not treated as a failed mathematical gate.

**2026-10-05 priority recheck:** the current September 2026 competing paper still publicly headlines 4x5=17 rather than an exact 4x6 result; a bounded search found no public Ickstadt dissertation/material stating M(4,6)=29. See `literature/PRIORITY_RECHECK_2026-10-05.md`. Priority risk remains high because the same active group is working on the problem. Level remains 7.

**Human-only items:** specialist/library search for dissertation/unposted material; owner decision whether/how to communicate with the S1 authors or post a note (§3.4); expert read of the 1-paragraph reduction.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | openness gate: S1 read in full; 4x6 open in [29, 33] (F01) |
| 2026-10-04 | 1 → 2 | published counts and S1's 4x5/4x4 stable-set statistics reproduced exactly (F02) |
| 2026-10-04 | 2 → 3 | stable-set bound <= 30 for all 162,004 types -> 4x6 max = 29 (F03), two implementations |
| 2026-10-04 | 3 → 4 | red team SURVIVES: independent exact C/GMP recheck of all 162,004 types (0 with a size-16 pair, exactly 3 with size 15), 162,004 distinct canonical forms, reduction and Thm 3 counting re-checked, 29-equilibrium game re-verified, controls rejected (red_team/RED_TEAM_2026-10-04.md) |
| 2026-10-04 | 4 → 5 | blind replication from the statement only (own data download, own exact hull + B&B + ILP, own game construction) gives 29 (replication/BLIND_2026-10-04/REPORT.md); statement fidelity confirmed (expert_review/STATEMENT_FIDELITY.md). Same model family: correlated. |
| 2026-10-04 | 5 → 6 | self-contained theorem proof written in `manuscript/THEOREM_PROOF.md`; published dependencies and certified finite step separated explicitly; normalization/duality/counting ambiguities corrected |
| 2026-10-04 | 6 → 7 | hostile referee reconstructed and attacked the proof; `SURVIVES_WITH_FIXES`; R1–R18 ledger closed except the explicitly human level-8 bibliographic gate; fixes incorporated in manuscript |
