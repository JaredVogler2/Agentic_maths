# T2-R04 (IRDCS with every class hit >= 3 times) — take2 audit

Take2 ID: **T2-R04** (= repository P04; MathOverflow Q1 on incongruent restricted disjoint covering systems).
Auditor: take2 audit agent, 2026-09-26. Governing program: `Prompt2` §21. Naming: `take2/README.md`.
Status of this file: IN PROGRESS (written incrementally; sections marked TODO are not yet filled).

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

TODO

## 3. Strongest results with labels

TODO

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

Not re-run (cost or environment): `test_sat_review.py`, `test_cpsat_verifier_review.py`, the endsearch/dlx runs at
n = 96..114 (each 10^8–10^9 nodes, 10–95 min), the SAT DRAT proofs, the mutation suites, `drat-trim` (not installed;
still never run on these proofs), the t <= 1 scan (n = 70, 71 took 1.9 h and 3.1 h). No `cypari2` is needed anywhere
in P04. Total audit compute about 4 CPU-minutes.

**Verdict on reproducibility:** everything cheap that I re-ran reproduces exactly, including logged node counts. The
repository's P04 artefacts are in good order; the only discrepancy is the environmental 2829-vs-2774 check count.

## 5. Issues found

TODO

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

## 7. Publishable partial results and gaps

TODO

## 8. Bottleneck

TODO

## 9. Expected return

TODO

## 10. Recommendation and concrete next steps

TODO
