# PS-L018 status

Track(s): P · Ladder level: 2 (openness of the audit question verified 2026-10-04; the paper's explicit objects reproduced; no
new signal) · Label: `REPRODUCED_BASELINE` · Status: killed · Role: none · Lead class (brief §5.1): verification of a
fresh unrefereed claim
Responsible human: Jared Vogler · Conception record: n/a

**Frozen statement (quote the source's wording):** Chen & Hall, arXiv:2609.28751v1, Theorem 1: "The decision version of
1 | r_j, p_j = p | sum_j w_j T_j is strongly NP-complete, even under d_j >= r_j + p for every job." Proposition 2 (29):
"OPT = K - (P/2) max_{x in {0,1}^n} sum_{1<=a<b<=n} Delta_{a,b} |x_a - x_b|". Theorem 2 (35):
"Phi_alg/Phi* <= 3/2 - sum_j w_j^2/(2W^2) <= 3/2 - 1/(2N) < 3/2"; Proposition 3: "an integer-data instance attains ratio
3/2 - 1/(2N)". Full list C1-C7 in `deep_dive.md` §1.

**Why an agent can win here (§5):** the reduction is fully explicit, so it can be instantiated literally and solved exactly.
Theorem 2 is a universally quantified inequality, so it can be enumerated. But a finite check can only falsify. See
`lead.md`.

**Strongest prior art (with inspection level):**
- Chen-Hall arXiv:2609.28751v1 (full text).
- Brucker-Knust page, "minimal open" (full text).
- Gafarov et al. 2020 (abstract).
- van den Akker et al. 2010 (abstract).
- No independent audit was found (OpenAlex: 0 citations).
- Missed by the discovery run, found by the red team: Bouma 2009 MSc thesis (snippet) claiming polynomial solvability
  (F06); arXiv:2405.18789 (full text, red team); Kühn et al. 2024 (abstract, red team: still open).
- The 2026 MDPI survey is unread (403).

**Attack strategies:**
- A0, proof reading: done, no gap (F05).
- A1, exact solving of the constructed instances (DP + SCIP + LP-dual certificate): done. Certified for n <= 4;
  solver-reported for all graphs on n = 5 and n = 6 (F02, F03). CP-SAT was a dead end.
- A2, exhaustive phase-grid audit: done, 0 violations on 14.3M instances (F04).
- Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-04, before any solver run):**
- K1: if the exact optimum equals the Proposition 2 formula for every graph on n <= 4 vertices (two independent exact
  methods), Theorem 2's additive bound (34) holds on the exhaustive small-N grid, and no lemma-level gap is found on
  reading, then there is no publishable output: KILL as a publication lead (verification banked as findings).
  **TRIGGERED 2026-10-04.**
- K2: if exact solving of the n = 4 instances (32 jobs) by two methods is not possible within 25 min wall-clock per
  instance on 2 cores, cap the table at n = 3 and stop. Not triggered for n = 4 (DP about 13 s, SCIP under 1 s); it applied
  at n = 5, where the DP ran out of memory and time.
- K3: if a v2 or withdrawal of arXiv:2609.28751 appears, stop and re-freeze. Not triggered (v1 only on 2026-10-04).

**High-ceiling budget and milestones:** n/a

**High-value signal (brief §9.6):** none. No certified result contradicts the paper; every check agrees with it.

**Evidence so far (files in this folder, checkers, CI runs):**
- `verification/verify_all.py` (output in `verification/verify_all_output.txt`): ALL PASS.
  - V1: DP equals brute force on 300 instances.
  - V2: OPT = (29) certified for 17 graphs.
  - Negative controls: NC1 4/4 mutated schedules rejected; NC2 a mutated construction is detected; NC3 a wrong formula
    is rejected; NC4 239 UB checks.
- `work/A1_reduction_audit/results/` (tables, SUMMARY.txt, canonical_sweep.txt, magnitudes.txt, dp_n5_path_ubclaimed.txt).
- `work/A2_phase_grid_audit/results/` (exhaustive and random outputs, python_reference.txt, negative_controls.txt).
- `reproduction/REPRODUCTION.md`.
- `red_team/RED_TEAM_2026-10-04.md`: SURVIVES_WITH_CORRECTIONS (integrated as F06 by the salvage run).
- No CI.

**Next gate:** none (killed). The project reopens only if:
- the preprint is revised (v2);
- an expert reports a gap;
- the owner wants the certified range pushed to n = 5-6 (exact MIP with VIPR certificates, about 2 CPU-hours).

**Human-only items:**
- (optional, public action) decide whether to tell Chen and Hall, or the referees, that an independent computational
  check agrees;
- read Vakhania-Werner-Ramirez-Fuentes, Algorithms 19(1):38 (2026), doi:10.3390/a19010038, for the pre-2026-09 status
  (MDPI blocked from the container, about 10 min);
- an expert reading of Proposition 1 / Lemma 4 is the only way to settle correctness;
- (about 30 min) obtain the Bouma 2009 thesis (Groningen) and read its model chapter (F06).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | paper exists (v1), read in full; no independent audit found (F01, deep_dive §2) |
| 2026-10-04 | 1 → 2 | the paper's explicit objects (reference schedule cost K, Lemma 1 margins, canonical identity (29), Prop. 3 family) reproduced exactly (`reproduction/REPRODUCTION.md`) |
| 2026-10-04 | 2 → 2 (killed) | no new signal: every exact check agrees with the paper (F02-F04); K1 triggered |
| 2026-10-04 | 2 → 2 (killed) | red-team report integrated by salvage run claude/jolly-faraday-yp0iq0 (F06); no level change |
