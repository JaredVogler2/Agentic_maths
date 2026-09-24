# P05 audit A2: induction thresholds and the 3-adic separation

**Audited:** `research/P05_PROOF.md` (label `PROOF_DRAFT`, conditional on the finite hypothesis (H)):
Theorem A (N3 bases 41..81, step a ≥ 82), Theorem B (M3 bases 109..326, step n ≥ 327), the
Main Theorem case split (17..108 direct, ≥ 109 via M3) and Lemma 3.2.
**Mindset:** falsification. Every claim was re-derived and then tested against the data on disk.
**Script:** `tests/p05/audit_thresholds.py` (new file, 160 checks, about 12 s).
**Date:** 2026-09-24.

**Verdict: `MINOR_ISSUES`.** No mathematical error was found in Theorems A and B, the Main Theorem
split or Lemma 3.2. The findings concern the *sharpness remarks* of §6, §7 and §10.3: the base
ranges of (H) are sufficient but not minimal. One expectation in the audit request is false in the
data (§3.3), but the proof never makes that claim.

Status labels are unchanged. The result is still a **candidate theorem** (`PROOF_DRAFT`,
conditional on (H)). Its novelty label is still `APPARENTLY_NOVEL_PENDING_EXPERT_AND_BIBLIOGRAPHIC_REVIEW`.
Nothing here is `SOLVED`.

---

## 0. Independence and scope

* The script was written from the text of `research/P05_PROOF.md` and the certificate files alone.
  It does not import or read `src/p05`, and it reuses none of the proof writer's scratch scripts.
* The script reads the certificate files `results/P05/base/{N3,M3,P}/nNNNN.json`, as follows:
  * parts 1, 2 and 4 use only file names and the `n`/`family` header fields;
  * part 3 uses only the moduli lists;
  * residues are read once, in §4.2, to build and check the three covers that replace the
    removable files.
* The validity of the certificates is **not** re-checked here. It was established by the proof
  writer's three checking paths and by reviewer R3's Rust verifier (all 622 files, including all
  351 (H) files). This audit re-hashes the 351 (H) files instead. The manifest SHA-256 is
  `f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`, identical to §11.2 of the proof.
  So the files on disk are exactly the files that were validated.
* Non-existence results enter only in §4.4, the re-check of the "lower end is forced" remarks. These
  are the CP-SAT results of §10.2, reproduced by R2 with pysat/CaDiCaL and a C enumerator, plus the
  trivial n ≤ 2:
  * no N3 cover for a ∈ {1..33, 35, 40};
  * no M3 cover for n ∈ {1..97, 108}.

---

## 1. Threshold inequalities, per residue class (request item 1)

**Derivation.** Write the length as qk + s with 0 ≤ s < q. Since qk/q = k is an integer,

  ℓ_r(qk + s, q) = ⌊(qk + s − r)/q⌋ + 1 = k + β(s, r),  β(s, r) = ⌊(s − r)/q⌋ + 1 ∈ {0, 1}.

Each inequality below is linear in k. Substitute k = k₀ + j, where k₀ is the least k in the
residue class at which the proof applies the step. Every margin then becomes a polynomial in
j ≥ 0 with non-negative coefficients, which proves it for every length in that class. The script
re-derives each closed form with sympy (floor simplification with an integer symbol), checks β
against integer arithmetic, and certifies each margin's coefficients. It also checks every step by
brute force for all lengths up to 3·10⁵, and checks the lane lengths against point counts
(Lemma 2.2) for n ≤ 3000.

**Theorem A** (Proposition 4.1 with r = 2, r_s = 1; step a ≥ 82; a = 2k + s, k = 41 + j):

| a | ℓ₂ (N3 recursion lane) | ℓ₂ − 41 | a − ℓ₂ − 1 | ℓ₁ (single class (1,2)) | ℓ₁ − 2 |
|---|---|---|---|---|---|
| 2k, k ≥ 41 | k | j | j + 40 | k | j + 39 |
| 2k + 1, k ≥ 41 | k | j | j + 41 | k + 1 | j + 40 |

**Theorem B** (Proposition 4.2 with r_v = 1, r_i = 2, r_s = 3; step n ≥ 327; n = 3k + s, k = 109 + j):

| n | ℓ₁ (M3 lane) | ℓ₁ − 109 | n − ℓ₁ − 1 | ℓ₂ (N3 lane) | ℓ₂ − 41 | ℓ₃ (single class (3,3)) | ℓ₃ − 2 |
|---|---|---|---|---|---|---|---|
| 3k, k ≥ 109 | k | j | 2j + 217 | k | j + 68 | k | j + 107 |
| 3k + 1, k ≥ 109 | k + 1 | j + 1 | 2j + 217 | k | j + 68 | k | j + 107 |
| 3k + 2, k ≥ 109 | k + 1 | j + 1 | 2j + 218 | k + 1 | j + 69 | k | j + 107 |

Every recursive lane therefore lies in [threshold, n − 1], and every single-class lane has at least 2
points. The N3 lane of Theorem B is also shorter than n (margin 2j + 217 or 2j + 218), although
Theorem A needs no upper bound. The hypotheses a ≥ 2 and n ≥ 3 of Propositions 4.1 and 4.2 hold
trivially.

**Main Theorem split.** [17, 108] ∪ [109, ∞) = [17, ∞), with no gap. M3(n) ⊆ P(n) because every
modulus is ≥ 2 and divisible by 3, hence ≥ 3. All 92 P certificates for 17..108 exist.

**Exact first lengths at which the step conditions hold.** For each residue class the script
computes the least valid k. It confirms by brute force on [1, 5000] that the valid set is exactly
the union of these class tails.

| step | first valid length per residue class | valid for every length ≥ |
|---|---|---|
| N3, Theorem A's lanes (r = 2) | a = 2k: 82; a = 2k + 1: 83 | **82** |
| N3, either lane (r ∈ {1, 2}) | 2k: 82; 2k + 1: **81** | **81** |
| M3, Theorem B's lanes | 3k: 327; 3k + 1: **325**; 3k + 2: **326** | **325** |
| M3, any of the 6 lane assignments | same as Theorem B's lanes | **325** |

The proof's step starts (82 and 327) are therefore safe. The M3 step start is not tight: with
Theorem B's own lanes, n = 325 has lanes (109, 108, 108) and n = 326 has lanes (109, 109, 108). Both
already satisfy the step's actual requirements: M3 lane ≥ 109 and < n, N3 lane ≥ 41, single-class
lane ≥ 2. For M3, any lane assignment gains nothing, because ℓ₁ = ⌈n/3⌉ is already the longest lane.

---

## 2. Closure from the (H) files on disk (request item 2)

The seeds are the (H) lengths present on disk. All 351 are present: N3 41..81 (41 files), M3
109..326 (218 files) and P 17..108 (92 files). The closure is computed on lengths only, under three
rules:

* **literal**: exactly the proof's rule. Bases are used only below 82 (N3), below 327 (M3) and below
  109 (P), with the lanes fixed as in Theorems A and B.
* **fixed**: the same lanes, but a step may be used at any length where its lane conditions hold.
* **any**: any lane assignment allowed by Propositions 4.1 and 4.2.

| rule | N3 domain | M3 domain | P domain |
|---|---|---|---|
| literal | [41, 10⁷] | [109, 10⁷] | **[17, 10⁷]** |
| fixed | [41, 10⁷] | [109, 10⁷] | **[17, 10⁷]** |
| any | [41, 10⁷] | [109, 10⁷] | **[17, 10⁷]** |

**Every n ∈ [17, 10⁷] is covered**, and no rule reaches a length below the thresholds. Three code
paths agree on this:

1. a pure-Python reference closure;
2. a vectorised closure, which matches the reference exactly up to 2·10⁵ for all three rules;
3. a depth-first descent of the literal recursion, run on 20 308 lengths up to 10⁷. These are 308
   boundary lengths (2^k ± 2, 3^k ± 2, 327·3^j ± 3, 246·2^j ± 3, 324–329, 978–980, 10⁷ − 1, 10⁷)
   and 20 000 random ones. The descent asserts the step inequalities at every node and ends only in
   (H) files.

Under the literal rule, all 351 (H) files are requested. N3 bases 41..81 are reached through halving
chains, for example 4b → 2b → b. Each M3 and P base is requested by its own length. Seeding with all
622 files on disk instead adds only N3 34 and 36–39, M3 98–107 and P 11. It reaches no new length
beyond the thresholds.

---

## 3. Lemma 3.2 re-derived and checked in the data (request item 3)

### 3.1 Re-derivation (sharp form)

For finite sets D_N, D_M of positive integers, the three groups {3}, 3·D_N and 3·D_M together
contain 1 + |D_N| + |D_M| pairwise distinct integers **if and only if 1 ∉ D_N ∪ D_M and
D_N ∩ D_M = ∅**. The reason is that x ↦ 3x is injective and 3 = 3d exactly when d = 1.

Lemma 3.2's hypotheses imply both conditions:

* D_N ⊆ {d ≥ 2 : 3 ∤ d} and D_M ⊆ 3ℤ give D_N ∩ D_M = ∅;
* d ≥ 2 excludes 1.

The valuation argument in the proof says the same thing: v₃(3d) = 1 and 3d ≥ 6 on 3·D_N, while
v₃(3d) ≥ 2 and 3d ≥ 9 on 3·D_M. This is the disjointness criterion of Remark 4.3. The script checks
the iff exhaustively over all 2¹⁴ pairs of subsets of {1..7}, and checks the valuation facts for
d ≤ 2·10⁵.

### 3.2 Data: moduli of the literal construction (no residues)

The moduli are built recursively from the certificates' moduli lists:

* N3(a) = {2} ∪ 2·N3(⌊a/2⌋);
* M3(n) = {3} ∪ 3·N3(⌊(n+1)/3⌋) ∪ 3·M3(⌈n/3⌉).

| check | range | result |
|---|---|---|
| M3 moduli pairwise distinct | n ∈ [109, 30000] (29 892 lengths) | pass |
| every M3 modulus divisible by 3; no modulus 1 or 2 | same | pass |
| modulus 3 occurs exactly once | same | pass for every n (see §3.3) |
| D_N (N3 lane) distinct, ≥ 2, 3 ∤ d; D_M (M3 lane) distinct, 3 \| d | every n ∈ [327, 30000] | pass |
| 3·D_N has v₃ = 1 and ≥ 6; 3·D_M has v₃ ≥ 2 and ≥ 9; the groups are disjoint | same | pass |
| class count = 1 + \|D_N\| + \|D_M\| | same | pass |
| N3 moduli distinct, ≥ 2, none divisible by 3 | a ∈ [41, 30000] (29 960 lengths) | pass |
| N3 has exactly one modulus 2; §9 closed form {2^i : i ≤ j} ∪ 2^j·D(a_j) | a ∈ [82, 30000] | pass |
| moduli-level family predicate of each (H) file | 351 files | pass |

The largest M3 cover in this range has 166 classes (n = 25272). As an incidental check, a count-only
recursion reproduces every entry of the §9 size table: 61, 122, 184, 255, 495, 1599 and 37722
classes at n = 10³, 10⁴, 10⁵, 10⁶, 10⁹, 10¹⁸ and 10¹⁰⁰.

**Mutation self-test.** A checker that cannot fail proves nothing, so the same scan was run on
deliberately corrupted bases. Each corruption was caught:

* modulus 21 injected into N3/41: real modulus collisions in M3 covers from n = 493 on;
* modulus 1 injected into N3/50: a repeated modulus 2 in N3(100), which is where Lemma 3.1's m ≥ 2
  is needed;
* modulus 4 injected into M3/110: the v₃ test fails at n = 328;
* modulus 3 removed from M3/200: the only effect is at n = 200.

### 3.3 Expectations of the audit request that do not match the data

* **"N3 moduli sets for a ∈ [41, 30000] contain exactly one 2."** This is **false for all 41 base
  lengths 41..81**, because no N3 base certificate uses modulus 2. It holds for every a ≥ 82, where
  the doubling step adds (1, 2) and all lifted moduli are ≥ 4. The proof never claims that a base
  contains modulus 2. Lemmas 3.1 and 3.2 need only m ≥ 2 and 3 ∤ m, so this has no effect.
* **"3 appears exactly once" in M3 covers.** This holds for every n ∈ [109, 30000]. It holds at the
  base lengths only because all 218 M3 base certificates happen to contain modulus 3. The proof
  does not need this at the bases: for n ≥ 327 the class (3, 3) is added and lifted moduli are ≥ 6.

---

## 4. Sharpness remarks and minimal base sets (request item 4)

### 4.1 Minimal subsets of (H)

For each rule and each (H) file, the script recomputes the closure with that file removed:

* either some P(n), n ∈ [17, 3000], is lost, and that n is a **witness of necessity**;
* or the removed length is re-derived, and the file is **removable**.

Necessity in the presence of all the other files implies necessity in every subset. The complement
of the removable files re-derives every (H) length, so Theorems A and B then apply verbatim.
Therefore each minimal subset below is **unique**, and it is the minimum both by inclusion and by
size.

| rule | removable (H) files | unique minimal subset of (H) | size |
|---|---|---|---|
| literal (thresholds 82 and 327 hard-coded) | none | (H) | 351 |
| Theorem A/B lanes, step wherever its lane conditions hold | **M3/325, M3/326** | N3 [41, 81], M3 [109, 324], P [17, 108] | **349** |
| any lane assignment of Propositions 4.1/4.2 | **N3/81, M3/325, M3/326** | N3 [41, 80], M3 [109, 324], P [17, 108] | **348** |

Witnesses of necessity (the smallest n that loses its cover when the file is removed):

* N3/41: n = 491 (fixed lanes, since ⌊492/3⌋ = 164 = 4·41) or n = 492 (any lanes);
* N3/80: n = 479 or 480;
* N3/81, fixed lanes only: n = 485;
* M3/b and P/b: n = b itself.

The largest witness is 648.

### 4.2 Concrete replacements, checked against the definition

The three covers that make the removable files redundant were built with residues from retained
(H) bases and checked literally (exact partition of [n], ≥ 2 hits per class, distinct moduli, family
predicate):

* M3(325) = {(3,3)} ∪ lift₃,₂(N3(108)) ∪ lift₃,₁(M3(109)): 43 classes, valid. Here N3(108) comes
  from N3/54.
* M3(326) = {(3,3)} ∪ lift₃,₂(N3(109)) ∪ lift₃,₁(M3(109)): 43 classes, valid.
* N3(81) = {(2,2)} ∪ lift₂,₁(N3(41)): 16 classes, valid. This uses Proposition 4.1 with r = 1 and
  r_s = 2; lane 2 has 40 ≥ 2 points.

### 4.3 The remarks of §6, §7 and §10.3

* **§6: "81 is the largest length that must be a base".** This is true for Theorem A's lane choice
  (r = 2), because ℓ₂(81, 2) = 40. It is false for Proposition 4.1 as stated, which allows r = 1:
  a = 81 has lanes (41, 40). The N3 base range [41, 80] = [L, 2L − 2] suffices.
* **§7: "326 is the largest length at which a uniform 'every lane ≥ 109' argument can fail, and the
  base range [109, 326] is exactly [K, 3K − 1]".** This is literally true of the uniform criterion,
  but Theorem B's step never requires every lane to be ≥ 109. It needs:
  * the M3 lane ℓ₁ ≥ 109 (and ℓ₁ < n);
  * the N3 lane ≥ 41;
  * the single-class lane ≥ 2.

  With the proof's own lanes, n = 325 and n = 326 are reachable, as shown in §1 and §4.2. So the
  minimal contiguous M3 base range is [109, 324] = [K, 3K − 3]. This holds for any lane assignment
  as well.
* **§10.3: "The M3 base range can be shrunk by using other lane assignments".**
  * M3/325 and M3/326 can be dropped even with the fixed lanes.
  * The alternative set {98..107} ∪ [109, 291] ∪ {324} does suffice with some lane assignment:
    verified to 10⁶, and it matches the text.
  * With Theorem B's fixed lanes, that set would also need M3/322 and M3/323. Their lanes are
    (108, 107, 107) and (108, 108, 107), so the fixed M3 lane has length 108. Without them,
    322, 323 and 964–969 are the first M3 lengths that are not reached.

### 4.4 The "lower end is forced" remarks

The script re-checks the arithmetic with the non-existence inputs of §0. For each threshold, it
lists the lengths that no step can reach when the domain is [L, ∞) (N3) or [K, ∞) (M3, with N3 from
Theorem A). These lengths are forced to be bases. The results:

* every L ≤ 40 has a forced N3 base with no N3 cover, and L = 41 has none;
* every K ≤ 108 has a forced M3 base with no M3 cover, and K = 109 has none;
* both hold for the fixed lanes and for any lane assignment.

| threshold | forced bases, fixed lanes | forced bases, any lanes | forced bases without a cover |
|---|---|---|---|
| N3, L = 34 | [34, 67] | [34, 66] | 35, 40 |
| N3, L = 40 | [40, 79] | [40, 78] | 40 |
| N3, L = 41 | [41, 81] | [41, 80] | none |
| M3, K = 98 | [98, 291] | [98, 291] | 108 |
| M3, K = 108 | [108, 321] | [108, 321] | 108 |
| M3, K = 109 | [109, 324] | [109, 324] | none |

So "41 and 109 are the smallest thresholds for this form of induction" holds, conditional on the
non-existence results. The text speaks of the ranges [L, 2L] and [K, 3K − 1]. The ranges that
matter are [L, 2L − 1] (fixed lanes), [L, 2L − 2] (either lane) and [K, 3K − 3]. The witnesses the
text names (L itself, 40, 17 and 108) all lie inside the smaller ranges, so the conclusions stand.

### 4.5 Secondary: the minimum over all 622 certificate files on disk

This question goes beyond (H). The files outside (H) were validated by the proof writer's 622-file
check and by R3.

The minimum was computed with CP-SAT (OR-Tools 9.15.6755, 2 workers), exactly on the window
[17, 1200]. The window optimum is a lower bound for the infinite problem. It is attained, because
the optimal set's closure contains N3 [51, 101] and M3 [109, 326], after which Theorem B's step
applies unchanged.

| rule | minimum number of files | one optimal set |
|---|---|---|
| Theorem B's fixed lanes | **314** (N3 36, M3 196, P 82) | N3 {34, 36–39, 41–67, 70, 71, 80, 81}; M3 {98–107, 109–291, 322–324}; P {17–97, 108} |
| any lane assignment | **309** (N3 33, M3 194, P 82) | N3 {34, 36–39, 41–66, 70, 80}; M3 {98–107, 109–291, 324}; P {17–97, 108} |

A hand argument gives the same lower bound of 309 for any lane assignment:

* each n ∈ [17, 291] needs its own P or M3 file, because an M3 step needs an M3 lane ≥ 98, which
  forces n ≥ 292: 275 files;
* M3(324) is forced by n = 972, whose lanes are all 324; the lanes of 324 are all 108, and there is
  no M3(108): 1 file;
* N3 lengths [51, ∞) are forced, through n = 3a for a ≥ 114 and then halving;
  * [51, 66] must be files, since their lanes are ≤ 33: 16 files;
  * each c ∈ [34, 50] needs N3(c) or N3(2c) as a file: 17 files.

The total is 275 + 1 + 16 + 17 = 309. The minimum set is not unique; for example, 45 can be swapped
for 90.

(H) could therefore be restated with 348 files, or with 309 files by using certificates already on
disk. This is optional; the current (H) is correct as stated.

---

## 5. Findings

| id | severity | location | finding |
|---|---|---|---|
| A2-1 | minor | §6, "Sharpness of the case split" | "81 is the largest length that must be a base" holds only for the lane choice r = 2. Proposition 4.1 with r = 1 gives N3(81) from N3(41), since the lanes are (41, 40), so N3 bases [41, 80] suffice. Suggested fix: qualify with "for Theorem A's lane choice r = 2". |
| A2-2 | minor | §7, "Sharpness of the case split" | The remark measures the uniform criterion "every lane ≥ 109", which Theorem B's step does not use. With the proof's own lanes the step is valid for every n ≥ 325, and M3/325 and M3/326 are redundant. The minimal contiguous range is [109, 324] = [K, 3K − 3]. Suggested fix: say that [109, 326] is sufficient, not sharp, and give the conditions-only threshold 325. |
| A2-3 | info | §10.3 | Shrinking the M3 range is attributed to "other lane assignments", but 325 and 326 can be dropped with the fixed lanes. The quoted set {98..107} ∪ [109, 291] ∪ {324} is correct "with some lane assignment", but it needs 322 and 323 if the fixed lanes are kept. |
| A2-4 | info | §6 and §7, lower-end remarks | The ranges [L, 2L] and [K, 3K − 1] should be [L, 2L − 1] (or [L, 2L − 2]) and [K, 3K − 3]. The conclusions (41 and 109 are minimal for this form of induction) are unchanged, because every witness lies in the smaller ranges. |
| A2-5 | info | audit request, item 3 | "N3 moduli contain exactly one 2 for a ∈ [41, 30000]" is false for a ∈ [41, 81], because no N3 base uses modulus 2. It holds for a ≥ 82. The proof does not claim it. |
| A2-6 | info | data | All 218 M3 bases contain modulus 3 and no N3 base contains modulus 2. Neither fact is used by the proof (see the mutation test in §3.2). |

No finding affects the truth of Theorem A, Theorem B, the Main Theorem or Lemma 3.2.

---

## 6. Reproduction

```
python3 tests/p05/audit_thresholds.py                      # full: X = 10^7, NMAX = 30000, CP-SAT minimum; about 12 s
python3 tests/p05/audit_thresholds.py --quick              # X = 10^5, NMAX = 3000, no CP-SAT; about 5 s
python3 tests/p05/audit_thresholds.py --json OUT.json      # also write the JSON summary (all 160 checks listed)
python3 -m unittest discover -s tests/p05 -p audit_thresholds.py
```

Environment: Python 3.11.15, numpy 2.4.6, sympy 1.14.0 and OR-Tools 9.15.6755 (optional; used only for
§4.5, with at most 2 workers). The run outputs are in the session scratchpad `a2/` (`full.json`,
`quick.json`); they are not part of the repository. The full run reports 160 checks and 0 failures.
No existing file was modified.
