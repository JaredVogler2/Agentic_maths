# T2-R04 (IRDCS with every class hit >= 3 times) — take2 audit

Take2 ID: **T2-R04** (= repository P04; MathOverflow Q1 on incongruent restricted disjoint covering systems).
Auditor: take2 audit agent, 2026-09-26. Governing program: `Prompt2` §21. Naming: `take2/README.md`.
Status of this file: COMPLETE (2026-09-26). Recommendation: **PARKED** as a research target; publishable pieces go to the T2-R05 publication workflow (§7, §10).

## 1. Frozen problem statement

Frozen from `research/P04_SOURCE_DOSSIER.md` and `results/P04/REPORT.md` §1 (unchanged by this audit).

* A **class** is (a, m) with m >= 2 and 1 <= a <= m; as a set S(a,m) = {x in [1,n] : x ≡ a (mod m)}; its **hits**
  are |S(a,m)|.
* An **H-cover of length n** is a finite set of classes with pairwise distinct moduli such that every x in [1,n] lies in
  exactly one class and every class has >= H hits. An **IRDCS** (incongruent restricted disjoint covering system,
  Myerson–Poon–Simpson) is an H = 2 cover. For an IRDCS, t = number of 2-hit classes.
* **T2-R04 question (MathOverflow 462981, answer by G. Myerson, "Q1"; originally Myerson–Poon–Simpson 2009 Open
  Problem (4) = IWOCA 2007 Open Problem (6)):** does an H = 3 cover exist for some n? Equivalently (restriction
  lemma), does some IRDCS have t = 0?
* Definition caveat (already noted in REPORT §1): the dossier literally allows m_1 >= 1; with m = 1 the problem is
  trivial, so m >= 2 is intended and used by every verifier and solver.
* Acceptance: an explicit certificate (n; list of (a_i, m_i)) accepted by two independent verifiers. Also valuable:
  certified non-existence for a new range of n, or structural theorems (Prompt2 tiers B–E).

## 2. What exists (file map)

All paths relative to the repository root; none were modified by this audit.

| area | files | what they hold (audit reading) |
|---|---|---|
| task + status | `prompts/P04_EXACT_CONGRUENCE_COVER_3_HITS.md`; `research/P04_SOURCE_DOSSIER.md` (frozen statement, 2026-09-25 update box); `research/P04_AGENT_HANDOFF.md`; `research/P04_SOLVED_NEIGHBOR_Q3.md`; `research/P04_CONGRUENCE_COVER_3_HITS/README.md` (short pointer, "checked 2026-09-23") | problem, offline openness evidence, Q3 neighbour (n = 344) |
| prior art | `research/PRIOR_ART_AUDIT_2026-09-25.md` (F5 openness, F7 Emanuel n <= 105) | web audit of MPS 2007/2009, Emanuel 2011/2012, MathOverflow |
| proofs | `research/P04_PROOF_ATTEMPT.md` (Lemmas 1.1–1.6, Theorem A, Theorem B, Cor. B2/B3); `research/P04_PROOF_REFEREE.md` (referee of it); `research/P04_PROOF_ATTEMPT_2.md` (Theorem B6, Cor. B6.4, Theorem C, LP reach, t <= 2 enumeration, inline referee notes R1–R11) | the Tier-E content |
| construction | `research/P04_CONSTRUCTION_NOTES.md` (tabu/LNS/pencils, heft identity, pencil lemma, checker notes §11) | existence attack, near-misses |
| code reviews | `research/P04_ENDSEARCH_REVIEW.md`, `P04_DLX_REVIEW.md`, `P04_SAT_REVIEW.md`, `P04_CPSAT_VERIFIER_REVIEW.md` | four adversarial reviews, mutants killed, no soundness bug |
| solvers | `src/p04/endsearch.c` (MRV bitset backtracker, 255 lines), `dlx.c` (DLX + `inc` engine, 943), `cpsat_solver.py` (903), `sat_solver.py` (own CNF + forward DRAT checker, 1433), `candidates.py`, `run_frontier.py` (split driver); READMEs `README.md`, `DLX_README.md`, `SAT_README.md` | five exhaustive code bases (+ `tests/p04/bruteforce_count.py`) |
| proof code | `src/p04/proof_checks.py`, `proof2_checks.py` (B6 certificate `B6_W`/`B6_U`, `verifyB6`, `smallB6`, `referee`), `referee_checks.py` (first referee, independent), `theory_checks.py` (checks for the **missing** `research/P04_THEORY.md`) | exact rational / scaled-integer checks |
| construction code | `src/p04/construct/` (`tabu.c`, `rsearch.c`, `pencil.c`, `cpsat_min2hit.py`, analysis scripts, `save_certs.py`) | heuristics; logs in `results/P04/construct/` |
| verifiers | `verifiers/p04_verify.py` (80 lines, definition-level), `verifiers/p04_verify.c` (799 lines, own strict JSON parser) | certificate acceptance |
| tests | `tests/p04/test_*.py` (8 suites), `bruteforce_count.py`, `tests/p04/data/` (malformed-JSON corpus) | see §4 |
| results | `results/P04/REPORT.md` (main report, fact-check and audit logs), `README.md` (artifact index), `COVERAGE.md` (generated), `ledger.jsonl` (1,345 lines, 1.3 MB), `summarize_ledger.py`, `construct/near_miss/` (39 certificates), `sweeps/` (logs/snapshots), `exploratory/` (unreviewed probes), `candidates/` (one H = 2 **test** file only); `data/p04/bruteforce_counts.json` | finite ranges, near-miss data |
| repo-level | `RESEARCH_STATUS.md` (P04 row: "work complete, background runs stopped; open") | portfolio status |

## 3. Strongest results with labels

Labels are this audit's assessment (Prompt2 §12–§13). "Refereed" in the repository means refereed by other AI agents;
nothing has had human review or formalisation.

| # | result (as it stands after this audit) | verification | novelty (2026-09-26) | tier |
|---|---|---|---|---|
| S1 | **Theorem B6**: every H = 3 cover of [1,n] has a class of modulus <= n/6, hence >= 6 hits; Cor. B6.4: classes with m <= n/6 carry >= A(n) − B(n) > 0 points (n >= 54), >= (2223/160000)n − 38113/4000 for n >= 686. Vacuous for n <= 114 (no cover exists there). | `PROOF_DRAFT`, computer-assisted with an **exact** certificate (1167-vertex arrangement, exact A − B for n <= 900, analytic tail, per-n Farkas certificates n <= 53, brute force n = 11); agent referee R1–R4; re-run by this audit (§4 R2–R4); tail constants re-derived by hand | `NO_PRIOR_ART_FOUND` (MPS 2007/2009, Emanuel 2011/2012, MathOverflow, OEIS, arXiv, Semantic Scholar); `NOVELTY_REQUIRES_EXPERT_REVIEW` (LP-duality weight certificates are a standard technique) | E (small B) |
| S2 | **Theorem C**: every IRDCS satisfies 2t + P >= A(n) − B(n) (t = # 2-hit classes, P = # points in classes with m <= n/6); for n >= 192, all moduli > n/6 forces t >= 2; t >= 0.00694n − 4.77 when all moduli > n/6 | `PROOF_DRAFT`, same certificate; three-way split re-derived by this audit; tested by the referee on all 262,646 IRDCS with n <= 36 | `NO_PRIOR_ART_FOUND`; `NOVELTY_REQUIRES_EXPERT_REVIEW` | E |
| S3 | **Theorem B**: some modulus <= n/5 (>= 5 hits); no fractional cover with all moduli > n/5 for n >= 10; Cor. B2 (>= n/10 − 11/2 points in classes with m <= n/5), B3 (IRDCS form) | `PROOF_DRAFT`, fully human-readable (piecewise-linear weight w, bound Ū); **re-derived line by line by this audit** (Lemma B1 cases k = 3, 4, 5; ∫w = 3/5; ∫Ū = 1/2; tail n/10 − 11/2); exact finite check n <= 400 re-run | `NO_PRIOR_ART_FOUND`; superseded in strength by B6 but the only fully hand-checkable certificate | E |
| S4 | **Finite non-existence**: no H = 3 cover for n <= 108 (two code bases: endsearch + dlx; for 85..95 plain dlx and endsearch visit the identical MRV tree, for 96..108 dlx runs its pruned fast mode) and n <= 114 (dlx fast mode only) | `VERIFIED_FINITE_RESULT` for n <= 108 (repository-internal; no checkable certificate above n = 84); n = 109..114 single code base | **n <= 105 is `KNOWN_RESULT`** (Emanuel 2011 Ch. 4, confirmed verbatim by this audit). New: 106..108 (+3 lengths), 109..114 (+6, one code base). The multi-solver re-verification with DRAT/DRUP proofs for n <= 84 is `KNOWN_RESULT` re-verified | C (marginal) |
| S5 | **Near-miss certificates**: 36 IRDCS with exactly two 2-hit classes at 29 lengths 53..107, 3 with exactly three (n = 54, 55, 56) | `VERIFIED_FINITE_RESULT` (both verifiers; re-run by this audit, §4 R1, R13) | `NO_PRIOR_ART_FOUND` (not in Emanuel's thesis, OEIS or MathOverflow) | D (data) |
| S6 | **No IRDCS with t <= 1 for n <= 71** (so t_min(n) >= 2 there); exact t_min(n) for many n <= 69 (t_min = 2 first at n = 53) | n <= 16 brute force; 17..71 rests on endsearch cap mode (cap logic validated against dlx for n = 20..36); a second code base confirms t_min only for n <= 41 (fact-checker's C enumerator; referee's dlx re-enumeration for n <= 36); `VERIFIED_FINITE_RESULT`, **single code base for 42 <= n <= 71** | `NO_PRIOR_ART_FOUND` | C/E (data) |
| S7 | **Theorem A**: no H = 3 cover with every class of exactly 3 points | `PROOF_DRAFT`, re-derived by this audit (10-line proof) | **`KNOWN_RESULT_NEW_PROOF`**: implied by Emanuel 2011 Ch. 4 (t < ⌊n/3⌋ for minhits-3 IRDCS, via band counting + his exhaustive search). Not noticed by the 2026-09-25 audit | — |
| S8 | Structural lemmas: positions (3a <= n, 3e >= 2n+3), ℤ-disjointness when lcm <= n, restriction (Q1 ⇔ IRDCS with t = 0), maximal extension (Mirsky–Newman), lanes (moduli 2 or 3 force divisibility; minimal cover has q >= 4), reflection; heft identity; pencil lemma | `PROOF_DRAFT` (elementary; lanes/positions re-derived by this audit) | mostly `LIKELY_KNOWN` / folklore (positions ~ Emanuel's primary positions; lanes ~ MPS doubling and Emanuel's doubling remark) | E (supporting) |
| S9 | LP reach: the LP with classes of <= 5 hits is infeasible for every n (proved); with <= 6 hits it is feasible at the tested n; continuum threshold in [8/51, 4/25) | first part `PROOF_DRAFT`; rest `EXPERIMENTAL_OBSERVATION` (float LP, relaxation-specific) | — | E (negative, method limit) |
| S10 | IRDCS counts for n <= 36 and the histograms of t | `VERIFIED_FINITE_RESULT` | **counts `KNOWN_RESULT`** (OEIS A123298 to n = 40; Emanuel App. A.1 to n = 45; exact agreement, see §6.2); t-histograms `NO_PRIOR_ART_FOUND` | — |

**Bottom line of §3:** the strongest items are S1–S3 (a clean, exactly certified LP-duality obstruction: any H = 3 cover
needs a small-modulus "backbone") and the near-miss/t_min data S5–S6. None resolves Q1, none is close to resolving it,
and the method provably (for this relaxation) stops near n/6.4.

## 4. Reproducibility check

All runs 2026-09-26 on the take2 container (4 shared CPUs), single-threaded, from the repository root, with outputs in
the session scratchpad (`.../scratchpad/t2r04/`). Nothing in the repository was modified.

| # | what was run | outcome |
|---|---|---|
| R1 | `gcc -O2 -std=c99 verifiers/p04_verify.c`; then both verifiers (`p04_verify.py`, C binary) at `--min-hits 2` and `--min-hits 3` on all 39 files in `results/P04/construct/near_miss/` | **39/39 ACCEPT at H = 2 by both, 39/39 REJECT at H = 3 by both.** Matches REPORT §3(c). |
| R2 | `python3 src/p04/proof2_checks.py verifyB6 900` (8 s) | 1167 vertices, max(F − U) = 0; ∫w = 14189/40000, ∫U = 54533/160000, δ = 2223/160000; tail constant 38113/4000 valid n >= 686; A <= B exactly at n ∈ {10,11,16,17,22,23,28,29,35,41,47,53}; max n with A − B <= 2 is 191. **Reproduces Lemma B6.1–B6.3 exactly.** |
| R3 | `python3 src/p04/proof2_checks.py referee 2000 400` (9 s) | refined arrangement 1132 lines / 4577 vertices, max(F − U) = 0; discrete class bound on 1,485,920 classes (7 <= n <= 400), max 0; tail inequality never violated to n = 2000; fresh exact Farkas certificates for every exceptional n except 11; n = 11 exhaustive: no H = 3 cover with moduli > n/6. **Reproduces.** |
| R4 | `python3 src/p04/proof2_checks.py smallB6` (0.25 s) | exact per-n Farkas certificates for 6 <= n <= 53 missing only at n = 11; brute force at 11: no cover. I read `farkas_n`: it re-computes u_m = max(0, max_a Σ w_x) exactly after rationalising the LP weights, so the certificate check does not trust the float LP. **Reproduces.** |
| R5 | `python3 src/p04/referee_checks.py all` (6.8 s) | Theorem B: no class-bound violation n <= 400, A − B <= 0 only at n = 9; Lemma B1: 30 vertices, min(Ū − F) = 0, ∫w = 3/5, ∫Ū = 1/2, tail estimate holds 10 <= n <= 3000; Theorem A: no all-3-hit cover n <= 150; no H = 3 cover n <= 30; IRDCS counts n = 10..22 match Table 4.1; six quoted certificates valid. **RESULT: PASS.** |

In addition, I re-derived by hand (not by code) the proofs of Lemma 1.1 (positions), Lemma 1.5 (lanes), Theorem A,
Lemma B1 (all three cases k = 3, 4, 5, including ∫w = 3/5, ∫Ū = 1/2 and the tail n/10 − 11/2), Lemma B6.2 (all
three constants) and the three-way split in Theorem C. I found no gap. See §3 for what this does and does not cover.

**Test suites and solver re-runs** (pytest is not installed; every suite has a plain-python entry point):

| # | what was run | outcome |
|---|---|---|
| R6 | `python3 tests/p04/test_verifiers.py --quick` (9.6 s) | ALL PASSED: 44 enumerated covers, 300 fuzzed files (261 malformed), 70 (H, n) count pairs agree with CP-SAT enumeration, 572 randomized certificates through both verifiers. |
| R7 | `python3 tests/p04/test_endsearch.py --quick` (27 s) | **2774 checks, 0 failures, 1 warning.** The warning is "src/p04/dlx not built; skipping the DLX cross-check": the suite expects a prebuilt binary inside `src/p04/`, which this audit may not create. REPORT §3(a) quotes "2,829 checks, 0 failures, 0 warnings"; the 55-check difference is this skipped cross-check (environmental, not a failure). endsearch source sha256 prefix `ca694f654cf1` = the `ca694f65…` quoted in REPORT. |
| R8 | `python3 tests/p04/test_dlx.py --quick` (9 s) | ALL PASSED (builds its own dlx copy in a temp dir). |
| R9 | `python3 tests/p04/test_sat.py` (20 s) | Ran 23 tests, OK. |
| R10 | `python3 tests/p04/test_cpsat.py` (43 s) | Ran 20 tests, OK. |
| R11 | `python3 tests/p04/test_dlx_review.py --quick` (18 s) | ALL PASSED; one sub-check "skipped: endsearch file absent" (environmental). |
| R12 | `gcc -O3 -march=native -DW=2 src/p04/endsearch.c`; `es -H 3 -c 80 80`, `es -H 3 -c 84 84` | UNSAT, **nodes 995,860 and 2,962,956 — identical to the ledger lines** (backfilled from the 2026-09-23 count sweep), 2.9 s and 9.2 s. |
| R13 | own 20-line Python recount over `near_miss/*.json` (exact cover, distinct moduli, hits, t, P = points in classes with m <= n/6) | 39 files valid; t = 2 in 36 files at 29 distinct n (53 … 107, list identical to REPORT §3(c)), t = 3 in 3 files; file-name t matches in all 39; only n = 53 has P = 0 (all moduli > n/6), consistent with the referee's R9.3 correction; minimum moduli 6–13. |

**New external check by this audit (addresses part of issue I3):**

| # | what was run | outcome |
|---|---|---|
| R14 | own from-the-definition CNF encoder, saved as `take2/T2-R04_irdcs-three-hits/enc_h3.py` (sha256 prefix `b30404d1cc26f68e`; one variable per class (a, m) with m >= 2, 1 <= a <= m and >= H hits; per point at-least-one + pairwise at-most-one; per modulus pairwise at-most-one; shares no code with the repository). Sanity: H = 2 gives SAT at n = 11 and 17, UNSAT at 12..16 (matches OEIS A123298). Then system `cadical -q --binary=false` writing a text DRAT proof, and **`drat-trim` compiled from upstream source** (`https://raw.githubusercontent.com/marijnheule/drat-trim/master/drat-trim.c`, "Last edit: April 21, 2024", fetched 2026-09-26) | H = 3: **UNSAT with `s VERIFIED` by drat-trim at n = 40, 60, 70, 80** (n = 80: 532 vars, 44,386 clauses, CaDiCaL 31 s, 217 MB proof, drat-trim 45.6 s, 0 RAT lemmas). This is the first external-checker confirmation of any P04 UNSAT claim; all four n lie inside the prior-art range (n <= 105). Proof files deleted after checking. |

Plain CaDiCaL cost grows roughly ×15 from n = 70 to n = 80; the repository needed cube-and-conquer from n = 81. Extrapolating
the proof size (217 MB at n = 80, growth of this order) makes DRAT certificates for the new range n = 106..108 very
large (tens to hundreds of GB) unless symmetry breaking or a better encoding is added; this is an estimate, not a
measurement.

Not re-run (cost or environment): `test_sat_review.py`, `test_cpsat_verifier_review.py`, the endsearch/dlx runs at
n = 96..114 (each 10^8–10^9 nodes, 10–95 min), the SAT DRAT proofs, the mutation suites, `drat-trim` (not installed;
still never run on these proofs), the t <= 1 scan (n = 70, 71 took 1.9 h and 3.1 h). No `cypari2` is needed anywhere
in P04. Total audit compute about 8 CPU-minutes, single-threaded; no background processes left running.

**Verdict on reproducibility:** everything cheap that I re-ran reproduces exactly, including logged node counts. The
repository's P04 artefacts are in good order; the only discrepancy is the environmental 2829-vs-2774 check count.

## 5. Issues found

Severity: HIGH = would be wrong in a paper; MEDIUM = prior-art/labelling error or missing evidence that a referee would
catch; LOW = staleness, presentation. No mathematical error was found in any statement labelled PROVED.

| id | severity | where | issue | fix (for whoever owns the files; this audit edits nothing outside take2) |
|---|---|---|---|---|
| I1 | MEDIUM (prior art) | `results/P04/REPORT.md` §2 ("Not found in any source read: Theorems A, B, B6 and C"), §8 caveat 1; `research/PRIOR_ART_AUDIT_2026-09-25.md` F7 and §3 | **Theorem A is a corollary of Emanuel 2011, Ch. 4.** Emanuel shows by band counting that a minhits-3 IRDCS of order t = ⌊n/3⌋ needs n < 82, and with his exhaustive search to 105 concludes t < ⌊n/3⌋ (then t <= ⌊(31n+111)/100⌋). An all-3-point cover has t = n/3. | Relabel Theorem A `KNOWN_RESULT_NEW_PROOF` ("implied by [Ema11, Ch. 4]; short computer-free proof"). B, B6, C are unaffected (band counting cannot give B, see §6.2). |
| I2 | MEDIUM (overclaim) | `research/P04_PROOF_ATTEMPT_2.md` Summary: "Complete enumeration of all IRDCS for n ≤ 36 (**new totals for n = 31..36**)" | The totals 5554, 9244, 25384, 62092, 68176, 85762 are in **OEIS A123298** (data to n = 40, J. Simpson 2007) and in Emanuel 2011 (§2 table for n <= 32 from MPS; Appendix A.1 for 33..45). No repository document cites A123298. | Drop "new"; cite A123298 and [Ema11, App. A.1]; present the exact agreement as an external validation of the enumerators (useful in a paper). The t-histograms may still be new. |
| I3 | MEDIUM (evidence) | REPORT abstract/§3(a): "at least two independent code bases agree for every n <= 108" | For 85 <= n <= 108 the two code bases are endsearch and dlx. For 85..95 plain dlx and endsearch visit the identical MRV tree (REPORT caveat 3: independent code, shared algorithm); for 96..108 dlx runs in fast mode with reflection and probe pruning. The only part of the finite range that is new (106..114) has **no checkable certificate** (node counts only), and the SAT/DRAT proofs (n <= 84) were checked only by the repository's own checker; `drat-trim` was never run. | State "two independent implementations of the same MRV search" for 85..108. Before publishing any range beyond 105, produce a checkable artefact (e.g. DRAT for 106..108 with an external checker, or at least an independent third implementation). |
| I4 | MEDIUM (unrefereed claim in ledger) | 252 `RESTRICTED` ledger lines; `src/p04/theory_checks.py mod4`; REPORT §3(a) "Auxiliary finite results" | "No H = 3 cover containing a modulus-4 class for n = 9..260" depends on "Theorem 4.3" of **`research/P04_THEORY.md`, which is missing** from the repository. Correctly flagged in REPORT, still unresolved. | Never cite it. Either recover and referee the note or mark the 252 lines as void in a take2 note. |
| I5 | LOW (reproducibility doc) | REPORT §3(a) ("2,829 checks, 0 failures, 0 warnings") and §7 | In a clean checkout `test_endsearch.py --quick` gives **2774 checks, 1 warning** because the DLX cross-check needs a prebuilt `src/p04/dlx` binary; the REPORT's reproduction section does not say to build it there. | Add the build step (`gcc -O3 -o src/p04/dlx src/p04/dlx.c`) to REPORT §7, or make the test build into a temp dir. |
| I6 | LOW (scope) | REPORT §3(b) Theorem B6 row | The REPORT does not say that B6 and C have content only for n >= 115 (resp. n >= 192), since no H = 3 cover exists for n <= 114. PROOF_ATTEMPT_2 says it. | Add one sentence. |
| I7 | LOW (staleness) | REPORT title line "Status (2026-09-23, about 23:15 UTC)"; `research/P04_CONGRUENCE_COVER_3_HITS/README.md` ("checked 2026-09-23"); dossier label `OPEN_CONFIRMED_FROM_CURRENT_MATHOVERFLOW_AS_OF_2026-09-23` | Body text was updated to 2026-09-25, the headers were not. | Openness re-checked 2026-09-26 by this audit (§6.1): unchanged. |
| I8 | LOW (hazard) | `results/P04/candidates/endsearch_H2_n17_6412f2d871b1.json` | The folder meant for H = 3 candidates holds an H = 2 test certificate (explained in `results/P04/README.md`). An automated "any file in candidates/ = solved" check would misfire. | Move to a `test_artifacts/` folder. |
| I9 | LOW (weak inference) | REPORT §8 caveat 8, CONSTRUCTION_NOTES | "A first cover, if one exists, near n ≈ 130–250" is extrapolated from three t_min data points and heuristic searches restricted to moduli >= 4. It is labelled CONJECTURE, correctly, but it should not appear in a paper. | Keep out of any manuscript. |
| I10 | LOW (logical weakness, not an error) | REPORT §3(c) | The t <= 1 scan (no IRDCS with t <= 1 for n <= 71) implies non-existence of H = 3 covers only for n <= 72 (restriction lemma), far below the direct range. Its interest is as IRDCS-landscape data ("every IRDCS of length <= 71 has at least two 2-hit classes"), not as evidence about Q1. | Present it that way. |

**Checked and found consistent** (no issue): the coverage table vs `COVERAGE.md`; the 39 near-miss files vs the
REPORT list (§4 R13); theorem constants vs code output (§4 R2–R5); the referee corrections recorded in REPORT
(k > c − 1 in Lemma 1.1; B6.4 constant rounded down; n = 55 removed from the "all moduli > n/6" sharpness remark) are
present in the source notes; the Python verifier is a correct definition-level check (read in full); endsearch source
hash equals the one behind the n = 99..108 confirmations.

## 6. Current literature / open status (dated, with URLs)

All accessed 2026-09-26 by this audit.

### 6.1 MathOverflow (primary source for openness)

* Stack Exchange API, `https://api.stackexchange.com/2.3/answers/499017?site=mathoverflow&filter=withbody`
  (answer 499017 by G. Myerson to https://mathoverflow.net/questions/462981/open-problems-which-might-benefit-from-computational-experiments ;
  WebFetch is blocked for mathoverflow.net, curl through the proxy works). Answer created 2025-08-11,
  **last edit 2026-08-17T06:04:36Z, last activity 2026-08-17T06:04:36Z** (unchanged since the 2026-09-25 audit).
* The "First question" (every congruence satisfied by at least three of 1..n) is stated with **no update, answer or
  partial result**. The two updates concern Q3 (9 Aug 2026: n = 344, all moduli divisible by 4, found by OpenAI Codex
  after a prompt by Josiah Wilson) and the heft question (16 Aug 2026: covers of length 47 and 123).
* The 16 Aug 2026 update says Emanuel's 2011 thesis "computed every cover of length up to 50 (there are over 406
  million of length 47 alone!)". This matters for the repository's enumeration claims (§5, issue I2).
* **Status: `OPEN_CONFIRMED_AS_OF_2026-09-26`** (on the MathOverflow evidence; see §6.3 for the search for newer work).

### 6.2 Emanuel 2011 thesis — re-read from the primary source by this audit

P. R. Emanuel, *Covering systems*, PhD thesis, Macquarie University, 2011, figshare DOI 10.25949/19441907, file
`https://ndownloader.figshare.com/files/34541747` (`02whole.pdf`, 229 pp., sha256 `0d1f003a…a980c8`, identical to the
file hashed by `research/PRIOR_ART_AUDIT_2026-09-25.md`). Text extracted with `mutool draw -F txt`.

* **Ch. 4, p. 50 (verbatim):** "An exhaustive search has thus far shown that there are no IRDCS with minhits ≥ 3 for
  lengths up to and including 105." **F7 confirmed.** One program, no certificates, no node counts.
* **Ch. 4, pp. 54–56: order bound.** Counting minimum hits over the modulus bands (n/(k+1), n/k] with the t largest
  moduli gives #hits >= (67/60)n − 191/20, so a minhits-3 IRDCS of order t = ⌊n/3⌋ needs n < 82; with the exhaustive
  search this gives **t < ⌊n/3⌋**, then t <= ⌊(31n + 111)/100⌋. Also: "a modulus at least as small as
  ⌊(n−1)/2⌋ − t + 1 must be used", and minhits-3 covers can be doubled (so no linear lower bound on t).
  **Consequence for this audit: the repository's Theorem A (no H = 3 cover with all classes of exactly 3 points,
  i.e. t = n/3) is implied by Emanuel's t < ⌊n/3⌋.** The repository's proof of A is shorter and computer-free, so A is
  at best `KNOWN_RESULT_NEW_PROOF`. The prior-art audit of 2026-09-25 said A "does not appear"; literally true, but it
  missed that A is a corollary.
* **Theorems B, B6, C are not implied by the thesis.** Pure band counting (the thesis method) cannot give B: with
  all moduli in (n/5, n/2) the maximal hit total is about 3·n/6 + 4·n/12 + 5·n/20 = 13n/12 > n, so counting alone does
  not exclude "all moduli > n/5". B/B6 need the position-dependent weight w(x/n). Not found in the thesis (also not by
  the 2026-09-25 audit). The thesis's pigeonhole bound "some modulus <= ⌊(n−1)/2⌋ − t + 1" is weaker unless t ≈ n/3.
* **IRDCS counts.** §2 (table "first appearing in [23]" = MPS) lists the number of IRDCS for lengths 11..32,
  including **31: 5554, 32: 9244**; **Appendix A.1** lists lengths 33..45: **33: 25,384; 34: 62,092; 35: 68,176;
  36: 85,762**; 37: 304,892; … 45: 75,748,582. These equal the repository's counts exactly (PROOF_ATTEMPT_2 §1.2).
  So the repository's "new totals for n = 31..36" are **prior art** (issue I2). The exact agreement is, however, a
  valuable independent cross-check of the repository's enumerators (five code bases vs Emanuel's program).
* **Number of 2-hit classes.** The thesis does not tabulate the number of congruences hit exactly twice (t in the
  repository's notation) except in special near-2t length arguments (§2, pp. ~20–25). The repository's t_min(n)
  table, the t <= 1 non-existence scan (n <= 71) and the 36 t = 2 near-miss certificates were **not found** in the
  thesis text (greps for twice/two hits/exactly two). `NO_PRIOR_ART_FOUND` in this source only.

### 6.3 Searches for newer work (all 2026-09-26)

| source | query / URL | result |
|---|---|---|
| OEIS | `https://oeis.org/A123298` (via `https://oeis.org/search?q=A123298&fmt=json`) | "Number of incongruent restricted disjoint covering systems (IRDCS) of length n", J. Simpson 2007, data n = 1..40; **equals the repository's counts for every n <= 36** (§6.2, issue I2). No OEIS entry for the t_min sequence (`search?q=5,4,5,4,4,4,4,3,3,3,4,4,4,3,…`: no hits) nor for "covering system" + Emanuel. |
| arXiv | `https://arxiv.org/search/?query="restricted disjoint covering"` | 0 results. |
| arXiv | `https://arxiv.org/search/?query="disjoint covering system"` | 2 results: Y. Hashimoto, *Finiteness of disjoint covering systems with precisely one repeated modulus*, arXiv:2603.26043 (26 Mar 2026; covers of ℤ, minimum modulus >= 3, one repeated modulus; **not about intervals, not relevant to Q1**), and arXiv:1511.04293 (2015). |
| Semantic Scholar | citations of DOI 10.1016/j.disc.2009.02.002 (MPS 2009) and 10.1515/integers-2012-0038 (Emanuel 2012) | 1 (Emanuel 2012) and 0, unchanged since 2026-09-25. |
| GitHub | `https://github.com/Aperturesurvivor/irdcs-divisible-by-4` (via WebFetch) | the Q3 (n = 344) repository; does not mention Q1 or Q2. GitHub search API is not available in this session (repository-scoped), so other repositories could not be searched. |
| web search | "incongruent restricted disjoint covering" 2026; IRDCS three hits Myerson solved 2026; Myerson–Poon–Simpson "at least k times"; Logsdon / Shengjie Zhou heft 2026 | only MPS 2009, Emanuel's thesis and 2012 paper, OEIS A123298, covering-system papers on ℤ (e.g. arXiv:2208.09720, 1703.02133, 2506.11359, 2607.19029, 2501.15170); **nothing on Q1**. |

Limits: no Google Scholar, no MathSciNet/zbMATH, no GitHub code search. A paper or preprint that uses none of the
terms searched above could be missed.

### 6.4 Open status and novelty verdict

* **Q1 (T2-R04): `OPEN_CONFIRMED_AS_OF_2026-09-26`.** No 2025–2026 source solves it, supersedes the repository's
  partial results, or anticipates Theorems B, B6, C, the near-miss certificates or the t_min data.
* **Anticipated:** the finite range n <= 105 (Emanuel 2011, Ch. 4), Theorem A (a corollary of Emanuel's t < ⌊n/3⌋),
  the IRDCS counts n <= 36 (OEIS A123298; Emanuel App. A.1).
* **Not found anywhere searched:** Theorems B, B6, C and Corollaries B2/B3/B6.4; the non-existence for n = 106..114;
  the 36 t = 2 near-misses; "no IRDCS with t <= 1 for n <= 71"; t_min(n). Label `NO_PRIOR_ART_FOUND` →
  `NOVELTY_REQUIRES_EXPERT_REVIEW`. Novelty is not inferred from these negative searches; the natural expert to ask
  is G. Myerson (Macquarie), who supervised Emanuel's thesis.

## 7. Publishable partial results and gaps

Publication ledger rows (Prompt2 §14 format: result | novelty | verification | significance | paper potential | missing).

| result | novelty | verification | significance | paper potential | missing work |
|---|---|---|---|---|---|
| **Theorems B, B6, C** (+ Cor. B2, B3, B6.4; "LP with <= 5-hit classes infeasible") — tier E | `NO_PRIOR_ART_FOUND`, needs expert review | B: human-checkable, re-derived by this audit; B6/C: exact computer-assisted certificate, two independent exact checkers (author + referee) re-run here | modest: they show that an H = 3 cover needs a small-modulus backbone and that IRDCS with all moduli > n/6 have linearly many 2-hit classes; they do not approach Q1, and this LP relaxation stops near n/6.4 | **not standalone.** Good as one section of a joint IRDCS paper (below) | a paper-grade write-up of the B6 certificate (tables of W_i, U_j as exact rationals; the arrangement argument; code + hashes as supplementary material); a human check of B and of the B6 reduction; a sentence comparing with Emanuel's band counting (§6.2) |
| **Finite non-existence n = 106..108** (two implementations of one MRV algorithm), **109..114** (one) — tier C | beyond Emanuel's n <= 105: `NO_PRIOR_ART_FOUND` | node counts only; no checkable certificate above n = 84; DRAT spot checks by an external checker only at n <= 80 (§4 R14) | marginal (+3 lengths, +9 with one code base) | a sentence and table row inside the joint paper, crediting Emanuel for n <= 105 | either a checkable certificate for 106..108 or an honest "two implementations of the same search" statement; 109..114 must be flagged single-code-base |
| **Independent multi-solver confirmation of n <= 105** (five code bases, DRAT/DRUP n <= 84; external drat-trim at n = 40, 60, 70, 80) | `KNOWN_RESULT` re-verified | strong | low (confirms an uncertified thesis computation) | one paragraph | none beyond the above |
| **Near-miss certificates** (36 IRDCS with t = 2 at 29 lengths 53..107; t = 3 at 54, 55, 56) — tier D (data) | `NO_PRIOR_ART_FOUND` | both verifiers, re-run here | the closest known approaches to Q1; useful data for anyone attacking it | table + certificate archive in the joint paper | archive with DOI (e.g. alongside T2-R05's certificates) |
| **No IRDCS with t <= 1 for n <= 71; t_min(n) table** — tier C/E (data) | `NO_PRIOR_ART_FOUND` (Emanuel tabulates orders, not 2-hit counts) | single code base for 17 <= n <= 71 (cap logic validated against dlx n = 20..36) | low–modest | a table in the joint paper | a second code base (e.g. an own SAT/CP-SAT cardinality model) at least for spot values; the scan stopped at n = 72 |
| **Theorem A** | `KNOWN_RESULT_NEW_PROOF` (corollary of Emanuel's t < ⌊n/3⌋) | re-derived here | negligible | a remark with the 10-line proof | relabel (issue I1) |
| **IRDCS counts n <= 36** | `KNOWN_RESULT` (OEIS A123298, Emanuel App. A.1) | exact agreement | none as a result; useful as validation | cite as validation | drop "new totals" (issue I2) |
| structural lemmas (positions, restriction ⇔ t = 0, lanes ⇒ minimal cover has q >= 4, maximal extension, heft identity, pencil lemma) | mostly `LIKELY_KNOWN`/folklore | re-derived (positions, lanes) | supporting | preliminaries section | attribution (MPS doubling; Emanuel's primary positions and doubling remark) |

**Answer to the audit question — are Theorems A, B, B6, C publishable, e.g. together with T2-R05 as one IRDCS
paper?**

* **Theorem A: no** (as a new result). It follows from Emanuel 2011, Ch. 4. It can appear as a remark with its short
  proof.
* **Theorems B, B6, C: not as a standalone paper**, but **yes as a supporting section of a joint paper with T2-R05**
  (working title: "On two questions of Myerson on incongruent restricted disjoint covering systems"). Part I would be
  T2-R05's Main Theorem (Q2: every n >= 17 has an IRDCS with minimum modulus >= 3; currently `PROOF_DRAFT`, recommended
  `READY_FOR_EXPERT_REVIEW` by T2-R05's own audit and referee). Part II would give the Q1 material: preliminaries
  (restriction ⇔ t = 0, lanes, positions), Theorem B with full proof, Theorems B6 and C with the exact certificate as
  supplementary material, the LP-reach remark, the finite range (Emanuel to 105, independent confirmation, extension to
  108), the near-miss table and t_min data, and open problems. The two parts share definitions, the IRDCS literature and
  the certificate/verifier infrastructure, and Myerson is the natural expert reviewer for both.
* **Condition:** Part II must not delay Part I. If the B6 write-up or its review lags, T2-R05 should go alone and the
  Q1 material can follow as a short note (e.g. *Integers* or *J. Integer Sequences*).
* **Venue fit** (unverified guess): *Integers*, *Discrete Mathematics* (MPS 2009 appeared there), *Electronic J.
  Combinatorics*. Needs the T2-R05 authorship and AI-disclosure decision, which is human-gated.

## 8. Bottleneck

1. **Conceptual (main).** Every obstruction found is either linear, and then capped near n/6.4 for this LP relaxation
   (and never reaching "t >= 1"), or integral and finite. There is no idea for an integral argument in the band
   (n/6.4, n/2), and none for a construction that controls the 2-hit classes: tabu, LNS, pencils, lanes and maximal
   extension all plateau at t = 2 (heuristic, moduli >= 4 only).
2. **Computational.** Exhaustive cost grows about ×1.3–1.5 per unit n (n = 114: 2.4·10^9 dlx nodes, 1.6 h). Reaching
   n ≈ 130 would take CPU-weeks and n ≈ 150 tens of CPU-years, by extrapolation (estimate). A cover, if one exists, could be far
   larger; the data say nothing either way.
3. **Certification.** The only new part of the finite range (106..114) has no checkable certificate; DRAT proofs grow
   fast (217 MB at n = 80 for plain CaDiCaL, §4 R14).
4. **Publication.** The publishable Q1 material is thin on its own; its value is as Part II of the T2-R05 paper, which
   is itself gated on human expert review.

## 9. Expected return

Qualitative, Prompt2 §2 (no fake numbers):

* **Pr(resolving Q1 in the next cycles): low.** No promising line is open. Brute force reaches only a few more n per
  CPU-day; the heuristics plateau at t = 2; the LP method has hit its (relaxation-specific) limit.
* **Mathematical value if resolved: high** (a 2007/2009 open problem of Myerson–Poon–Simpson, still listed on
  MathOverflow). But the expected value is dominated by the low probability.
* **Value of the existing partial results: low–modest**, and mostly realisable at low cost as Part II of the T2-R05
  paper (the code, certificates and referee reports already exist).
* **Prior-art risk:** now well mapped for the finite range, A and the counts (all anticipated); low for B6/C and the
  near-miss data, but only expert review can confirm.
* **Verification strength:** high for what exists (exact certificates, five solvers, four code reviews, external DRAT
  spot checks), except for the single-code-base ranges.
* **Overall:** **LOW** for further research on T2-R04; **LOW–MEDIUM** for publication extraction, conditional on the
  T2-R05 paper going ahead.

## 10. Recommendation and concrete next steps

**Recommendation: PARKED** as a research target (no further search compute), with its publishable pieces handed to the
T2-R05 publication workflow (`ACTIVE_PUBLICATION_WORKFLOW` there). Reconsider T2-R04 only if a new structural idea
appears, for example: a lane/lifting scheme (as in the Q3 n = 344 construction) whose lane partitions provably have
>= 3 hits, an integral cut family in the band (n/6.4, n/2), or a t-optimised certificate that lowers the 192 of
Theorem C.

Concrete next steps, in order:

1. **(cheap, agent)** Draft "Part II: the three-hits question" for the T2-R05 manuscript inside `take2/` (copying, not
   moving, repository material): definitions and lemmas with attributions; Theorem B with the full proof; Theorems B6
   and C with the certificate tables as exact rationals and a pointer to `proof2_checks.py verifyB6 900` /
   `referee 2000 400`; the LP-reach remark (labelled numerical); the finite range, crediting Emanuel for n <= 105; the
   near-miss and t_min tables; open problems.
2. **(cheap, agent)** Apply the labelling fixes in take2's copy: Theorem A → `KNOWN_RESULT_NEW_PROOF` (I1); cite
   OEIS A123298 and Emanuel App. A.1 for counts and drop "new totals" (I2); "two implementations of one MRV search"
   for 85..108 (I3); B6/C vacuous below n = 115 / 192 (I6); never cite the mod-4 lines (I4).
3. **(cheap, agent, about 1 CPU-hour; untested idea)** Test whether the weight/LP method also **improves Emanuel's
   order bound** t <= ⌊(31n + 111)/100⌋ for minhits-3 IRDCS (maximise Σ y in the fractional-cover LP; if the maximum
   stays below c·n with c < 0.31 uniformly, extract a certificate). That would improve a bound in the literature
   directly and would strengthen Part II. Label until done: `CONJECTURE`-grade idea.
4. **(medium, optional)** For the new range 106..108: either a third independent implementation (e.g. the take2 SAT
   encoder `enc_h3.py` with reflection symmetry breaking and cube-and-conquer, checked by drat-trim) or a plain
   statement of what was done. Do not extend beyond 114 by brute force.
5. **(cheap)** Archive the 39 near-miss certificates, the B6 certificate and a sha256 manifest together with
   T2-R05's certificate archive (DOI).
6. **(human-gated)** Include the Q1 material in the expert contact planned for T2-R05 (G. Myerson): ask whether B6/C,
   the near-miss data and t_min are known or of interest.
7. **(repository owners, not take2)** Issues I1–I10 of §5 for `results/P04/REPORT.md`, `research/P04_PROOF_ATTEMPT_2.md`,
   `research/PRIOR_ART_AUDIT_2026-09-25.md` and `results/P04/candidates/`.
