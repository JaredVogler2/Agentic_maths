# P04 construction line: searching for an H = 3 cover (existence attack)

**Date:** 2026-09-23. **Thread:** existence / construction (separate from the exhaustive sweeps and the proof attempt).
**Labels:** **PROVED** = complete proof written here; **CHECKED** = computation, exact range stated;
**CONJECTURE** = heuristic only. Heuristic searches (tabu, LNS, randomized DFS) are *incomplete*: when they do not
find something, that is **not** a proof of non-existence and is reported as "not found (heuristic)".

## 0. Summary

* **No H = 3 cover was found.** Nothing was written to `results/P04/candidates/` because no search produced a
  cover without 2-hit classes (the saving pipeline routes any such cover there and runs both verifiers on it).
* **New near-miss certificates (CHECKED, both verifiers accept at H = 2).** IRDCS with exactly two 2-hit classes at
  n = 53, 55, 57 (known), and new at **n = 68, 69, 72, 79, 86, 87, 88, 91** and more (full list in §2, files in
  `results/P04/construct/near_miss/`). Combined with the exhaustive "≤ 1 two-hit class is infeasible for n ≤ 68"
  scan, **the minimum number of 2-hit classes is exactly 2 at n = 68** (and at 53, 55, 57).
* **No IRDCS with ≤ 1 two-hit class was found** at any n in 58..120 (heuristic; see §3). The best value reached by
  every heuristic at every n in 58..200 is 2, 3 or 4 (and 5 at n = 190). There is no sign of the
  "number of 2-hit classes" going down with n. The heuristic effort per n was constant, and the problem gets harder
  with n, so this is weak evidence only.
* **Structure of near-misses (CHECKED on all certificates found).**
  * heft Σ1/m ∈ [0.999, 1.012];
  * a *run of 9–15 consecutive moduli, all used*, located around [0.22n, 0.38n];
  * a backbone of 2–6 classes with m ≤ n/5 carrying 11–49 points;
  * the two 2-hit classes have large moduli (≈ 0.4n–0.5n or even ≈ 0.9n), and their missing third point would lie
    3–46 beyond n;
  * large *pencils* (many classes through one external point) occur (e.g. 7 classes through 60 = n+3 at n = 57).
* **Maximal extension is a free improvement (CHECKED).** About half of the covers found at length n are exact on a
  longer interval (Lemma 1.4). This produced T = 2 covers at 72, 79, 86, 88 and 91. The tabu search now scores every
  cover on its maximal extension.
* **Pure pencil covers essentially do not exist (CHECKED).** No IRDCS at all consists of two pencils (n ≤ 57). Among
  3-pencil configurations only 4 instances at n = 40 have one. So pencils can be a backbone but not the whole cover.
* **H = 3 packings (only ≥3-hit classes, moduli ≥ 5, holes allowed):** the best number of uncovered points found is
  about 4–6 for n = 60..300 (§4).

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
* **Calibration of the heuristics (CHECKED facts about the tools, not about P04).**
  * Randomized DFS with restarts (`rsearch -mode dfs`, 60 CPU-s) found T=2 at n = 53 in 13.5 s. It failed at n = 55
    and 57, where T=2 covers exist, and at 60 and 61.
  * The soft tabu (20 s) reaches 3 quickly at 53, 55, 57, 80, but found 2 only sometimes (seed-dependent).
  * LNS with exact repair found T=2 at n = 53 in 0.7–21 s.
  * CP-SAT with one worker is much weaker at this size: best 11 at n = 80 in 60 s, 3 at n = 57 in 60 s, 6 at n = 69
    in 30 s even with the known band of consecutive moduli forced.

  So a heuristic "not found" is weak evidence: T=2 covers at lengths where they exist are missed about half the time
  with 5–8 s per n.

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
* N≤3 grows only about ×1.1 per unit of n over 37..48.

So low-defect covers are an extremely thin, slowly growing tail. At n = 48 only 12 covers (up to reflection) have
≤ 3 two-hit classes.

**Threshold spacing.** Let n_T be the first n with a cover having ≤ T two-hit classes, beyond which such covers
occur for most n.

| T | 4 | 3 | 2 |
|---|---|---|---|
| n_T (first; robust from) | 11 (18–20) | 37 (41) | 53 (≈ 68) |

The spacing is about 16–19 per defect level. A linear continuation gives n_1 ≈ 70–75 and n_0 ≈ 88–95. The second is
already **ruled out** (no H = 3 cover for n ≤ 112).

**Assessment (CONJECTURE).** T = 2 covers appear to exist for most n in 53..110 (found at 25 values with a few
seconds each). The failure to find T = 1 anywhere in 58..120 is consistent with two readings. (i) T = 1 covers are
much rarer needles, perhaps with a threshold beyond 120. (ii) The minimum is ≥ 2 for all n. The data cannot separate
them. The sequence of first-appearance thresholds 4 → 3 → 2 (n ≈ 11–18, 24–37, 53) would, extrapolated linearly,
put T = 1 near 70–90 and T = 0 near 90–110. The latter is already excluded (no H=3 cover for n ≤ 112). So the
thresholds grow **faster than linearly**, or T ≤ 1 has an obstruction.

## 4. Structure of the near-misses (CHECKED on the certificates of §2)

* **Heft** Σ 1/m ∈ [0.9990, 1.0128] for every certificate. PROVED identity explaining this (§6.1):
  (n−1)(heft−1) = 1 + Σ_i (σ_i − 1), where σ_i = (a_i − 1 + n − e_i)/m_i ∈ [0, 2).
* **Moduli.**
  * Smallest modulus 6–13 (0.06n–0.17n).
  * Largest modulus between 0.46n and 0.92n; above n/2 only for 2-hit classes.
  * There is always a **run of consecutive moduli, all used**: length 3–15, median 7, typically inside [0.2n, 0.3n].
    The early examples n = 53, 55, 57, 69 and the n = 86/88 family have runs of 10–15.
* **Backbone** (classes with m ≤ n/5; Theorem B requires ≥ n/10 − 5.5 of its points in an H=3 cover): 2–6 classes
  carrying 11–57 points, i.e. 0.2n–0.5n. That is far more than Theorem B demands.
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
* **Pencils.** Every class (a,m) passes through the external points a − m ≤ 0 and e + m > n. The largest pencil
  (classes sharing an external point) carries 9–36 points. The standout is n = 57: 7 classes (moduli 7, 10, 11, 12,
  13, 17, 19) all contain 60 = n + 3, covering 32 of the 57 points.
* **Relation to H = 3.** Restricting an H=3 cover of length N to [2, N−1] gives a T ≤ 2 cover of length N − 2. Its
  2-hit classes have a − m = 0 (from the class of 1) and a + 2m = N − 1 (from the class of N), and its maximal
  extension contains [0, N − 1]. None of the near-misses has this shape. Their "long pair" class is 23–75 points away
  from a third hit.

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

### 6.2 Maximal extension (Lemma 1.4) as a search device

**Observation (CHECKED).**
* In sweep A, 14 of the 27 best covers were exact on a strictly longer interval, lengthening them by 1 to 5 points.
* Extensions produced T = 2 covers at lengths 72, 79, 86, 88 and 91 from base lengths 69, 74, 80, 86/87 and 89.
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

   Local improvements of T = 2 covers to T = 1 therefore do not exist in these (large) neighbourhoods. This is
   CHECKED for the specific neighbourhoods explored, and says nothing global.
6. **T = 1 hunt, n = 58..120** (tabu, target 1, extension scoring): nothing with ≤ 1 two-hit class (§3).

## 9. Assessment and recommendations

* **Existence is not settled.** Heuristic evidence is mixed.
  * *Positive:* near-misses with two defects are common from n ≈ 68 onward (25 lengths certified). The structure of
    the best covers (heft ≈ 1, dense modulus band, large backbone) looks "generic" rather than rigid.
  * *Negative (CONJECTURE-level):* no single-defect cover was found anywhere up to 120, and the best value found does
    not improve as n grows to 200. Every T = 2 cover found has one "long pair" class, which is structurally far from an
    H = 3 cover (its third point is 23–75 beyond n).
* **The most informative next computations.**
  1. Let the exhaustive T ≤ 1 scan finish n = 69, 70, … If it becomes SAT at some n ≤ 112, the certificate will be
     far more instructive than anything heuristic.
  2. Run the tabu search much longer, many seeds, at n = 100..130 with target T ≤ 1. The detection rate for T = 2 at
     5 s per n was about 1/3, so needles one level deeper need orders of magnitude more time.
  3. **Exact counts** N_T(n) of IRDCS with ≤ T two-hit classes (endsearch `-c -t T -L 3`), for T = 3 at
     n ≈ 37..60 and T = 2 at n ≈ 53..66. Their growth rates would give a quantitative extrapolation of the thresholds
     for T = 1 and T = 0. That is the best available "trend" statistic, and it is exact rather than heuristic.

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
45 CPU-minutes.
