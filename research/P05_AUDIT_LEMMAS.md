# P05 audit A1: independent proofs of the lemmas in §1–§4 of `research/P05_PROOF.md`

**Audit verdict: `SOUND_WITH_MINOR_ISSUES`.** All ten audited statements are true under their stated
hypotheses. Every proof in the document is correct, and no step is wrong. The audit found 11
imprecisions: 4 `minor` and 7 `info`. None of them affects the Main Theorem, and each one can be fixed by
editing a sentence.

* **Subject.** `research/P05_PROOF.md` as committed in 23e84b4 and unchanged through cc8ec2a (SHA-256
  `64cd04aa0ad294ac4f78690f4307f781a4d2d63446ff4a7b4f8c8d40e085d344`). The document argues for the
  **candidate theorem** P05 (MathOverflow Q2): every n ≥ 17 has an IRDCS of length n with minimum modulus
  ≥ 3, and every n ≥ 109 has one with all moduli divisible by 3. Its prior-art status is
  `APPARENTLY_NOVEL_PENDING_EXPERT_AND_BIBLIOGRAPHIC_REVIEW`
  (`research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md`, `research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md`).
  This audit does not change that status. Nothing here is `SOLVED`.
* **Scope.** The §1 definitions; Lemmas 2.1, 2.2 and 2.3; Corollary 2.4; Lemmas 2.5, 2.6, 3.1 and 3.2;
  Propositions 4.1 and 4.2; and Remark 4.3. The audit also checks the hypotheses of 4.1 and 4.2 where
  Theorems A and B use them.
* **Not in scope.** Hypothesis (H) and the certificates (reviewed by R2 and R3), the §9 size bounds, and
  prior art.
* **Companion test.** `tests/p05/audit_lemmas.py`, 20 plain-unittest tests. The full run takes 151 s and
  the `--quick` run 33 s, both on one core.
* **Scratch material.** `/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a1/`,
  outside the repository. It holds the pre-comparison proofs `own_proofs.md`, the C cross-check
  `lane_exhaustive.c` (reproduced in Appendix A), the z3 exploration scripts and logs, and the JSON
  summaries.

---

## 0. Summary

| statement | true? | document's proof | findings |
|---|---|---|---|
| Lemma 2.1 (lanes) | yes | correct | F1 (domain of (c)), F2 (role of n ≥ q in (b)) |
| Lemma 2.2 (lane lengths) | yes | correct | F1 (rows with k = 0 lie outside the domain) |
| Lemma 2.3 (lane lemma) | yes | correct | F3 (d = 1 is used outside the §1 definition of S), F4 (normalisation is only needed for (a)) |
| Corollary 2.4 (lifting) | yes | correct | F5, F6 (justifications are slightly off-target or implicit) |
| Lemma 2.5 (single lane class) | yes | incomplete justification | F7 |
| Lemma 2.6 (assembly) | yes | correct | F8 ("partition" must be read as an indexed family), F9 |
| Lemma 3.1 | yes | correct | – |
| Lemma 3.2 | yes | correct | – |
| Proposition 4.1 | yes | correct | F10 (a ≥ 2 is redundant; the normalisation check is implicit) |
| Proposition 4.2 | yes | correct | F11 (n ≥ 3 is redundant; all six lane assignments work) |

Evidence beyond the hand proofs:

* **Lemma 2.3, exhaustive.** Every tuple of the requested range was checked: 9,740,505 tuples with
  q ∈ [2,12], n ∈ [1,300], r ∈ [1,q] and all normalised (c,d) with 2 ≤ d ≤ max(2, ℓ_r). Two independent
  implementations (Python/numpy and C) each compare S_n(A,M) with φ_r(S_ℓ(c,d)) literally, as sets. Both
  report 0 failures and the same tuple counts.
* **Lemma 2.3, beyond the range.** The C check was extended to n ≤ 500 (44,603,511 tuples, 0 failures).
  Further checks cover d = 1, d = max(2, ℓ_r) + 1, n < r and non-normalised c.
* **Sensitivity.** Mutated versions of Lemma 2.3 are all rejected.
* **z3.** Lemma 2.3(a), (b) and (c) are proved for q = 2, q = 3 and symbolic q ≥ 2. The robust encoding
  takes under 0.2 s per query. The direct `%` encoding succeeds for q = 2, but for q = 3 its outcome depends
  on the run (§7).
* **Lemma 2.6.** Checked on 3,000 random lane assemblies and 40 assemblies from randomly generated covers.
  It was also checked on all 27,253 pairs from the complete enumeration of lane covers for q = 2, with
  negative controls showing that each hypothesis (i), (ii) and (iii) is needed.
* **Propositions 4.1 and 4.2.** Checked with every lane assignment: 3,859 instances of 4.1 and 7,230 of
  4.2, using literally checked inputs.

---

## 1. Protocol

1. I first read only §0 and §1 (lines 1–88) and the statements of the ten results: lines 89–102,
   121–145, 159–175, 188–200, 204–213, 217–224 and 236–242, and lines 251–260 for Proposition 4.2.
   *Disclosure:* the `grep` I used to find where each statement ends printed one truncated line from some
   proofs (lines 103, 119, 146, 150, 154, 158, 176, 178, 184, 186, 201, 203, 214, 215, 225, 232, 243–250,
   261–270). I did not read the proofs themselves at that point.
2. I then wrote my own proofs, in `scratchpad/a1/own_proofs.md`, created at 2026-09-24T04:24Z. Every
   statement is true, so there was no counterexample to record. §2 gives these proofs in clean form.
3. Only after that did I read the document's proofs (lines 103–279) and compare them line by line (§3).
4. Finally I ran the finite and symbolic checks (§6, §7). No existing file was modified.

---

## 2. Independent proofs, written before reading the document's proofs

Conventions:

* Fix q ≥ 2 and 1 ≤ r ≤ q.
* Λ_r(n,q) = {x ∈ [n] : q | x − r}, ℓ_r(n,q) = ⌊(n − r)/q⌋ + 1 and φ_r(t) = r + q(t − 1). The document
  defines these only for n ≥ r.
* S_m(c,d) := {t ∈ [m] : d | t − c}. This is the §1 set-builder, read for every d ≥ 1.

**F0 (least positive representative).** Let m ≥ 1, 1 ≤ a ≤ m, y ≥ 1 and m | y − a. Then y = a + jm with
j ≥ 0: if j ≤ −1, then y ≤ a − m ≤ 0.

**Lemma 2.1.**

* (a) *Into.* Take t ∈ [ℓ_r]. Then 1 ≤ r ≤ φ_r(t) ≤ r + q⌊(n−r)/q⌋ ≤ n, and q | φ_r(t) − r.
  *Injective.* q ≠ 0.
  *Onto.* Take x ∈ Λ_r. F0 with (a, m) = (r, q) gives x = r + jq with j ≥ 0; this is where r ≤ q is
  used. From x ≤ n we get j ≤ ⌊(n−r)/q⌋, so t = j + 1 ∈ [ℓ_r] and φ_r(t) = x.
  For 0 ≤ n < r the formula gives ℓ_r = 0 = |Λ_r|, so the statement also holds outside the document's
  domain.
* (b) {1, …, q} is a complete residue system, so each x ∈ [n] lies in exactly one Λ_r. The hypothesis
  n ≥ q makes every ℓ_r defined, so (a) applies to every r and Σ ℓ_r = n. It also makes every lane
  non-empty, because r ∈ Λ_r.
* (c) Write n = kq + s with 0 ≤ s < q.
  * If r ≤ s, then 0 ≤ s − r < q, so ℓ_r = k + 1.
  * If r > s, then −q ≤ s − r ≤ −1, so ℓ_r = k.

  So ℓ_r = k + [r ≤ s]. This value lies in {⌊n/q⌋, ⌈n/q⌉} and does not increase with r.

**Lemma 2.2.** Put q = 2 and q = 3 into ℓ_r = k + [r ≤ s]. The closed forms follow from the identities

* ⌊(m−1)/q⌋ + 1 = ⌈m/q⌉ (check the cases s = 0 and s ≥ 1);
* ⌊(a−2)/2⌋ + 1 = ⌊a/2⌋;
* ⌊(n−2)/3⌋ + 1 = ⌊(n+1)/3⌋;
* ⌊(n−3)/3⌋ + 1 = ⌊n/3⌋.

**Lemma 2.3.** Put A = r + q(c−1) and M = qd.

* (a) A ≥ r ≥ 1. Also A ≤ q + q(c−1) = qc ≤ qd = M, using r ≤ q and c ≤ d. Finally M ≥ 2.
* (b) For every integer t, φ_r(t) − A = q(t − c).
  * ⊇: Take t ∈ S_ℓ(c,d). Then φ_r(t) ∈ Λ_r ⊆ [n] by 2.1(a), and qd | q(t − c).
  * ⊆: Take x ∈ S_n(A,M). Then q | M | x − A and q | A − r, so q | x − r and x ∈ Λ_r. This is the "in
    particular" clause. By 2.1(a), x = φ_r(t) with t ∈ [ℓ]. Now q(t − c) = x − A = kqd, so t − c = kd
    (cancel q ≠ 0).

  The proof of (b) uses neither n ≥ q, nor d ≥ 2, nor 1 ≤ c ≤ d.
* (c) φ_r is injective.

**Corollary 2.4.** Let C be a cover of length ℓ = ℓ_r(n,q), with n ≥ r.

* (i) Each (c,d) ∈ C is a class, so d ≥ 2 and 1 ≤ c ≤ d. Apply 2.3(a). Also M = qd ≥ 2q ≥ 4.
* (ii) The map β(c,d) = (r + q(c−1), qd) is injective on ℤ², since d = M/q and c = (A − r)/q + 1. By the
  definition of lift it maps C onto lift_{q,r}(C). The moduli qd are pairwise distinct by (C1).
* (iii) By 2.3(b), S_n(β(c,d)) = φ_r(S_ℓ(c,d)) ⊆ Λ_r. By (C2), the indexed family (S_ℓ(c,d)) is
  pairwise disjoint with union [ℓ]. The bijection φ_r : [ℓ] → Λ_r preserves both properties.
* (iv) This is 2.3(c) together with (C3).

**Lemma 2.5.** (r, q) is a class. S_n(r,q) = Λ_r by definition. h_n(r,q) = |Λ_r| = ℓ_r by 2.1(a), which
needs only n ≥ r. This is the case (c,d) = (1,1) of Lemma 2.3.

**Lemma 2.6.**

* (C1): By (iii). No class lies in two different F_r: by (ii) its set has at least 2 points, and by (i)
  that set would lie in Λ_r ∩ Λ_{r'} = ∅.
* (C2): Take x ∈ [n]. By 2.1(b), using n ≥ q, x lies in exactly one lane Λ_r. By (i), read as an indexed
  family, exactly one member of F_r contains x. Members of F_{r'} with r' ≠ r lie inside Λ_{r'}.
* (C3): By (ii).

Hypothesis (ii) makes the two readings of "partition" in (i) agree. A set S_n(A,M) with at least 2 points
determines (A, M): A is its least point, and M is the gap between its two least points.

**Lemma 3.1.** The map d ↦ 2d is injective. For d ≥ 2 we have 2d ≥ 4, so 2 ∉ 2D. Since 3 is prime,
3 ∤ 2 and 3 ∤ d, also 3 ∤ 2d.

**Lemma 3.2.**

* 3 = 3d forces d = 1. That value is in neither set: D_N has d ≥ 2, and in D_M, 3 | d with d ≥ 1
  forces d ≥ 3.
* 3d = 3d' forces d = d', which is impossible when 3 ∤ d and 3 | d'.
* d ↦ 3d is injective.
* Positive multiples of 3 are ≥ 3.

**Proposition 4.1.** Apply Lemma 2.6 with q = 2 and n = a ≥ 2.

* F_{r_s} = {(r_s, 2)}: use Lemma 2.5 (r_s ≤ 2 ≤ a); the hit count is ℓ_{r_s} ≥ 2.
* F_r = lift_{2,r}(C): use Corollary 2.4.
* The moduli are {2} ∪ 2·mod(C). Lemma 3.1 applies with D = mod(C): its elements are ≥ 2 because they are
  moduli of classes, and none is divisible by 3 because C ∈ N3.
* Lemma 2.6 gives a cover, and Lemma 3.1 puts it in N3(a).

Note that ℓ_{r_s}(a,2) ≥ 2 holds exactly when a ≥ r_s + 2, so this hypothesis already forces a ≥ 3.

**Proposition 4.2.** The same argument works with q = 3 and Lemma 3.2 in place of 3.1. The inputs are
D_N = mod(C_N) and D_M = mod(C_M). Every modulus is 3 or 3d. Note that ℓ_{r_s}(n,3) ≥ 2 holds exactly
when n ≥ r_s + 3, so this hypothesis already forces n ≥ 4. The weaker hypothesis of Remark 4.3,
mod(C_N) ∩ mod(C_M) = ∅, is enough for the same argument, because 1 lies in neither set.

---

## 3. Line-by-line comparison with the document's proofs

The document's line numbers refer to the audited version.

**Lemma 2.1**

| doc line(s) | step | verdict |
|---|---|---|
| 105–106 | into, injective | OK. q⌊y/q⌋ ≤ y holds for every integer y. |
| 108 | "x − r ≥ 1 − q > −q, so x − r = q(t − 1) with t ≥ 1" | OK. This is exactly where r ≤ q enters. |
| 109–110 | t − 1 ≤ ⌊(n − r)/q⌋ | OK. |
| 112–113 | (b) | OK but imprecise (**F2**): the proof does not say what n ≥ q is used for. |
| 115–117 | (c), cases r ≤ s and s < r ≤ q | OK, including the boundary (r − s)/q = 1 (s = 0, r = q), where the floor is k − 1. |
| 117–119 | (c), conclusions | OK, but the statement has no domain hypothesis (**F1**). |

**Lemma 2.2**

| doc line(s) | step | verdict |
|---|---|---|
| 121–132 | table and closed forms | OK. The rows with k = 0 (a ∈ {0,1}, n ∈ {0,1,2}) involve lanes with n < r (**F1**); the formula still gives the table values. |

**Lemma 2.3**

| doc line(s) | step | verdict |
|---|---|---|
| 148 | (a) | OK. Uses r ≤ q and c ≤ d, as stated. |
| 150–151 | (b) ⊇ | OK. For d = 1 it uses S_ℓ(c,1), which §1 does not define (**F3**). |
| 153–156 | (b) ⊆ | OK. "x ≡ A ≡ r (mod q), so x ∈ Λ_r" also uses x ∈ [n], which is part of x ∈ S_n(A,M). The cancellation is correct. The final "hence x ∈ φ_r(S_ℓ(c,d))" is left implicit. |
| 158 | (c) | OK. |
| – | general | (**F4**): parts (b) and (c) never use 1 ≤ c ≤ d. |

**Definition of lift (lines 160–165)**

| doc line(s) | step | verdict |
|---|---|---|
| 160–165 | lift and its special cases | OK. lift_{2,2} = (2c, 2d), lift_{3,1} = (3c − 2, 3d), lift_{3,2} = (3c − 1, 3d). |

**Corollary 2.4**

| doc line(s) | step | verdict |
|---|---|---|
| 178 | (i) "follows from Lemma 2.3(a), since qd ≥ 2q ≥ 4" | True, but the reason given is off-target (**F5**). |
| 180–181 | (ii) | OK. Proves injectivity; surjectivity holds by definition but is not stated (**F6**). |
| 183–184 | (iii) | OK. The image of a partition under a bijection is a partition. "Contained in Λ_r" follows from 2.3(b). |
| 186 | (iv) | OK. |

**Lemma 2.5**

| doc line(s) | step | verdict |
|---|---|---|
| 188–189 | "∎ (This is the definition of Λ_r.)" | The statement is true. The justification covers S_n(r,q) = Λ_r but not h_n(r,q) = ℓ_r (**F7**). |

**Lemma 2.6**

| doc line(s) | step | verdict |
|---|---|---|
| 201 | "(C1) is (iii), and (C3) is (ii)" | OK (**F9**). |
| 201–202 | "x lies in exactly one lane Λ_r" (2.1(b)) | OK. Uses n ≥ q, which is stated. |
| 202 | "By (i) it lies in exactly one class of F_r" | OK, provided "partition" is read as an indexed family (**F8**). |
| 202–203 | no class of F_{r'} contains x | OK. |

**Lemmas 3.1 and 3.2**

| doc line(s) | step | verdict |
|---|---|---|
| 214–215 | Lemma 3.1 | OK. "(this is where m ≥ 2 is used)" is accurate. |
| 227–232 | Lemma 3.2 | OK. "{3} ∩ 3D_N = ∅ because 3d ≥ 6" is where D_N ≥ 2 is used. "(so it is ≥ 3)" silently uses positivity, which holds. |

**Propositions 4.1 and 4.2, Remark 4.3**

| doc line(s) | step | verdict |
|---|---|---|
| 243–250 | Proposition 4.1 | OK (**F10**). |
| 252–254 | the doubling remark | OK. The even lane has length ⌊a/2⌋. |
| 261–270 | Proposition 4.2 | OK (**F11**). |
| 272–279 | Remark 4.3 | OK. 3 ∉ 3·mod(C) because 1 ∉ mod(C). The q = 3 positive instances of the random assembly test (§6) with one single-class lane are instances of this remark. |

---

## 4. Hypothesis ledger

**n ≥ r**

* *Stated:* in the §2 preamble ("for n ≥ r define") and in Lemma 2.3.
* *Needed for:* the definitions of ℓ_r and Λ_r; 2.1(a); 2.3; 2.4, where it is implicit in ℓ = ℓ_r(n,q);
  and 2.5, where it follows from q ≤ n.
* *Assessment:* adequately stated. The formula extends to 0 ≤ n < r, giving an empty lane with ℓ_r = 0.
  Every statement stays true there (checked on 1,716 + 286 + 66 cases).

**n ≥ q**

* *Stated:* in 2.1(b), in 2.5 (as q ≤ n) and in 2.6. In 4.1 and 4.2 it comes in through a ≥ 2 and n ≥ 3.
* *Needed for:* 2.1(b), so that every lane is defined and non-empty; the chain ℓ_1 ≥ … ≥ ℓ_q in 2.1(c);
  the table rows of 2.2; and 2.6.
* *Assessment:* missing from 2.1(c) and 2.2 (**F1**), and stronger than needed in 2.5 (**F7**).

**d ≥ 2 versus d ≥ 1**

* *Stated:* 2.3 allows d ≥ 1; classes have d ≥ 2.
* *Needed for:*
  * 2.3: d ≥ 1 is enough, but see **F3**.
  * 2.4: d ≥ 2 holds automatically.
  * 3.1: d ≥ 2 is essential, since 1 ∈ D gives 2 ∈ 2D.
  * 3.2: d ≥ 2 is essential for D_N, since 1 ∈ D_N gives 3 ∈ 3D_N.
* *Assessment:* correct. The negative controls in §6 confirm that d ≥ 2 is needed in 3.1 and 3.2.

**Normalisation 1 ≤ c ≤ d**

* *Stated:* in 2.3 and in the definition of a class.
* *Needed for:* only 2.3(a).
* *Assessment:* stated where it is needed. Parts (b) and (c) hold for every integer c (**F4**).

**Empty lanes**

* *Stated:* excluded by n ≥ q.
* *Needed for:* nothing. Empty lanes cannot occur in 2.3 or 2.4, because n ≥ r gives ℓ_r ≥ 1.
* *Assessment:* fine, and harmless if allowed (see F1).

**Lanes of length 1**

* *Stated:* not mentioned.
* *Needed for:* the single-class lane needs ℓ_{r_s} ≥ 2, which 4.1 and 4.2 state. A lane of length 1
  cannot carry a cover, and in fact no cover of length ≤ 10 exists (§8).
* *Assessment:* if some lane has length 1, the hypotheses of 2.6 are unsatisfiable. The lemma is then
  vacuous, not wrong.

**a ≥ 2 in Proposition 4.1**

* *Stated:* yes.
* *Needed for:* Lemma 2.6 (n ≥ q = 2) and Lemma 2.5 (q ≤ n).
* *Assessment:* redundant, because ℓ_{r_s}(a,2) ≥ 2 already forces a ≥ 3 (**F10**).

**n ≥ 3 in Proposition 4.2**

* *Stated:* yes.
* *Needed for:* the same two lemmas, with q = 3.
* *Assessment:* redundant, because ℓ_{r_s}(n,3) ≥ 2 already forces n ≥ 4 (**F11**).

**C ∈ N3 (in 4.1); C_N ∈ N3 and C_M ∈ M3 (in 4.2)**

* *Stated:* yes.
* *Needed for:* Lemmas 3.1 and 3.2.
* *Assessment:* necessary; the negative controls in §6 show what goes wrong without them.
  * A P cover in place of C: the result is still a cover but never in N3 (628 of 628 cases).
  * A P cover in place of C_M: modulus collision in 884 of 884 cases.
  * A P cover in place of C_N: modulus collision in 697 of 697 cases.

---

## 5. Findings

None of the findings is a mathematical error. "Fix" means a suggested edit to `research/P05_PROOF.md`.
This audit does not make these edits.

**F1 (`minor`): domain of Lemma 2.1(c) and Lemma 2.2.**

* *Problem.* ℓ_r is defined only for n ≥ r, but 2.1(c) has no domain hypothesis. Its chain
  ℓ_1 ≥ … ≥ ℓ_q uses ℓ_r with r > n whenever n < q. The rows with k = 0 of the 2.2 table do the same.
* *Evidence.* Taking ℓ_r := ⌊(n−r)/q⌋ + 1 for all n ≥ 0 gives ℓ_r = 0 = |Λ_r| when n < r. Every claim
  of 2.1 and 2.2 then holds:
  * finite check: 286 lanes with n < r, and 66 values of (q, n) with n < q;
  * z3 proves the 2.2 closed forms for all n ≥ 0.

  Every use in the proof has a ≥ 82 or n ≥ 327.
* *Fix.* Add "n ≥ q" to 2.1(c) and "a ≥ 2, n ≥ 3" to 2.2. Alternatively, define Λ_r and ℓ_r for all
  n ≥ 0.

**F2 (`info`): the proof of Lemma 2.1(b) is silent on n ≥ q.**

* *Problem.* The partition of [n] into residue classes needs no hypothesis. n ≥ q is what makes every
  ℓ_r defined, so that (a) applies to every r in the count Σ ℓ_r = n, and it makes the lanes non-empty.
* *Fix.* Say so in one clause.

**F3 (`minor`): Lemma 2.3 uses S and h outside their definition when d = 1.**

* *Problem.* §1 defines S_n(a,m) and h_n(a,m) only for classes, which have m ≥ 2. Lemma 2.3 allows d = 1,
  and then uses S_ℓ(c,1).
* *Why it is harmless.* The set-builder formula makes sense for m = 1 (S_ℓ(1,1) = [ℓ]), and the proof
  goes through verbatim; 22,814 tuples with d = 1 were checked. The case d = 1 is exactly Lemma 2.5,
  which the document proves separately.
* *Fix.* Define S_n(a,m) := {x ∈ [n] : m | x − a} for every m ≥ 1. Alternatively, restrict 2.3 to d ≥ 2.

**F4 (`info`): normalisation is needed only in Lemma 2.3(a); this bridges to §5.**

* *Observation.* Parts (b) and (c) hold for every integer c. This was checked on 1,033,056
  non-normalised pairs: (b) and (c) held in every case, and (a) failed in every case, as expected.
* *Consequence.* lift_{q,r} is well defined on congruence classes, since replacing c by c + kd changes A
  by kM.
* *Why this matters.* §5 lets certificate files contain non-normalised representatives, while Theorems A
  and B feed certificate class lists into 4.1 and 4.2, which are stated for normalised classes. The
  bridging step (reduce a mod m into [1, m], which changes neither S_n nor the moduli) is unstated.
* *Current status.* The gap is moot at present: all 622 files in `results/P05/base/` are normalised
  (checked).
* *Fix.* Add one sentence to §5 or §6.

**F5 (`info`): the justification of Corollary 2.4(i) is off-target.**

* *Problem.* The document says "since qd ≥ 2q ≥ 4". What (i) actually needs is that each (c,d) ∈ C is a
  class, so that the hypotheses of 2.3 hold. The bound M ≥ 4 is true and is useful later, because it
  keeps 2 out of the lifted moduli.
* *Also.* The standing assumptions q ≥ 2, 1 ≤ r ≤ q and n ≥ r of 2.4 are inherited from the §2
  preamble and not restated.
* *Fix.* Cite "every (c,d) ∈ C is a class" instead.

**F6 (`info`): Corollary 2.4(ii) states a bijection but proves only injectivity.**

* *Problem.* Surjectivity onto lift_{q,r}(C) holds by definition, but this is not said.
* *Fix.* Add half a sentence.

**F7 (`minor`): the justification of Lemma 2.5 is incomplete.**

* *Problem.* "(This is the definition of Λ_r.)" covers S_n(r,q) = Λ_r, but h_n(r,q) = ℓ_r needs
  Lemma 2.1(a).
* *Also.* The hypothesis q ≤ n is stronger than needed: r ≤ n suffices. This was checked on 286 cases
  with r ≤ n < q. It is harmless, since every use has n ≥ q.
* *Fix.* Cite 2.1(a). Noting that 2.5 is the case (c,d) = (1,1) of 2.3 would also explain why 2.3
  allows d ≥ 1.

**F8 (`minor`): the word "partition" in Lemma 2.6(i).**

* *Problem.* The proof's step "By (i) it lies in exactly one class of F_r" needs (i) to mean that the
  indexed family (S_n(A,M))_{(A,M)∈F_r} is pairwise disjoint with union Λ_r.
* *Why there is no gap.* Under (ii) this reading agrees with the set-of-sets reading, because a set with
  at least 2 points determines (A, M). The exhaustive structure check shows more: any class whose set lies
  in one lane and has at least 2 points has q | M and A ≡ r (mod q) (98,176 classes). So (i) and (ii)
  together say precisely that F_r is the lift of a generalised cover of [ℓ_r].
* *Fix.* State (i) as "pairwise disjoint with union Λ_r".

**F9 (`info`): "(C1) is (iii)" skips a small point.**

* *Problem.* The argument silently uses the fact that no class lies in two different F_r. This is
  immediate from (i) and (ii), and (iii) excludes it anyway.
* *Fix.* None needed.

**F10 (`info`): details left implicit in Proposition 4.1.**

* *Problem.* The proof does not mention that F_{r_s} and F_r are finite sets of normalised classes, which
  Lemma 2.6 requires (by 2.5 and 2.4(i)). It also does not say that a ≥ 2 is what makes Lemmas 2.5 and 2.6
  applicable.
* *Redundancy.* a ≥ 2 follows from ℓ_{r_s}(a,2) ≥ 2. The smallest a with an actual instance, using the
  available inputs, is 67.
* *Fix.* Add one clause.

**F11 (`info`): details left implicit in Proposition 4.2.**

* *Redundancy.* n ≥ 3 follows from ℓ_{r_s}(n,3) ≥ 2. The smallest n with an actual instance, using the
  available inputs, is 292.
* *Generality.* All six lane assignments are valid, not only the one Theorem B uses (tested, §6).
* *Fix.* None needed. Optionally note the redundancy.

**Checked and not flagged.** The applications of 4.1 and 4.2 in Theorems A and B satisfy every
hypothesis. z3 proves the lane-length inequalities for *all* a ≥ 82 and n ≥ 327; the proof writer's
`lanes_check.py` checked them only for a, n < 20000. §11.3's `lane_lemma_check.py` tested Lemma 2.3 on
20,000 random tuples; the exhaustive check here supersedes it.

---

## 6. Finite checks (`tests/p05/audit_lemmas.py`, full mode, seed 20260924)

Every check uses the literal §1 and §2 definitions, re-implemented in the test. Nothing is imported from
`src/p05` or `verifiers/`.

* S_n(a,m) is computed as {x ∈ [n] : (x − a) mod m = 0}.
* Covers are checked by testing every x against every class.
* Every certificate or constructed cover is checked literally before it is used as a lemma input.

**§1: the two descriptions of S_n(a,m), and h_n(a,m) = ⌊(n−a)/m⌋ + 1.** 95,200 classes (n ≤ 80). 0 failures.

**Lemma 2.1 (a), (b), (c).** q ∈ [2,12], n ∈ [1,300], r ∈ [1,q]. 0 failures.

* 22,814 lanes checked for (a) and the bounds of (c).
* 3,234 values of (q, n) checked for (b) and the monotone chain of (c).
* Outside the domain: 286 lanes with n < r and 66 values of (q, n) with n < q.

**Lemma 2.2.** The table for k ∈ [0, 20000] and the closed forms for every length in [0, 60002].
0 failures.

**Lemma 2.3 (a), (b), (c), task range.** q ∈ [2,12], n ∈ [1,300], r ∈ [1,q], all normalised (c,d) with
2 ≤ d ≤ max(2, ℓ_r): **9,740,505 tuples, 0 failures** (27.4 s).

* S_n(A,M) and φ_r(S_ℓ(c,d)) are compared as sets, as indicator vectors over [n].
* The "in particular" clause (S_n(A,M) ⊆ Λ_r) is checked too.

**Lemma 2.3, extensions.** 0 failures in each:

* d = 1: 22,814 tuples;
* d = max(2, ℓ_r) + 1: 520,113 tuples;
* n < r: 1,716 tuples;
* non-normalised c ∈ [1 − 2d, 3d] \ [1, d]: 1,033,056 pairs. (b) and (c) held in every case; (a)
  failed in every case, as expected.

**Lemma 2.3, mutations.** Changing A to A + q, ℓ to ℓ + 1, M to M + q, or φ_r(t) to r + qt is detected
50,373, 6,554, 22,841 and 50,319 times respectively (q ≤ 5, n ≤ 60).

**C cross-check (Appendix A).**

* Same range as the Python check: 9,740,505 task-range tuples (the same count), 0 failures, 9.4 s.
* n ≤ 500: 44,603,511 task-range tuples, 0 failures, 69 s.
* Mutations 1–4: 10,283,641, 543,136, 4,753,949 and 10,259,320 failures.

**Corollary 2.4 (i)–(iv), enumerated covers.** All 242 covers of length ≤ 23. For every q ∈ [2,12],
every r and every n with ℓ_r(n,q) = L: 157,058 lifts, 0 failures.

**Corollary 2.4 (i)–(iv), certificates.** All 622 certificate files.

* q ∈ {2,3}: every r and every n with ℓ_r(n,q) = L.
* q ∈ [4,12]: every seventh file.
* 14,494 lifts, 0 failures.

**Lemma 2.5.** q ∈ [2,12], r ∈ [1,q], n ∈ [r,300]: 22,528 cases with n ≥ q, plus 286 with r ≤ n < q.
0 failures.

**Lemma 2.6, random lane covers.** 3,000 trials with q ∈ {2,3,4} and n up to 1,500. The lane covers come
from the complete enumeration, the certificates, the covers N3(L) and M3(L) built by 4.1 and 4.2, and
"doubled" covers.

* 911 positive instances (744 with q = 2, 167 with q = 3): hypotheses (i)–(iii) hold, and the union is a
  cover.
* 2,089 negative instances (448 with q = 2, 1,048 with q = 3, 593 with q = 4): (iii) fails, and exactly
  (C1) fails.
* Of the positives, 274 have no single-class lane.

**Lemma 2.6, randomly generated covers.** 40 trials with q = 2. The lane covers come from a randomised
search, not a pool. 14 positive and 16 negative instances, all as predicted; in 10 trials the generator
gave up.

**Lemma 2.6, all pairs for q = 2.** n ∈ [34,47], with every pair of covers from the complete enumeration
plus the single class. 868 positive and 26,385 negative instances, all as predicted.

**Lemma 2.6, negative controls.** Each broken hypothesis breaks exactly the predicted property, and
nothing else:

* (iii) violated: exactly (C1) fails (239 cases);
* (ii) violated: exactly (C3) fails (120 cases);
* (i) violated by dropping a class: exactly (C2) fails (120 cases);
* (i) violated by adding an overlapping class: exactly (C2) fails (120 cases).

**Lemma 2.6, structure.** Every class whose set lies in one lane and has at least 2 points has q | M and
A ≡ r (mod q): 98,176 classes, q ≤ 7, n ≤ 90.

**Lemma 3.1.** All 8,192 subsets of the 13 integers in [2, 20] not divisible by 3, and the 65 N3
certificate modulus sets. Negative controls: adding 1 to D is rejected 15 times out of 15, and adding 3 is
rejected 15 times out of 15.

**Lemma 3.2.** 524,288 pairs of subsets (D_N ⊆ 10 integers in [2,16] not divisible by 3, D_M ⊆
{3, 6, …, 27}), and 15,730 pairs of certificate modulus sets (N3 × M3). The three negative controls
(1 ∈ D_N, 3 ∈ D_N, 2 ∈ D_M) are all rejected.

**Proposition 4.1.** a ∈ [2, 2000] with both lane assignments. 0 failures.

* (r, r_s) = (2,1): 1,929 instances.
* (r, r_s) = (1,2): 1,930 instances.
* Negative control: 628 P covers on lane 2 all gave a cover, and none gave an N3 cover.

**Proposition 4.2.** n ∈ [3, 1500] with all six lane assignments, 1,204–1,206 instances each. 0 failures.
Negative controls:

* a P cover on the M3 lane caused a modulus collision in 884 of 884 cases;
* a P cover on the N3 lane caused a modulus collision in 697 of 697 cases.

---

## 7. z3 (5.1.0)

**Encoding.**

* Membership in S_n(A,M) is written as 1 ≤ x ≤ n ∧ ∃k (x − A = k·M). This is the definition of
  divisibility.
* Membership in S_ℓ(c,d) is written as 1 ≤ t ≤ ℓ ∧ ∃j (t − c = j·d).
* ℓ = (n − r) div q + 1. SMT-LIB `div` is the floor when q > 0.

Each inclusion of Lemma 2.3(b) is negated under the hypotheses 1 ≤ r ≤ q, n ≥ r, d ≥ 1 and
1 ≤ c ≤ d, and z3 checks it for `unsat`. The negation produces universal quantifiers, handled in two
modes:

* `forall`: the quantifiers are left to z3.
* `inst`: each quantifier is replaced by its single relevant instance, t = (x − r) div q + 1 and
  j := k. This is sound for `unsat`.

**Lemma 2.3, witness encoding.** Every query returned `unsat` (proved):

| query | q = 2 | q = 3 | symbolic q ≥ 2 |
|---|---|---|---|
| (a) | 0.00 s | 0.00 s | 0.05 s |
| (b) φ_r(S_ℓ) ⊆ S_n, `forall` / `inst` | 0.00 / 0.00 s | 0.00 / 0.00 s | 0.03 / 0.01 s |
| (b) S_n ⊆ φ_r(S_ℓ), `forall` / `inst` | 0.02 / 0.00 s | 0.01 / 0.00 s | 0.13 / 0.01 s |
| (c) φ_r injective | 0.00 s | 0.00 s | 0.01 s |

**Lemma 2.3(b), z3's own non-linear `%` encoding.** The outcome depends on the run, so it is reported but
not asserted. For q = 2 both directions are proved reproducibly (⊇ in 0.1–0.3 s, ⊆ in 7.5–7.7 s). For
q = 3 both directions were proved in some runs and timed out in others:

| run | q = 3, ⊇ | q = 3, ⊆ |
|---|---|---|
| exploration, 60 s limit | `unknown` | `unknown` |
| fresh process, 600 s limit | `unsat`, 5.15 s | `unsat`, 0.43 s |
| test file, 60 s limit | `unsat`, 1.08 s | `unknown` |
| split by r, 300 s limit, r = 1 | `unknown` | `unsat`, 0.2 s |
| split by r, 300 s limit, r = 2 | `unsat`, 0.2 s | `unknown` |
| split by r, 300 s limit, r = 3 | `unsat`, 0.2 s | `unsat`, 0.7 s |

The honest summary is that the direct `%` encoding for q = 3 is not reliably provable within a fixed
budget. The witness encoding above is, in under 0.2 s.

**Sanity check with mutated statements.** z3 must refute the mutated statements A := r + qc and
ℓ := ℓ + 1, and each z3 model is re-checked literally in Python.

* Refuted (`sat`, model verified): both directions for A := r + qc, and the ⊇ direction for
  ℓ := ℓ + 1, for both q = 2 and q = 3.
* Still `unsat`: the ⊆ direction for ℓ := ℓ + 1. This is correct, because enlarging ℓ keeps
  S_n ⊆ φ_r(S_ℓ) true.

**Other results, all `unsat` (proved).**

* Lemma 2.1(a) (into [n], and onto Λ_r) for q = 2, q = 3 and symbolic q.
* Lemma 2.1(b) (Σ ℓ_r = n) and 2.1(c) (bounds and monotone chain, n ≥ q) for q = 2 and 3.
* The five closed forms of Lemma 2.2, for all n ≥ 0.
* The pointwise forms of Lemmas 3.1 and 3.2.
* The step inequalities of Theorem A (a ≥ 82 ⟹ 41 ≤ ℓ_2(a,2) < a and ℓ_1(a,2) ≥ 2) and of Theorem B
  (n ≥ 327 ⟹ 109 ≤ ℓ_1(n,3) < n, ℓ_2(n,3) ≥ 41 and ℓ_3(n,3) ≥ 2).

---

## 8. Side observations

These are outside the lemma scope and do not affect the proof.

**Complete enumeration of covers of length ≤ 23.** Covers here allow any moduli ≥ 2; the DFS runs on the
least uncovered point and is complete.

* Number of covers: length 11 has 2, 17 has 4, 18 has 6, 19 has 18, 20 has 14, 21 has 26, 22 has 84 and
  23 has 88.
* There are **none** for lengths 1–10 or 12–16.
* The exploration run `proto_gen.py`, for lengths ≤ 24, found no N3 and no M3 cover.

This independently confirms three claims that the proof uses only in remarks, never in the Main Theorem:

* the remark in §6 that "no cover of length ≤ 10 exists at all";
* P(n) = ∅ for 12 ≤ n ≤ 16;
* N3(a) = ∅ for 3 ≤ a ≤ 24. This is part of R2's result for 3..33.

**Certificates.** All 622 files in `results/P05/base/` pass the literal check for their family and are
normalised.

**§10.4.** The claim "Such moduli can collide" is not just possible: with the available certificates, it
happened in every tested case (the negative controls in §6).

---

## 9. Reproduction

```
cd /home/user/Agentic_maths
pip install z3-solver                     # optional; the z3 tests are skipped without it
python3 tests/p05/audit_lemmas.py         # full: 20 tests, OK, 151 s
python3 tests/p05/audit_lemmas.py --quick # 20 tests, OK, 33 s
python3 tests/p05/audit_lemmas.py --summary-out summary.json   # also writes all counts as JSON
gcc -O2 -Wall -Wextra -o lane_exhaustive lane_exhaustive.c   # Appendix A
./lane_exhaustive 12 300      # {..."task_range_tuples":9740505,...,"fails":0}
./lane_exhaustive 12 500      # {..."task_range_tuples":44603511,...,"fails":0}
./lane_exhaustive 12 300 1    # mutation 1; must report fails > 0 (likewise 2, 3, 4)
```

Environment: Python 3.11.15, numpy 2.4.6, z3-solver 5.1.0, gcc 13.3.0, repository at cc8ec2a.
`tests/p05/audit_lemmas.py` and this file were added by audit A1. No existing file was edited.

---

## Appendix A: `lane_exhaustive.c` (C cross-check, verbatim)

SHA-256 `c27f3fb7bb60bcda5c75e823d6a12c41ad63f989e97e1af85a87ef8a6dd23ae0`.

```c
/* Audit A1: fully literal exhaustive check of Lemma 2.1(a) and Lemma 2.3(a),(b),(c) of
 * research/P05_PROOF.md.  Independent of the Python test (different language, no shared code).
 *
 * For q in [2,QMAX], n in [1,NMAX], r in [1,q], l = floor((n-r)/q)+1 (mathematical floor; l = 0
 * when n < r, which is outside the document's domain and is counted separately),
 * d in [1, max(2,l)+1], c in [1,d]:
 *   A = r + q(c-1), M = q d
 *   (a) 1 <= A <= M
 *   (b) S_n(A,M) = { x in [n] : M | x - A }  equals  phi_r(S_l(c,d)) = { r+q(t-1) : t in [l], d | t-c },
 *       compared as sets (indicator arrays over [n]); every image point must lie in [n].
 *       'in particular': every x in S_n(A,M) has q | x - r.
 *   (c) |S_n(A,M)| = |S_l(c,d)|.
 * Counts are reported separately for the task range (n >= r, 2 <= d <= max(2,l)) and extensions
 * (d = 1, d = max(2,l)+1, and n < r).
 * Lemma 2.1(a): phi_r is a bijection [l] -> Lambda_r (literal Lambda_r), for every (q,n,r).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static long fdiv(long a, long b) { long q = a / b; if ((a % b != 0) && ((a < 0) != (b < 0))) q--; return q; }
static long pmod(long a, long b) { long m = a % b; return m < 0 ? m + b : m; }

int main(int argc, char **argv) {
    int QMAX = argc > 1 ? atoi(argv[1]) : 12, NMAX = argc > 2 ? atoi(argv[2]) : 300;
    int MUT = argc > 3 ? atoi(argv[3]) : 0; /* 0 none; 1 A=r+qc; 2 l+1; 3 M=qd+q; 4 phi=r+qt */
    static unsigned char inS[4096], inImg[4096], inLane[4096];
    long task_tuples = 0, ext_d1 = 0, ext_dbig = 0, ext_nltr = 0, fails = 0, lanes_checked = 0;
    for (int q = 2; q <= QMAX; q++)
    for (int n = 1; n <= NMAX; n++)
    for (int r = 1; r <= q; r++) {
        long l = fdiv(n - r, q) + 1; long lz = l; if (MUT == 2) l = lz + 1;
        /* Lemma 2.1(a) */
        memset(inLane, 0, n + 2); long lane_sz = 0;
        for (int x = 1; x <= n; x++) if (pmod(x - r, q) == 0) { inLane[x] = 1; lane_sz++; }
        if (lane_sz != (lz < 0 ? 0 : lz)) { fails++; printf("FAIL 2.1a size q=%d n=%d r=%d\n", q, n, r); }
        for (long t = 1; t <= lz; t++) { long x = r + q * (t - 1);
            if (x < 1 || x > n || !inLane[x]) { fails++; printf("FAIL 2.1a map q=%d n=%d r=%d t=%ld\n", q, n, r, t); } }
        lanes_checked++;
        long dmax = (l > 2 ? l : 2) + 1;
        for (long d = 1; d <= dmax; d++)
        for (long c = 1; c <= d; c++) {
            long A = r + q * (c - 1), M = q * d;
            if (MUT == 1) { A = r + q * c; }
            if (MUT == 3) { M = q * d + q; }
            int ok = 1;
            if (!(1 <= A && A <= M)) ok = 0;                          /* (a) */
            memset(inS, 0, n + 2); memset(inImg, 0, n + 2);
            long hS = 0, hT = 0;
            for (long x = 1; x <= n; x++) if (pmod(x - A, M) == 0) { inS[x] = 1; hS++;
                    if (pmod(x - r, q) != 0) ok = 0; }                 /* in particular */
            for (long t = 1; t <= l; t++) if (pmod(t - c, d) == 0) { hT++;
                    long x = (MUT == 4) ? r + q * t : r + q * (t - 1);
                    if (x < 1 || x > n) { ok = 0; continue; }
                    inImg[x] = 1; }
            if (memcmp(inS + 1, inImg + 1, n) != 0) ok = 0;           /* (b) */
            if (hS != hT) ok = 0;                                      /* (c) */
            if (!ok) { fails++; if (fails < 20) printf("FAIL 2.3 q=%d n=%d r=%d c=%ld d=%ld\n", q, n, r, c, d); }
            if (n < r) ext_nltr++;
            else if (d == 1) ext_d1++;
            else if (d == dmax) ext_dbig++;
            else task_tuples++;
        }
    }
    printf("{\"QMAX\":%d,\"NMAX\":%d,\"lanes_checked\":%ld,\"task_range_tuples\":%ld,"
           "\"ext_d_eq_1\":%ld,\"ext_d_eq_max_plus_1\":%ld,\"ext_n_lt_r\":%ld,\"fails\":%ld}\n",
           QMAX, NMAX, lanes_checked, task_tuples, ext_d1, ext_dbig, ext_nltr, fails);
    return fails != 0;
}
```
