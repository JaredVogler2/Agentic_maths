# P05 audit A5: hidden assumptions (falsification mindset), second run

**Audited:** `research/P05_PROOF.md` (SHA-256 `64cd04aa0ad294ac4f78690f4307f781a4d2d63446ff4a7b4f8c8d40e085d344`,
unchanged since commit `23e84b4`; the same text that A1, A2 and the first A5 run audited). It is a `PROOF_DRAFT` of the
**candidate theorem** P05 (MathOverflow Q2), conditional on the finite hypothesis (H): every n ≥ 17 has an IRDCS of
length n with minimum modulus ≥ 3, and every n ≥ 109 has one whose moduli are all divisible by 3.
**Run:** this is the second A5 run; the workflow was asked to try again. It replaces the first run's report and script
(committed in `ff8cd87` and `7c63715`; both remain in git history). The script was written again from the proof text,
and no code of the first run was reused. §7 compares the two runs. They agree on every point that both examined.
**Mindset:** falsification. The audit looks for readings, degenerate cases and inputs under which the statement or the
construction could fail.
**Script:** `tests/p05/audit_hidden.py` (rewritten). It runs 38 checks in full mode (112 s on one core) and 36 in
`--quick` mode (6 s). `python3 -m unittest discover -s tests/p05 -p audit_hidden.py` runs the quick mode as one test.
**Scratch:** `/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a5/run2/`:
* `enum_readings.py`, the first enumeration sketch;
* `zdisj_search.py`, the pruned search of §2.4 up to n = 60, with its output `zdisj_search_n60.log` (only n = 36..60
  were kept by the `tail` used there; every line reports 0 systems);
* `full.json`, `full.log` and `quick.json`, the summaries of the final runs.

The first run's scratch files in `scratchpad/a5/` were left as they were.
**Date:** 2026-09-24.

**Verdict: `MINOR_ISSUES`.** No counterexample to the Main Theorem was found, and no mathematical error in the proof.
All 38 checks pass. There are six findings, one `minor` and five `info`:

* **H1 (`minor`, confirmed from the first run).** For n ≤ 0 the empty set is a cover under the §1 definition. Two
  finite side statements are therefore false as literally written (after Corollary 8.1, and Corollary 8.1 itself).
  The fix is to add "n ≥ 1".
* **H2 (`info`, extended).** The proof never explains the word "incongruent". It means distinct moduli (C1). A residue
  class of ℤ determines its modulus, and two classes are congruent under an isometry of ℤ exactly when their moduli are
  equal. **New in this run:**
  * If "incongruent" meant pairwise distinct residues written in [0, m − 1], that would **not** be automatic. It fails
    for 103 of the 351 (H) files, and also for both IRDCS of length 11. So it cannot be the definition of
    Myerson–Poon–Simpson (MPS).
  * The "pairwise disjoint in ℤ" reading admits no system of any length n ≤ 60, against the first run's n ≤ 24.
* **H3–H5 (`info`, confirmed).** H3: normalisation of base residues. H4: the degenerate lane cases are unreachable.
  H5: output-level checks are weak evidence that the lane arithmetic is right. This run reproduces the first run's
  counts for the six "slips" exactly.
* **H6 (`info`, new).** §9 says the largest constructed P cover for n ≤ 10⁵ has 193 classes "(n = 75816)". The
  maximum 193 is attained at **every** n in [75655, 75816], which is 162 lengths. The text names only the largest.

Status labels are unchanged. The result is still a **candidate theorem** (`PROOF_DRAFT`, conditional on (H)). Its
prior-art label is still `APPARENTLY_NOVEL_PENDING_EXPERT_AND_BIBLIOGRAPHIC_REVIEW`. Nothing here is `SOLVED`.

---

## 0. Summary of findings

| id | severity | where | finding | this run | affects the Main Theorem? |
|---|---|---|---|---|---|
| H1 | minor | §1; §8 (Cor. 8.1 and the paragraph after it) | For n ≤ 0, [n] = ∅, so the empty class set satisfies (C1)–(C3) vacuously and P(n) ∋ ∅. "For n ≤ 2 no cover exists at all" and "exists if and only if n = 11 or n ≥ 17" are false at every n ≤ 0. | confirmed | no (n ≥ 17) |
| H2 | info | §1, §12 | "Incongruent" (MPS title) is not discussed. It is (C1) (Lemmas I.1, I.2). Readings that ask only that congruences differ or not contain one another are automatic (Lemma I.3). The two readings that are not automatic are refuted as MPS's definition by MPS's own existence claims: residues distinct in [0, m − 1] (Lemma I.4, new) and pairwise disjointness in ℤ. | extended | no |
| H3 | info | §5 vs §6–§7 | Confirms A1 F4. All 622 files are normalised. With shifted base residues the construction still yields a valid congruence system, but not a set of §1 classes. | confirmed | no |
| H4 | info | Props. 4.1/4.2 | None of these arises in the construction: lanes of length 0/1, a single-class lane with 2 points, a recursion below 41/109, a lifted modulus above n − 1. ℓ_{r_s} ≥ 2 is never binding (≥ 41 and ≥ 109 in the construction; ≥ 10 in any instance of Props. 4.1/4.2 at all). | confirmed | no |
| H5 | info | §11.3 (method) | A valid output does not certify the lane arithmetic. Six plausible slips give valid covers at 25–91 % of n ∈ [330, 3000]. The counts are identical to the first run's. Each slip fails somewhere in that range, so full sweeps catch them. | confirmed | no |
| H6 | info | §9, last paragraph | "193 classes (n = 75816)": the maximum is attained at all 162 lengths 75655..75816. | new | no |

Nothing was found under item (4). The case split never asks for a certificate that is missing, never leaves the base
ranges, and every constructed cover passes a literal check of the definition.

---

## 1. Independence and scope

* **Code.** `tests/p05/audit_hidden.py` was written from the text of §1, §2, §4, §5 and §6–§9 of the proof:
  * the definition (C1)–(C3), with classes normalised to 1 ≤ a ≤ m;
  * ℓ_r(n, q) = ⌊(n − r)/q⌋ + 1 and lift_{q,r}(C) = {(r + q(c − 1), qd)};
  * Proposition 4.1 with r = 2, r_s = 1, and Proposition 4.2 with r_v = 1, r_i = 2, r_s = 3;
  * the base ranges N3 41..81, M3 109..326 and P 17..108;
  * the closed forms of §9.

  It imports and reads nothing under `src/p05` or `verifiers/`. It reuses no scratch script of the proof writer, R2,
  R3, A1–A4 or the first A5 run, and it shares no code with the Appendix scripts printed in the proof. The three
  construction paths receive **only** the 351 (H) files, so a request for any other file raises an exception.
* **What I read before writing code.**
  * The first run's report, which describes its method. Its script I did not read, apart from two comment lines shown
    by a `grep`.
  * The slip definitions D1–D6 are taken from that report, so that the counts can be compared (§7).
  * The expected counts for n ≤ 24 come from `verifiers/P05_VERIFIERS.md`.
  * The meaning of the fixture parameter sets comes from `tests/p05/data/manifest.json` and the usage text of
    `verifiers/p05_verify.py`. That file's code is not used.
* **Data read by the script.**
  * The certificate files `results/P05/base/{N3,M3,P}/nNNNN.json`, parsed strictly. That means: UTF-8 without BOM, no
    duplicate keys at any depth, and no NaN or Infinity. n, the residues and the moduli must be JSON integers, written
    without a fraction or an exponent and not as `true`/`false`. The `n` and `family` fields must match the file name
    and the directory.
  * `tests/p05/data/*` with its manifest, used only in check 4f, a sanity test of this script's own parser and checker.
* **Not redone** (cited instead):
  * R2: translation invariance, normalised residues, "moduli < n", "≥ 3 hits" and "m₁ = 3 exactly"; the pysat/CaDiCaL
    and C reproduction of the non-existence side results;
  * R3: the Rust verifier;
  * A1: proofs of the lemmas;
  * A2: the thresholds and minimal base sets;
  * A3: regeneration of (H);
  * A4: the standalone M3 theorem.
* **Non-existence results** enter only as remarks (§2.4, H4). They come from this script's own complete enumeration
  for n ≤ 24, which reproduces `verifiers/P05_VERIFIERS.md` exactly. The Main Theorem uses none of them.
* **Environment.** Python 3.11.15 and numpy 2.4.6, on one core, at repository commit `ff8cd87`. No solver was used and
  there was no web access.

---

## 2. Item (1): what "incongruent" means

### 2.1 What the repository's sources say

* **`research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md` §1.** It reports reading an accessible copy of MPS 2009: *"The paper
  defines an IRDCS exactly as used here: distinct moduli, exact cover of [1,n], and each congruence class contains at
  least two interval members."* Its §3 says that Emanuel 2012 (full text) *"repeats the standard IRDCS definition"*.
  These are paraphrases. No file in the repository quotes MPS's definition verbatim.
* **`research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md`.** Snippets only, and no definition. Its relevant facts are
  *"IRDCS exist of length 11 and of all lengths >= 17"* and MPS's two open questions.
* **`research/P04_SOURCE_DOSSIER.md`.** This is the wording that governs Q2. Gerry Myerson, a co-author of MPS, defines
  a cover of length n with *"strictly increasing distinct moduli m_1 < … < m_r, such that every integer 1,…,n
  satisfies **exactly one** congruence, and every congruence is satisfied by **at least two** integers in [1,n]"*.
* **`research/P05_M3_THEOREM.md` (A4) §1.** It gives the same definition and adds: *"(Moduli are ≥ 2 there; with
  distinct moduli, 'incongruent' is automatic.)"* It also records the OEIS A123298 example of length 11
  (6, 9, 3, 4, 5, 3, 6, 4, 3, 5, 9) and the first nonzero values 2, 4, 6, 18, 14, 26, 84, both from snippets.
  Its §8.1 lists a Fraenkel–Simpson title (snippet) with "incongruent" and "disjoint" as separate adjectives.
* **`research/P05_PROOF.md`.** It uses the word only in the §12 citation. §1 ("Relation to the MathOverflow
  formulation") does not mention it.

### 2.2 Formal statements

Write K(a, m) = a + mℤ for m ≥ 1 and S_n(a, m) = K(a, m) ∩ [n].

**Lemma I.1 (a class determines its modulus).** If K(a, m) = K(b, k), then m = k and a ≡ b (mod m). Hence distinct
moduli give pairwise distinct residue classes of ℤ: under (C1), no two congruences of a cover are the same class of ℤ.

*Proof.* The difference set {u − v : u, v ∈ K(a, m)} equals mℤ, whose least positive element is m. So the set K(a, m)
determines m, and K(a, m) = K(b, k) forces m = k. Then b ∈ K(a, m), so b ≡ a (mod m). ∎

The same holds inside [n] once a class has two hits. The two least elements of S_n(a, m) differ by m, and the least
one is the normalised a. So a trace with at least 2 points determines its class. Check 1a confirms Lemma I.1 by brute
force: all 11,025 pairs of classes with m, k ≤ 14, compared on a full period.

**Lemma I.2 (geometric reading).** The isometries of ℤ are x ↦ sx + t with s = ±1. Such a map sends K(a, m) onto
K(sa + t, m), and x ↦ x + (b − a) sends K(a, m) onto K(b, m). Hence two residue classes are *congruent* (images of
each other under an isometry of ℤ) if and only if their moduli are equal. "Pairwise incongruent classes", read in this
sense, is exactly (C1).

*Proof.* s·mℤ = mℤ. ∎ Check 1b tests 4,212 images by brute force.

**Lemma I.3 (automatic readings).** Let C satisfy (C2) and (C3), with or without (C1), and let (a, m) ≠ (b, k) be in C.
Then:

* (i) K(a, m) ⊄ K(b, k), and in particular K(a, m) ≠ K(b, k);
* (ii) the traces S_n(a, m) and S_n(b, k) are nonempty and disjoint, hence different;
* (iii) if both classes are normalised, then a ≠ b.

*Proof.*
* (i) By (C3), S_n(a, m) contains a point x. If K(a, m) ⊆ K(b, k), then x lies in two classes of C, which (C2)
  forbids.
* (ii) This is (C2) together with (C3).
* (iii) The least positive element of K(a, m) is a. That class has an element in [n], so a ≤ n and a ∈ S_n(a, m). If
  b = a, the point a lies in both classes. ∎

None of (i)–(iii) uses (C1). If "incongruent" meant any of them, the word would add nothing to "restricted disjoint
covering system", and repeated moduli would be allowed. For example, {(1, 2), (2, 2)} would then be a system of
length 4.

**Lemma I.4 (residues written in [0, m − 1]; new).** Write ā = a mod m. Let C satisfy (C2) and (C3). Two distinct
classes of C can have ā = b̄ only if ā = 0. Two classes 0 mod m and 0 mod k (m ≠ k) can both occur in a cover of length
n only if lcm(m, k) > n.

*Proof.* If ā = b̄ = r ≥ 1, then r is the least positive element of both classes, and the argument of I.3(iii) applies.
If ā = b̄ = 0, both classes contain lcm(m, k), so lcm(m, k) ∉ [n]. ∎

So "the residues are pairwise distinct" depends on the convention for representatives. With [1, m] it is automatic
(I.3(iii)). With [0, m − 1] it is a real restriction: several classes "0 mod m" may coexist. The OEIS example of length
11 contains 0 mod 3, 0 mod 4 and 0 mod 5, with pairwise lcms 12, 15 and 20, all > 11.

### 2.3 Readings

| reading | meaning | relation to (C1)–(C3) | could it be MPS's definition? |
|---|---|---|---|
| I-a | pairwise distinct moduli | this is (C1) | yes: this is the definition |
| I-g | classes pairwise incongruent under isometries of ℤ | ⟺ (C1) (Lemma I.2) | yes: the same as I-a |
| I-b | no two congruences define the same class of ℤ | implied by (C1) (I.1), and by (C2) + (C3) alone (I.3) | only together with (C1); on its own it is I-f |
| I-c | no class is contained in another as a subset of ℤ | implied by (C2) + (C3) (I.3) | redundant |
| I-d | normalised residues in [1, m] pairwise distinct | implied by (C2) + (C3) (I.3) | redundant |
| I-d0 | residues in [0, m − 1] pairwise distinct | **not implied** (I.4) | **no**: both IRDCS of length 11 violate it |
| I-e | classes pairwise disjoint in ℤ (gcd(m, k) ∤ a − b) | **not implied** | **no**: no such system of any length n ≤ 60 |
| I-f | only I-b; moduli may repeat | weaker than (C1) | **no**: systems exist at n = 4..10, and there are 20 at n = 11 |

### 2.4 Data: which reading is MPS's?

Check 1c enumerates **all** covers of length n ≤ 24 under the proof's definition. The search branches on the least
uncovered point x. Its class has least element x in [n], so x ≤ m ≤ n − x. Every cover found is then evaluated under
each reading.

| n | 1–10 | 11 | 12–16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| I-a: covers (the proof's definition) | 0 | **2** | 0 | **4** | **6** | **18** | **14** | **26** | **84** | 88 | 46 |
| … with every modulus ≥ 3 | 0 | 2 | 0 | 4 | 6 | 18 | 14 | 24 | 80 | 86 | 46 |
| … N3 / M3 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| … and I-d0 (residues in [0, m − 1] distinct) | 0 | **0** | 0 | 3 | 2 | 6 | 10 | 20 | 33 | 19 | 22 |
| … and I-e (pairwise disjoint in ℤ) | 0 | **0** | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| I-f: moduli may repeat (computed for n ≤ 13) | 0,0,0,1,1,2,3,6,6,10 | **20** | 28, 44 (n = 12, 13) | – | – | – | – | – | – | – | – |

Check 1d searches directly for I-e covers, pruning every new class that meets a chosen class in ℤ. It finds **none for
any n ≤ 44** (9.8 s), and it agrees with the filtered counts above for n ≤ 24. The scratch run `zdisj_search.py`
extends this to **every n ≤ 60**: no system, 607 s, 9.2 million search nodes at n = 60.

Reading off the table:

* **I-a is the published definition.**
  * The bold values at n = 11 and 17..22 are 2, 4, 6, 18, 14, 26 and 84, which are the first nonzero values of OEIS
    A123298 (snippet, recorded by A4).
  * The existence set up to 24 is {11} ∪ [17, 24], as in the MPS abstract (snippet).
  * Both rows of `verifiers/P05_VERIFIERS.md` (M = 2 and M = 3) are reproduced exactly, by an enumerator written for
    this run.
  * The row "every modulus ≥ 3" is the finite part of Corollary 8.1 for 1 ≤ n ≤ 24.
* **I-d0 is not MPS's definition.** It admits no system of length 11, yet MPS assert that IRDCS of length 11 exist.
  Both covers of length 11 violate it:
  * {(1,6), (2,9), (3,3), (4,4), (5,5)}, the OEIS example, has three classes 0 mod m;
  * its reversal {(1,9), (2,5), (3,3), (4,4), (5,6)} has two.
* **I-e is not MPS's definition.** It admits no system at n = 11 or at any n in [17, 60], so MPS's theorem would be
  false under it. In the OEIS example six pairs of classes meet in ℤ, for example (3, 3) and (4, 4) at 12.
* **I-f is not MPS's definition.** It gives systems at n = 4..10 and 12..16, and 20 systems at n = 11 instead of 2.

### 2.5 The certificates and the constructed covers under each reading

* **Certificate files (check 1f; all 622 files).**
  * The automatic readings hold: no ℤ-containment, no two equal classes and no repeated normalised residue.
  * **None** of the files is pairwise disjoint in ℤ. Every file has at least 6 pairs of classes that meet in ℤ.
  * **I-d0 fails in 225 files.** Among the 351 (H) files that is 103: N3 18, M3 33 and P 52. Examples:
    * `P/n0018.json` contains (5, 5) and (9, 9), that is 0 mod 5 and 0 mod 9 (lcm 45 > 18);
    * `M3/n0116.json` contains (18, 18) and (42, 42).
* **Constructed covers (check 1g; all 238 lengths of §4).**
  * The automatic readings hold, and no cover is ℤ-disjoint.
  * For **every one of the 208 tested lengths n ≥ 327, exactly one class has a = m, namely (3, 3).** The reason: every
    other class of M3(n) is lifted onto lane 1 or lane 2 mod 3. Its residue A is ≡ 1 or 2 (mod 3), while 3 divides its
    modulus M, so M ∤ A.
  * So for n ≥ 327 the construction would satisfy even I-d0, whatever the base files contain. Under I-d0, only the
    base files used *directly* would need replacing: P for n ≤ 108 and M3 for 109 ≤ n ≤ 326, which is 85 of the
    lengths 17..326. Since I-d0 is not the definition, nothing needs replacing.

### 2.6 Conclusion for item (1)

In MPS, "incongruent" is (C1). This agrees with Myerson's own MathOverflow wording and with the 2026-09-23
paraphrase, and it is also the natural geometric meaning (Lemma I.2).

Every reading that is consistent with MPS's own existence theorem and with the recorded OEIS values is either (C1) or
a consequence of (C1)–(C3). The two readings under which the certificates or the construction would fail are I-d0
(103 (H) files) and I-e (every file and every constructed cover). MPS's theorem refutes both of them as definitions.

The Main Theorem therefore does not depend on how "incongruent" is read, among the readings that keep MPS's theorem
true. A one-sentence clarification is recommended (H2).

---

## 3. Item (2): degenerate cases

| case | can it occur in the proof? | evidence |
|---|---|---|
| lanes of length 0 or 1 | Only when n < q: (0, 0) and (1, 0) for q = 2, n = 0, 1; (0, 0, 0), (1, 0, 0) and (1, 1, 0) for q = 3, n = 0, 1, 2. For n ≥ q every lane has ≥ 1 point, the lanes differ by ≤ 1, and the counted lane sizes equal both the formula and the closed forms of Lemma 2.2 (all 0 ≤ n ≤ 3000). The steps are applied only at a ≥ 82 and n ≥ 327, where every lane has ≥ 41, resp. ≥ 109, points. | 2b, 2d, 4c |
| a single-class lane with exactly 2 points | Never in the construction: the smallest single-class lane is 41 for (1, 2) and 109 for (3, 3). This holds for every n ∈ [17, 10⁷] (4c), per n for 327 ≤ n ≤ 200,000 (2d), and for 2,000 random n ≤ 10¹⁰⁰ (4d). It cannot happen in *any* instance of Props. 4.1/4.2 either. A recursive lane carries a cover, so it has ≥ 11 points (no cover of length 1..10 exists, 1c), and the lanes differ by ≤ 1, so ℓ_{r_s} ≥ 10. With exactly 2 points the class (r_s, q) would still be admissible (2 hits). | 1c, 2d, 4c, 4d |
| lifted classes with exactly 2 hits | Frequent and harmless: 16,437 of the 34,858 classes in the 238 sample covers. For 95 of them the second hit is among the last three points of [n]. All pass the literal check. | 2f, 3a |
| lifted classes with modulus > n | Impossible. Two hits mean a + m ≤ n, so m ≤ n − 1, and Lemma 2.3(c) keeps hit counts. The largest m/(n − 1) is 0.9739 in the sample (n = 336,853, class (6562, 328050)) and exactly 1 in the certificates (P n = 23, class (1, 22), hits 1 and 23). | 2a, 2f |
| base certificates with non-normalised residues | None on disk: all 622 files are normalised, and every class has a + m ≤ n. The lift is well defined on classes and commutes with normalisation (20,000 random cases). Shifting 9,280 of the 10,830 (H) residues by random nonzero multiples of their moduli still gives a valid congruence system at every tested length (17, 108, 109, 326, 327, 1000, 4321, 12345, 99999, 531441). It normalises exactly to the proof's cover, but contains 7–150 pairs outside [1, m], so it is not a set of §1 classes (H3). | 2a, 2c |
| recursion reaching a length < 41 or < 109 | Never. For every n ∈ [17, 10⁷] the case split requests only N3 lengths ≥ 41 and M3 lengths ≥ 109. The same holds for 2,000 random n up to 10¹⁰⁰. Path A raises an exception on any such request, and it never did. | 3a, 4c, 4d |
| the empty cover | The definition admits it exactly for n ≤ 0 (H1). A nonempty class set never covers an empty interval, because (C3) fails. | 2e |

---

## 4. Item (3): adversarial construction check

**Three construction paths of the fixed rule, compared on every tested n.**

* **A, the recursion of §6–§8.** It uses explicit lifts (r + q(c − 1), qd). Every hypothesis of Props. 4.1/4.2 and of
  the induction steps is asserted where it is used (ℓ_{r_s} ≥ 2, 41 ≤ ℓ < a, 109 ≤ ℓ₁ < n, ℓ₂ ≥ 41). The code records
  the smallest lanes used and every base file requested.
* **B, an owner map x ↦ modulus assembled lane by lane with numpy slices.**
  * N3: odd x get modulus 2, and the even lane gets 2 × owner(N3(lane size)).
  * M3: x ≡ 0 (mod 3) gets 3, the lane x ≡ 2 gets 3 × owner(N3), and the lane x ≡ 1 gets 3 × owner(M3).

  Lane sizes are **counted** (the slice lengths), not taken from the formula. The classes are then read back from the
  owner map. For each modulus, its positions must be exactly a, a + m, … ≤ n with a = least position ≤ m, and there
  must be at least two of them. That is itself a complete validity test. The class set read back must equal path A's.
* **C, the unrolled closed forms of §9.**
  * N3(a) = {(2^{i−1}, 2^i) : i ≤ j} ∪ 2^j·B_N(⌊a/2^j⌋);
  * M3(n) = ⋃_{i<J} lift_{3,1}^i({(3,3)} ∪ lift_{3,2}(N3(⌊(n_i + 1)/3⌋))) ∪ lift_{3,1}^J(B_M(n_J)), where
    n_i = ⌈n/3^i⌉ is computed directly (not iteratively) and lift_{3,1}^i(A, M) = (3^i(A − 1) + 1, 3^i M).

  Its class set must equal path A's.

**Literal checker.**

* For every x ∈ [n] and every class it evaluates (x − a) mod m = 0. It requires exactly one class per x, at least 2
  hits per class, pairwise distinct integer moduli ≥ 2, normalisation, and the family predicate: P (m ≥ 3) for n ≤ 108
  and M3 (3 | m) for n ≥ 109.
* For n ≤ 5000 this is pure Python, O(n·r). For n > 5000 the same predicate is evaluated for every (x, class) pair on
  buckets of consecutive x, as an r × B numpy matrix with r·B ≤ 2²¹.
* A second checker, written differently, normalises each residue and adds 1 along each progression with a slice. It
  must agree.

**Sanity of the checker.**

* All 55 point mutants are rejected by both checkers (4e):
  * a dropped class;
  * a shifted residue;
  * a modulus copied from another class;
  * an extra class;
  * (1, 3) in place of (3, 3);
  * a class with modulus 0, which the M3 predicate "3 | m" alone would accept.
* Four mutants of the *rule* are rejected (4e):
  * M3 covers on both recursive lanes: rejected at all 2,674 n ∈ [327, 3000];
  * the N3 step without (1, 2): rejected at all 2,674;
  * §10.4's naive lift of P certificate files onto both lanes: rejected at all 664 tested n;
  * the P predicate applied to N3 covers, which contain modulus 2: rejected at all 2,919 a.
* Against the repository's verifier fixtures (4f), this parser and checker agree with 274 of the 276 (file, parameter
  set) expectations (minimum modulus 3 or 2, minimum hits 2). The 2 differences are `bad_depth129.json` under both
  parameter sets. It tests the verifier contract's nesting-depth limit of 128, which this parser does not implement.

**Lengths tested.**

* **60 random n in [17, 10⁶]**, drawn with `random.Random(520260924)`: 4604, 5098, 29097, 29115, 42606, 46461, 82439,
  101677, 109762, 126604, 162644, 170794, 177735, 180159, 266906, 293304, 305930, 313072, 321700, 328161, 336853,
  354009, 370665, 372806, 379991, 380836, 451037, 470883, 475590, 496764, 507511, 512370, 515069, 518170, 518702,
  534664, 557901, 578446, 611492, 619605, 639758, 641134, 645099, 652474, 654919, 678885, 679132, 695542, 707780,
  709790, 715807, 795120, 807563, 838369, 867565, 920907, 940337, 955746, 997685, 999468.
* **178 boundary n in [17, 10⁶]:**
  * 17, 97, 98, 107, 108, 109, 110 and 324..329;
  * 3^k, 2·3^k and 3^k ± 1, for 17 ≤ value ≤ 10⁶;
  * 2^k ± 1 (17, 31, 33, …, 524287, 524289);
  * 999999 and 10⁶;
  * every n where the M3 chain meets the base/step boundary at depth i ≤ 7, that is ⌈n/3^i⌉ ∈ {326, 327}, taking the
    range ends and the switch points (for example 976, 978, 979, 981, 2926, 2934, 2935, 2943, …, 712962, 712963, 715149);
  * every n where the first N3 lane's halving chain meets 81/82 at its last step, that is ⌊(n + 1)/3⌋ ∈ {2^j·82 − 1,
    2^j·82} (for example 488..493, 980..985, 1964..1969, …, 503804..503809).
* **Full sweeps:** the literal check for every n ∈ [17, 1000], and paths A = B, slices and structure for every
  n ∈ [17, 20000].

**Result: 0 failures.**

* All 238 sample lengths pass: the literal check (82 in pure Python, 156 on buckets), the slicing checker, path B = A
  and path C = A.
* The largest length is n = 10⁶. The largest class count is 260 (n = 955,746).
* The sweeps have no failure. Path A's instrumentation shows smallest lanes of 41 (N3 step) and 109 (M3 step), and
  requests only (H) files.
* The sample run took 64 s. The sweeps took 1.3 s (literal, n ≤ 1000) and 17 s (paths, n ≤ 20000).

---

## 5. Item (4): counterexample hunt

* **(H) itself (4a).**
  * All 351 files exist and parse strictly, and their headers match their file names and directories.
  * Each one is normalised and passes the literal check with its family predicate.
  * The manifest SHA-256 is `f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`, identical to §11.2.
  * **All 622** certificate files on disk also pass (4b). That includes M3 98..107 of §10.1 and the redundant P and N3
    files.
* **The case split (4c, 4d).**
  * For every n ∈ [17, 10⁷], the fixed rule requests **exactly** the 351 (H) files: none is missing, none lies outside
    (H), and none is unused. This was computed by a vectorised closure and cross-checked per n by the exact recursion
    for n ≤ 30,000.
  * The smallest lanes of any step performed are (109, 109, 109) for the M3 step and (41, 41) for the N3 step.
  * 2,000 random n up to 10¹⁰⁰ (exact integer recursion) request 259 distinct base files, all in (H).
  * So there is no n for which the proof's case split assigns a certificate that does not exist on disk.
* **Constructed covers (§4).** None of 238 sample lengths and none of the full sweeps fails any check.
* **Side claims of §9 (4h).** All are reproduced:
  * c_M = 61, 122, 184, 255, 495, 1599 and 37722 at 10³, 10⁴, 10⁵, 10⁶, 10⁹, 10¹⁸ and 10¹⁰⁰;
  * 264 at 3¹³ and 328 at 10⁷;
  * the bounds 128.1, 214.3, 314.5, 428.6, 854.4, 2883.6 and 73326.4;
  * β_N = 29 (a = 78), β_M = 58 (n = 322), and at most 42 classes in the P files (n = 105);
  * Proposition 9.1(a) (checked exactly in integers) and 9.1(b) (smallest margin 31.0) for every length up to 10⁶;
  * the largest c_P for n ≤ 10⁵ is 193, but see H6.
* **Statement as written.** The only literal falsification found concerns lengths n ≤ 0 (H1), outside the Main
  Theorem. Among 1 ≤ n ≤ 24, covers with every modulus ≥ 3 exist exactly for n ∈ {11} ∪ [17, 24] (1c), as Corollary
  8.1 says.

---

## 6. Findings in detail

**H1 (`minor`): covers of length n ≤ 0.**

* *Problem.* §1 says "[n] = {1, 2, …, n}" and "all lower-case letters denote integers", with no lower bound on n. For
  n ≤ 0, [n] = ∅. The empty class set then satisfies (C1), (C2) and (C3) vacuously, and so do the family predicates.
* *Consequences.*
  * "For n ≤ 2 no cover exists at all" (after Corollary 8.1) is false at every n ≤ 0. Its argument (no class has two
    hits) shows only that a cover must be empty, and ∅ fails (C2) exactly when n ≥ 1.
  * Corollary 8.1, "exists if and only if n = 11 or n ≥ 17", is false at every n ≤ 0.
  * "Minimum modulus ≥ 3 means every modulus ≥ 3" (§1) is exact only for nonempty systems. MathOverflow's m₁ does not
    exist for the empty system.
* *Evidence.* Check 2e evaluates (C1)–(C3) literally for −5 ≤ n ≤ 30. The empty set passes exactly for n ≤ 0, and a
  nonempty class set never passes for n ≤ 0.
* *Scope.* The Main Theorem, Theorems A and B and the recursion are unaffected, since they use only n ≥ 17, a ≥ 41 and
  n ≥ 109. The repository's verifier contract already excludes this case: its acceptance conditions include "n is an
  integer >= 1 and the class list is non-empty" (usage text of `verifiers/p05_verify.py`; order of checks in
  `verifiers/P05_VERIFIERS.md`). The fixtures with n ≤ 0 (`neg_n0.json`, `neg_n_negative.json`) have nonempty class
  lists, so they would fail (C3) under the §1 definition too.
* *Fix.* Define covers only for n ≥ 1 in §1. Alternatively, write "for 1 ≤ n ≤ 2" in §8 and "for n ≥ 1, a cover …" in
  Corollary 8.1.

**H2 (`info`): "incongruent" is not discussed.**

* *Problem.* The proof cites MPS's "incongruent restricted disjoint covering systems" but never says how the word maps
  onto (C1)–(C3). A reader could take "incongruent" to mean "pairwise disjoint in ℤ", or "pairwise distinct residues".
* *Evidence (§2).*
  * Lemmas I.1–I.4, with brute-force checks 1a and 1b.
  * The complete enumeration for n ≤ 24 and the pruned search: no ℤ-disjoint system for n ≤ 44 in the script, and none
    for n ≤ 60 in scratch.
  * No certificate is ℤ-disjoint, and 103 (H) files fail I-d0.
  * MPS's existence at length 11 refutes both I-d0 and I-e as the definition.
* *Note on A4.* `research/P05_M3_THEOREM.md` says "with distinct moduli, 'incongruent' is automatic". That is right
  for the class-level readings (I-b, I-c) and for residues in [1, m]. It is not right for residues in [0, m − 1]
  (Lemma I.4). The statement is correct once the representative convention is fixed.
* *Fix.* Add to the §1 paragraph "Relation to the MathOverflow formulation" a sentence of this kind:

  > MPS call these systems incongruent restricted disjoint covering systems. "Incongruent" is (C1). A residue class
  > determines its modulus, and two classes are congruent (translates or reflections of each other) exactly when their
  > moduli agree, so distinct moduli means that no two congruences coincide or are congruent. "Restricted" and
  > "disjoint" refer to [1, n]: the classes need not be disjoint in ℤ (in the length-11 example, (3, 3) and (4, 4) meet
  > at 12), and several of them may be of the form 0 mod m (0 mod 3, 0 mod 4 and 0 mod 5 there).

**H3 (`info`): normalisation of base residues (confirms A1 F4).**

* *Observation.* §5 allows non-normalised residues in certificate files. Props. 4.1/4.2 and the §1 notion of a cover
  use normalised classes.
* *Evidence.*
  * All 622 files are normalised, so the gap is moot on disk (2a).
  * The lift commutes with normalisation (2c).
  * With 9,280 shifted (H) residues, the construction gives valid congruence systems that normalise to the proof's
    covers, but with 7–150 pairs outside [1, m] (2c).
* *Fix.* The sentence proposed in A1 F4, for example: "reduce each certificate residue into [1, m] before use; this
  changes neither S_n nor the moduli, and commutes with lift_{q,r}".

**H4 (`info`): degenerate lane cases are unreachable; ℓ_{r_s} ≥ 2 is never binding.**

* *Observation.*
  * In the construction every lane has ≥ 41 points (N3 step) or ≥ 109 points (M3 step).
  * In any instance of Props. 4.1/4.2 at all, ℓ_{r_s} ≥ 10, because a recursive lane carries a cover (length ≥ 11)
    and lanes differ by at most one point.
  * So none of the following occurs: lanes of length 0/1, a single-class lane with 2 points, a recursion below
    41/109, or a lifted modulus above n − 1. Each would be handled correctly anyway: Lemma 2.5 covers 2 points, and a
    modulus above n − 1 is excluded by (C3).
* *Fix.* None needed. Optionally, note that ℓ_{r_s} ≥ 2 is automatic. A1 F10/F11 already note that a ≥ 2 and n ≥ 3
  are redundant.

**H5 (`info`): what finite output checks do and do not certify.**

* *Observation.* A passing literal check proves that a constructed cover is valid, which is all an existence claim
  needs for that n. It is weak evidence that an implementation follows the proof's lane arithmetic.
* *Evidence.* Six slips in one M3 step, with sub-covers from the correct construction, still give **valid** covers at
  many n ∈ [330, 3000] (2,671 lengths; 4g):

  | slip | valid covers | fraction |
  |---|---|---|
  | D1: M3 lane given length ℓ₁ − 1 | 2023 | 75.7 % |
  | D2: M3 lane given length ℓ₁ + 1 | 2161 | 80.9 % |
  | D3: N3 lane given length ℓ₂ − 1 | 2402 | 89.9 % |
  | D4: N3 lane given length ℓ₂ + 1 | 2341 | 87.6 % |
  | D5: recursive lanes swapped, lengths not swapped | 2431 | 91.0 % |
  | D6: lift A = r + qc instead of r + q(c − 1), in both lifts | 674 | 25.2 % |

  One reason is structural. N3(2k) and N3(2k + 1) are the same class set for every 41 ≤ k ≤ 1500 (checked), because
  (1, 2) absorbs the extra odd point. Each slip fails at some n in the range (asserted), so a full sweep catches it.
* *Existing evidence has no gap.* §11.3 of the proof reports full sweeps, and A1 and A2 check the lane arithmetic
  symbolically. Path B here counts lane sizes instead of computing them, and path A asserts every step hypothesis.
* *Fix.* None for the proof. Future tests of the construction should sweep ranges or compare lane lengths directly,
  not rely on spot values.

**H6 (`info`, new): "193 classes (n = 75816)" is not a unique maximiser.**

* *Problem.* §9 says: "Over 17 ≤ n ≤ 10⁵, the largest constructed P cover has 193 classes (n = 75816)". The count
  c_P(n) = 193 holds for **every** n ∈ [75655, 75816] (162 lengths), and for no n ≤ 10⁵ is it larger (4h). The
  proof writer's `sizes.py` takes max over pairs (count, n), which returns the largest such n.
* *Fix.* Write "193 classes (attained for 75655 ≤ n ≤ 75816)", or "for example at n = 75816".

---

## 7. Comparison with the first A5 run

| topic | first run (`ff8cd87`, `7c63715`) | this run | agreement |
|---|---|---|---|
| verdict and findings | `MINOR_ISSUES`; H1 minor; H2–H5 info | `MINOR_ISSUES`; H1 minor; H2–H6 info | same, plus H6 and the H2 extension |
| enumeration, n ≤ 24 | rows I-a, "≥ 3", N3/M3, I-e; I-f to n = 16 | the same rows (I-f to n = 13), plus I-d0 | identical where both computed |
| ℤ-disjoint reading | none for n ≤ 24 | none for n ≤ 44 (script) and n ≤ 60 (scratch) | consistent |
| residues in [0, m − 1] | not considered (I-d used [1, m]) | Lemma I.4; fails in 103 (H) files and at n = 11 | new |
| geometric meaning of "incongruent" | not considered | Lemma I.2 | new |
| certificates in ℤ | none ℤ-disjoint; ≥ 6 meeting pairs | the same | identical |
| random lengths | 60, seed 20260924 | 60, seed 520260924 (different values) | both 0 failures |
| boundary lengths | 141 (N3-chain 81/82 boundaries for 2^j·82 − 1, 2^j·82 with j ≤ 3) | 178 (the same families; N3-chain boundaries for j ≤ 11) | both 0 failures |
| sweeps | literal, every n ≤ 1000 | literal, every n ≤ 1000; paths A = B and slices, every n ≤ 20000 | both 0 failures |
| case split | exactly (H), n ≤ 10⁷; 2,000 n up to 10¹⁰⁰ | the same | identical |
| slips D1–D6 | 2023, 2161, 2402, 2341, 2431, 674 of 2671 | 2023, 2161, 2402, 2341, 2431, 674 of 2671 | **identical** (independent code) |
| verifier fixtures | 272/276 (two depth files × 2) | 274/276 (`bad_depth129` × 2; a RecursionError counts as MALFORMED here) | consistent |
| §9 side claims | reproduced | reproduced, plus H6 | consistent |

No mathematical or computational disagreement was found between the two runs.

---

## 8. Reproduction

```
python3 tests/p05/audit_hidden.py --json /tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a5/run2/full.json
    # 38 checks, 0 failed; 112 s (part 1: 17 s, part 2: 3 s, part 3: 82 s, part 4: 9 s)
python3 tests/p05/audit_hidden.py --quick      # 36 checks, 0 failed; about 6 s
python3 -m unittest discover -s tests/p05 -p audit_hidden.py    # 1 test, OK, about 6 s
python3 /tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a5/run2/zdisj_search.py 60
    # scratch only: no cover disjoint in Z for any n <= 60 (607 s)
```

The check identifiers in this report (1a–1g, 2a–2f, 3a–3b, 4a–4h) are the ones printed by the script and stored in the
JSON summary. The manifest hash in §5 pins the 351 (H) files that were checked.
