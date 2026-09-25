# Exact covers of [1, n] by congruences with distinct moduli, all at least 3, for every n ≥ 17

*A candidate theorem. P05 working note, 2026-09-24; prior-art status updated 2026-09-25.*

**Status.** Candidate theorem: `PROOF_DRAFT`, conditional on a finite hypothesis (H) of 351 explicit certificates,
which is a `VERIFIED_FINITE_RESULT`. Novelty: `NO_PRIOR_STATEMENT_FOUND_2026-09-25` for the Main Theorem (hence
`APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW`); `PARTIAL_PRIOR_ART` for the stronger divisible-by-3 statement (§8).
Publication status: `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM`. The note was written by AI agents. Five agent audits found no
mathematical error, but no human expert has reviewed it. It is not a claim that the problem is solved, and it claims
neither priority nor unconditional novelty.

## Abstract

An *incongruent restricted disjoint covering system* (IRDCS) of length n is a finite set of congruences
x ≡ a_i (mod m_i) with pairwise distinct moduli m_i ≥ 2, such that every integer in [1, n] satisfies exactly one of
them and each congruence is satisfied by at least two integers of [1, n]. Myerson, Poon and Simpson (2009) showed that
IRDCS exist for n = 11 and for every n ≥ 17. G. Myerson asked (MathOverflow, question Q2 of his list) whether for every
n ≥ 17 there is an IRDCS of length n with minimum modulus at least 3. We give a short argument that the answer is yes,
conditional on 351 machine-checked certificates. For n ≥ 109 the covers even have every modulus divisible by 3. The
argument combines lane lifting with a separation of the moduli by their 3-adic valuation.

## 1. Definitions and the reading of the question

Write [n] = {1, …, n}, with n ≥ 1. A *class* is a pair (a, m) with m ≥ 2 and 1 ≤ a ≤ m; it stands for x ≡ a (mod m).
Its trace on [n] is S_n(a, m) = {x ∈ [n] : x ≡ a (mod m)} = {a, a + m, a + 2m, …} ∩ [n], and h_n(a, m) = |S_n(a, m)|.
We use the same notation for m = 1 (then S_n(1, 1) = [n]). A *cover of length n* is a finite set C of classes such that

* (C1) the moduli of the classes in C are pairwise distinct;
* (C2) the sets S_n(a, m), (a, m) ∈ C, partition [n];
* (C3) h_n(a, m) ≥ 2 for every (a, m) ∈ C.

Reducing each residue into [1, m] turns an IRDCS into a cover, and conversely. Let **P(n)**, **N3(n)** and **M3(n)**
be the sets of covers of length n in which every modulus is ≥ 3, no modulus is divisible by 3 (modulus 2 is allowed),
and every modulus is divisible by 3, respectively. Since every modulus is ≥ 2, M3(n) ⊆ P(n).

We read the question as follows: "minimum modulus ≥ 3" means that every modulus is ≥ 3, and exactness refers to [1, n]
only. The classes need not be disjoint in ℤ: in the IRDCS {(1, 6), (2, 9), (3, 3), (4, 4), (5, 5)} of length 11,
(3, 3) and (4, 4) meet at 12. "Incongruent" means distinct moduli.

## 2. Lanes and the lane lemma

Fix q ≥ 2, 1 ≤ r ≤ q and n ≥ q. The *lane* Λ_r = {x ∈ [n] : x ≡ r (mod q)} has ℓ_r = ⌊(n − r)/q⌋ + 1 elements, and
φ_r(t) = r + q(t − 1) is a bijection from [ℓ_r] onto Λ_r. The q lanes partition [n]. For q = 2 the lane lengths are
ℓ_1 = ⌈a/2⌉ and ℓ_2 = ⌊a/2⌋ (length a); for q = 3 they are ℓ_1 = ⌈n/3⌉, ℓ_2 = ⌊(n + 1)/3⌋ and ℓ_3 = ⌊n/3⌋.

**Lemma 1 (lane lemma).** Let (c, d) satisfy d ≥ 1 and 1 ≤ c ≤ d, and put A = r + q(c − 1) and M = qd. Then (A, M) is a
class (1 ≤ A ≤ M), S_n(A, M) = φ_r(S_{ℓ_r}(c, d)), and so h_n(A, M) = h_{ℓ_r}(c, d) and S_n(A, M) ⊆ Λ_r.

*Proof.* A ≥ r ≥ 1 and A ≤ q + q(c − 1) = qc ≤ qd. If t ∈ S_{ℓ_r}(c, d), then x = φ_r(t) ∈ [n] and
x − A = q(t − c) is divisible by qd. Conversely, if x ∈ S_n(A, M), then x ≡ A ≡ r (mod q), so x = φ_r(t) for some
t ∈ [ℓ_r]; then qd divides q(t − c), so d divides t − c. ∎

For a set C of classes let lift_{q,r}(C) = {(r + q(c − 1), qd) : (c, d) ∈ C}. By Lemma 1, if C is a cover of length
ℓ_r, then lift_{q,r}(C) is a set of classes with moduli q·mod(C) whose traces partition Λ_r, with the same hit
counts. The case (c, d) = (1, 1) says that the single class (r, q) has trace Λ_r, with ℓ_r points. Replacing c by
c + jd replaces A by A + jM, the same congruence, so the lift does not depend on the chosen representatives.

**Lemma 2 (assembly).** For each r ∈ [q] let F_r be a finite set of classes whose traces lie in Λ_r, are pairwise
disjoint, cover Λ_r, and have at least 2 points each. If all moduli occurring in F_1 ∪ … ∪ F_q are pairwise distinct,
then F_1 ∪ … ∪ F_q is a cover of length n. (Each x ∈ [n] lies in exactly one lane, hence in exactly one trace.) ∎

## 3. The two recursion steps

**Proposition 3 (N3 doubling).** Let a ≥ 3 and C ∈ N3(⌊a/2⌋). Then {(1, 2)} ∪ {(2c, 2d) : (c, d) ∈ C} ∈ N3(a).

*Proof.* Lemma 2 with q = 2: lane 1 carries the class (1, 2), with ⌈a/2⌉ ≥ 2 points; lane 2 carries lift_{2,2}(C). The
moduli are 2 and 2d with d ∈ mod(C). They are distinct, because d ≥ 2 gives 2d ≥ 4, and none is divisible by 3,
because 3 ∤ d. ∎

**Proposition 4 (M3 step).** Let n ≥ 6, C_M ∈ M3(⌈n/3⌉) and C_N ∈ N3(⌊(n + 1)/3⌋). Then

  {(3, 3)} ∪ {(3c − 1, 3d) : (c, d) ∈ C_N} ∪ {(3c − 2, 3d) : (c, d) ∈ C_M}  ∈  M3(n).

*Proof.* Lemma 2 with q = 3: lane 3 carries (3, 3), with ⌊n/3⌋ ≥ 2 points; lane 2 carries lift_{3,2}(C_N); lane 1
carries lift_{3,1}(C_M). The moduli fall into three groups: the modulus 3, with 3-adic valuation v_3 = 1; the moduli
3d with d ∈ mod(C_N), which have v_3 = 1 and are ≥ 6; and the moduli 3d′ with d′ ∈ mod(C_M), which have v_3 ≥ 2. The
three groups are pairwise disjoint, each is injectively indexed, and every modulus is divisible by 3. ∎

A naive lift of P covers would not work: a lifted P modulus 3d can have v_3 = 1 and collide with a lifted N3
modulus. The two families N3 and M3 are exactly what keeps the lanes' modulus sets disjoint at every level of the
recursion. The modulus 2 of an N3 cover becomes 6 after lifting, so the final cover never contains the modulus 2.

## 4. The finite hypothesis and the inductions

**(H)** Each of the following 351 files, in `results/P05/base/`, lists a cover of the stated length and family:
N3 for 41 ≤ a ≤ 81 (41 files), M3 for 109 ≤ n ≤ 326 (218 files), and P for 17 ≤ n ≤ 108 (92 files). The files have at
most 58 classes and moduli at most 279. The SHA-256 of the manifest (lines `FAM/nNNNN.json:<sha256>`, in that order)
is `f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`.

**Theorem A.** Assume (H). Then N3(a) ≠ ∅ for every a ≥ 41.

*Proof.* Strong induction. For 41 ≤ a ≤ 81 use (H). For a ≥ 82, ⌊a/2⌋ lies in [41, a − 1], so N3(⌊a/2⌋) ≠ ∅, and
Proposition 3 applies. ∎

**Theorem B.** Assume (H). Then M3(n) ≠ ∅ for every n ≥ 109.

*Proof.* Strong induction. For 109 ≤ n ≤ 326 use (H). For n ≥ 327, ⌈n/3⌉ lies in [109, n − 1], and
⌊(n + 1)/3⌋ ≥ ⌊n/3⌋ ≥ 109 ≥ 41. So M3(⌈n/3⌉) ≠ ∅ by induction, N3(⌊(n + 1)/3⌋) ≠ ∅ by Theorem A, and
Proposition 4 applies. ∎

**Main Theorem (candidate).** Assume (H). For every n ≥ 17 there is a cover of length n in which every modulus is
≥ 3, that is, an IRDCS of length n with minimum modulus ≥ 3. For every n ≥ 109 there is one in which every modulus is
divisible by 3.

*Proof.* For 17 ≤ n ≤ 108 use the P files of (H). For n ≥ 109, Theorem B gives an M3 cover, and M3(n) ⊆ P(n). ∎

*Remarks.* (1) The base ranges are sufficient, not minimal. Proposition 4 with the same lanes needs only
⌈n/3⌉ ≥ 109, which holds for n ≥ 325, so M3/325 and M3/326 are redundant; and N3(81) follows from N3(41) by using
lane 1 instead of lane 2. (2) The lower ends 41 and 109 cannot be lowered in this form of induction if the finite
non-existence results of §5 hold. For example, every length in [K, 3K − 3] must be a base for Theorem B's induction
with least length K, and 108, which has no M3 cover, lies there for 98 ≤ K ≤ 108. (3) Together with the complete
enumerations for n ≤ 16, the theorem gives: for n ≥ 1, an IRDCS of length n with minimum modulus ≥ 3 exists if and
only if n = 11 or n ≥ 17.

## 5. The stronger statement and the characterisation

Ten further certificates give M3(n) ≠ ∅ for 98 ≤ n ≤ 107. Conversely, M3(n) = ∅ for every n ≤ 97 and for n = 108.
This non-existence side is a `TWO_SOLVER_FINITE_RESULT`: OR-Tools CP-SAT and CaDiCaL agree (CaDiCaL with two
different encodings, and Kissat for n = 108). For n ≤ 97 an enumeration without SAT solvers agrees, and for n ≤ 49
there is a short hand proof. The mechanism of that proof: an M3 cover of length n restricts to covers of two of the
three lanes mod 3 (the third may carry only (r, 3)) with disjoint modulus sets. So we have the **candidate
characterisation**: for n ≥ 1, an IRDCS of length n with every modulus divisible by 3 exists if and only if n ≥ 98 and
n ≠ 108. No structural reason for the exception 108 (lanes 36, 36, 36) is known.

## 6. Explicit form and size

Unwinding gives N3(a) = {(2^{i−1}, 2^i) : 1 ≤ i ≤ j} ∪ {(2^j c, 2^j d) : (c, d) ∈ B(⌊a/2^j⌋)}, where j is least with
⌊a/2^j⌋ ≤ 81 and B denotes the base certificate. The M3 recursion has depth O(log n), and the covers have
O(log² n) classes: 61 classes at n = 10^3, 255 at n = 10^6, 495 at n = 10^9 and 37 722 at n = 10^100.

## 7. Verification

* **(H).** All 351 files were accepted by three verifiers in three languages: Python, C, and Rust (the last by a
  third author). They were also accepted by separate literal checkers, which check the family predicates. All 351
  certificates were regenerated from scratch in a clean clone without solution hints, and every regenerated one was
  accepted by four checkers. All checkers were written by instances of the same LLM.
* **Constructed covers.** These were checked against the definition for every n ≤ 10^5, and at n = 10^6, 10^7,
  5·10^7 and 10^8. The proof's own fixed rule was checked for every n ≤ 60 000.
* **The argument.** Five agent audits (lemmas, thresholds, reproduction, a standalone rewrite of the M3 statement,
  hidden assumptions) found no mathematical error. Their minor findings were applied as sentence-level fixes.

## 8. Caveats and prior art

* The theorem is conditional on (H). Checking (H) needs software, or tedious but elementary hand work: 351 covers,
  each with n ≤ 326 and at most 58 classes. Nothing is formalised.
* **Prior art.** MPS 2009 defined IRDCS, proved existence for n = 11 and all n ≥ 17, and asked whether the smallest
  modulus can be arbitrarily large and whether all moduli can be odd. Emanuel (2012) found odd IRDCS for
  83 ≤ n ≤ 101. A 2026 construction answered the "every modulus divisible by 4" question with one IRDCS of length 344,
  by lane lifting mod 4. A reading of the primary sources on 2026-09-25 (`research/PRIOR_ART_AUDIT_2026-09-25.md`)
  covered MPS 2009, MPS's IWOCA 2007 paper, Emanuel's 2011 thesis and the MathOverflow page. It found no statement of
  the Main Theorem, and Q2 is still open on MathOverflow. It confirmed that MPS already record the case "every modulus
  divisible by 3": two IRDCS of length 43 with disjoint modulus sets, lifted to lanes mod 3 with S(3, 0), give one of
  length 129 (2009 Open Problem (3), 2007 Open Problem (5)). Emanuel's thesis gives one of length 99. So the
  existence of *some* such IRDCS, and the one-step three-lane construction, are not new. What appears to be new is
  making that step recursive, via the families N3 and M3, at every length. Expert review is the remaining step before
  any public claim.
* The ingredients, lane lifting (for q = 3 already in MPS) and doubling (MPS 2009 §2), are standard. An expert may
  regard the 3-adic separation as routine.

**References.** G. Myerson, J. Poon, J. Simpson, *Incongruent restricted disjoint covering systems*, Discrete Math.
309 (2009) 4428–4434. G. Myerson, J. Poon, J. Simpson, *Computing incongruent restricted disjoint covering systems*,
Proc. IWOCA 2007, pp. 137–142. P. R. Emanuel, *Covering systems*, PhD thesis, Macquarie University, 2011.
P. R. Emanuel, *Odd incongruent restricted disjoint covering systems*, Integers 12 (2012). OEIS A123298.
MathOverflow question 462981 (G. Myerson's list of computational open problems).
`github.com/Aperturesurvivor/irdcs-divisible-by-4`. Repository documents: `research/P05_PROOF.md` (full proof draft,
§13 audit trail), `research/P05_M3_THEOREM.md` (the stronger statement), and the package `README.md` next to this note.
