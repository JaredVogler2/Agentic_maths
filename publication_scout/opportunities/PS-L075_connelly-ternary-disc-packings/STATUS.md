# PS-L075 status

Track(s): P · Ladder level: 7 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Status: active · Role: secondary (signal) · Lead class
(brief §5.1): computational counterexample search for a published conjecture (small community)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** S1 (Fernique-Pchelina, SoCG 2023) Conjecture 3: "(Connelly, 2018).
If a finite set of discs allows a triangulated saturated packing, then the density of packings by these discs is
maximized on a triangulated packing." Ternary instance: 164 cases of FHS21, 149 saturated; per Pchelina's thesis
(2023, Sec. 5.1), "The remaining 72 cases which are not covered by Theorems 3.1 and 3.2 are discussed in Chapter 5"
(open: 18 two-corona, 50 empty-polyhedron, 4 mysterious cases).

**Why an agent can win here (§5):** counterexamples are periodic packings with algebraic radii, certifiable exactly in
seconds; the search is a broad mechanical sweep over published deformation families, where the authors' own sweep had
a gap (their b2 formula evaluates b2 at 0.5999 instead of 0.9116).

**Strongest prior art (with inspection level):** S3 thesis (full text of the relevant chapters): 16 + 16 proven,
45 refuted; S4 survey Feb 2026 (full text): "at least 45 counterexamples"; S7 Fernique survey 2025 (full text).

**Attack strategies:** A1 binary-flow sweep: done (5 open cases beaten, 2 non-trivially); A2 exact certificates:
done (F01); A3 implicit b6 flow: dead for now; A4 small-cell SLSQP search: done, weak, nothing found. Explored
regions: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** (1) an overlap in a certificate, a triangulated packing for 78/123 at
least as dense as the competitor, or a conjecture misreading (competitors must use all three sizes) -> F01 FALSIFIED;
(2) 78/123 found already published -> PRIOR_ART_COLLISION for F01; (3) 3 runs of broader sweeps with no further
refuted open case -> PARK the extension.

**High-value signal (brief §9.6):** 2026-10-03, F01 (cases 78 and 123 refuted by certified b2-flow packings), next
milestone: level 4 (independent red team + statement-fidelity check), then more cases.

**Evidence so far:** `verification/verify_all.sh` (verify_packing.py: exact; verify_packing_iv.py: second
implementation; negative_controls.py: 12/12 rejected; check_claim.py: corona enumeration + bundle bound, 2/2 claims
hold); outputs `verification/*_output.txt`; manifest `verification/manifest.sha256`.

**Red team (2026-10-03):** F01 SURVIVES independent replication (exact verifier, LP + arb dual-certificate bound, controls,
statement fidelity); see `red_team/REDTEAM_2026-10-03.md`. Correlated (same model family) evidence; no human review.

**Written proof and exact certificates (2026-10-03, run 8pbn9a):** `manuscript/F01_proof.md` (F04): every disc size has exactly two admissible coronas in cases 78/123; bundle counting with O(R) boundary terms bounds every triangulated packing (not only periodic) by B78 = 0.9102079224696123022 (degree 4) and B123 = δ_T = 0.9094548637038017570 (degree 11); competitor densities 0.91158783183594559 (degree 16) and 0.91135784508098715 (degree 88); strict inequality certified (python-flint tower + PARI/GP); also refutes the stricter all-three-sizes reading. Hostile red team with new code (F06, `red_team/REDTEAM_F01_proof_2026-10-03.md`): SURVIVES; GAP-1c (square density) fixed in §2. Near-miss sweep F05: no further refuted case (broader-sweep run 1 of 3 under kill criterion 3).

**Next gate:** level 8 remains blocked only on direct inspection of the full *Computational Geometry* 115 (2023) case list. A 2026-10-05 publisher-page recheck confirms the **journal abstract itself reports 45 counterexamples**, matching the later thesis whose exact 45-case list excludes 78/123 and calls them open; residual collision risk is therefore very low but not zero. See `literature/JOURNAL_RECHECK_2026-10-05.md`. After O1, if clean, promote novelty to `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW` and proceed to Part C.

**Human-only items:** O1 now applies: use institutional/author access to the full *Computational Geometry* 115 (2023) paper and search the case list for 78, 123 and b2. Later: whether and how to tell the original authors (Fernique, Pchelina) is an owner decision (§3.4); priority risk is low-moderate (one active group).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness confirmed: thesis (2023) and survey (Feb 2026) read; forward citations and 2024-2026 preprints searched (deep_dive.md §2) |
| 2026-10-03 | 1 → 2 | baseline reproduced: δ_T for 164 cases, 9 binary densities, case-73 counterexample (F02) |
| 2026-10-03 | 2 → 3 | new signal: F01 certified counterexamples for open cases 78 and 123 |
| 2026-10-03 | 3 → 4 | survived red team (no overlap, bound re-derived, statement fidelity OK; red_team/REDTEAM_2026-10-03.md) |
| 2026-10-03 | 4 → 5 | independently reproduced from the definition by a separate agent (red_team/replication/; same model family) |
| 2026-10-03 | 5 → 6 | mechanism stated and proved precisely: two-corona lemma + forced bundle counting with O(R) boundary control; exact algebraic bounds and competitor densities from two independent exact implementations (F04, run 8pbn9a) |
| 2026-10-03 | 6 → 7 | written proof + certificates adequate for the claim type: separate hostile red team with new code re-derived Lemma 4 (48,042 count vectors, third angle formula), Theorem B (extreme rays), Theorem A from prose (tangency-free rational certificate), statement fidelity against S1/S2/thesis/FHS21 (F06); GAP-1c fixed; correlated AI-only evidence |
