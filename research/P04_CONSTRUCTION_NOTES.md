# P04 construction line: searching for an H = 3 cover (existence attack)

**Date:** 2026-09-23. **Thread:** existence / construction (separate from the exhaustive sweeps and the proof attempt).
**Labels:** **PROVED** = complete proof written here; **CHECKED** = computation, exact range stated;
**CONJECTURE** = heuristic only. Heuristic searches (tabu, LNS, randomized DFS) are *incomplete*: when they do not
find something, that is **not** a proof of non-existence and is reported as "not found (heuristic)".

## 0. Summary

### No H = 3 cover found

No search produced a cover without 2-hit classes. `save_certs.py` would have routed such a cover to
`results/P04/candidates/` and run both verifiers on it. No H = 3 certificate exists, so nothing was written there.

### Near-miss certificates (CHECKED; both verifiers accept at `--min-hits 2`, both reject at 3)

IRDCS with exactly **two** 2-hit classes exist at:
* the known lengths n = 53, 55, 57;
* **22 new lengths**: 61, 68, 69, 72, 77, 79, 81, 82, 84, 85, 86, 87, 88, 89, 90, 91, 94, 97, 100, 101, 106, 107.

The 32 files are in `results/P04/construct/near_miss/` (§2). Consequences:
* Combined with the exhaustive "≤ 1 two-hit class infeasible for n ≤ 68" scan, **min #2-hit = 2 exactly at
  n = 61 and 68** (new) as well as at 53, 55, 57.
  *[Checker correction, §11.3: min = 2 exactly also at n = 60, 65, 66 and 69. n = 60 and 61 were already
  implied by `P04_PROOF_ATTEMPT.md` §4.1 (positional minimum 2), so only the n = 61 certificate is new, not the
  value. The T ≤ 1 scan is now UNSAT through n = 69.]*
* For 69 ≤ n ≤ 107 in the list, the minimum is 1 or 2. *[Checker: 70 ≤ n ≤ 107; n = 69 is now exactly 2.]*

### Exact counts (CHECKED, §3)

* N≤3(n), the number of IRDCS with ≤ 3 two-hit classes: 0 for n = 31..36, then 2, 14, 12, 0, 6, 4, 10, 14, 30, 22,
  22, 24 for n = 37..48. *[Audit correction: the original said "0 for n ≤ 36". That is false: N≤3 is nonzero at
  n = 24–26 and 30 (first appearance of T = 3 is n = 24, below; `P04_PROOF_ATTEMPT.md` Table 4.1).
  `results/P04/construct/counts_lowdefect.txt` covers only n = 31..48.]*
* N≤2(53) = N≤2(55) = 2, i.e. unique up to reflection.
* Low-defect covers grow about ×1.1 per unit of n, against about ×1.5 for all IRDCS.
  *[Checker: the ×1.1 figure depends on the fit. A least-squares fit of log N≤3 over the nonzero values for
  n = 37..48 gives ×1.18. The endpoints give ×1.25 (37→48) or ×1.06 (38→48). The contrast with ×1.5–1.6 for all
  IRDCS stands, but ×1.1 should not be used to extrapolate.]*
* First appearances of ≤ T defects are at n = 11 (T=4), 24 (T=3), 53 (T=2), so the gaps are 13, then 29.
* The "robust from" thresholds are 20, 41, and ≥ 55 (the T = 2 value is still undetermined: n = 54 is infeasible,
  and 56, 58–60, 62–67 are open).
  *[Checker correction, §11.3: the T = 2 threshold is **≥ 57**. n = 56 is infeasible (endsearch, UNSAT). n = 60,
  65 and 66 have T = 2 covers (certificates in §11.3). Only 58, 59, 62, 63, 64 and 67 remain open in 53..69.]*
  *[Audit correction: n = 58 is not open either. `P04_PROOF_ATTEMPT_2.md` §1.1 has a verified T = 2 cover at
  n = 58, now saved as `near_miss/irdcs_n58_t2_8282f5fff8.json`, so min = 2 at 58. Open in 53..69: 59, 62, 63, 64
  and 67.]*
* A crude continuation with growing gaps (CONJECTURE, weak) puts the first T = 1 cover around 80–110 and the first
  H = 3 cover beyond 120.

### No IRDCS with ≤ 1 two-hit class found (heuristic; §3, §8)

Searched with:
* tabu with extension scoring at every n = 58..120;
* soft tabu at n = 58..100 and 110..200 (step 10);
* 10 exact-repair LNS runs started from T = 2 covers at n = 86..107. Here 5,442 improving repairs were exhaustively
  refuted inside their neighbourhoods.

Best values found stay at 2–4 up to n = 200 (5 once), with **no downward trend**. The effort per n was constant, so
this is weak evidence (CONJECTURE level).

*[Checker, restricted vs full problem: every search in this list excludes moduli 2 and 3. None of the 666 logged
covers uses them. So "not found" refers to IRDCS with all moduli ≥ 4. This loses nothing for the H = 3 question,
because an H = 3 cover of length ≤ 224 has no modulus 2 or 3 and its restriction keeps its moduli. It is a
restriction for the T ≤ 1 IRDCS question as such, and the exhaustive scan does allow moduli 2 and 3.]*

*Calibration:* 20-s tabu runs at n = 53, 55, 57 all stopped at 3, although T = 2 covers exist there (unique up to
reflection at 53 and 55). So the heuristics routinely miss rare low-defect covers.

### Structure of the near-misses (CHECKED on all 32 certificates, §4)

* heft ∈ [0.999, 1.013]. This is explained by the PROVED identity (n−1)(heft−1) = 1 + Σ(σ_i − 1), §6.1.
* A run of 3–15 consecutive moduli, all used (median 7, typically inside [0.2n, 0.3n]).
* A backbone (m ≤ n/5) carrying 0.2n–0.5n points: much more than Theorem B's n/10 − 5.5.
* Mostly 3- and 4-hit classes.
* No 2-hit class has the shape an H = 3 cover's restriction would produce (a = m, or third point exactly n+1).
  * The third points miss by 2..75.
  * 17 of 32 covers contain a 2-hit class with modulus > 0.55n.

### Pencils (§5)

* **PROVED (Lemma 5.1):** classes through a common external point c are disjoint on [1,n] iff their pairwise lcms
  are ≥ c (right side), resp. ≥ n+1−c (left side).
* **CHECKED:** covers made only of 2 pencils do not exist (n = 20, 30, 40, 57). Covers made of 3 pencils exist only
  for 4 of 9,880 configurations at n = 40, and not at n = 20, 30, 50, 57.
* The n = 57 near-miss has 7 classes through 60 = n+3. Pencils are a partial backbone, not a construction.

### Maximal extension (Lemma 1.4) is a free improvement (CHECKED)

* 44 of the 53 covers recorded in sweep A (83%) are exact on a longer interval, by 1–6 points.
* This yielded T = 2 at 72, 79, 86, 88 and 91.
* `tabu.c` scores every visited cover on its maximal extension.

### H = 3 packings with holes (moduli ≥ 5; §7)

The best number of uncovered points found is 4–7 for n = 60..200 and 12–14 at 250–300. This is never better than
2·(best T), so the measure adds nothing beyond §3.

## 1. Tools written (all in `src/p04/construct/`)

| file | what it does |
|---|---|
| `rsearch.c` | Randomized MRV DFS with incremental counters and Luby restarts (`-mode dfs`), and LNS (`-mode lns`: destroy classes by window/band/ends/short/random, exact DFS repair with a node limit). Rows are real classes (≥ Hmin hits; cost 1 if < L hits) and optional hole rows. Target cost T. |
| `tabu.c` | Weighted tabu / breakout local search over packings (add a class, drop conflicts). Soft mode penalises short classes; `-hard` enforces ≤ T short classes. Every full cover is also scored on its **maximal extension** (lines `XCOVER`). Moduli can be excluded (`-x 2,3`). About 1–3 million moves/s. |
| `pencil.c` | Exhaustive search over all k-pencil configurations (k = 2, 3). All classes must pass through one of k external points. Each instance is solved completely. |
| `cpsat_min2hit.py` | CP-SAT: minimise #(classes with < L hits) [+ holes]. Options: `--band lo:hi` forces every modulus in [lo,hi] to be used; also `--fix`, `--hint`, `--exclude`, `--minmod/--maxmod`. |
| `analyse.py`, `pencils.py`, `extend.py`, `postproc.py` | Structure reports: hits, bands, backbone, 2-hit class positions, pencils, maximal extension, runs of consecutive moduli, heft. |
| `save_certs.py` | Extracts covers from logs and re-checks them at the definition level. Keeps covers (and their maximal extensions) with ≤ T two-hit classes, dedupes up to reflection and writes JSON. Runs **both** verifiers (`verifiers/p04_verify.py` and `verifiers/p04_verify`) at H = 2 and H = 3. A cover with 0 two-hit classes would go to `results/P04/candidates/`. |
| `sweep_tabu.sh`, `sweep_tabu2.sh` | Sweep drivers (logs in `results/P04/construct/`). |

Build: `gcc -O3 -march=native -o /tmp/tabu src/p04/construct/tabu.c` (same for `rsearch.c` and `pencil.c`).

## 2. Near-miss certificates: IRDCS with exactly two 2-hit classes (CHECKED)

Every file below is an exact cover of [1,n] by full residue classes with pairwise distinct moduli, each with ≥ 2
hits, and exactly two classes with 2 hits. Each was accepted by **both** `verifiers/p04_verify.py --min-hits 2` and
`verifiers/p04_verify --min-hits 2`, and (as expected) rejected by both at `--min-hits 3`. Files are in
`results/P04/construct/near_miss/`. They are deduplicated up to reflection, and several n have more than one
certificate.

| n | file | the two 2-hit classes (a,m) |
|---|---|---|
| 53 | `irdcs_n53_t2_6c67aa0e22.json` | (20,21), (16,26) |
| 55 | `irdcs_n55_t2_716fcde9dc.json` | (20,27), (10,28) |
| 57 | `irdcs_n57_t2_86ac4cd761.json` | (19,25), (13,29) |
| 61 | `irdcs_n61_t2_84a04b1253.json` | (19,26), (14,32) |
| 68 | `irdcs_n68_t2_a44a729e27.json` | (23,36), (8,39) |
| 68 | `irdcs_n68_t2_efb2b51e05.json` | (23,24), (8,51) |
| 69 | `irdcs_n69_t2_afb65f6c0f.json` | (7,44), (19,48) |
| 72 | `irdcs_n72_t2_dffae331b7.json` | (10,39), (25,40) |
| 77 | `irdcs_n77_t2_a1891bc466.json` | (25,33), (19,38) |
| 79 | `irdcs_n79_t2_8cec55fb2f.json` | (26,29), (24,32) |
| 81 | `irdcs_n81_t2_9c8f235d95.json` | (12,45), (13,67) |
| 82 | `irdcs_n82_t2_1f29961ea2.json` | (13,43), (19,54) |
| 84 | `irdcs_n84_t2_49c15cddf7.json` | (24,33), (16,58) |
| 85 | `irdcs_n85_t2_0ff9d8dc92.json` | (14,43), (20,54) |
| 85 | `irdcs_n85_t2_ae988f82ae.json` | (32,35), (13,64) |
| 86 | `irdcs_n86_t2_443bdd76f7.json` | (30,32), (12,68) |
| 86 | `irdcs_n86_t2_7c386b37b1.json` | (17,36), (31,40) |
| 86 | `irdcs_n86_t2_b36b221cf7.json` | (25,40), (15,43) |
| 87 | `irdcs_n87_t2_db6f64b3a3.json` | (26,32), (2,80) |
| 88 | `irdcs_n88_t2_11f508f704.json` | (26,32), (2,80) |
| 88 | `irdcs_n88_t2_a2593fc400.json` | (27,40), (17,43) |
| 88 | `irdcs_n88_t2_a2de83c6c2.json` | (26,32), (8,68) |
| 89 | `irdcs_n89_t2_45486bf89d.json` | (25,35), (10,73) |
| 90 | `irdcs_n90_t2_0264540670.json` | (26,35), (11,73) |
| 90 | `irdcs_n90_t2_488276360e.json` | (28,34), (26,41) |
| 91 | `irdcs_n91_t2_974bc8c17c.json` | (35,37), (21,42) |
| 94 | `irdcs_n94_t2_450f41ce0c.json` | (17,46), (27,49) |
| 97 | `irdcs_n97_t2_f0798a0f67.json` | (19,46), (29,49) |
| 100 | `irdcs_n100_t2_07e5b2728a.json` | (5,59), (29,62) |
| 101 | `irdcs_n101_t2_64e4f565e7.json` | (26,39), (23,62) |
| 106 | `irdcs_n106_t2_be722b98b5.json` | (31,50), (19,58) |
| 107 | `irdcs_n107_t2_663c66bcce.json` | (38,50), (18,56) |

**n with a certified T = 2 IRDCS:** 53, 55, 57, 61, 68, 69, 72, 77, 79, 81, 82, 84, 85, 86, 87, 88, 89, 90, 91, 94,
97, 100, 101, 106, 107.

*Consequences (CHECKED, combining with the exhaustive scan `results/P04/sweeps/live/min_two_hit_t1_55_100.txt`,
which shows T ≤ 1 infeasible for all n ≤ 68):* the minimum number of 2-hit classes over IRDCS of length n is
**exactly 2** for n ∈ {53, 55, 57, 61, 68}. (For 61 and 68 this is new. 53, 55, 57 were known.)

For the other listed n (69 ≤ n ≤ 107), the minimum is **1 or 2**:
* T = 0 would be an H = 3 cover (Corollary 1.3(a)), and none exists for n ≤ 112, so the minimum is ≥ 1;
* the certificates give ≤ 2.

Deciding between 1 and 2 at n = 69 is exactly what the running exhaustive T ≤ 1 scan does.

*[Checker, §11.3: the scan has since returned UNSAT at n = 69, so the minimum there is exactly 2. There are new
T = 2 certificates at n = 60, 65 and 66, inline in §11.3 and not in `near_miss/`. The 32 files are 29 distinct
congruence systems: 87/88 (`db6f…`/`11f5…`), 89/90 (`4548…`/`0264…`) and 94/97 (`450f…`/`f079…`) are one system
on nested intervals (maximal extension).]*

## 3. Trend of the best number of 2-hit classes found (heuristic upper bounds)

All runs use moduli ≥ 4 (2 and 3 excluded, as the lane lemma allows for any H=3 cover with n ≤ 224). They report
the best #2-hit classes over covers of [1,n], and ("ext") over the maximal extensions of the covers visited.

* **Sweep A** (`results/P04/construct/tabu_trend_x23.txt`): soft tabu, 8 CPU-s per n, one seed.
  * best = 3 for n = 58..82, 84, 85, 88..92, 95..98;
  * 2 at n = 86, 87;
  * 4 at 83, 93, 94, 99, 100;
  * 3 at n = 110;
  * 4 at 120, 130, 140, 150, 160, 170, 180, 200;
  * 5 at 190.
* **Sweep B** (`results/P04/construct/tabu_T1hunt_58_120.log`): soft tabu with target T ≤ 1 and extension scoring,
  5 CPU-s per (n, seed); seeds 1, 2 for n = 58..65 and seed 1 for n = 64..120.
  Best cover / best extension per n:

  58:3/3 59:3/2 60:3/3 61:3/2 62:3/3 63:3/3 64:3/3 65:3/3 66:3/3 67:3/2 68:2/3 69:3/3 70:3/3 71:4/3 72:3/2 73:3/3
  74:3/3 75:4/3 76:3/3 77:3/3 78:3/2 79:4/3 80:3/2 81:4/3 82:2/2 83:3/3 84:3/2 85:3/2 86:2/2 87:3/3 88:3/3 89:2/2
  90:3/3 91:4/2 92:4/3 93:5/4 94:2/2 95:3/3 96:3/3 97:3/3 98:3/3 99:3/3 100:4/3 101:5/4 102:3/3 103:4/3 104:3/2
  105:3/3 106:4/3 107:2/3 108:4/4 109:4/3 110:4/3 111:4/4 112:3/3 113:3/3 114:4/4 115:4/3 116:3/3 117:3/4 118:3/4
  119:4/3 120:4/4

  ("x/y": x = best cover of [1,n], y = best maximal extension, which has length > n; the T=2 extensions are saved at
  their own length.)
* **No cover or extension with ≤ 1 two-hit class was found anywhere** (n = 58..120 in sweep B; n up to 202 in sweep A).
  *[Checker: sweep A ends at n = 200 and records no extensions, so "202" should read "200". Both sweeps use moduli
  ≥ 4 only. The per-n table above was reproduced exactly from the log (§11.5).]*
* **Calibration of the heuristics (CHECKED facts about the tools, not about P04).**
  * Randomized DFS with restarts (`rsearch -mode dfs`, 60 CPU-s) found T=2 at n = 53 in 13.5 s. It failed at n = 55
    and 57, where T=2 covers exist, and at 60 and 61.
  * The soft tabu (20 s) reaches 3 quickly at 53, 55, 57, 80, but found 2 only sometimes (seed-dependent).
    *[Checker: this contradicts §0 ("all stopped at 3"). Re-run with 2 seeds × 15 s at each of 53, 55, 57, the
    best cover of length exactly n was 3, 3, 3, 3, 4, 3, never 2. One run found a T = 2 **extension** of
    length 57 from base 55.]*
  * LNS with exact repair found T=2 at n = 53 in 0.7–21 s.
  * CP-SAT with one worker is much weaker at this size: best 11 at n = 80 in 60 s, 3 at n = 57 in 60 s, 6 at n = 69
    in 30 s even with the known band of consecutive moduli forced.

  So a heuristic "not found" is weak evidence. The T = 2 covers at 53 and 55 are unique up to reflection (exact
  counts below), and 20-s tabu runs missed them.

**Exact counts of low-defect IRDCS (CHECKED).** Computed with `endsearch -H 2 -t T -L 3 -c` (no symmetry
breaking, so a cover and its mirror image are counted separately). Log:
`results/P04/construct/counts_lowdefect.txt`.

N≤3(n) = number of IRDCS of length n with ≤ 3 two-hit classes:

| n | 31–36 | 37 | 38 | 39 | 40 | 41 | 42 | 43 | 44 | 45 | 46 | 47 | 48 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N≤3 | 0 | 2 | 14 | 12 | 0 | 6 | 4 | 10 | 14 | 30 | 22 | 22 | 24 |

* **N≤2(53) = 2 and N≤2(55) = 2.** So the T = 2 covers at 53 and 55 are unique up to reflection.
* From Table 4.1 of the proof attempt (n ≤ 30):
  * the total number of IRDCS grows by about ×1.5 per unit of n (84 → 2164 over n = 22..30);
  * the mean number of 2-hit classes grows by about 0.27 per unit of n (7.6 at n = 30);
  * N≤4 grows only about ×1.2 per unit of n (4 at n = 18–20, 20–26 at n = 29–30).
    *[Checker: Table 4.1 gives N≤4(19) = 0, not 4. A least-squares fit over the nonzero n = 18..30 gives ×1.11.]*
* N≤3 grows only about ×1.1 per unit of n over 37..48. *[Checker: fit-dependent, ×1.06–1.25; least squares
  gives ×1.18 (§11.4).]*

So low-defect covers are an extremely thin, slowly growing tail. At n = 48 only 12 covers (up to reflection) have
≤ 3 two-hit classes.

**Threshold spacing.** Let n_T be the first n with a cover having ≤ T two-hit classes, beyond which such covers
occur for most n.

| T | 4 | 3 | 2 |
|---|---|---|---|
| first n with a cover with ≤ T two-hit classes | 11 | 24 | 53 |
| "robust from" (such covers exist for every n from here on, as far as checked) | 20 | 41 (exact to 48) | ≥ 55, undetermined (54 infeasible; T = 2 certified at 25 of the n in 53..107) *[Checker: ≥ 57, because 54 and 56 are infeasible. T = 2 is certified at 28 n in 53..107, adding 60, 65 and 66. For T = 4 the checker confirmed n = 40 (N≤3(40) = 0 but a T = 4 cover exists). For T = 3 it confirmed 49..52, 54 and 56 (§11.3).]* |

Details:
* The T = 4 row is exact for n ≤ 30 (Table 4.1). It fails at n = 19.
* For T = 3, N≤3 = 0 at n = 27–29, 31–36 and 40.
* The spacing of first appearances is 13, then 29.
* The spacing of "robust" thresholds is 21, then ≥ 14.

The spacing of first appearances grows. That fits the fact that T = 0 is absent up to at least 112, whereas the
first gap (13) repeated would have put it near 90. The evidence is thin: only three data points.

**Assessment (CONJECTURE).** T = 2 covers seem to exist for many n in 53..110: 25 lengths certified with a few
seconds per n, and missed elsewhere by a heuristic that also misses known ones. The failure to find T = 1 anywhere
in 58..120 fits two readings, and the data cannot separate them:
* (i) T = 1 covers are much rarer needles, with a threshold beyond about 70–90;
* (ii) the minimum is ≥ 2 for all n.

If the threshold spacings keep growing (13, 29, …), a crude guess is:
* first T = 1 cover somewhere in 80–110;
* first H = 3 cover (T = 0) well beyond 120, perhaps 130–200.

Such a cover would be a needle among IRDCS, whose low-defect tail grows only by about ×1.1 per unit of n. It would
not be found by the heuristic effort spent here.

## 4. Structure of the near-misses (CHECKED on the certificates of §2)

* **Heft** Σ 1/m ∈ [0.9990, 1.0128] for every certificate. PROVED identity explaining this (§6.1):
  (n−1)(heft−1) = 1 + Σ_i (σ_i − 1), where σ_i = (a_i − 1 + n − e_i)/m_i ∈ [0, 2).
* **Moduli.**
  * Smallest modulus 6–13 (0.06n–0.17n).
  * Largest modulus between 0.46n and 0.92n; above n/2 only for 2-hit classes. *[Checker: the range is
    0.43n–0.92n; at n = 79 the largest modulus is 34. "Above n/2 only for 2-hit classes" is automatic, since a
    ≥ 3-hit class has a + 2m ≤ n.]*
  * There is always a **run of consecutive moduli, all used**: length 3–15, median 7, typically inside [0.2n, 0.3n].
    The early examples n = 53, 55, 57, 69 and the n = 86/88 family have runs of 10–15.
* **Backbone** (classes with m ≤ n/5; Theorem B requires ≥ n/10 − 5.5 of its points in an H=3 cover): 2–6 classes
  carrying 11–57 points, i.e. 0.2n–0.5n. That is far more than Theorem B demands. *[Checker: 2–8 classes
  (7 at n = 97, 8 at n = 101), carrying 0.21n–0.54n points.]*
* **Hit histogram** is dominated by 3- and 4-hit classes, e.g. n = 86: {2:2, 3:13, 4:5, 5:1, 6:3}.
* **The two 2-hit classes.** They are (usually) of two kinds.
  * An **"almost 3-hit" class** with a + 2m − n = 2..6. For example:
    * (26,32) at n = 87, 88;
    * (17,36) at n = 86;
    * (26,39) at n = 101;
    * (26,29) at n = 79;
    * (24,33) at n = 84.
  * A **"long pair"** {a, a+m} with m ≈ 0.6n–0.92n and a + 2m − n = 23..75. For example:
    * (2,80) at n = 87;
    * (13,67) at n = 81.

  Both classes are "crossing" (start ≤ n/3, second point ≥ 2n/3) or start in the middle third.
  *[Checker: this is false as a universal statement. 5 of the 64 two-hit classes start ≤ n/3 and have their
  second point < 2n/3, i.e. they end in the middle third: (5,59) at n = 100 = {5,64}; (26,39) at n = 101 =
  {26,65}; (17,36) at n = 86 = {17,53}; and (26,32) at n = 88 = {26,58}, which occurs in two files.]*
* **Pencils.** Every class (a,m) passes through the external points a − m ≤ 0 and e + m > n. The largest pencil
  (classes sharing an external point) carries 9–36 points. The standout is n = 57: 7 classes (moduli 7, 10, 11, 12,
  13, 17, 19) all contain 60 = n + 3, covering 32 of the 57 points.
* **Relation to H = 3.** Restrict an H=3 cover of length N to [2, N−1] and shift by one, to get a T ≤ 2 cover of
  length L = N − 2.
  * Its 2-hit classes (if any) are exactly of two shapes: a = m (from the class of 1, when it had 3 hits) and
    a + 2m = L + 1 (from the class of N).
  * Its maximal extension contains [0, L+1].
  * **None of the 32 near-misses has a 2-hit class of either shape.**
    * Over all certificates, the 2-hit classes have a + 2m − n between 2 and 75, never 1.
    * No 2-hit class has a = m.
    * The smallest gap per certificate is 2, 2, 3, 3, 3, 3, 5, 6, … (median about 14).
    * In 17 of the 32 certificates one 2-hit class has modulus > 0.55n (a "long pair").

## 5. Pencil structure (restricted exhaustive searches, CHECKED)

**Motivation.** In the n = 57 near-miss, 7 of the 16 classes are x ≡ 60 (mod m). If covers were organised around
few external points, the search space would collapse.

**Definition.** A *pencil* is the set of classes through a common external point c ∉ [1,n].

**Lemma 5.1 (PROVED).** Let m₁ ≠ m₂, let L = lcm(m₁,m₂), and let c ∈ [n+1, n+min(m₁,m₂)]. Then the classes
x ≡ c (mod m₁) and x ≡ c (mod m₂) are disjoint on [1,n] iff L ≥ c. For c ∈ [1−min(m₁,m₂), 0] they are disjoint iff
L ≥ n+1−c.

*Proof.* Their common elements in Z are exactly c + LZ. For c ∈ (n, n+L], the largest common element below c is
c − L ≤ n, and every other one is smaller. So a common element lies in [1,n] iff c − L ≥ 1. The left case is
symmetric (the smallest common element above c is c + L ≥ 1). The hypothesis c ≤ n + min(m₁,m₂) ≤ n + L holds
automatically because c is the right neighbour of both classes. ∎

(Also brute-force checked for all n < 40 and all admissible pairs.)

**Consequence.** A pencil contains at most one modulus < √c, since two such moduli have lcm ≤ m₁m₂ < c. So a pencil
is a set of mostly large, pairwise "lcm-large" moduli. The multiples of those moduli in [c−n, c−1] are disjoint, and
the points left uncovered include all x with c − x prime in ((c−1)/3, c−1]. (Such a class would have ≤ 2 hits.)

**Exhaustive search over k-pencil covers** (`pencil.c`). All classes must pass through one of k external points,
which range over the right points n+1..n+⌊n/2⌋ and the left points 0..1−⌊n/2⌋.

* k = 2, IRDCS (H = 2, any number of 2-hit classes): **no cover at all** for n = 20, 30, 40, 57 (all 190–1540
  configurations each).
* k = 3, IRDCS: covers exist only at n = 40 (4 of 9,880 configurations, costs 8 and 10 two-hit classes). There are
  **none** at n = 20, 30, 50, 57 (1,140–27,720 configurations each, all solved completely).

**Conclusion (CHECKED in that range).** Covers are not unions of a few pencils. Near-misses mix one or two large
pencils (9–36 points) with many classes in their own pencils. A pencil can serve as a seeded backbone at most.

## 6. Two elementary facts (PROVED) and the maximal-extension effect (CHECKED)

### 6.1 Heft identity

**Statement.** For any cover of [1,n] by r full residue classes (a_i, m_i) with last points e_i,

  (n−1)·(Σ_i 1/m_i − 1) = 1 + Σ_i (σ_i − 1),  where σ_i = (a_i − 1 + n − e_i)/m_i ∈ [0, 2).

*Proof.* For each class, n − 1 = (e_i − a_i) + (a_i − 1) + (n − e_i) = (k_i − 1)m_i + (a_i − 1) + (n − e_i), so
k_i = (n−1)/m_i − σ_i + 1. Summing over i and using Σ k_i = n gives n = (n−1)·heft − Σσ_i + r. Rearranging gives
the identity. ∎

(Checked exactly on all certificates in §2.)

**Consequences.**
* heft − 1 = (1 + Σ(σ_i − 1))/(n−1), with each σ_i − 1 ∈ [−1, 1). So heft ≈ 1 exactly when the start offsets
  (a_i − 1)/m_i and end offsets (n − e_i)/m_i average to about ½ each.
* This explains the observed heft ∈ [0.999, 1.013]. It is **not** an obstruction: the LP relaxation (which respects
  it) is feasible.
  *[Checker: "explains" is too strong. The identity is exact, but by itself it only gives
  |heft − 1| ≤ (1 + r)/(n − 1), with r ≤ n/2 (about n/3 in these covers). The narrow observed range is the empirical fact that the σ_i
  average about 1; the identity does not force it.]*

### 6.2 Maximal extension (Lemma 1.4) as a search device

**Observation (CHECKED).**
* In sweep A, 44 of the 53 recorded (improving) covers were exact on a strictly longer interval: 18 by one point,
  14 by two, and 12 by three to six. h(0) = 1 or h(n+1) = 1 is common because heft ≈ 1.
* Extensions produced T = 2 covers at lengths 72, 79, 86, 88 and 91 from base lengths 69, 74, 80, 86/87 and 89.
  *[Checker: recomputed from the 53 covers in `tabu_trend_x23.txt`. The 44/53 count and the 18/14/12 split are
  correct. T = 2 extensions occur at 79 (base 74), 86 (base 80), 88 (bases 86 and 87) and 91 (base 89). The case
  "72 from 69" is not in that log. The n = 69 and 72 certificates (timestamps 21:17) come from runs whose logs
  were not kept. Both certificates are valid.]*
* An H = 3 cover of length N is exactly a cover of length N−2 whose maximal extension contains [0, N−1] and has all
  hits ≥ 3 there.

The tabu search checks this at every full cover it visits (`XCOVER` lines). It never found an extension with ≤ 1
two-hit class.

## 7. H = 3 packings with holes (experiment (c))

**Set-up.** Only classes with ≥ 3 hits are allowed, moduli 2, 3, 4 are excluded, and points may stay uncovered.
The tabu search (`tabu -H 3 -x 2,3,4`, 5 CPU-s per n) minimises the number U of uncovered points.
Log: `results/P04/construct/h3_deficit_tabu.txt`.

**Soundness of the exclusions.**
* Moduli 2 and 3 are unusable in any H = 3 cover with n ≤ 224, by the lane lemma and "no cover ≤ 112".
  *[Checker: for modulus 2 the bound 224 uses the whole range n ≤ 112. Above n = 97 that range rests partly on dlx
  fast mode (`--sym --probe`), which the README marks "pending review". The endsearch-unconditional range
  n ≤ 97 alone justifies the exclusion for n ≤ 194. This matters only for how the heuristics here are read.]*
* Modulus 4 is unusable for n ≤ 260, by the restricted mod-4 lane computation in the ledger.
* At n = 250 and 300 the exclusions are heuristic only.

| n | 60 | 80 | 100 | 113 | 130 | 150 | 200 | 250 | 300 |
|---|---|---|---|---|---|---|---|---|---|
| best U found | 4 | 5 | 6 | 5 | 6 | 5 | 7 | 12 | 14 |

**Reading.** Dropping the two 2-hit classes of a T = 2 IRDCS gives an H = 3 packing with U = 4. So the deficit
measure is at most 2·(min T) and carries no more information than §3. The tabu search did not beat that bound, and
its growth at n ≥ 200 mostly reflects fewer moves per point.

The dyadic trap (moduli 2, 4, 8, … with one repeated modulus) is excluded by the modulus exclusions. No packing with
U ≤ 2 was found at any n.

## 8. What was tried and failed

1. **Randomized DFS with Luby restarts** for T = 2 (60 s each at n = 55, 57, 60, 61): not found. It is much weaker
   than local search here.
2. **CP-SAT (1 worker) minimising #2-hit classes**: best 11 at n = 80 (60 s), 3 at n = 57 (60 s). With the observed
   band of consecutive moduli forced ([15,24] at n = 69): best 6 in 30 s. So forcing the band did not help CP-SAT.
3. **Soft/hard tabu without excluding moduli 2 and 3**: it collapses into the modulus-2 lane basin (S = 3–4, "[1,2]"
   in every cover). With moduli 2 and 3 excluded (justified by the lane lemma for n ≤ 224) it reaches S = 3 in well
   under a second for n ≤ 120.
4. **Pure 2- and 3-pencil covers**: essentially nonexistent (§5).
5. **LNS with exact repair started from T = 2 covers, target T = 1** (`results/P04/construct/lns_T1_from_T2.log`):
   10 runs of 25 CPU-s each, started from the T = 2 certificates at n = 86 (two different ones), 88, 89, 90, 94, 100,
   101, 106 and 107 (moduli 2 and 3 excluded).
   * **No T ≤ 1 cover was found.**
   * In total 17,767 destroy/repair iterations were made (neighbourhoods freeing about 60–80 points).
   * 5,442 strict repairs (target: one 2-hit class fewer) were **exhaustively refuted** within their neighbourhood.
   * 4,471 lateral moves (other T = 2 covers) were accepted, and 7,854 repairs hit the node limit.

   *[Checker, §11.4 (1).*
   * *The log sums are 17,747 iterations and 7,834 node-limit hits (5,442 exhausted and 4,471 lateral are
     correct).*
   * *The `exhausted` counter counts every exhaustive failure, strict or not. So "strict" is right only because of
     a cost double count in `rsearch.c`, which makes every exhaustible repair a search for total cost ≤ 1. Each
     of the 5,442 is therefore a genuine refutation of T ≤ 1 given the kept classes (moduli ≥ 4).*
   * *The 10 start covers are 9 distinct congruence systems: 89 and 90 are one system.]*

   Local improvements of T = 2 covers to T = 1 therefore do not exist in these (large) neighbourhoods. This is
   CHECKED for the specific neighbourhoods explored, and says nothing global.
6. **T = 1 hunt, n = 58..120** (tabu, target 1, extension scoring): nothing with ≤ 1 two-hit class (§3).

## 9. Assessment and recommendations

* **Existence is not settled.** Heuristic evidence is mixed.
  * *Positive:* near-misses with two defects are common from n ≈ 68 onward (25 lengths certified). The structure of
    the best covers (heft ≈ 1, dense modulus band, large backbone) looks "generic" rather than rigid.
  * *Negative (CONJECTURE-level):* no single-defect cover was found anywhere up to 120, and the best value found does
    not improve as n grows to 200.
    * No T = 2 cover found is close to the H = 3 precursor shape: every 2-hit class misses its third point by ≥ 2, and
      in 17 of the 32 covers one 2-hit class has modulus > 0.55n.
    * The exact counts show that low-defect covers form a very thin tail. N≤3(48) = 24, and N≤2 = 2 at 53 and 55.
* **The most informative next computations.**
  1. Let the exhaustive T ≤ 1 scan finish n = 69, 70, … If it becomes SAT at some n ≤ 112, the certificate will be
     far more instructive than anything heuristic.
  2. Run the tabu search much longer, many seeds, at n = 100..130 with target T ≤ 1. With 5 s per n, only 16 of the
     63 base lengths in 58..120 produced a T = 2 cover or extension. Needles one level deeper need orders of
     magnitude more time.
  3. **Extend the exact counts** N≤T(n) (endsearch `-c -t T -L 3`): T = 3 from 49 to about 60, and T = 2 at
     n = 56..66. Done here: T = 3 for n ≤ 48, and T = 2 at 53 and 55. The growth rate of N≤2 is the best available
     exact "trend" statistic for extrapolating the T = 1 and T = 0 thresholds. The cost is about ×1.5 per n
     (152 s at n = 55 for T = 2).

     A targeted search for the H = 3 *precursor shape* gives nothing new. That shape is a T = 2 cover of length N−2
     whose maximal extension contains [0, N−1] and makes every class ≥ 3-hit. Searching for it is equivalent to
     searching for H = 3 covers of length N directly, and the extension check in `tabu.c` already covers it
     heuristically.

## 10. Reproduction

```
S=/tmp/p04c; mkdir -p $S
gcc -O3 -march=native -o $S/tabu src/p04/construct/tabu.c
gcc -O3 -march=native -o $S/rs src/p04/construct/rsearch.c
gcc -O3 -march=native -o $S/pencil src/p04/construct/pencil.c
# trend sweep A and T=1 hunt (logs in results/P04/construct/)
src/p04/construct/sweep_tabu.sh  $S/tabu out.txt 8 "58 59 60"              # sweep A style
src/p04/construct/sweep_tabu2.sh $S/tabu out.log 5 "1" "58 59 60" -T 1      # sweep B style
# save / verify all covers with <= 2 two-hit classes (and their maximal extensions)
python3 src/p04/construct/save_certs.py 2 results/P04/construct/near_miss results/P04/candidates out.log
# structure reports
python3 src/p04/construct/postproc.py out.log
python3 src/p04/construct/analyse.py results/P04/construct/near_miss/*.json
python3 src/p04/construct/pencils.py results/P04/construct/near_miss/*.json
# pencil covers
$S/pencil -n 57 -H 2 -T 99 -k 3
# LNS from a near-miss towards T = 1
$S/rs -n 86 -mode lns -init results/P04/construct/near_miss/irdcs_n86_t2_b36b221cf7.json -T 1 -x 2,3 -time 25
```

All runs used CPU-time limits (`clock()`), so results are reproducible up to the time cut-off for a fixed seed. The
machine was heavily oversubscribed, so wall times were 2–4× the CPU times. Total heavy compute of this thread is about
50 CPU-minutes, at most 2 processes at a time.

## 11. Checker notes (adversarial check of §0–§10, 2026-09-23)

**Scope.**
* Re-verified every certificate.
* Re-ran selected trend points and exact counts.
* Re-audited every logged cover and the LNS accounting in `rsearch.c`.
* Corrected overclaims (marked *[Checker …]* in the text above).

**Tools.**
* Verifiers: `verifiers/p04_verify.py`, the C verifier freshly built (`gcc -O2 -std=c99 -o /tmp/p04_chk/v
  verifiers/p04_verify.c`), and a separate 15-line definition-level check. That check loops over every x ∈ [1,n]
  and every class, and tests distinct moduli ≥ 2, exactly one class per point, and the hits.
* Searches: endsearch (`-DW=2`), CP-SAT with 1 worker (`proof_checks.build` / `mt_min_short`), and the
  construction line's own `tabu.c`, `rsearch.c` and `pencil.c`.
* Scratch files are in `/tmp/p04_chk/`. Heavy compute was about 45 CPU-min, with at most 2 processes.

### 11.1 H = 3 candidates

* `results/P04/candidates/` contains **one** file, `endsearch_H2_n17_6412f2d871b1.json`. It was not written by
  this thread: it is the n = 17 H = 2 test certificate of the frontier driver (commit `cefcd1f`).
  * It is an ordinary IRDCS with 5 two-hit classes.
  * At `--min-hits 2`, all three checks ACCEPT it. At `--min-hits 3`, all three REJECT it.
* **There is no H = 3 certificate anywhere.** The statement "nothing was written there" is true of this thread,
  but the directory is not empty.

### 11.2 Near-miss certificates (CHECKED)

**Verification.** All 32 files in `near_miss/` are ACCEPTED by all three checks at H = 2 and REJECTED by all three
at H = 3. Each file has exactly two 2-hit classes, and the (a,m) pairs agree with the table in §2.

**Structural claims re-checked:**
* heft ∈ [0.99905, 1.01283], and the heft identity holds exactly (rational arithmetic) on all 32 files;
* no 2-hit class has a = m, and a + 2m − n ∈ [2, 75] (never 1);
* 17 of 32 files have a 2-hit class with m > 0.55n;
* the n = 57 pencil: moduli {7, 10, 11, 12, 13, 17, 19} through 60, carrying 32 points;
* the n = 86 (`b36b…`) hit histogram {2:2, 3:13, 4:5, 5:1, 6:3};
* longest runs of consecutive moduli 3–15, median 7.

**Corrections (made inline):** the largest-modulus range, the backbone class count, the "crossing or middle-start"
statement (false for 5 of 64 two-hit classes), and the pairing of files into 29 distinct congruence systems.

### 11.3 The T = 2 landscape for n ≤ 69 (new CHECKED results)

**Certificates.** Each was ACCEPTED by all three checks at H = 2 and REJECTED by all three at H = 3.

* **n = 60, T = 2.** Found by CP-SAT with the positional model (`mt_min_short(60, cap=2)`), in under 1 s.
  ```
  {"n": 60, "classes": [[6, 8], [7, 9], [10, 13], [5, 14], [12, 15], [8, 16], [11, 17], [17, 18], [13, 19],
   [1, 20], [18, 21], [15, 22], [2, 24], [3, 26], [4, 27], [20, 28], [9, 35]]}
  ```
  * 2-hit classes: (20,28) and (9,35).
  * It satisfies all positional H = 3 constraints.
  * This value was already implied by `P04_PROOF_ATTEMPT.md` §4.1: the positional minimum is 2 at n = 60 and 61.
    So "58–60 open" was wrong. For n = 61 the certificate is new, but the value is not.
* **n = 65, T = 2.** Found by `tabu -n 63 -T 0 -x 2,3 -time 15 -seed 11`, as the maximal extension of a length-63
  cover.
  ```
  {"n": 65, "classes": [[7, 9], [11, 11], [6, 13], [14, 14], [8, 15], [15, 16], [3, 17], [12, 18], [2, 19],
   [9, 20], [18, 21], [13, 22], [4, 23], [17, 24], [1, 25], [10, 26], [24, 40], [5, 41]]}
  ```
  2-hit classes: (24,40) and (5,41).
* **n = 66, T = 2.** Found by `tabu -n 59 -T 0 -x 2,3 -time 15 -seed 14`, as a maximal extension.
  ```
  {"n": 66, "classes": [[6, 9], [8, 11], [10, 12], [5, 13], [12, 14], [13, 16], [4, 17], [16, 20], [7, 21],
   [3, 22], [20, 23], [11, 24], [14, 25], [1, 26], [23, 27], [9, 28], [2, 30], [17, 31]]}
  ```
  2-hit classes: (23,27) and (17,31).
  * Both the n = 65 and n = 66 covers violate the positional constraints, one class each. This agrees with the
    CP-SAT result below.
* **n = 54 and n = 56, T = 3.** Found by `tabu -n 54|56 -T 0 -x 2,3 -time 10 -seed 54|56`.
  ```
  {"n": 54, "classes": [[6, 6], [8, 9], [9, 10], [7, 13], [10, 15], [15, 16], [4, 17], [14, 18], [3, 19],
   [13, 21], [1, 22], [5, 23], [2, 25], [11, 26], [16, 27]]}
  {"n": 56, "classes": [[4, 6], [5, 9], [9, 11], [12, 13], [7, 14], [3, 15], [11, 16], [8, 18], [17, 19],
   [19, 20], [15, 22], [1, 23], [6, 24], [2, 27], [13, 32]]}
  ```

**Exhaustive runs** (endsearch, `-H 2 -L 3`):

| n | T | option | status | nodes |
|---|---|---|---|---|
| 56 | 2 | `-S` | **UNSAT** (195 s) | 142,288,375 |
| 56 | 2 | none (no symmetry breaking) | **UNSAT** (232 s) | 174,610,690 |
| 54 | 2 | `-S` | UNSAT, re-run of the proof attempt's claim | 62,194,895 |
| 49, 50, 51, 52 | 3 | `-S` | SAT | |
| 40 | 4 | none | SAT | |

* A CP-SAT cross-check at n = 56, T ≤ 2 (full model, 1 worker, 360 s) ended **UNKNOWN**. It is not counted as
  UNSAT. So the n = 56 result rests on one solver (endsearch), run along two code paths: with and without the
  lazy symmetry cut.
* The T ≤ 1 scan (`results/P04/sweeps/live/min_two_hit_t1_55_100.txt`) is now UNSAT for every n ≤ 69.

**Resulting minimum number of 2-hit classes over all IRDCS of length n** (CHECKED; ≤ 2 infeasible for 17..52
from earlier data):

| n | 37–39 | 40 | 41–52 | 53 | 54 | 55 | 56 | 57 | 58 | 59 | 60 | 61 | 62–64 | 65 | 66 | 67 | 68 | 69 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| min | 3 | 4 | 3 | 2 | 3 | 2 | 3 | 2 | 2 *(audit)* | 2–3 | 2 | 2 | 2–3 | 2 | 2 | 2–3 | 2 | 2 |

* The T = 2 "robust-from" threshold is therefore **≥ 57**, not ≥ 55.
* Open in 53..69: n = 59, 62, 63, 64 and 67. *[Audit correction: the checker listed 58 as open, but
  `P04_PROOF_ATTEMPT_2.md` §1.1 has a verified T = 2 cover at n = 58 (saved as
  `near_miss/irdcs_n58_t2_8282f5fff8.json`), so min = 2 there. The §11.3 certificates at n = 54, 56, 60, 65 and
  66 are now also saved as JSON in `near_miss/`; both verifiers ACCEPT each at H = 2 and REJECT it at H = 3.]*
* At these n, CP-SAT (1 worker, 60 s each) reports the positional model with ≤ 2 two-hit classes INFEASIBLE, and
  also at n = 56. This is a **restricted** model and a single solver, so it says nothing about the full problem.
* 4 further tabu runs of 15 s at each open n (seeds 11–14; heuristic): the best cover of length exactly n had 3
  two-hit classes. The T = 2 extensions they produced landed at 61, 65, 66 and 68.

### 11.4 Overclaims and errors corrected

1. **LNS accounting (§8.5).** The totals are 17,747 iterations and 7,834 node-limit hits; the notes said 17,767
   and 7,854.

   *What `exhausted` counts.* It counts every exhaustive repair failure, strict or not. In `run_lns`, `apply()`
   also adds the kept classes' cost kc to `costused`, and the cap is `curcost − kc − strict`. So a repair may add
   short classes only while kc + rc < curcost − kc − strict, which double-counts kc.

   *Instrumented re-run* (patched copy in `/tmp/p04_chk/rs_instr.c`; n = 86, `b36b…`, same command, 25 s):

   | kc | strict | tried | exhausted |
   |---|---|---|---|
   | 0 | 0 | 469 | 0 |
   | 0 | 1 | 455 | 55 |
   | 1 | 0 | 264 | 258 |
   | 1 | 1 | 275 | 272 |
   | 2 | 0 | 447 | 0 |

   * With kc = 1, a "non-strict" repair is in fact strict, because of the double count.
   * With kc = 2, the kept 2-hit classes make T ≤ 1 impossible, and those repairs never exhaust.

   *Conclusion.*
   * Every exhausted repair is a genuine refutation of T ≤ 1 in its neighbourhood. That neighbourhood is the kept
     classes fixed, moduli ≥ 4, a node limit of 20,000, and exhaustion reached.
   * So the claim stands, but "strict" is correct only by accident.
   * The same bug suppresses lateral moves when kc = 1. It is a defect of the heuristic, not of any claim.
2. **Restricted vs full problem.**
   * Sweeps A and B, the LNS runs and the H = 3 packing runs all exclude moduli 2 and 3 (and 4 in the packing
     runs). All 666 logged covers were checked: none uses modulus 2 or 3.
   * "No IRDCS with ≤ 1 two-hit class found" therefore means IRDCS with moduli ≥ 4.
   * That is complete for the purpose of finding H = 3 covers of length ≤ 224. The bound is 194 if one relies
     only on the endsearch-unconditional range n ≤ 97 (see the note in §7).
   * It is **not** a statement about general T ≤ 1 IRDCS. The exhaustive scan, which allows all moduli, is the
     only statement about those.
3. **UNKNOWN vs UNSAT.** The following ended UNKNOWN and are not counted as UNSAT:
   * endsearch `-t 2 -S` at n = 60 (900 s wall timeout; superseded by the certificate above);
   * endsearch `-t 3 -S` at n = 54 and 56 (120 s timeouts; superseded by the tabu certificates);
   * CP-SAT `cap = 2` at n = 56.

   In the original notes, every UNSAT/"none" statement is backed by a complete run:
   * endsearch count mode;
   * `pencil.c`, whose instances are solved completely;
   * the exhaustive T ≤ 1 scan.

   None was UNKNOWN relabelled as UNSAT.
4. **"min = 2 exactly at n = 61 (new)".** The value at 60 and 61 was already implied by the proof attempt's
   positional table; only the certificates are new. The "open" list 56, 58–60, 62–67 was wrong at 56, 60, 65
   and 66.
5. **Growth rates.** N≤3 grows by ×1.06–1.25 depending on the fit; least squares over n = 37..48 gives ×1.18,
   not ×1.1. N≤4(19) = 0. The qualitative statement "the low-defect tail grows much more slowly than all IRDCS
   (×1.5–1.6)" is supported. The numerical extrapolations in §3/§9 (first T = 1 cover at 80–110, H = 3 beyond
   120) remain weak CONJECTURES.
6. **Smaller corrections.**
   * Sweep A goes to n = 200, not 202.
   * The calibration statements in §0 and §3 contradicted each other. The re-run agrees with §0: no T = 2 cover
     of length exactly 53, 55 or 57 in 2 × 15 s.
   * "Heft identity explains the range" overstates what the identity gives (§6.1).
   * "72 from base 69" is not reproducible from the kept logs (§6.2).
   * Lemma 5.1's "at most one modulus < √c" is for right pencils (c > n). For a left pencil read
     √(n + 1 − c).

### 11.5 Re-runs that reproduced exactly (CHECKED)

**Exact counts:**
* endsearch `-H 2 -t 3 -L 3 -c`: N≤3(37) = 2 and N≤3(40) = 0. The node counts 229,947 and 807,776 are identical
  to `counts_lowdefect.txt`.
* `-t 2 -c`: N≤2(53) = 2, with 49,379,921 nodes (identical). The cover found is the mirror image of
  `irdcs_n53_t2_6c67aa0e22.json`, and that cover is not self-mirror, so "unique up to reflection" holds.
* N≤2(55) was not re-run.

**Tabu trend points:**
* Sweep A at n = 86 (seed 86, 8 s) gives the same S = 2 cover as logged, at t = 0.15.
* Sweep B at n = 68 (seed 1068, target 1, 5 s) gives S = 2 at t = 0.32, as logged.

**Every logged cover** — 613 in sweep B and 53 in sweep A:
* each was re-verified at the definition level;
* each logged S equals the recomputed number of 2-hit classes;
* the per-n table of §3 is reproduced exactly, including "16 of 63 base lengths give T = 2";
* the sweep-A extension statistics (44/53; 18/14/12) are correct.

**LNS log sums:** exhausted 5,442, lateral 4,471, improve 0 — as stated.

**Pencils** (each instance solved completely), each result as stated:

| n | k | instances | result |
|---|---|---|---|
| 20 | 3 | 1,140 | none |
| 40 | 3 | 9,880 | 4 covers, 2-hit counts 10, 8, 8, 8; each verified |
| 57 | 2 | 1,540 | none |

**Lemma 5.1**, brute force: all n ≤ 35, m₁ < m₂ ≤ 2n+1 and all c in both ranges — 1,116,360 cases, 0 violations.
The proof was also re-derived. The heft identity (§6.1) was re-derived as well: correct.

**The modulus-4 exclusion for n ≤ 260** (§7) is backed by restricted UNSAT ledger lines for every
n = 9..260. These were not re-run.

### 11.6 Bottom line after checking

* **No H = 3 cover exists in the repository.** The only file in `candidates/` is an H = 2 test certificate,
  rejected at H = 3 by all three checks.
* Every certificate claimed by this thread is valid. The PROVED statements (Lemma 5.1 and the heft identity) are
  correct.
* The substantive corrections:
  * the T = 2 landscape — 56 is infeasible; 60, 65 and 66 are feasible; the threshold is ≥ 57;
  * the "moduli ≥ 4" qualifier on all heuristic negatives;
  * the LNS bookkeeping.
* None of them changes the overall picture:
  * in 53..69 the minimum is 2 or 3 wherever it is known (table in §11.3), and never below 2;
  * no IRDCS with ≤ 1 two-hit class has been found anywhere.
