# PS-L047 status

Track(s): P · Ladder level: 2 · Label: `REPRODUCED_BASELINE` · Status: parked · Role: none · Lead class
(brief §5.1): rigorous numerics / certified constant bounds
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** He 2026 (arXiv:2607.28810v2, eq. 1.2–1.3): "ℓ3 := lim
(1/(a1a2a3)) log f(a1,a2,a3) ... We call ℓ3 the dimer constant of Z^3"; "(1/2)log(5^5/6^4) + 0.001 = 0.441075... ≤ ℓ3 ≤
0.457547" (before He), "Theorem 1.1. ℓ3 ≤ 0.452130". Per-site normalisation.

**Why an agent can win here (§5):** not by transfer-matrix lower bounds (F02, F03). Possibly by certifying
Csikvári's gap route (A2), but the record holder has announced an unverified improvement by that route.

**Strongest prior art (with inspection level):** He 2026 (full text); FP 2005 (full text, §§3, 6, 8); Csikvári arXiv
1407.5409v2 (full text; published version not read); FKLM 2008 arXiv (intro). See `literature/SOURCES.md`.

**Attack strategies:** A1 FP Theorem 6.6 transfer-matrix lower bound: KILLED (best 0.38082; needs ≥ 2^49 states);
A2 Csikvári monotone gap with a certified λ_3(p) lower bound from monomer-dimer pressure bounds: not started (parked,
competitor active); A3 He's diagonal layers turned into lower bounds: no comparison inequality known, idea only.
Explored regions: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** A1 dead (F02/F03). Kill the lead if a public certified lower bound
≥ 0.4428 appears, or if an A2 pilot shows that the certifiable g(p) never exceeds 0.001 + certification error.

**High-value signal (brief §9.6):** none.

**Evidence so far (files in this folder, checkers, CI runs):** `work/A1_fp_transfer/` (code, runs, bound
assembly), `verification/check_transfer.py` → `verification/check_transfer.out` (ALL CHECKS PASSED),
`verification/manifest.sha256`, `reproduction/REPRODUCTION.md`.

**Next gate:** Parked. Re-check arXiv for Csikvári/He preprints in 2027-04. Unpark into an A2 pilot only if nothing
has appeared.

**Human-only items:** none. (FYI: He 2026 credits GPT-5.6 Sol Ultra with the diagonal-layer idea, and Csikvári's
announced improvement is a non-human-verified GPT computation. This is AI-assisted competition on exactly this
constant.)

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | Openness checked: no public lower bound above 0.441075 (He 2026 full text, arXiv searches); caveat: unpublished 0.002775 claim |
| 2026-10-03 | 1 → 2 | FP 2005 Table 4 and Theorem 6.6 bounds reproduced with certified intervals and an independent checker (F01) |
