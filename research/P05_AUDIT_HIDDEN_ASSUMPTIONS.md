# P05 audit A5: hidden assumptions (falsification mindset)

**Audited:** `research/P05_PROOF.md` (SHA-256 `64cd04aa0ad294ac4f78690f4307f781a4d2d63446ff4a7b4f8c8d40e085d344`, the
same text as audits A1 and A2). It is a `PROOF_DRAFT` of the **candidate theorem** P05 (MathOverflow Q2), conditional on
the finite hypothesis (H): every n ≥ 17 has an IRDCS of length n with minimum modulus ≥ 3, and every n ≥ 109 has one
with all moduli divisible by 3.
**Mindset:** falsification. The audit looks for readings, degenerate cases and inputs under which the statement or the
construction could fail.
**Script:** `tests/p05/audit_hidden.py` (new file). It runs 44 checks in full mode (about 97 s on one core) and 43 in
`--quick` mode (about 18 s, also run by `python3 -m unittest discover -s tests/p05 -p audit_hidden.py`).
**Scratch:** `/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a5/`. It holds the first
enumeration sketches (`enum_small.py`, `enum_weak.py`) and the JSON summaries of the final runs (`full.json`,
`quick.json`, `full.log`).
**Date:** 2026-09-24.

**Verdict: `MINOR_ISSUES`.** No counterexample to the Main Theorem was found, and no mathematical error in the proof.
All 44 checks pass. There are two textual findings:

* **H1 (`minor`).** For n ≤ 0 the empty set is a cover under the §1 definition. This makes two finite side statements
  false as literally written (§8, Corollary 8.1). The fix is to add "n ≥ 1".
* **H2 (`info`).** The proof never explains the word "incongruent". It means distinct moduli, and this is proved below.
  The only stronger reading, pairwise disjointness in ℤ, is ruled out by the length-11 example.

Three further `info` observations follow (H3–H5).

Status labels are unchanged. The result is still a **candidate theorem** (`PROOF_DRAFT`, conditional on (H)). Its
prior-art label is still `APPARENTLY_NOVEL_PENDING_EXPERT_AND_BIBLIOGRAPHIC_REVIEW`. Nothing here is `SOLVED`.

---

## 0. Summary of findings

| id | severity | where | finding | affects the Main Theorem? |
|---|---|---|---|---|
| H1 | minor | §1, §8 (after Cor. 8.1), Cor. 8.1 | For n ≤ 0, [n] = ∅, so the empty class set satisfies (C1)–(C3) vacuously and P(n) ≠ ∅. "For n ≤ 2 no cover exists at all" and "exists iff n = 11 or n ≥ 17" are then false at every n ≤ 0. | no (n ≥ 17) |
| H2 | info | §1, §12 | "Incongruent" (MPS title) is never discussed. Distinct moduli ⇒ pairwise distinct classes of ℤ, and in any cover also no ℤ-containment and distinct normalised residues. The only stronger reading (pairwise disjoint in ℤ) is not MPS's definition, and no certificate on disk satisfies it. | no |
| H3 | info | §5 vs §6–§7 | Confirms A1 F4. Every one of the 622 certificate files is normalised. Normalising commutes with lifting. With shifted (non-normalised) base residues the output is still a valid system of congruences, but not a set of §1 "classes". | no |
| H4 | info | Prop. 4.1/4.2 | The degenerate cases (lanes of length 0/1, a single-class lane with exactly 2 points, recursion below 41/109, lifted modulus > n) never occur. The hypothesis ℓ_{r_s} ≥ 2 is never binding: in every instance ℓ_{r_s} ≥ 10, and in the construction it is ≥ 41. | no |
| H5 | info | §11.3 (method) | Output-level checks are weak evidence for the lane arithmetic. Six plausible implementation slips (off-by-one lane lengths, swapped lanes, off-by-one lift) still give **valid** covers at 25–91 % of n ∈ [330, 3000]. Full-range sweeps and the symbolic checks of A1/A2 do catch them, so there is no gap in the existing evidence. | no |

Nothing was found under item (4). The case split never asks for a certificate that is missing. The recursion never
leaves the base ranges. Every constructed cover passes a literal check of the definition.

---

## 1. Independence and scope

* **Independence.** The construction in the script was written from the text of §2, §4 and §6–§9:
  * ℓ_r(n, q) = ⌊(n − r)/q⌋ + 1 and lift_{q,r}(C) = {(r + q(c − 1), qd)};
  * Proposition 4.1 with r = 2, r_s = 1, and Proposition 4.2 with r_v = 1, r_i = 2, r_s = 3;
  * bases N3 41..81, M3 109..326, P 17..108.

  The script does not import or read `src/p05` or `verifiers/`, and it reuses no scratch script of the proof writer, R2,
  R3, A1 or A2. The proof's Appendix prints the proof writer's `proof_construct.py` as part of the proof text. This audit
  shares no code with it and is organised differently: three construction paths, instrumentation, and a
  bucketed literal checker.
* **Data read.**
  * the certificate files `results/P05/base/{N3,M3,P}/nNNNN.json`, parsed strictly: no duplicate keys, no NaN or
    Infinity, and n, residues and moduli must be JSON integers (not floats or booleans);
  * `tests/p05/data/` (only for check 2e, a sanity test of this script's own parser and checker).
* **Not redone.** Earlier reviews covered the following, and they are cited, not repeated:
  * R2: translation invariance, normalised residues, "moduli < n", "≥ 3 hits", "m_1 = 3 exactly", and the SAT/C
    reproduction of the non-existence side results;
  * R3: the Rust verifier;
  * A1: proofs of the lemmas;
  * A2: the thresholds and the minimal base sets.
* **Non-existence results.** They enter only the remarks of H4 and §2.3. They come from this script's own complete
  enumeration for n ≤ 24, which reproduces the table in `verifiers/P05_VERIFIERS.md` exactly (both rows, M = 2 and M = 3).
  The Main Theorem uses none of them.

---

## 2. Item (1): what "incongruent" means

### 2.1 What the repository's sources say

* `research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md` §1. That audit read an accessible copy of MPS 2009 and says: *"The
  paper defines an IRDCS exactly as used here: distinct moduli, exact cover of [1,n], and each congruence class contains
  at least two interval members."* Its §3 says that Emanuel 2012 (full text read) *"repeats the standard IRDCS
  definition"*.
* `research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md` has snippets only and states no definition.
* `research/P04_SOURCE_DOSSIER.md` gives the MathOverflow wording: *"strictly increasing distinct moduli m_1 < … < m_r
  … every integer 1,…,n satisfies exactly one congruence … every congruence is satisfied by at least two integers in
  [1,n]"*.
* `research/P05_M3_THEOREM.md` (audit A4, committed in `7c63715` while this audit ran) says: *"(Moduli are ≥ 2 there; with distinct
  moduli, 'incongruent' is automatic.)"* Its snippet table also lists a Fraenkel–Simpson title, *"infinite incongruent
  disjoint covering systems"*, in which "incongruent" and "disjoint" are separate adjectives. This is snippet-level
  only.
* `research/P05_PROOF.md` uses the word only in the citation in §12. §1 ("Relation to the MathOverflow formulation")
  does not mention it.

### 2.2 Readings and formal statements

Write K(a, m) = a + mℤ for m ≥ 1. The readings of "incongruent" that one might consider are:

| reading | meaning | relation to the proof's (C1)–(C3) |
|---|---|---|
| (I-a) | pairwise distinct moduli | this is (C1) |
| (I-b) | the congruences define pairwise distinct residue classes of ℤ | implied by (I-a) (Lemma I.1) |
| (I-c) | no class is contained in another as a subset of ℤ | implied by (C2) + (C3) (Lemma I.2) |
| (I-d) | the normalised residues a_i are pairwise distinct | implied by (C2) + (C3) (Lemma I.3) |
| (I-e) | the classes are pairwise disjoint in ℤ | strictly stronger. **Not** MPS's definition (§2.3) |
| (I-f) | only "no two congruences are identical" (moduli may repeat) | strictly weaker. **Not** MPS's definition (§2.3) |

**Lemma I.1.** For m, m' ≥ 1: K(a, m) = K(a', m') ⇒ m = m' (and a ≡ a' mod m). So distinct moduli give pairwise
distinct residue classes of ℤ.

*Proof.* For S = K(a, m), the set of differences {s − s' : s, s' ∈ S} is exactly mℤ, whose least positive element is m.
So S determines m. If K(a, m) = K(a', m'), both moduli are the least positive difference of the same set, hence
m = m'. Then a' ∈ K(a, m), so a' ≡ a (mod m). ∎

The converse fails: (1, 4) and (3, 4) are distinct classes with the same modulus. That is why (I-b) is weaker than (I-a).
Check 1a confirms Lemma I.1 by brute force for all m, m' ≤ 12 and all residues (6,084 pairs of classes, each compared
on a full period [0, mm')).

**Lemma I.2.** Let C satisfy (C2) and (C3), and let (a, m) ≠ (a', m') be in C. Then K(a, m) ⊄ K(a', m').

*Proof.* By (C3), S_n(a, m) contains some x ∈ [n]. If K(a, m) ⊆ K(a', m'), then x also lies in S_n(a', m'), so x lies in
two classes of C, which contradicts (C2). ∎

**Lemma I.3.** If C satisfies (C2) and (C3) and all its classes are normalised (1 ≤ a ≤ m), then the residues a are
pairwise distinct.

*Proof.* The least positive element of K(a, m) is a. By (C3) the class has an element in [n], so a ≤ n and a ∈ S_n(a, m).
Two classes with the same a would both contain the point a, which contradicts (C2). ∎

So every reading of "incongruent" that asks only that the congruences differ, or that none implies another, is
automatic for an object satisfying (C1)–(C3). (C1) itself is the MathOverflow's "distinct moduli". The one reading that
would add a real constraint is (I-e).

### 2.3 Data: which reading is MPS's?

A complete enumeration of all covers of length n ≤ 24 was run under three readings (check 1b). The search branches on
the least uncovered point x. That point's class has least member x in [n], so x ≤ m ≤ n − x.

| n | 1–10 | 11 | 12–16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| (I-a) distinct moduli (the proof's definition) | 0 | **2** | 0 | **4** | **6** | **18** | **14** | **26** | **84** | 88 | 46 |
| of these, minimum modulus ≥ 3 | 0 | 2 | 0 | 4 | 6 | 18 | 14 | 24 | 80 | 86 | 46 |
| of these, N3 / M3 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| (I-e) distinct moduli and pairwise disjoint in ℤ | 0 | **0** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| (I-f) moduli may repeat (n ≤ 16 only) | 0,0,0,1,1,2,3,6,6,10 | **20** | 28, 44, 83, 134, 268 | – | – | – | – | – | – | – | – |

* **(I-a) is the published definition.** The bold values at n = 11, 17..22 are 2, 4, 6, 18, 14, 26 and 84. These equal
  the first nonzero values of OEIS A123298 quoted from a search snippet in `research/P05_M3_THEOREM.md` §8.1. The counts
  also equal both rows of the table in `verifiers/P05_VERIFIERS.md` (M = 2 and M = 3, n ≤ 24). The same match was found
  independently in `research/P04_PROOF_REFEREE.md` and `research/P05_M3_THEOREM.md`; this is a third enumerator. The row
  "minimum modulus ≥ 3" reproduces the finite part of Corollary 8.1 (P covers exactly at n = 11 and 17..24). The N3/M3
  row is consistent with R2's non-existence results; the proof does not use it.
* **(I-e) is not MPS's definition.** Under (I-e) there is **no** system of length 11, and none of any length ≤ 24. MPS's
  abstract says that IRDCS of length 11 exist (snippet in `P05_PRIOR_ART_WEBSEARCH_2026-09-24.md`). Check 1c converts
  the OEIS length-11 example (moduli by position 6,9,3,4,5,3,6,4,3,5,9) into the classes (3,3), (4,4), (5,5), (1,6) and
  (2,9). It is a valid cover under §1 and is one of the two enumerated covers of length 11. Six pairs of its classes meet
  in ℤ, for example (3,3) and (4,4) at 12.
* **(I-f) is not MPS's definition either.** It gives systems at n = 4..10 and 12..16, and 20 systems at n = 11 instead
  of 2.

### 2.4 The certificates under each reading

* **Automatic properties hold.** None of the 622 certificate files on disk has a ℤ-containment or a repeated normalised
  residue (check 1d). This is as Lemmas I.2 and I.3 predict.
* **(I-e) fails everywhere.** **None** of the 622 files is pairwise disjoint in ℤ; every file has at least 6 meeting
  pairs. The lane lift preserves the pattern of which classes meet in ℤ:
  * gcd(qd, qd') | q(c − c') exactly when gcd(d, d') | c − c';
  * lifts on different lanes are ℤ-disjoint, since they are ≡ r (mod q) for different r.

  So the constructed covers are never ℤ-disjoint either. The proof therefore says nothing under (I-e). This is not a
  defect, because (I-e) is not the definition. A careful statement of scope should still name the reading (H2).

---

## 3. Item (2): degenerate cases

| case | can it arise in the proof? | evidence |
|---|---|---|
| lanes of length 0 or 1 | Only when n < q (check 2d: for n < q every lane length is 0 or 1; for n ≥ q, lanes mod 2 and mod 3 differ by at most 1 point, n ≤ 5000). Steps are applied only at a ≥ 82 and n ≥ 327. | Closure over **every** n ∈ [17, 10⁷] (check 4b): the smallest single-class lane is **41** (N3 step) and **109** (M3 step), and the smallest recursive length is **41** (N3) and **109** (M3). |
| a cover of length 0 | Never used, but the definition admits it (H1). | Check 2f evaluates (C1)–(C3) as written: the empty set satisfies them exactly for n ≤ 0. |
| a single-class lane with exactly 2 points | Never in the construction (minimum 41 / 109). It is also vacuous for Props 4.1/4.2 in general: a lane that carries a cover has length ≥ 11, because no cover of length 1..10 exists (§2.3; that table is not used by the proof). Lanes differ by ≤ 1, so ℓ_{r_s} ≥ 10 in every instance (H4). | 2d, 4b, and the enumeration of 1b |
| lifted classes with exactly 2 hits, including the last lane point | Yes, very often. Lemma 2.3(c) preserves hit counts. | In the 201 covers of checks 3a/3b, **13,745 of 29,111** classes have exactly 2 hits. For 76 of them the second hit lies in the last three points of [n]. All pass the literal check; the minimum hit count is 2 everywhere. |
| lifted classes with modulus > n | Impossible. A class with ≥ 2 hits has a + m ≤ n, so m ≤ n − 1. | Largest m/n over the 201 covers: 0.9677 (n = 1023). Every certificate file has m ≤ n − 1 (2a). |
| base certificates with non-normalised residues | None on disk: all 622 files are normalised (2a). | Normalising after lifting equals lifting the normalised class (2b, 20,000 random cases). With every base residue shifted by a random multiple of its modulus (2c; n ∈ {17, 108, 109, 326, 327, 1000, 4321, 12345, 99999}), the output is still a valid system of congruences and normalises to the proof's cover, but it contains 6–131 non-normalised pairs (H3). |
| recursion reaching a length < 41 or < 109 | Never. | 4b: no length below the thresholds for any n ∈ [17, 10⁷]. 4c: 2,000 random n up to 10¹⁰⁰ (exact integer recursion). 4d: starting the N3 step already at a = 81 would request N3(40), which neither (H) nor the disk supplies. |
| lane sizes | The proof's formula matches point counts. | 2d: ℓ_r(n, q) equals the counted lane size for q ∈ {2, 3} and 0 ≤ n ≤ 5000. Path B of §4 counts lane sizes instead of using the formula. |

---

## 4. Item (3): adversarial construction check

**Three construction paths, compared on every tested n.**

* **A, the recursion of §6–§8.** Class lists are built with explicit lifts, and every hypothesis of Props 4.1/4.2 is
  asserted at the point of use. The code also records every base file requested and the smallest lane lengths seen.
* **B, a lane-by-lane owner map.** For each x ∈ [n], the modulus of the class containing x is computed by descending
  through the inverse lane maps φ_r⁻¹(t) = (t − r)/q + 1. Lane sizes are counted, not taken from the formula. This is
  Lemma 2.6's proof run pointwise. It is compared with the owner map read off path A's class list by the literal checker.
* **C, the unrolled closed forms of §9.**
  * N3(a) = {(2^{i−1}, 2^i) : i ≤ j} ∪ 2^j·B_N(⌊a/2^j⌋);
  * M3(n) = ⋃_{i<J} lift_{3,1}^i({(3,3)} ∪ lift_{3,2}(N3(⌊(n_i+1)/3⌋))) ∪ lift_{3,1}^J(B_M(n_J)), where
    n_i = ⌈n/3^i⌉ and lift_{3,1}^i(A, M) = (3^i(A − 1) + 1, 3^i M).

  The resulting class set is compared with path A's as a set.

**Literal checker.** For every x ∈ [n] and every class it tests (x − a) mod m = 0, and requires exactly one class per x.
It also requires at least 2 hits per class, pairwise distinct moduli ≥ 2, normalisation, and the family predicate (P for
n ≤ 108, M3 for n ≥ 109). For n ≤ 5000 it runs in O(n·r) pure Python. For n > 5000 it evaluates the same predicate with
numpy on buckets of 2¹⁶ consecutive x.

**Sanity of the checker.**

* It agrees with 272 of the 276 (file, parameter-set) expectations of `tests/p05/data/manifest.json` (minimum modulus
  3 and 2, minimum hits 2). The 4 differences are the two files that test the verifier contract's metadata
  nesting-depth limit of 128, under both parameter sets. This parser does not implement that limit (2e).
* It rejects all nine data-independently wrong variants G1–G9 (4e). Examples: the single class (1,3) instead of (3,3);
  a lifted class dropped; the M3 cover placed on both recursive lanes (identical modulus sets); the N3 step without
  (1,2).

**Lengths tested.**

* 60 random n in [17, 10⁶], drawn with `random.Random(20260924)`: 16028, 37874, 59923, 61157, 79194, 90724, 152276,
  216110, 230580, 256101, 267523, 276559, 278657, 291645, 340325, 349287, 361952, 385557, 387528, 447433, 453782, 462964,
  464497, 467955, 474692, 481748, 486323, 493161, 517841, 526614, 565012, 566779, 573000, 585870, 596296, 621759, 626922,
  661732, 682869, 692847, 735558, 754907, 763325, 787987, 793476, 799826, 820649, 824198, 854614, 859243, 881026,
  888452, 890898, 929261, 936656, 958045, 976468, 977104, 984972, 985086.
* 141 boundary n in [17, 10⁶]:
  * 17, 97, 98, 107, 108, 109, 110 and 324–329;
  * 3^k, 2·3^k and 3^k ± 1 (k up to 12);
  * 2^k ± 1 (k up to 19);
  * 3^i·{325, 326, 327} and the next integer, for i ≥ 1, where some level of the M3 recursion lands on 326 or 327;
  * 3a − 1, 3a, 3a + 1 for a ∈ {109, 163, 164, 327, 328, 655, 656}, where the first N3 lane lands on a boundary of the
    N3 recursion.
* **Every** n ∈ [17, 1000]: this covers each transition 108/109, 326/327 and 976–981.

**Result: 0 failures.** For all 60 + 141 + 984 lengths:

* the literal check passes;
* path C equals path A;
* path B equals the owner map of path A's cover;
* every modulus is ≤ n − 1.

78 of the 201 random and boundary covers were checked in pure Python and 123 with buckets. The largest was n = 985,086
(253 classes); the largest class count was 257 (n = 976,468).

---

## 5. Item (4): counterexample hunt

* **(H) itself (4a).**
  * All 351 files exist.
  * Each one parses strictly, has matching `n` and `family` headers, is normalised, and passes the literal check with
    its family predicate.
  * The manifest SHA-256 is `f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`, identical to §11.2.
  * In full mode, **all 622** certificate files on disk also pass, including M3 98..107 of §10.1.
* **The case split (4b, 4c).**
  * For every n ∈ [17, 10⁷] (vectorised closure), the construction requests only (H) files, and all of them exist.
    It requests **exactly** the 351 (H) files: none is missing and none is unused.
  * The exact per-n recursion was cross-checked against the builder for 1,483 lengths and against the closure for
    4,983 lengths.
  * 2,000 random n up to 10¹⁰⁰ request only (H) files.
  * So there is no n for which the proof's case split assigns a certificate that does not exist.
* **Mutations (4e).**
  * G1–G9 are wrong for reasons that do not depend on the data, and every one is rejected.
  * The naive lift of P covers onto both mod-3 lanes (§10.4) produces repeated moduli at **all** 2,674 n ∈ [327, 3000].
    This confirms that the N3/M3 separation is needed.
* **Side claims of §9 and §11.3 (4f).** All are reproduced exactly:
  * class counts 61, 122, 184, 255, 495, 1599 and 37722 at 10³, 10⁴, 10⁵, 10⁶, 10⁹, 10¹⁸ and 10¹⁰⁰;
  * 264 at 3¹³ and 328 at 10⁷;
  * the largest P cover for n ≤ 10⁵ has 193 classes (n = 75816);
  * β_N = 29 (a = 78), β_M = 58 (n = 322), and the P certificates have at most 42 classes (n = 105).
* **Statement as written.** The only literal falsification found concerns lengths n ≤ 0, outside the Main Theorem (H1).
  Checks 1b and 2f show that a cover of length n with every modulus ≥ 3 exists for n ∈ {…, −1, 0} ∪ {11} ∪ [17, 24]
  (n ≤ 24).

**Deviations D1–D6 (recorded, not asserted; H5).** These are plausible implementation slips in one M3 step, with the
sub-covers taken from the correct construction. The table counts how often each still gives a **valid** cover for
n ∈ [330, 3000] (2,671 lengths). Validity was decided by a second, differently written checker (progression slicing).
That checker agrees with the literal checker at the six sample lengths 1000, 1001, 1002, 4321, 12346 and 99998.

| deviation | valid covers | fraction |
|---|---|---|
| D1 M3 lane given length ℓ_1 − 1 | 2023 | 75.7 % |
| D2 M3 lane given length ℓ_1 + 1 | 2161 | 80.9 % |
| D3 N3 lane given length ℓ_2 − 1 | 2402 | 89.9 % |
| D4 N3 lane given length ℓ_2 + 1 | 2341 | 87.6 % |
| D5 recursive lanes swapped, lengths not swapped | 2431 | 91.0 % (all 1781 n ≢ 1 mod 3, where ℓ_1 = ℓ_2 and the swap is a legitimate lane assignment (A1 F11), plus 650 of the 890 n ≡ 1 mod 3) |
| D6 lift A = r + qc instead of r + q(c − 1) | 674 | 25.2 % |

One reason is structural. N3(2k) and N3(2k + 1) are the **same class set** for every 41 ≤ k ≤ 5000 (checked), because
the class (1, 2) absorbs the extra odd point. Every deviation still fails at some n in the range, so a full sweep catches
it; spot checks at a few n may not.

---

## 6. Findings in detail

**H1 (`minor`): covers of length n ≤ 0.**

* *Problem.* §1 says "[n] = {1, 2, …, n}" and "all lower-case letters denote integers", with no lower bound on n. For
  n ≤ 0, [n] = ∅. The empty class set then satisfies (C1), (C2) and (C3) vacuously, and so do the three family
  predicates. So P(n), N3(n) and M3(n) all contain ∅.
* *Consequences.*
  * The sentence after Corollary 8.1, "For n ≤ 2 no cover exists at all", is false for n ≤ 0. Its argument (no class has
    two hits) shows only that a cover must be empty, and ∅ fails (C2) exactly when n ≥ 1.
  * Corollary 8.1, "exists if and only if n = 11 or n ≥ 17", is false at every n ≤ 0.
  * The translation "minimum modulus ≥ 3 means every modulus ≥ 3" (§1) is exact only for nonempty systems. MathOverflow's
    m_1 does not exist for the empty system.
* *Evidence.* Check 2f evaluates (C1)–(C3) literally for −5 ≤ n ≤ 30. The empty set passes exactly for n ≤ 0.
* *Scope.* The Main Theorem, Theorems A and B and the recursion are unaffected, since every length they use is ≥ 17, ≥ 41
  or ≥ 109. The repository's verifiers already assume n ≥ 1: fixture `neg_n0.json` is expected `REJECT`.
* *Fix.* Define covers only for n ≥ 1 (§1). Alternatively, write "for 1 ≤ n ≤ 2" in §8 and "for n ≥ 1, a cover …" in
  Corollary 8.1.

**H2 (`info`): "incongruent" is not discussed.**

* *Problem.* The proof cites MPS's "incongruent restricted disjoint covering systems" but never says how "incongruent"
  maps onto (C1)–(C3).
* *Evidence.* §2 above:
  * Lemmas I.1–I.3 show that every reading asking only that the congruences be distinct, or that none implies another,
    follows from (C1)–(C3).
  * Enumeration shows that the distinct-moduli reading reproduces the OEIS A123298 values and the MPS existence set, and
    that the two alternatives (I-e) and (I-f) do not.
  * No certificate is ℤ-disjoint, so the proof does not address (I-e).
* *Fix.* Add to the §1 paragraph "Relation to the MathOverflow formulation" a sentence of this kind:

  > MPS call these systems incongruent restricted disjoint covering systems. "Incongruent" refers to the distinct
  > moduli (a class a + mℤ determines m, so distinct moduli give distinct congruences), "restricted" to the interval,
  > and "disjoint" to "exactly one". Disjointness is required only on [1, n], not in ℤ: the classes (3,3) and (4,4) of
  > the length-11 example meet at 12.

**H3 (`info`): normalisation of base residues (confirms A1 F4).**

* *Observation.* §5 allows non-normalised residues, while Props 4.1/4.2 and the §1 definition of a cover use normalised
  classes.
* *Evidence.*
  * All 622 files are normalised, so the gap is moot on disk.
  * Normalisation commutes with lifting (2b).
  * Feeding shifted residues through the construction gives valid congruence systems that normalise to the proof's
    covers, but whose pairs are not §1 "classes" (2c).
* *Fix.* The one sentence proposed in A1 F4, for example: "reduce each certificate residue into [1, m] before use; this
  changes neither S_n nor the moduli, and commutes with lift_{q,r}".

**H4 (`info`): degenerate lane cases are unreachable, and ℓ_{r_s} ≥ 2 is never binding.**

* *Observation.* In any instance of Props 4.1/4.2, a recursive lane carries a cover, so its length is ≥ 11. Lanes differ
  by at most one point, so ℓ_{r_s} ≥ 10. In the proof's construction the minima are 41 and 109, which follows from the
  step inequalities alone. So none of the following occurs in the proof: lanes of length 0/1, a single-class lane with
  exactly 2 points, a recursion below 41/109, or a lifted modulus above n.
* *Fix.* None needed. Optionally, remark that ℓ_{r_s} ≥ 2 is automatic. A1 F10/F11 already note that a ≥ 2 and n ≥ 3
  are redundant.

**H5 (`info`): what finite output checks do and do not certify.**

* *Observation.* A passing literal check of a constructed cover proves that this cover is valid, which is all an
  existence claim for that n needs. It is weak evidence that an implementation follows the proof's lane arithmetic:
  D1–D6 give valid covers at 25–91 % of n.
* *Existing evidence has no gap.* §11.3 reports **full sweeps** (every n ∈ [17, 4000] literally, [4001, 60000] by slice
  counts). A1 (z3) and A2 (sympy) check the lane arithmetic symbolically, and check 2d here compares the formula with
  counted lane sizes. Every deviation fails somewhere in [330, 3000].
* *Fix.* None for the proof. For future tests of the construction, use range sweeps, or compare the lane lengths
  directly, rather than rely on spot values.

---

## 7. Reproduction

```
python3 tests/p05/audit_hidden.py --json /tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a5/full.json
    # 44 checks, 0 failed; 96.5 s (part 1: 11.1 s, part 2: 2.9 s, part 3: 53.5 s, part 4: 29.0 s)
python3 tests/p05/audit_hidden.py --quick     # 43 checks, 0 failed; about 18 s
python3 -m unittest discover -s tests/p05 -p audit_hidden.py   # 1 test, OK, about 21 s
```

Environment: Python 3.11.15, numpy 2.4.6, one core. The runs used repository commit `cbe07b6`; commit `7c63715`
changes no certificate file, and the manifest hash above pins the (H) files. No solver was used. No web access was used.
