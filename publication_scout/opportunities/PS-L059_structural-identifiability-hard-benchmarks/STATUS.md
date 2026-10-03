# PS-L059 status

Track(s): P, O · Ladder level: 1 · Label: `EXPERIMENTAL_SIGNAL` · Status: parked (decision KEEP_SCOUTING) · Role: none ·
Lead class (brief §5.1): blocked by tedium/scale (reconciling tool inputs and outputs)
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (in the source's own wording):** S1 Sec. 3.3.1 says: "in three cases (HIV 1b, JAK-STAT 2 and Arabidopsis
thaliana) there was not a clear majority; in these cases, we did not make any assumptions about correctness".

The question: per-parameter global identifiability, with generic unknown initial conditions, plus the identifiable functions, for
JAK-STAT 2, A. thaliana, NFkB 1, PK 2 and Competition. Each verdict needs two independent methods. Each tool-input variant and
each input convention (time-varying or constant) is a separate question. See deep_dive.md §1.

**Strongest prior art (with inspection level):**
* Demin & Pogudin, arXiv:2602.10878 v4 (full text): settles PK 2 in the Pharm variant.
* S1 (full text).
* S7 = Rey Barreiro & Villaverde, IEEE Access 11:65457 (2023), doi 10.1109/ACCESS.2023.3288998. Abstract only (Semantic
  Scholar, DOAJ, OpenAlex, 2026-10-03); the PDF returns HTTP 418 from here. It covers NFKB1, PK2 and Competition, so it is a
  likely partial collision for F03 and F04. This is the main audit gap.
* Curated Bachmann 2011 SBML in Benchmark-Models-PEtab fcbddf1b (full text): used for the K2 check.

**Attack plan:**
* A1 StructuralIdentifiability.jl 0.5.34 global and identifiable functions.
  * Done for PK 2 and Competition.
  * Out of memory or timed out for NFkB 1, the JAK-STAT 2 reference and the A. thaliana lift (F06).
* A2: our own mod-p local test (all model variants).
* A3: an exact transcription diff (F02).
* A4: explicit exact symmetries.
* Red team: a blind re-implementation of A2, A3 and A4, which agrees, plus a Bachmann SBML check.
* Still to do:
  * A5: SIAN-Julia global, or a runner with at least 32 GB.
  * A6: a symmetry proof or refutation for the constant-input JAK-STAT 2 set {t8, t11, t14, t25, t26}.
  * A7: an input-variant audit of the remaining 23 cases.
* Explored regions and dead approaches: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03, in deep_dive.md §5):**
* K1 (prior art): S7, the Rey Barreiro thesis or a 2024-2026 paper already reports the input discrepancy, or per-parameter
  global verdicts for the JAK-STAT 2 reference and NFkB 1. If so, PARK as a literature identification.
  * Status 2026-10-03: not cleared, because S7 is unread.
* K2 (faithfulness): the SI.jl text turns out to be the faithful Bachmann model.
  * Status 2026-10-03: did NOT fire. The red team checked the Bachmann SBML, and the STRIKE-GOLDD text is the faithful one.
* K3 (scale): after one more block, fewer than 3 of the 25 cases show an input mismatch or a resolved disagreement. If so, KILL.
  * Status 2026-10-03: 2 of 25 so far (JAK-STAT 2, PK 2). Decide by 2026-10-17 or at the next work block, whichever is first.
* K4 (resources): the global runs do not finish in 4 CPU-hours at 2 threads, and SIAN also fails. If so, mark those cases
  INFEASIBLE_WITH_CURRENT_RESOURCES.
  * Status 2026-10-03: SI.jl failed (F06). SIAN has not been tried, so K4 has not fired.

**High-value signal (brief §9.6):** none. F02 is a benchmark erratum of modest value.

**Evidence so far:**
* `verification/verdict_table.md`: 124 parameter verdicts, 0 inconsistencies between methods.
* `verification/nfkb1_jakstat2_symmetries.out` and `verification/competition_symmetry_check.out`.
* `work/A3_transcription_audit/diff_output.txt`.
* `red_team/replication/*.out`: blind replication, 43 diff objects, 9/9 symmetry checks, rank tests at 3 primes.
* `red_team/sources/`: Bachmann SBML.

**Next gate:** read the S7 full text and date the openness check for F02 and F03. That restores level 2, since the
reproductions already exist. After that, a new signal (A5 or A6) would give level 3, and the red-team survival could then
count toward level 4.

**Human-only items:**
* Whether to tell the benchmark authors about F02 (JAK-STAT 2 and PK 2 input mismatches). No one has been contacted.
* Fetching the S7 PDF (gold OA; a few minutes in a normal browser).
* Optionally, a runner with at least 32 GB.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness partly checked: PK 2 collision (F01); the rest OPENNESS_UNCONFIRMED until S7 is read |
| 2026-10-03 | 1 → 2 | baseline reproduced: the SI.jl PK 2 global verdict matches S3 (reproduction/REPRODUCTION.md) |
| 2026-10-03 | 2 → 1 | correction (red-team I5, finalizer): the level-2 baseline was reproduced on the one case that is a prior-art collision, and openness is not confirmed for F02/F03 (S7 unread). Level 1 is kept because F02's openness was searched and dated 2026-10-03 (not exhaustive). |
