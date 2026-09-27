# Interval exact covers with every modulus divisible by 3: a candidate theorem (standalone)

**Audit A4 of the P05 work, 2026-09-24.**

| item | label |
|---|---|
| Theorem M3 (§5) and its lemmas (§2–§4) | `PROOF_DRAFT`. Conditional only on the finite hypothesis (H) of §4. No independent human expert review yet. |
| The 269 certificate files of (H) | `VERIFIED_FINITE_RESULT`. This audit checked them with three programs, using six coverage-checking algorithms in total, and earlier reviewers checked them independently. The SHA-256 of every file is in Appendix A. |
| Non-existence for n ≤ 97 and n = 108 (§6) | `TWO_SOLVER_FINITE_RESULT` (OR-Tools CP-SAT and CaDiCaL). This audit reproduced it with its own encoding and with Kissat, and for n ≤ 97 also by a third method that uses no SAT solver. **Update 2026-09-27:** now a `DRAT_CERTIFIED_FINITE_RESULT`: DRAT proofs for every n = 3..97 and 108 (CaDiCaL 3.0.0; n = 108 also Kissat 4.0.4) were checked by drat-trim; the CNF reproduces this audit's encoding byte for byte and was checked against brute force for small n. The encoding itself remains trusted. See `research/P05_DRAT_CERTIFICATION_2026-09-27.md`. |
| Characterisation (§6.4) | **candidate characterisation**: conditional on (H) and on the finite non-existence result. |
| Novelty (§8) | `PARTIAL_PRIOR_ART`, resolved on 2026-09-25 from the primary sources (§8.4; `research/PRIOR_ART_AUDIT_2026-09-25.md`). Some IRDCS with every modulus divisible by 3 were known: n = 129 (Myerson–Poon–Simpson 2007 and 2009) and n = 99 (Emanuel 2011). The all-n statement (98 ≤ n ≤ 107 and n ≥ 109) and the characterisation appear in no source read. |
| Publication status | secondary result; not publication-ready as a characterisation (its non-existence side has no archived proof certificates). The P05 Main Theorem itself is `EXPERT_REVIEW_READY` (2026-09-26). Historical label: `NOT_READY_FOR_PUBLIC_SOLVED_CLAIM` (the same as for the P05 Main Theorem of `research/P05_PROOF.md`; see also the package `results/P05/2026-09-24_candidate/`) |

Nothing in this document is `SOLVED`, and nothing is claimed to be novel unconditionally. We call the main statement a
**candidate theorem**.

This file was re-derived from the definitions. It does not copy the text of `research/P05_PROOF.md` (the P05 proof
draft). It uses the same certificate files and the same recursion, so it is not independent of that draft in *content*.
It adds three things: the converse half of the lane lemma (Lemma 3(b)), the non-existence side of the question (§6), and a
novelty search aimed at the divisibility-by-3 statement (§8).

---

## 0. The statement

**Candidate Theorem M3.** Assume the finite hypothesis (H) of §4. Then for every integer n with

  98 ≤ n ≤ 107  or  n ≥ 109

there is an IRDCS of length n in which **every modulus is divisible by 3**. That is, there are congruences
x ≡ a_i (mod m_i), i = 1, …, k, such that:

* the moduli m_1, …, m_k are pairwise distinct and all divisible by 3;
* every integer x with 1 ≤ x ≤ n satisfies exactly one of the congruences;
* every congruence is satisfied by at least two integers of [1, n].

The part n ≥ 109 needs only the 259 files (H-N) and (H-M). The part 98 ≤ n ≤ 107 needs only the 10 files (H-M').

**Candidate characterisation (§6.4).** Assume also the finite non-existence result (F) of §6. Then an IRDCS of length n
with every modulus divisible by 3 exists **if and only if n ∈ [98, 107] or n ≥ 109**. In other words, the set of such
lengths is {n ≥ 98} \ {108}.

Since every positive multiple of 3 is at least 3, Theorem M3 also gives IRDCS with minimum modulus ≥ 3 for every n ≥ 109.
This is the n ≥ 109 half of the P05 candidate theorem (MathOverflow Q2).

---

## 1. Definitions

Throughout, all letters denote integers and [n] = {1, 2, …, n}.

**Classes and traces.** A *class* is a pair (a, m) with m ≥ 1 and 1 ≤ a ≤ m. It stands for the congruence x ≡ a (mod m),
and every congruence has exactly one such representative. The *trace* of (a, m) on [n] is

  T_n(a, m) = {x ∈ [n] : m divides x − a} = {a, a + m, a + 2m, …} ∩ [n].

The second description holds because a is the least positive integer in its residue class. The *hit count* is
|T_n(a, m)|, which equals ⌊(n − a)/m⌋ + 1 when a ≤ n. In particular **|T_n(a, m)| ≥ 2 if and only if a + m ≤ n.**

**Weak IRDCS and IRDCS.** A *weak IRDCS of length n* is a finite set K of classes such that

* (W1) the moduli of the classes in K are pairwise distinct;
* (W2) the traces T_n(κ), κ ∈ K, partition [n], so every x ∈ [n] lies in exactly one of them;
* (W3) every trace has at least two elements.

An *IRDCS of length n* is a weak IRDCS of length n in which every modulus is at least 2. We write mod(K) for the set of
moduli of K. By (W1), |mod(K)| = |K|.

**Observation 1.1 (modulus 1).** If a weak IRDCS K of length n contains a class of modulus 1, then that class is (1, 1),
whose trace is all of [n]. By (W2), K = {(1, 1)}, and by (W3), n ≥ 2. Conversely, {(1, 1)} is a weak IRDCS of every length
n ≥ 2. So the weak IRDCS of length n are exactly the IRDCS of length n together with {(1, 1)} (the latter only when n ≥ 2).

**Agreement with the literature.** Myerson, Poon and Simpson (Discrete Math. 309 (2009) 4428–4434) define an
*incongruent restricted disjoint covering system* (IRDCS) on [1, n] as a set of congruence classes with distinct moduli, such
that each integer of [1, n] is in exactly one class and each class contains at least two members of [1, n]. Replacing
each congruence by its representative in [1, m] turns this into the definition above. (Moduli are ≥ 2 there; with distinct
moduli, "incongruent" is automatic.) The same definition is used by OEIS A123298, whose example for n = 11 is the
sequence 6, 9, 3, 4, 5, 3, 6, 4, 3, 5, 9: position x shows the modulus of the class containing x.

**Families.** For n ≥ 1 let

* **M3(n)** be the set of IRDCS of length n in which **every** modulus is divisible by 3;
* **N3(n)** be the set of IRDCS of length n in which **no** modulus is divisible by 3. Modulus 2 is allowed here.

Let **E** be the set of lengths L for which an IRDCS of length L exists. Myerson–Poon–Simpson give existence for L = 11
and every L ≥ 17. A123298 lists zero IRDCS for the other lengths. Together, E = {11} ∪ {L ≥ 17}. This audit re-checked the finite part, E ∩ [1, 33] = {11} ∪ [17, 33], by exhaustive enumeration (§6.3).

---

## 2. Lanes

Fix q ≥ 2 and n ≥ q. For r ∈ [q] put

  Λ_r = {x ∈ [n] : x ≡ r (mod q)},  ℓ_r = ℓ_r(n, q) = ⌊(n − r)/q⌋ + 1,  φ_r(t) = r + q(t − 1).

**Lemma 1 (lanes).**

* (a) φ_r is an increasing bijection from [ℓ_r] onto Λ_r.
* (b) Λ_1, …, Λ_q partition [n].
* (c) Write n = qk + s with 0 ≤ s < q. Then ℓ_r = k + 1 for r ≤ s and ℓ_r = k for r > s. In particular
  ⌊n/q⌋ ≤ ℓ_r ≤ ⌈n/q⌉, and all ℓ_r ≥ 1.
  * For q = 2: ℓ_1 = ⌈n/2⌉ and ℓ_2 = ⌊n/2⌋.
  * For q = 3: ℓ_1 = ⌈n/3⌉, ℓ_2 = ⌊(n + 1)/3⌋ and ℓ_3 = ⌊n/3⌋.

*Proof.*

(a) Let t ∈ [ℓ_r]. Then φ_r(t) ≥ r ≥ 1 and φ_r(t) ≤ r + q⌊(n − r)/q⌋ ≤ n. Also φ_r(t) ≡ r (mod q). So φ_r maps [ℓ_r] into
Λ_r, and it is strictly increasing. Conversely let x ∈ Λ_r. Then x − r = qj for some integer j. Since x ≥ 1 and r ≤ q,
qj ≥ 1 − q > −q, so j ≥ 0. Since x ≤ n, j ≤ (n − r)/q, so j ≤ ⌊(n − r)/q⌋. Hence t = j + 1 ∈ [ℓ_r] and φ_r(t) = x.

(b) Every integer is congruent mod q to exactly one r ∈ [q].

(c) We have (n − r)/q = k + (s − r)/q. If r ≤ s, then 0 ≤ (s − r)/q < 1, so ℓ_r = k + 1. If r > s, then
−1 ≤ (s − r)/q < 0, so ℓ_r = k. Since n ≥ q, k ≥ 1.

For q = 3, n = 3k + s: ⌈n/3⌉ = k + [s ≥ 1], ⌊(n + 1)/3⌋ = k + [s ≥ 2] and ⌊n/3⌋ = k. These agree with ℓ_1, ℓ_2 and ℓ_3.
Here [P] is 1 if P holds and 0 otherwise. The case q = 2 is the same computation. ∎

For a class κ = (c, d) and r ∈ [q], define the *lift*

  λ_r(c, d) = (r + q(c − 1), qd),  and  λ_r(K) = {λ_r(κ) : κ ∈ K} for a set K of classes.

For q = 2: λ_1(c, d) = (2c − 1, 2d) and λ_2(c, d) = (2c, 2d).
For q = 3: λ_1(c, d) = (3c − 2, 3d), λ_2(c, d) = (3c − 1, 3d) and λ_3(c, d) = (3c, 3d).

**Lemma 2 (lane lemma).** Let q ≥ 2, n ≥ q, r ∈ [q] and ℓ = ℓ_r(n, q).

* (a) For every class (c, d), λ_r(c, d) is a class, and **T_n(λ_r(c, d)) = φ_r(T_ℓ(c, d))**. In particular the two traces
  have the same number of elements, and the trace of λ_r(c, d) lies inside the lane Λ_r.
* (b) Let (A, D) be a class with q | D and A ≡ r (mod q). Then (A, D) = λ_r(c, d) for exactly one class (c, d), namely
  d = D/q and c = (A − r)/q + 1.
* (c) Let (A, D) be a class with q | D, and let r' ∈ [q] satisfy A ≡ r' (mod q). Then T_n(A, D) ⊆ Λ_{r'}.

*Proof.*

(c) If x ∈ T_n(A, D), then q | D | x − A, so x ≡ A ≡ r' (mod q).

(a) Put (A, D) = λ_r(c, d) = (r + q(c − 1), qd). Then A ≥ r ≥ 1 and A ≤ q + q(c − 1) = qc ≤ qd = D, so (A, D) is a class.
Also A ≡ r (mod q), so by (c) every element of T_n(A, D) lies in Λ_r. Every element of Λ_r is φ_r(t) for a unique t ∈ [ℓ]
(Lemma 1(a)). For such t,

  φ_r(t) − A = q(t − c),  and  qd | q(t − c)  ⟺  d | t − c.

So φ_r(t) ∈ T_n(A, D) exactly when t ∈ T_ℓ(c, d). The cardinalities agree because φ_r is injective.

(b) Put d = D/q ≥ 1 and j = (A − r)/q, an integer because A ≡ r (mod q). From A ≥ 1 and r ≤ q we get
A − r ≥ 1 − q > −q, so j ≥ 0. From A ≤ D = qd and r ≥ 1 we get A − r ≤ qd − 1 < qd, so j ≤ d − 1. Hence c = j + 1
satisfies 1 ≤ c ≤ d, so (c, d) is a class, and λ_r(c, d) = (r + qj, qd) = (A, D). The map λ_r is injective, which gives
uniqueness. ∎

**Lemma 3 (lane decomposition).** Let q ≥ 2, n ≥ q and ℓ_r = ℓ_r(n, q) for r ∈ [q].

* **(a) Assembly.** Let K_1, …, K_q be weak IRDCS of lengths ℓ_1, …, ℓ_q whose modulus sets mod(K_1), …, mod(K_q) are
  pairwise disjoint. Then

    C = λ_1(K_1) ∪ λ_2(K_2) ∪ … ∪ λ_q(K_q)

  is an IRDCS of length n, every modulus of C is divisible by q, and |C| = |K_1| + … + |K_q|.
* **(b) Decomposition.** Conversely, let C be an IRDCS of length n in which every modulus is divisible by q. For r ∈ [q]
  put K_r = {κ : λ_r(κ) ∈ C}. Then each K_r is a weak IRDCS of length ℓ_r, the sets mod(K_r) are pairwise disjoint, and
  C = λ_1(K_1) ∪ … ∪ λ_q(K_q).
* **(c) Consequence.** An IRDCS of length n with every modulus divisible by q exists if and only if there are weak IRDCS
  K_r of lengths ℓ_r (r ∈ [q]) with pairwise disjoint modulus sets. In any such tuple, at most one K_r is {(1, 1)}. So at
  least q − 1 of the K_r are IRDCS, and at least q − 1 of the lane lengths ℓ_r lie in E.

*Proof.*

(a) *Moduli.* The moduli of λ_r(K_r) are q·mod(K_r). Multiplication by q is injective. The moduli are pairwise distinct
within one K_r by (W1), and they are disjoint across different r by hypothesis. So the moduli of C are pairwise distinct.
Each is q·d with d ≥ 1, so each is divisible by q and at least 2. The same injectivity gives |C| = Σ|K_r|.

*Partition.* By (W2) for K_r, the traces of the classes of K_r partition [ℓ_r]. By Lemma 2(a) and Lemma 1(a), their images
under the bijection φ_r, which are the traces of the classes of λ_r(K_r), partition Λ_r. The lanes Λ_r partition [n]
(Lemma 1(b)). So the traces of all classes of C partition [n].

*Hits.* Lemma 2(a) preserves hit counts, so (W3) carries over.

(b) Let (A, D) ∈ C. Then q | D. Let r ∈ [q] with A ≡ r (mod q). By Lemma 2(b), (A, D) = λ_r(κ) for a unique class κ, and
κ ∈ K_r by definition. Hence C = ∪_r λ_r(K_r).

Fix r. The traces of the classes of C partition [n]. By Lemma 2(c), those of the classes in λ_r(K_r) lie in Λ_r, and all
other traces lie in other lanes, so they miss Λ_r. Hence the traces of λ_r(K_r) partition Λ_r. Pulling back along φ_r
(Lemma 2(a)), the traces of K_r partition [ℓ_r] and have the same sizes, so they satisfy (W2) and (W3).

For (W1) and disjointness: if two classes (c, d) ∈ K_r and (c', d') ∈ K_{r'} are different and d = d', then their lifts are
different classes of C with the same modulus qd. That contradicts (W1) for C. So the d are distinct within each K_r and the
sets mod(K_r) are pairwise disjoint.

(c) The equivalence is (a) together with (b). The only weak IRDCS with 1 in its modulus set is {(1, 1)} (Observation 1.1).
By disjointness, at most one K_r has 1 in its modulus set. Every other K_r is an IRDCS of length ℓ_r, so ℓ_r ∈ E. ∎

*Remark.* Part (a) is the "lane lifting" used in the published solution of the divisible-by-4 question (§7.2), where
N = 4p + r + 1 in 0-based notation. Part (b), the converse, is what turns the non-existence question into a statement
about modulus sets of shorter IRDCS (§6.3).

---

## 3. The two recursion steps

**Lemma 4 (N3 doubling).** Let a ≥ 2 with ⌈a/2⌉ ≥ 2, and let C ∈ N3(⌊a/2⌋). Then

  𝔇(C) = {(1, 2)} ∪ {(2c, 2d) : (c, d) ∈ C}  ∈  N3(a).

*Proof.* Apply Lemma 3(a) with q = 2 and n = a:

* K_1 = {(1, 1)} is a weak IRDCS of length ℓ_1 = ⌈a/2⌉ ≥ 2;
* K_2 = C is an IRDCS of length ℓ_2 = ⌊a/2⌋.

The modulus sets {1} and mod(C) are disjoint, because every modulus of C is at least 2. The lifts are
λ_1(1, 1) = (1, 2) and λ_2(c, d) = (2c, 2d). So 𝔇(C) is an IRDCS of length a. Its moduli are 2 and 2d with d ∈ mod(C).
3 does not divide 2, and since gcd(2, 3) = 1 and 3 ∤ d, 3 does not divide 2d either. ∎

**Lemma 5 (M3 step).** Let n ≥ 3 and put ℓ_1 = ⌈n/3⌉, ℓ_2 = ⌊(n + 1)/3⌋ and ℓ_3 = ⌊n/3⌋. Assume ℓ_3 ≥ 2,
C_M ∈ M3(ℓ_1) and C_N ∈ N3(ℓ_2). Then

  𝔖(C_M, C_N) = {(3, 3)} ∪ {(3c − 2, 3d) : (c, d) ∈ C_M} ∪ {(3c − 1, 3d) : (c, d) ∈ C_N}  ∈  M3(n).

*Proof.* Apply Lemma 3(a) with q = 3 and K_1 = C_M, K_2 = C_N, K_3 = {(1, 1)}. The lane lengths are those of Lemma 1(c),
and K_3 is a weak IRDCS because ℓ_3 ≥ 2. The three modulus sets are pairwise disjoint:

* every element of mod(C_M) is divisible by 3, and no element of mod(C_N) is;
* 1 lies in neither set, because all moduli of an IRDCS are ≥ 2.

The lifts are λ_1(c, d) = (3c − 2, 3d), λ_2(c, d) = (3c − 1, 3d) and λ_3(1, 1) = (3, 3). Lemma 3(a) says that every
modulus of the result is divisible by 3. ∎

*Remarks.*

1. **3-adic view.** In 𝔖(C_M, C_N) the modulus 3 has 3-adic valuation 1. The moduli 3d with d ∈ mod(C_N) have valuation
   exactly 1 and are ≥ 6. The moduli 3d with d ∈ mod(C_M) have valuation ≥ 2. The three groups are therefore visibly
   disjoint.
2. **What is really needed.** Lemma 5 needs only disjointness of mod(C_M) and mod(C_N). The partition of the positive
   integers into "divisible by 3" and "not divisible by 3" makes this disjointness automatic, and **both families are
   closed under a recursion**: M3 under Lemma 5, and N3 under Lemma 4. This is the whole idea.
3. **The final cover never uses modulus 2.** Modulus 2 occurs inside N3 covers, via Lemma 4, but after lifting by λ_2 it
   becomes 6.

---

## 4. The finite hypothesis (H)

(H) is the conjunction of the following three statements about files in the repository (paths relative to
`/home/user/Agentic_maths`):

| part | statement | files | count |
|---|---|---|---|
| **(H-N)** | for 41 ≤ a ≤ 81, the file lists a member of N3(a) | `results/P05/base/N3/n0041.json` … `n0081.json` | 41 |
| **(H-M)** | for 109 ≤ n ≤ 326, the file lists a member of M3(n) | `results/P05/base/M3/n0109.json` … `n0326.json` | 218 |
| **(H-M')** | for 98 ≤ n ≤ 107, the file lists a member of M3(n) | `results/P05/base/M3/n0098.json` … `n0107.json` | 10 |

Each file is a JSON object with fields `n`, `family` (`"N3"` or `"M3"`) and `classes`, a list of pairs [a, m]. "Lists a
member" means all of the following:

* `n` and `family` match the file name and directory;
* the pairs, read as classes, satisfy (W1)–(W3) for length n;
* every m is ≥ 2;
* every m is not divisible by 3 (N3) or is divisible by 3 (M3).

In all 269 files every pair already satisfies 1 ≤ a ≤ m.

**Hashes.** Appendix A lists the SHA-256 of every file in `sha256sum -c` format. Manifests: form the text consisting of one
line `<FAM>/nNNNN.json:<sha256 of the file>` followed by `\n` per file, in the order stated, and take its SHA-256.

| manifest | files, in this order | SHA-256 |
|---|---|---|
| (H-N) | N3 41..81 | `e536f352cbe77c17caddcded9205477e4824c45ca5ac765bef2bae3f2c86bc9c` |
| (H-M) | M3 109..326 | `79ca0368fd735f4b1434c458807cedbdf37a70d7c9eafff244731e647e6ddafd` |
| (H-M') | M3 98..107 | `7b1a9a6aceff320b842712a8ffb758ad19135ebf278a209dd44a9f72b3066937` |
| **n ≥ 109 part: (H-N) + (H-M), 259 files** | N3 41..81, then M3 109..326 | **`b3ffefdee99323a39a031a1705a7d24c48afd01a4e45bfa22b8a086a278ccca8`** |
| **whole statement: 269 files** | N3 41..81, then M3 98..107, then M3 109..326 | **`a4a2362c1460f59481a94cc3bf7988a0545cdc4f12e080a1cdeafd1524f9b664`** |

For cross-reference, this audit also recomputed the manifest of the 351-file hypothesis of `research/P05_PROOF.md` §11.2
(N3 41..81, M3 109..326, P 17..108). It is `f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`, equal to
the value recorded there. The certificate files were last changed in commit `56226f5` (2026-09-23 23:17 UTC); the
repository HEAD at the time of this audit is `cbe07b6`. Every file hash also equals the `cert_sha256` of a `SAT` line in
`results/P05/ledger.jsonl`.

**How (H) was checked (this audit, 2026-09-24, plus earlier independent runs).** All of the following accept all 269 files:

1. `deps_check.py` (written for this audit; Appendix B). It uses two algorithms per file: a literal count of
   (x − a) mod m over all x and all classes, and an arithmetic check (least point s = (a − 1) mod m + 1, hit count
   ⌊(n − s)/m⌋ + 1, array marking, and Σ hits = n). It also checks the fields, integer entries, m ≥ 2, distinct moduli and
   the family predicate.
2. `m3_indep.py` (Appendix B). Its literal definition check runs directly on every M3 certificate, because M(n) is the
   certificate for n ≤ 326, and on every N3 certificate, because N(a) is the certificate for a ≤ 81. It also checks the
   decomposition of Lemma 3(b) on each of the 228 M3 files.
3. The third-party Rust verifier `verifiers/p05_verify_rs` (source `src/main.rs`, SHA-256
   `8dd1da5cf35eee1159cce57f3e6d2a61d247e44650a6175fde4858490597f3a1`), built here into a scratch target directory. It was run with
   `--family-check --path-check --require-normalized --methods-required 3`, so all three of its coverage algorithms had to
   agree (array, CRT pairwise, literal). Result: `certificates=269 accept=269`.
4. Earlier, independently: the P05 proof writer's three paths (§11.2 of `P05_PROOF.md`, covering the 259 files of the
   n ≥ 109 part) and reviewer R3's run over all 622 base certificates. The 622 include M3 98..107.

---

## 5. The inductions

**Theorem N (3-free IRDCS).** Assume (H-N). Then N3(a) ≠ ∅ for every a ≥ 41.

*Proof.* We use strong induction on a.

* *Base, 41 ≤ a ≤ 81.* (H-N).
* *Step, a ≥ 82.* Put b = ⌊a/2⌋. Then b ≥ 41 because a ≥ 82, and b ≤ a/2 < a. Also ⌈a/2⌉ ≥ b ≥ 2. By the induction
  hypothesis there is C ∈ N3(b), and Lemma 4 gives 𝔇(C) ∈ N3(a). ∎

The base range is exact for this step: ⌊a/2⌋ ≥ 41 holds if and only if a ≥ 82, and ⌊81/2⌋ = 40. (This is exact for
Lemma 4, which recurses on lane 2. With the other lane, N3(81) = {(2, 2)} ∪ λ_1(N3(41)) for q = 2, since the lanes of 81
have lengths 41 and 40; so N3 bases on [41, 80] would also suffice. Audit A2, finding A2-1.)

**Theorem M (all moduli divisible by 3, n ≥ 109).** Assume (H-N) and (H-M). Then M3(n) ≠ ∅ for every n ≥ 109.

*Proof.* We use strong induction on n.

* *Base, 109 ≤ n ≤ 326.* (H-M).
* *Step, n ≥ 327.* Let ℓ_1 = ⌈n/3⌉, ℓ_2 = ⌊(n + 1)/3⌋ and ℓ_3 = ⌊n/3⌋. Then:
  * ℓ_3 ≥ ⌊327/3⌋ = 109 ≥ 2;
  * ℓ_2 ≥ ℓ_3 ≥ 109 ≥ 41, so Theorem N gives C_N ∈ N3(ℓ_2). This does not use the induction hypothesis;
  * ℓ_1 ≥ ℓ_3 ≥ 109, and ℓ_1 ≤ (n + 2)/3 < n because n > 1. So the induction hypothesis gives C_M ∈ M3(ℓ_1).

  Lemma 5 gives 𝔖(C_M, C_N) ∈ M3(n). ∎

The step is stated for n ≥ 327 because ⌊n/3⌋ ≥ 109 holds if and only if n ≥ 327; then every lane has length ≥ 109.
Lemma 5 itself needs less: ℓ_1 = ⌈n/3⌉ ≥ 109 (and ℓ_1 < n), ℓ_2 ≥ 41 and ℓ_3 ≥ 2. These hold for every n ≥ 325; the
lanes are (109, 108, 108) at n = 325 and (109, 109, 108) at n = 326. So the base range [109, 326] = [K, 3K − 1] with
K = 109 is **sufficient but not minimal**: [109, 324] = [K, 3K − 3] would do, and M3/325 and M3/326 are redundant.
(Correction from audit A2, finding A2-2, which built M3(325) and M3(326) this way and checked them. An earlier version
of this sentence called the range exact.)

**Candidate Theorem M3 (restated).** Assume (H). Then M3(n) ≠ ∅ for n ∈ [98, 107] (by (H-M') directly) and for every
n ≥ 109 (by Theorem M).

**Explicit form and size.** Unwinding the recursion gives an explicit cover for every n ≥ 109:

  M(n) = certificate for n ≤ 326,  M(n) = 𝔖(M(⌈n/3⌉), N(⌊(n + 1)/3⌋)) for n ≥ 327,

where N(a) is the certificate for a ≤ 81 and 𝔇(N(⌊a/2⌋)) for a ≥ 82. The recursion has depth O(log n) and each level adds
O(log n) classes, so M(n) has O(log² n) classes. The class counts found in this audit are:

| n | 10^5 | 3^11 | 10^6 | 3^13 | 10^7 |
|---|---|---|---|---|---|
| classes | 184 | 200 | 255 | 264 | 328 |

These agree with the counts given in `P05_PROOF.md` §9 for 10^5 and 10^6.

**Computational sanity checks of §2–§5** (this audit, `m3_indep.py`, Appendix B). All of the following passed:

* lane-length formulas checked against direct counting for q ∈ {2, 3} and n < 3000;
* the closed forms for q = 2, 3 and the step inequalities of Theorems N and M checked for all n < 2·10^5;
* Lemma 2(a) checked on 20 000 random instances;
* the construction M(n), checked against the literal definition, for every n ∈ [98, 107] ∪ [109, 1500];
* M(n) checked by an array method for every n ∈ [1501, 30000] and at the nine spot values 10^5, 3^11 − 1, 3^11, 3^11 + 1,
  2·3^11 + 1, 10^6, 3^13, 10^7 and 10^7 + 1;
* N(a) checked against the literal definition for every a ∈ [41, 1000];
* Lemma 3(b) checked on every M3 certificate: each splits into three lane weak-IRDCS with pairwise disjoint modulus sets;
* mutated covers (a class dropped, a residue shifted, a modulus changed, a class with fewer than 2 hits added) rejected
  by both checkers.

Reviewer R3 had already checked the constructed covers for all n ∈ [17, 30000] and at sizes up to 10^8, with the Rust
verifier.

**Example (n = 98, the smallest length with an M3 cover).** The certificate `M3/n0098.json` has 20 classes, with moduli

  3, 6, 12, 18, 24, 27, 30, 33, 36, 39, 42, 45, 48, 51, 54, 63, 66, 69, 72, 75.

By Lemma 3(b) it splits into three lane pieces:

| lane | length | piece | moduli d of the piece |
|---|---|---|---|
| 1 | 33 | an IRDCS of length 33 | {2, 8, 10, 12, 16, 18, 22, 24} |
| 2 | 33 | an IRDCS of length 33 | {4, 6, 9, 11, 13, 14, 15, 17, 21, 23, 25} |
| 3 | 32 | {(1, 1)} (the class (3, 3)) | {1} |

So this cover is exactly "two IRDCS of length 33 with disjoint modulus sets, plus the class (3, 3)".

---

## 6. The non-existence side and the candidate characterisation

### 6.1 What is claimed

**(F)** For every n ≤ 97 and for n = 108, M3(n) = ∅.

**Label: `TWO_SOLVER_FINITE_RESULT`.** Two different solvers found (F): OR-Tools CP-SAT and CaDiCaL. This audit reproduced
it with its own CNF encoding, with CaDiCaL 1.9.5 and with Kissat 4.0.4. For n ≤ 97 it also reproduced it with a third
method that uses no SAT solver. No solver produced a proof certificate (DRAT/LRAT) that was checked, so (F) is not a
certified proof. **(F) is not used in the proof of Theorem M3.** It is used only in the characterisation of §6.4 and in the
remarks on the base ranges.

### 6.2 Sources of (F)

| # | method | range with M3(n) = ∅ | where |
|---|---|---|---|
| 1 | OR-Tools CP-SAT 9.15.6755, 2 workers, exact model of `src/p05/base_search.py` | 17 ≤ n ≤ 97 and n = 108: status `INFEASIBLE`, 82 lines | `results/P05/ledger.jsonl` (commit `6fc0139`, 2026-09-23 22:03–22:05 UTC) |
| 2 | Reviewer R2: pysat + CaDiCaL 1.5.3. Variables are indexed by residue and "exactly one" uses sequential-counter encodings; the model is re-checked literally. | 3 ≤ n ≤ 97 and n = 108 UNSAT. SAT for 98..107 and 109. | scratch `r2/sat_family.py`, `r2/m3_sat.jsonl` |
| 3 | This audit: its own CNF (`m3_sat_own.py`, Appendix B), one variable per class (s, m) with 3 \| m and s + m ≤ n, plain pairwise at-most-one clauses, solved with CaDiCaL 1.9.5 via pysat 1.9.dev15 | 3 ≤ n ≤ 97 and n = 108 UNSAT. For 3 ≤ n ≤ 5 some x has no admissible class, which gives an empty clause. SAT for 98..107, with the model re-checked literally. | scratch `a4/sat_cadical195_n3_89.log`, `a4/sat_cadical195_n90_107.log`, `a4/sat_cadical195_n108.log` (05:21–05:26 UTC) and a fresh re-run `a4/run2/sat_cadical195_n90_108.log` (12:15–12:22 UTC). The CNF hashes and statuses were identical in both runs. |
| 4 | This audit: the same CNF for n = 108 (SHA-256 `8837513649522c739d5e6d14e5632e64b220de1cf0b1c57c59aa6fd40fbe4a98`, 972 variables, 55 089 clauses), solved with Kissat 4.0.4 | n = 108 UNSAT, 482 s | scratch `a4/sat_kissat404_n108.log` |
| 5 | This audit: lane-mask method, §6.3. No SAT solver is involved. | 3 ≤ n ≤ 97 (and, as a positive control, M3 ≠ ∅ found at n = 98 and 99) | scratch `a4/m3_lane_masks.py`, `a4/masks/` |

For n ≤ 2 there is nothing to check: a class with two hits needs a + m ≤ n with a ≥ 1 and m ≥ 2, so n ≥ 3.

The CaDiCaL times for n = 108 were 289 s and 303 s. The times for n = 90..97 grew from 3 s to 24 s. For n = 98..107 the
satisfying assignment was found in at most 16 s.

### 6.3 A structural proof of (F) for n ≤ 49, and the third method for n ≤ 97

By Lemma 3(c) with q = 3, M3(n) ≠ ∅ for n ≥ 3 if and only if there are weak IRDCS of the three lane lengths
(⌈n/3⌉, ⌊(n + 1)/3⌋, ⌊n/3⌋) with pairwise disjoint modulus sets, and **at least two lanes must carry genuine IRDCS**.

**Proposition 6.1.** Assume the two small finite facts

* (E16) E ∩ [1, 16] = {11};
* (U11) both IRDCS of length 11 (the example of §1 and its reversal) have the modulus set {3, 4, 5, 6, 9}.

Then M3(n) = ∅ for every n ≤ 49.

*Proof.* For n ≤ 2 see §6.2. Let 3 ≤ n ≤ 49. The lane lengths satisfy ℓ_2, ℓ_3 ≤ ⌊50/3⌋ = 16 and differ from each other and
from ℓ_1 by at most 1. By Lemma 3(c), two lanes carry IRDCS, so their lengths lie in E. At least one of these two lanes is
lane 2 or lane 3, so its length is in E ∩ [1, 16] = {11}. Then every lane length lies in {10, 11, 12}, so both genuine
lanes have length 11. By (U11) both have modulus set {3, 4, 5, 6, 9}, which contradicts disjointness. ∎

(E16) and (U11) are finite facts. They appear in Myerson–Poon–Simpson and in A123298, and this audit re-checked them with two
independent exhaustive enumerators (below).

**Third method for n ≤ 97 (lane masks).** By Lemma 3(c), M3(n) ≠ ∅ if and only if one can choose, for r = 1, 2, 3, a set
D_r ∈ 𝓕(ℓ_r) such that D_1, D_2, D_3 are pairwise disjoint. Here 𝓕(L) is the family of modulus sets of IRDCS of length L,
plus the set {1} when L ≥ 2. For n ≤ 97 every lane has length ≤ 33. The program `irdcs_masks.c` (Appendix B) enumerates
**every** IRDCS of length L ≤ 33 and outputs the set of distinct modulus sets as bitmasks.

How the enumerator works:

* it branches on the least uncovered point x;
* every point below x is already covered by another class, so the class through x has x as its least point in
  [1, L]; this forces m ≥ x;
* it needs a second point, which forces x + m ≤ L;
* so the class is {x, x + m, …} ∩ [1, L], and it must avoid the covered points.

Each IRDCS is produced exactly once. The program `m3_lane_masks.py` then decides the disjoint-triple question for every n
from 3 up to the largest n whose lanes are all ≤ 33.

Checks of the enumerator:

* its counts of IRDCS for L = 11 and L = 17..22 (2; 4, 6, 18, 14, 26, 84) equal the A123298 values shown in the search
  snippet (§8);
* its counts for every L = 2..33 equal those of reviewer R2's independently written C enumerator `r2/enum_x.c`, run with
  minimum modulus 2 and minimum hits 2. That run took 1252 s for L = 28..33 (scratch `a4/run2/r2_enum_counts_*.txt`), and
  L = 33 gives 25 384 in both;
* it gives zero IRDCS for L ∈ [2, 10] ∪ [12, 16], which is (E16);
* the unique modulus set at L = 11 is {3, 4, 5, 6, 9}, which is (U11).

Enumeration results. The column "IRDCS" counts every IRDCS of length L; "modulus sets" counts the distinct modulus
sets among them. Only lengths with at least one IRDCS are listed; for 2 ≤ L ≤ 33 all other lengths have none.

| L | IRDCS | modulus sets |
|---|---|---|
| 11 | 2 | 1 |
| 17 | 4 | 2 |
| 18 | 6 | 3 |
| 19 | 18 | 9 |
| 20 | 14 | 4 |
| 21 | 26 | 9 |
| 22 | 84 | 32 |
| 23 | 88 | 32 |
| 24 | 46 | 14 |
| 25 | 176 | 53 |
| 26 | 380 | 119 |
| 27 | 812 | 250 |
| 28 | 844 | 275 |
| 29 | 1770 | 569 |
| 30 | 2164 | 533 |
| 31 | 5554 | 1242 |
| 32 | 9244 | 2041 |
| 33 | 25384 | 5106 |

L = 2..32 was enumerated twice, at 05:26–05:34 UTC and again at 12:29–12:37 UTC (440 s), with byte-identical outputs. L = 33 was enumerated
once, at 12:15–12:27 UTC (733 s).

**Result of `m3_lane_masks.py 33`:**

* for every 3 ≤ n ≤ 97 there is no pairwise disjoint triple, so **M3(n) = ∅ for 3 ≤ n ≤ 97**. This is a third
  derivation of (F) on that range, and it is structurally different from methods 1–4;
* positive control: triples exist at n = 98, lanes (33, 33, 32), and at n = 99, lanes (33, 33, 33). The n = 98 triple is
  exactly the lane split of the certificate shown in §5.

A sharper by-product of the enumeration is the following.

**Proposition 6.2 (conditional on the enumeration).** Among all IRDCS of lengths ≤ 33, two IRDCS whose lengths differ
by at most 1 and whose modulus sets are disjoint exist **only for the pair of lengths (33, 33)**. The complete list of
length pairs L_1 ≤ L_2 ≤ 33 that admit two IRDCS with disjoint modulus sets is:

(11,29), (11,30), (11,31), (11,32), (11,33), (21,31), (21,32), (21,33), (22,31), (22,32), (22,33), (23,31), (23,32), (23,33), (25,33), (27,33), (28,33), (29,33), (33,33).

*Consequence.* Let 3 ≤ n ≤ 97. Then ℓ_1 = ⌈n/3⌉ ≤ 33 and ℓ_2 = ⌊(n + 1)/3⌋ ≤ 32. Of the two lanes that must carry IRDCS with disjoint modulus sets
(Lemma 3(c)), at least one is lane 2 or lane 3, so it has length ≤ 32. The two lengths differ by at most 1. So they are
not (33, 33), and M3(n) = ∅. This explains the threshold 98: n = 98 is the first length with two lanes of length 33.
(The threshold 108 has no such simple explanation. There the lanes are (36, 36, 36), and the only evidence is methods
1–4.)

### 6.4 The candidate characterisation

**Candidate characterisation.** Assume (H) and (F). Then

  M3(n) ≠ ∅  ⟺  n ∈ [98, 107] or n ≥ 109.

*Proof.* "⇐" is Theorem M3. "⇒" is (F). ∎

Status: the "⇐" direction is a `PROOF_DRAFT` conditional on the `VERIFIED_FINITE_RESULT` (H). The "⇒" direction is a
`TWO_SOLVER_FINITE_RESULT`, reproduced as described above. For n ≤ 49 it has a short human-checkable proof from (E16) and
(U11).

**Minimality of the base ranges, given (F).**

* In an induction of the form of Theorem M whose least length is K, every n ∈ [K, 3K − 3] must be a base, because
  all three lanes of such an n are shorter than K; K itself always must be one. So the induction needs M3(n) ≠ ∅ for
  all n in [K, 3K − 3]. Under (F), every K ≤ 108 fails:
  * for K ≤ 97, the length K itself is excluded;
  * for 98 ≤ K ≤ 108, the length 108 lies in [K, 3K − 3].

  (Audit A2, finding A2-4. An earlier version used the range [K, 3K − 1]; the conclusion is the same.)

  So **K = 109 is forced**.
* For Theorem N, reviewer R2's CaDiCaL runs and the CP-SAT ledger both report N3(a) = ∅ for 11 ≤ a ≤ 33, a = 35 and a = 40
  (and no IRDCS exists at all for a ≤ 10). So a base [L, 2L − 1] needs L ≥ 41.
* Theorem M uses N3 only at lengths ≥ 109, so the N3 base range could be moved, but not below 41 with this step.

---

## 7. Relation to known results

### 7.1 Myerson–Poon–Simpson (2009) and Emanuel (2011, 2012)

* **MPS 2009**, Discrete Math. 309 (2009) 4428–4434, DOI 10.1016/j.disc.2009.02.002, introduced IRDCS. They showed that
  IRDCS exist for n = 11 and for every n ≥ 17 (this is the set E). According to the earlier audits'
  reading (`research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md`, `research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md`), they asked
  (1) whether the smallest modulus can be arbitrarily large and (2) whether IRDCS with all moduli odd exist. Those audits
  found no statement about all moduli being divisible by a fixed integer. Theorem M3 does not bear on question (1): its
  minimum modulus is exactly 3 for every n. Every certificate of (H-M) and (H-M') contains modulus 3 (checked), and the
  step of Lemma 5 adds the class (3, 3). It is a
  different kind of divisibility restriction from (2): (2) forbids the prime 2 in every modulus, while M3 requires the
  prime 3 in every modulus. *(Update, 2026-09-25: the sentence "Those audits found no statement about all moduli being
  divisible by a fixed integer" is superseded. MPS 2009 Open Problem (3) builds an IRDCS of length 129 with every modulus
  divisible by 3 and asks about general k; see §8.4.)*
* **Emanuel's thesis** (*Covering systems*, Macquarie University 2011, repository copy 2022, DOI 10.25949/19441907) has
  chapters on IRDCS with minimum hits ≥ 3, on large minimum modulus (an example with minimum modulus 50) and on odd moduli.
  **Its full text has not been read by any audit.** Only the metadata and snippets have been seen. It is the most important
  item for the bibliographic review (§8.3). *(Update, 2026-09-25: the relevant chapters have now been read. §2.4.0.1 gives
  an IRDCS of length 99 with every modulus divisible by 3, and §2.4.0.3 states the q = 2 lane decomposition used in §7.2.
  See §8.4.)*
* **Emanuel 2012**, *Odd incongruent restricted disjoint covering systems*, Integers 12 (2012), A8 / 12(6) 1239–1245. It
  answers MPS question (2): the shortest odd IRDCS has length 83, unique up to reversal, and odd IRDCS exist for
  83 ≤ n ≤ 101. According to the 2026-09-23 audit, which read the full text, it states no result about moduli divisible by 3.

  Our family N3 ("no modulus divisible by 3") is the mod-3 analogue of Emanuel's odd family ("no modulus divisible by 2").
  Theorem N gives N3 covers for every a ≥ 41 (conditional on (H-N)). The reason is that **N3 may use modulus 2**: the
  doubling of Lemma 4 is exactly the step that the odd family forbids. The repository also has N3 certificates for a = 34 and 36–39, and N3 is
  reported empty for 11 ≤ a ≤ 33, a = 35 and a = 40. Together these suggest (not claimed; same labels as §6) that N3(a) ≠ ∅
  exactly for a ∈ {34, 36, 37, 38, 39} ∪ [41, ∞).

### 7.2 The solved "every modulus divisible by 4" question (MathOverflow Q3)

`research/P04_SOLVED_NEIGHBOR_Q3.md` records the August 2026 solution of the neighbouring question: *is there an IRDCS in
which every modulus is divisible by 4?* The answer was yes, via one certificate with n = 344 and 50 classes. It was built by
splitting [1, 344] into the four residue lanes mod 4 (lengths 86) and lifting four exact partitions with pairwise disjoint
"reduced" moduli. That is Lemma 3(a) with q = 4.

How the three divisors compare, using Lemma 3:

* **q = 2 (all moduli even).** This is elementary given E. By Lemma 3(c), an all-even IRDCS of length n exists if and only
  if ⌈n/2⌉ ∈ E or ⌊n/2⌋ ∈ E. For the "if" direction, put {(1, 1)} on one lane and an IRDCS on the other. The condition holds
  if and only if **n ∈ {21, 22, 23} or n ≥ 33**. This audit checked the formula for 2 ≤ n ≤ 66 with lane masks and for 2 ≤ n ≤ 44 with a direct CaDiCaL run (`q2_even_check.py`); both agree. We expect this to be folklore. It is recorded only as a
  consistency check of Lemma 3.
* **q = 3 (this document).** Two lanes must carry IRDCS with disjoint modulus sets. For small n that is impossible
  (Proposition 6.1 and (F)). For large n, the N3/M3 split provides the disjointness recursively. The answer is a statement
  about **all** lengths, with a candidate exact characterisation.
* **q = 4 (Q3).** Q3 asked only for existence, and one length (n = 344) answers it. Here **three** lanes need IRDCS with
  pairwise disjoint modulus sets. Our method does not directly extend to "for all large n":
  * the obvious analogue of Lemma 5 puts (4, 4) on one lane and the recursive family (all moduli divisible by 4) on
    another;
  * it then needs two further families on the remaining two lanes, with moduli not divisible by 4 and disjoint from each
    other, each closed under some recursion;
  * the natural choice, odd moduli and moduli ≡ 2 (mod 4), requires odd IRDCS of lengths about n/4 for every large n,
    that is, of essentially all large lengths. The same holds for the "≡ 2 (mod 4)" lane: by Lemma 3 with q = 2, such an
    IRDCS pulls back to an odd IRDCS on at least one of its two lanes mod 2. That is Emanuel's territory, and we do not
    know it to be settled.

  We have not examined other separations, and **we make no claim about divisibility by 4**, nor about the least n for q = 4.

Theorem M3 is not a consequence of the Q3 solution, and it does not imply it.

### 7.3 Relation to `research/P05_PROOF.md`

This document proves the M3 part of that draft (its Theorems A and B and §10.1) again, with the same certificates and the
same base ranges. It differs in four places:

* disjointness in Lemma 5 is argued directly from "divisible by 3 / not divisible by 3" (the 3-adic view is a remark);
* the lane lemma is proved in both directions (Lemma 3(b));
* the non-existence side is organised and extended (§6);
* the novelty search in §8 is specific to divisibility by 3.

No mathematical discrepancy with `P05_PROOF.md` was found.

One point was out of date there. P05_PROOF §10.2 called the M3/N3 non-existence reports "single-solver … not
independently reproduced". R2's CaDiCaL runs and this audit have since reproduced them. (Fixed in the 2026-09-24
revision of `P05_PROOF.md`, which now labels them `TWO_SOLVER_FINITE_RESULT`.)

---

## 8. Novelty search (WebSearch, 2026-09-24)

### 8.1 Method and exactly what was seen

The WebSearch tool was used, and no page was fetched. Direct fetches of arXiv, MathOverflow, Zenodo, Colgate and figshare are
blocked for this session, and no other fetch was attempted. **Everything below is from search-result snippets and titles
only. Nothing was read in full in this audit.** Queries, in order:

1. `covering system all moduli divisible by 3 interval`
2. `incongruent restricted disjoint covering system moduli divisible by 3`
3. `IRDCS every modulus divisible by 3`
4. `disjoint covering interval moduli multiples of 3`
5. `"incongruent restricted disjoint covering systems" moduli divisible`
6. `IRDCS moduli divisible by 4 construction 344`
7. `restricted disjoint covering system of [1,n] all lengths all moduli multiples of a fixed integer`
8. `Myerson Poon Simpson incongruent restricted disjoint covering systems smallest modulus arbitrarily large answer`
9. `A123298 incongruent restricted disjoint covering systems number OEIS`
10. `irdcs divisible by 4 github Aperturesurvivor`
11. `exact cover of interval by congruence classes distinct moduli each at least two elements every modulus multiple of 3 every n`
12. `"IRDCS" "divisible by 3"`
13. `incongruent restricted disjoint covering systems 2025 2026 new results minimum modulus`
14. `"restricted disjoint covering" lane lifting residue classes construction all large n`
15. `mathoverflow open problems computational experiments IRDCS minimum modulus 3 every n at least 17 divisible by 4`
16. `Emanuel "Covering systems" thesis Macquarie IRDCS moduli even multiples chapter`
17. `Myerson "every modulus divisible by 4" covering interval congruences at least two integers`
18. `"all moduli divisible by 3" OR "every modulus divisible by 3" covering system interval Myerson Emanuel`

What came back (snippet-only in every case):

| source surfaced | relevance | seen as |
|---|---|---|
| Myerson–Poon–Simpson 2009 (ScienceDirect S0012365X09000399; ACM DL) | defines IRDCS; existence at 11 and all n ≥ 17; the smallest-modulus question | snippet |
| Emanuel, *Covering systems*, thesis (figshare 19441907) | chapter list: minimum hits ≥ 3, large minimum modulus, only odd moduli, 2-dimensional IRDCS | snippet |
| Emanuel 2012, odd IRDCS (Zenodo 10144191; Colgate a8self.pdf) | shortest odd IRDCS has length 83, unique up to reversal | snippet |
| OEIS A123298 | counts of IRDCS; example of length 11: 6,9,3,4,5,3,6,4,3,5,9; first nonzero values 2, 4, 6, 18, 14, 26, 84 | snippet |
| Hough–Nielsen, *Covering systems with restricted divisibility* (arXiv 1703.02133) | every distinct covering system **of ℤ** has a modulus divisible by 2 or 3. A different object (covers of all integers, overlaps allowed); no bearing on interval exact covers | snippet |
| Fraenkel–Simpson, *On infinite disjoint covering systems* (ResearchGate) | structure of infinite incongruent disjoint covering systems with moduli divisible by no prime > 3. A different object | snippet |
| arXiv 2506.11359 (no distinct covering with all moduli in [n, 10n]); arXiv 2605.18644 (coverings with moduli supported on {2, 3, 5}); arXiv 1511.04293 (disjoint coverings with one repeated modulus); Agrawal et al., *Computations and observations on congruence covering systems*, Integers 24A (2024); Nielsen, *A covering system whose smallest modulus is 40*; arXiv 1307.0874 (*Solution of the minimum modulus problem for covering systems*); arXiv 1905.07386 (*Extreme covering systems of the integers*); arXiv 2507.16135 and 2104.00602 (odd-moduli coverings of ℤ) | covering systems of ℤ; different objects | snippet / title |
| the MathOverflow question 462981 and the divisible-by-4 GitHub repository | **did not surface** in any search | — |

### 8.2 Finding

No source seen states or implies either of the following:

* an IRDCS (exact cover of an interval, distinct moduli, at least two hits per class) with **every modulus divisible by 3**,
  for any n;
* an IRDCS with every modulus divisible by a fixed integer q ≥ 3 **for all large n**;
* a characterisation of the lengths for which such IRDCS exist.

The only divisibility-restricted IRDCS results found are the odd-moduli results of Emanuel and, from the repository
dossier rather than from search, the single divisible-by-4 certificate (n = 344).

**Label: `APPARENTLY_NOVEL_PENDING_EXPERT_AND_BIBLIOGRAPHIC_REVIEW`** (as of 2026-09-24; superseded by §8.4, where the label
is `PARTIAL_PRIOR_ART`).

### 8.3 Why this label is only provisional

1. **The MathOverflow text itself.** Question Q3 asks specifically about divisibility **by 4**. It is possible that the
   MathOverflow answer, or its comments, says why 2 and 3 were not asked. For example, examples with every modulus
   divisible by 2 or by 3 may already have been known, perhaps from Emanuel's computations. That would make *existence
   for some n* prior art. The all-n theorem and the characterisation might still be new. The page is blocked here, so a
   human must read it.
2. **Emanuel's thesis** has not been read in full. It has chapters on restricted IRDCS families.
3. **Citation graph.** No citation search (MathSciNet, zbMATH, Google Scholar) of MPS 2009 or of Emanuel was possible.
4. **Routine-ness.** The ingredients, lane lifting and doubling, are standard. An expert may regard the N3/M3 separation as
   routine. Novelty of the *statement* and non-triviality of the *method* are separate questions, and neither has had
   expert review.

**Addendum (2026-09-24, after this audit).** An unmerged re-run of this audit (scratch `a4/run3/`, not committed and not
reviewed) read the divisible-by-4 repository `github.com/Aperturesurvivor/irdcs-divisible-by-4` in full. The fixer
re-read its README, `PROVENANCE.md` and the note generator `build_note.py` on 2026-09-24. The note, generated with
OpenAI Codex, says: *"Myerson, Poon, and Simpson asked whether, for every positive integer k, an IRDCS exists whose
moduli are all divisible by k. Their paper records the cases k = 2 and k = 3."* `PROVENANCE.md` says: *"The 2009 paper
records constructions for divisibility parameters 2 and 3 and asks about general parameters."* If this is accurate, the
existence of **some** IRDCS with every modulus divisible by 3 is prior art, and §7.1 and §8.2 above, which say that no
source seen states such an IRDCS for any n, are superseded on that point. The claim is secondhand. MPS 2009 could not be
fetched in either A4 session, and the 2026-09-23 prior-art audit, which read an accessible copy, does not mention a
divisibility question. No source seen states the all-n form (98 ≤ n ≤ 107 and n ≥ 109), the thresholds 98 and 108, or
the characterisation. The unmerged re-run proposed the label `NOVELTY_UNRESOLVED_PARTIAL_PRIOR_ART` for this statement;
this file keeps the label of the header table, with this caveat, until MPS 2009 has been read and it is known exactly
what it records for k = 3 (which lengths, and whether all large n).

### 8.4 Resolution (2026-09-25, primary sources)

`research/PRIOR_ART_AUDIT_2026-09-25.md` read the following, and checked every example below by computer:
* MPS 2009 (the authors' preprint) and MPS, IWOCA 2007, in full;
* the relevant chapters of Emanuel's 2011 thesis;
* the current MathOverflow page.

* **MPS 2009 Open Problem (3) = MPS 2007 Open Problem (5).** Two IRDCS of length 43 with disjoint modulus sets, lifted to
  two lanes mod 3 together with S(3, 0), give an IRDCS of length 129 in which every modulus is divisible by 3. They ask
  for which k this is possible, and note that doubling gives k = 2. This is the three-lane step of Lemma 5, used once,
  with two particular covers whose modulus sets are disjoint.
* **Emanuel 2011, §2.4.0.1.** The smallest pair of equal-length IRDCS with disjoint modulus sets has length 33, which
  gives n = 99. This agrees with Proposition 6.2: (33, 33) is the only admissible pair of nearly equal lengths ≤ 33.
* **Emanuel 2011, §2.4.0.3.** An IRDCS whose moduli are all even, without the modulus 2, splits into two IRDCS with
  disjoint modulus sets. This is the q = 2 case of Lemma 3(c) that §7.2 expected to be folklore.
* **Not found in any source read.** None of them gives an all-n statement for q = 3 (98 ≤ n ≤ 107 and every n ≥ 109), the
  thresholds 98 and 108, the characterisation of §6.4, or a recursion that keeps the lanes' modulus sets disjoint at
  every length.
* **MathOverflow.** The answer (last edited 2026-08-17) asks Q3 for k = 4 without comment, which settles item 1 of §8.3
  as far as the page goes. That k = 2 and k = 3 were already in MPS presumably explains the choice.

**Label: `PARTIAL_PRIOR_ART`.** Existence at particular lengths (99, 129) and the one-step construction are prior art.
The all-n form of Theorem M3 and the characterisation show `NO_PRIOR_STATEMENT_FOUND_2026-09-25`. Expert review is
still pending.

---

## 9. Reproduction

All audit scripts live in the scratch directory
`/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a4/`, which is not part of the repository, so
they are reproduced verbatim in Appendix B. The environment was Python 3.11, numpy, pysat 1.9.dev15 (CaDiCaL 1.9.5,
Kissat 4.0.4), gcc 13.3.0 and rustc/cargo from `/root/.cargo/bin`.

| command (run in the scratch directory `a4/`) | result |
|---|---|
| `cd /home/user/Agentic_maths && sha256sum -c <(Appendix A)` | 269 × OK |
| `python3 deps_check.py` | 269/269 accepted; manifests as in §4; the P05_PROOF 351-file manifest reproduced |
| `python3 m3_indep.py 1500 30000` | `ALL_PASS` (13 s) |
| `CARGO_TARGET_DIR=a4/rs_target cargo build --release --offline` in `verifiers/p05_verify_rs`, then run with `--family-check --path-check --require-normalized --methods-required 3` on the 269 files | 269/269 ACCEPT |
| `python3 m3_sat_own.py cadical195 $(seq 3 89)`, then `$(seq 90 108)` (the latter run twice) | UNSAT 3..97 and 108; SAT 98..107 |
| `python3 m3_sat_own.py kissat404 108` (run 05:24–05:32 UTC, not repeated) | UNSAT, 482 s, same CNF hash as the CaDiCaL runs |
| `gcc -O2 -Wall -Wextra -o irdcs_masks irdcs_masks.c; for L in $(seq 2 33); do ./irdcs_masks $L > masks/L$L.txt; done` (counts cross-checked with `gcc -O2 -o enum_x ../r2/enum_x.c; ./enum_x L 2 2`) | counts in §6.3; L = 33: 25 384 IRDCS, 5 106 modulus sets, 733 s; L = 2..32 re-run byte-identical |
| `python3 m3_lane_masks.py 33` | M3(n) = ∅ for all 3 ≤ n ≤ 97; M3 ≠ ∅ at n = 98, 99 (1.3 s) |
| `python3 q2_even_check.py` | all-even IRDCS exist exactly for n ∈ {21, 22, 23} ∪ [33, 66] within 2..66 (masks) and within 2..44 (SAT) |

Thread use was at most two solver or enumeration processes at a time. No repository file was modified. The Rust build
used a target directory in the scratch area, not `verifiers/p05_verify_rs/target`.

---

## 10. Summary of labels

* Lemmas 1–5, Theorems N and M, Theorem M3 (conditional on (H)), Proposition 6.1 (conditional on (E16) and (U11)):
  `PROOF_DRAFT`.
* (H), the 269 files hashed in Appendix A: `VERIFIED_FINITE_RESULT`.
* (F), non-existence for n ≤ 97 and n = 108: `TWO_SOLVER_FINITE_RESULT`, reproduced as described. For n ≤ 97 there is also
  a third method that uses no SAT solver. No certified UNSAT proofs.
* The characterisation "M3(n) ≠ ∅ ⟺ n ∈ [98, 107] or n ≥ 109": **candidate characterisation**, conditional on (H) and (F).
* Novelty: `PARTIAL_PRIOR_ART` (§8.4, 2026-09-25). Existence of some IRDCS with all moduli divisible by 3 (n = 129,
  MPS 2007/2009; n = 99, Emanuel 2011) and the one-step three-lane construction are prior art. For the all-n form and the
  characterisation, no prior statement was found (`NO_PRIOR_STATEMENT_FOUND_2026-09-25`); expert review is pending.
  **Never `SOLVED`.**

---

## Appendix A. SHA-256 of every file the candidate theorem depends on

The list is in `sha256sum -c` format: run it from the repository root. There are 269 lines, in this order: (H-N) N3 41..81,
then (H-M') M3 98..107, then (H-M) M3 109..326. The theorem for n ≥ 109 uses the 41 + 218 = 259 lines of (H-N) and (H-M).
The range 98..107 uses the 10 lines of (H-M').

Manifests recomputed from this list, as defined in §4:

* (H-N): `e536f352cbe77c17caddcded9205477e4824c45ca5ac765bef2bae3f2c86bc9c`
* (H-M'): `7b1a9a6aceff320b842712a8ffb758ad19135ebf278a209dd44a9f72b3066937`
* (H-M): `79ca0368fd735f4b1434c458807cedbdf37a70d7c9eafff244731e647e6ddafd`
* the 259 files for n ≥ 109: `b3ffefdee99323a39a031a1705a7d24c48afd01a4e45bfa22b8a086a278ccca8`
* all 269 files: `a4a2362c1460f59481a94cc3bf7988a0545cdc4f12e080a1cdeafd1524f9b664`

```text
f748d6b4e0cb9c13970a8ef2bbf4bd5fa4a5cfc715e9e79db44251883bc965dc  results/P05/base/N3/n0041.json
14af6a378b309aa82ef059190af00d48ecd351c45248931aefca414d6497d85d  results/P05/base/N3/n0042.json
f7552c290cec0e2bd962c6334e66f170c7fc99ef5f622dabea0bf666accabe05  results/P05/base/N3/n0043.json
fedc12753b2d5a5cb5de4c77e57d29313fbe0bab7b8ec8450f9dbf97e363c1fa  results/P05/base/N3/n0044.json
387409f9ed89fe6c8d8c9f65691c1f69efdce98909c233b6cfe04324eddc0da9  results/P05/base/N3/n0045.json
bb4cd52ea72c06bd5d5dfd9f5e5384ad027b0872ee400bdbbc780bf87381f44c  results/P05/base/N3/n0046.json
9f58bfc3429f1420960a1d0d3b9d5d4c6c772aebf3c60212742e895c6d6a67ed  results/P05/base/N3/n0047.json
1a2be3dfcb5da8069442f584af5043690a8243e3cdddcc47ed7f4db895aa1d56  results/P05/base/N3/n0048.json
9c27dd76633dc9516c0102103a3a5815dd7743864c70c331ab296ae0d3c170e7  results/P05/base/N3/n0049.json
a6f7e1b0ec2cb4a7ee9ad5ae11208a1aec4e0ee5c64ead232099cae606855d0b  results/P05/base/N3/n0050.json
0241e8d3dee45684e4ea91f7d5b760085690bb073cc286dcd500c242cedee1c2  results/P05/base/N3/n0051.json
93cd09065811c22350c7f599eaa08c8fef5e46ca07c2d51fbfa04b05ba61201d  results/P05/base/N3/n0052.json
8926cf7fca1cd3fae4d141806236154d7d36e4d98b3e810da3da4f4421a68e7e  results/P05/base/N3/n0053.json
cc925e9fc1c966c18aa24eb481df91189e079f93705045388c01ee039e235545  results/P05/base/N3/n0054.json
02bcd65b28fe086aaf291bd49833b79311dc55b886d095347d17e14a86b0adee  results/P05/base/N3/n0055.json
03ee12469786709e81905b72b6a064263fca4ddbc19eb72fcf0575caeca00250  results/P05/base/N3/n0056.json
a2dcd9f6801897c231ccd0b89e28e61cd7f7bc6640935bcd177c1646332172cd  results/P05/base/N3/n0057.json
a8e7f03549327018b2f79273dc15f984915d4418c6872d45bfa3b6d88e8925e5  results/P05/base/N3/n0058.json
2750c957205d4d25c5f231e76b9cc5d231a93b6f2877a6e3460357f0bbd6ac32  results/P05/base/N3/n0059.json
5053ac84e2d4f93fbba190dc3d6f9dd93c40d1976a9d7414eecf1456e13fa685  results/P05/base/N3/n0060.json
409580d430a8d17aa723f718fdeb8fde848d418faf5939624bd05b45364ad07b  results/P05/base/N3/n0061.json
582e3689af358c4f20e26294df6542646896334104fec9c0773938dd83d2fd63  results/P05/base/N3/n0062.json
5abc7e2e5cbd106d3e0fbc53b081e108711733b62b8f49a5e01187cc09f45a0d  results/P05/base/N3/n0063.json
ebe4c6d01e50c6e62c4ccef37eb17ce7077efd3cca0ddeb4f62b8c0ad434043b  results/P05/base/N3/n0064.json
fdc4380ca75a535c46006bb9a2f71c9c805903557b2518acca0a9c74f3e296ee  results/P05/base/N3/n0065.json
492eebc30cd2b85bf6b464bc556b4bf36d2eae47102629d2bb284906b9094014  results/P05/base/N3/n0066.json
a86d8f773f8cc4bbda7dc391174b83fa506ee925cdb507a53b74d4a83b7b79c5  results/P05/base/N3/n0067.json
2e625bf1360f443f1ebf23b2a990bc966a1d8c753f610b1a1de7407b7c660a38  results/P05/base/N3/n0068.json
0be68916258f8b541e678078e962440dd6339b5f59750918da4c68d19a1e22e2  results/P05/base/N3/n0069.json
38d5025b3935745de7153f41191fb62e24fe75e6b738e1f1aec530d444d6c170  results/P05/base/N3/n0070.json
d183bf7e16f51eafc7ae401d1ad3997a856157b4824d235ac47256ad28e7bf2b  results/P05/base/N3/n0071.json
dc3b55a38910aed21955fd6585478e91984a7dcc090b6da0d5ddb4907b7b57d5  results/P05/base/N3/n0072.json
a636c929209f67bcd9c15f35c26f531e3918a3222bd5a288a697f931b06445c1  results/P05/base/N3/n0073.json
96f7d3d57e3e586b03547223c60b42b8ced9d5e0ceaa64d9eeb23796c8dd68a8  results/P05/base/N3/n0074.json
080118df47b1b2e8d55dacef05b68bd2bc0c44ed15eb854fb571fb5166d18aaf  results/P05/base/N3/n0075.json
77d0470f8c9b93843e20eabf997503620d5eae904349f3ae30324ebb2ea5ac13  results/P05/base/N3/n0076.json
4cc99ef205ce1573abfc7e6cb27cbc71188a7428fbc2faf4a2fdfe01e686e460  results/P05/base/N3/n0077.json
d86633fe4989ff13f3e294764cede6b3093a70de6018d62409d69297a3f93741  results/P05/base/N3/n0078.json
6dde64397d99793b230248abfac90f6dd6973c0a634621914200e716a2a89888  results/P05/base/N3/n0079.json
82b5bb2a59d51db8a1b46c6754890e058d0a70bb00dc6f07fcef34a0c3fbc2f9  results/P05/base/N3/n0080.json
1de479911d1676aae518788eb41caaab2d09335766acfbfd048e9098b6d3d523  results/P05/base/N3/n0081.json
2428e53a14d39470088afd297c0e27c20cadec7daa4b6cc253e9d2befb8b15aa  results/P05/base/M3/n0098.json
be2c074ffb16f1a2aedf0f95a30d5478efa7b4c0c694a700f04d2984fe14e05c  results/P05/base/M3/n0099.json
0b6e3893d9f4662530a09b49bf3582a86aff296fc244b306ff0767f648f279fb  results/P05/base/M3/n0100.json
d8d8f8cf00eba99db7c9c29fbb5164a7f96569146301e16c61cb5839d22a0428  results/P05/base/M3/n0101.json
dcf8c0afda561ea8e4d7036be603b45ddfb47b1571ea12d4f127c81231f3b1e0  results/P05/base/M3/n0102.json
ed539d0e5e899d70fc6ab3f045ede94f39ecb9975653f7c1592b127d1f7a958d  results/P05/base/M3/n0103.json
935a1a512a663fe09d2b5315d9f300e72fd23c77cfa84acacebb9fe76ad2703b  results/P05/base/M3/n0104.json
47058e8c7a7dc87e241a91649bfeff8c059757bbd55e194474f8d2d6e68d0902  results/P05/base/M3/n0105.json
88a91501d33eebecc59fe6220d614d5eb0810c1f6515e5e8e674c12cc42388b2  results/P05/base/M3/n0106.json
0102a551d72d4af3be902c1ce99269e493eabc8e36c089ac56d14641ab5c3c8d  results/P05/base/M3/n0107.json
2cb25343df424a3e905b468a3ad22081f071f88c62e7a951cb5d8487b00edfa8  results/P05/base/M3/n0109.json
5c480ecc66cc0ac37f11e2fc0ebb9cfb82b83b6ab78d81d3db73dd95c6d29b0f  results/P05/base/M3/n0110.json
a8fadea7767df663f1914c414375db930c1fc33d61fb56892e072c45fba3202e  results/P05/base/M3/n0111.json
09232667daf19c8a63dd8cd44cfa7b68a7e4ed0228854aeed39033b77740b6d4  results/P05/base/M3/n0112.json
fc7500953d1f70417ca50544ed02a805cc9746853096c5b724dc065dfc7a1a7e  results/P05/base/M3/n0113.json
a2584999eb08ce7a7e6effd51fcc1988ed672ed23f9473e28c45ebfa2b6e0dec  results/P05/base/M3/n0114.json
faa08efd062625070f759fdce9e17496e1bfc57eb5329aa46f0a587a00045191  results/P05/base/M3/n0115.json
7fb4b057c2b2d5cde02f3b9169a10ffeda4dcafd18077016eb2a648050d473c1  results/P05/base/M3/n0116.json
30987e791f072827f73ec2f7858a24691a16f584133b7ffaf10d482e896892e5  results/P05/base/M3/n0117.json
e2b383135fbd9b514d8902595a3ffa8eda69f684a7fdcb3dda7a34bc15cb3aa2  results/P05/base/M3/n0118.json
ed6c60b5220cb47de386677fa668d0516ca34d556cb8e22736f9afcb6f59e69c  results/P05/base/M3/n0119.json
e1bdfa837a786913d74c9350f7d04f5276a33442fbde886dc2d0069b0335f906  results/P05/base/M3/n0120.json
4fce3b541360b9cd74e816eebc9c4f53e8b68ef47368e8ea4b75d39992954f9c  results/P05/base/M3/n0121.json
71a3adf1b55fd57ef458ebe850273d3a1fcd424451b5f4ed8cfcc984939cbd96  results/P05/base/M3/n0122.json
0330b519ec04dcd77f9ef8599067a444f588a59e8405b008c3939b6bb5077f8d  results/P05/base/M3/n0123.json
dc5bba034564dfea554eea4cdc13768776237e518cced61a88afecaf9148aa88  results/P05/base/M3/n0124.json
ca42b884b3e613ed993ce266517bf205b6d69aa31964b527b13a1b8b0c74d878  results/P05/base/M3/n0125.json
1fadc52d045da3a9200de2d46115463fbd3a3d56656799b1bb5cbc291d25f5fc  results/P05/base/M3/n0126.json
4a1f9faab104b6d81c507e99a6c38d6dbebf38af2e1e7be89446b617fb879608  results/P05/base/M3/n0127.json
2fd00eacb2559f2d7ab3659fb2b3aa9035e9a104140c3aaeaa0126425083fd39  results/P05/base/M3/n0128.json
4c61d6764463b341c1dd1feeb73ef9ac9a9738af8fe190cb6241ff001ce349da  results/P05/base/M3/n0129.json
01d92fd83492876d0a41b5d70c32ad78080997a4fa2bf9438bb37584f0de1064  results/P05/base/M3/n0130.json
15979bf26e66483b5b03696c470b4276e34f5cfed7b533a89eaf0dba03c5795d  results/P05/base/M3/n0131.json
d54ce943ad2660cdb4c6458aa82f112663c6440cad4960c0a08be3673691117f  results/P05/base/M3/n0132.json
8f698dd5566218fdfce267c542ab7699b57329468d0eb08c76fd94dc980de322  results/P05/base/M3/n0133.json
d177e4311be7ba88a77765f8c9d1c15679131cb6e30f921c60dd42515d00c5d3  results/P05/base/M3/n0134.json
32435bd477192732b8bbea0d7c96cf7edb837a84b649416e9bed06dc34ff205b  results/P05/base/M3/n0135.json
4f438a762730be8f0b72c71451327b0329272a745cba751fad110d77c2a385fd  results/P05/base/M3/n0136.json
50955dd9f58e28360a4ebf8b931b55d7a5567263be92e98a625021f76beff5f8  results/P05/base/M3/n0137.json
cb77d52f3e7e3d19e89e175f57fc941553017051a52e45d5605dbaf8f0287fe7  results/P05/base/M3/n0138.json
feb8d37e93e939ce0b1b72fea165165071594097a4f6b9bcdaf81deae62bc131  results/P05/base/M3/n0139.json
615bb944b3550f72cc5439d5975fddf644dde45615be7cd3327a5afe19958d24  results/P05/base/M3/n0140.json
7a9bb6bbe13565bef622180f79877e64aceb5cff2020ce1855738afaf64b876b  results/P05/base/M3/n0141.json
6647dd06ee30e8fab905d02b9a58c4a72dd295d4258b50d152acd48ff4e5a418  results/P05/base/M3/n0142.json
abcaf400d31516aabb3894f93c130643e16d4406323d52d216d212991f5a0ad4  results/P05/base/M3/n0143.json
0b147c6c38d9fa70a113e11edfc84797a17ae55f25177c31738499672112a1f2  results/P05/base/M3/n0144.json
852ca67b7169dc993ba145d33e47af8e1d6f08a1b13b19fc4e1a9e491b75be0c  results/P05/base/M3/n0145.json
43a09f9c19ada5c0ea8296895ae8aa08fc3240ef07f8fe947ba9c2e87feddb38  results/P05/base/M3/n0146.json
2ba4bef0fdd6462d6ccd91c5d73fe9cc8187c512c082d06dcf76786c38481dac  results/P05/base/M3/n0147.json
bb40ce27f9e836cb84f96661fd9b03be70b241f8fe7a955f9d562850ecb947ee  results/P05/base/M3/n0148.json
51c2c90744463f88c77d2e92e27627c31252b64c5c98a986753ff4888ccd5f26  results/P05/base/M3/n0149.json
546628eb12d90c9f3ebd595d9fa3b54dc550c39bac0abfc1e0da8a21cf56cf3a  results/P05/base/M3/n0150.json
54cf0f71a74a230d369dbaa8910377d4304cb02d09343862f7dd8124575b97b1  results/P05/base/M3/n0151.json
076641aa6d8118e827a70000159356b38c58b219824c251f9b1a425361b78c01  results/P05/base/M3/n0152.json
3d68c913a88a65b4339fda65a82ca6ea5cb280ce41de3e68dc6e973bc674e11e  results/P05/base/M3/n0153.json
9df1d88f5991be123c6505f00f73742b91378e2cf1b865dc476d334ff82b5ddb  results/P05/base/M3/n0154.json
dcaa6be315c1b5ae74c845c4875e4b6555e91ef164518f1a62fbcb34a497dcad  results/P05/base/M3/n0155.json
f7b914a33f79af1545154cbdf8ea656527b57fe5147314ea47ad01371b2719fe  results/P05/base/M3/n0156.json
6c14ed8f5e13064d3c1ba0a3d1f64e9b76b4d8eb1f548262536f54a0bd43fb22  results/P05/base/M3/n0157.json
243cf5b2c5b38c939b78125e08cf6800ac27aba0d0ce0424f83b3593d1f45ab1  results/P05/base/M3/n0158.json
293f7e01750909173ca83188b0b04a828981d13c24527a419ee8511329609f46  results/P05/base/M3/n0159.json
972ced47376c13be5c40e00d2736ade3ff00fc372377ab53c7781e33e4985478  results/P05/base/M3/n0160.json
56d7dcc4ca0beb263750aed6388426360ec1bea02bab32e7693a52eba6b7e6b7  results/P05/base/M3/n0161.json
3a3754ebfd7627a0c058144a73dec9bf1daa612970da30d241733d5ec5ddadef  results/P05/base/M3/n0162.json
05c4cdd850959f869391485c0c1c5e14b9474b35e709c1f5b357a93145db4d0c  results/P05/base/M3/n0163.json
c6b9163885e611765045a28ef7548ff61e5aabf0a25d17118caddd0bac0f6756  results/P05/base/M3/n0164.json
1c64cf42bf9709769d3fbe12af9c6fb8260f0dd63e61e8a02ac9e5e31292e7d5  results/P05/base/M3/n0165.json
6a983aa68cc206864ff3dc1b9973ffeb9c155a88e062e1575c3cbf36d3dc9752  results/P05/base/M3/n0166.json
b8bbda61ab4ac4599727f391be7a16f1266ef9ef949226591f3b53fecdca9557  results/P05/base/M3/n0167.json
6a2ca9bf0de125be86686498c22f0f89fec7fd21cc9bc98de29a931ca10d1441  results/P05/base/M3/n0168.json
634d6d8e227799ac256ba774adfaab1372791c4b5d39e98db813148a8280dd7c  results/P05/base/M3/n0169.json
b71af01d799ba36410315ff69867c8c36c019870fce8d89cde4f7d978d93d304  results/P05/base/M3/n0170.json
b7c3e52aa4748902bf15663bee24296ea5dcec9efc3ea90f4b2dda66c5daa5f9  results/P05/base/M3/n0171.json
d7155a2246d4d9d9e2255c5a9d406e51fc5d9e26f030e6c4fffa946631aa2dd1  results/P05/base/M3/n0172.json
950ff9296e5b0a3431b9835f9da7911da4afc9cd7a595d47706c4d51300625c2  results/P05/base/M3/n0173.json
a89c41d0c4a72748aa9c6143800b46d970a94684c1a55da75c2552b6f0d0f562  results/P05/base/M3/n0174.json
b9d750fbd0a9eaf3fb220992b2b59488bf99d1b25b67b280e301d1a8c8321a53  results/P05/base/M3/n0175.json
caeb8d4d83eb578f7d74c9108ed8b3a88d835c2d5178357ae516594a5daddded  results/P05/base/M3/n0176.json
0c93d52461a143a1fffd15bfe5aec6c5a33e5a20a3c97874c0ab1f687a4483bd  results/P05/base/M3/n0177.json
add38164419d17d495a189b0092eef632063e741c0189e0e911dac4f4c16cbcc  results/P05/base/M3/n0178.json
451cd26fa8aeefd3fe13387ec798fa8e7398e70e5928bfca090a4cad42f27226  results/P05/base/M3/n0179.json
72c33b17bc0ee1de565dc21f5096f1795d2040b587c2cbd3828aa65f7cf3addb  results/P05/base/M3/n0180.json
6730f6ef12cac3ed882117101bfe3c6d9198fc1ead4b12d54229183e36a8076c  results/P05/base/M3/n0181.json
01bc568f161eed2c52ac72944de9133096b981e7c022a027e47da43be63e8e9e  results/P05/base/M3/n0182.json
cdabc9c9c8b51b91ae9f14928c9c631d3d3d5fc2c13084993588f9581667e746  results/P05/base/M3/n0183.json
b06ae5985d2461a2d0f8700cc1bd00119da23eb06aadf788eccdee5e2a8ae975  results/P05/base/M3/n0184.json
478ee35423064ec73ae5379c3f10aa009d46758f5ca9f01a03c09ed395c446ed  results/P05/base/M3/n0185.json
88b2a0f484c1c6578acfaac9d74a646e8cd70693803f377b4b2adbb894775392  results/P05/base/M3/n0186.json
64ac44f61f21b7b5ee090ca758def76874f6591519d53608a9f1c797b4fb6c3b  results/P05/base/M3/n0187.json
4c2661659b91bd2c6729ed84d53bf42c0c95760cc470a3e1f2b92c437455de51  results/P05/base/M3/n0188.json
c92150ecf42ed64a3113b377cfcee453c337954ca5f429797a210baf91883b0f  results/P05/base/M3/n0189.json
7621a73ce86569e4fdcf9de080f83abfa2f0957e5c54c0089ea446a828016d25  results/P05/base/M3/n0190.json
90a2b4667b6042b5ef2aaeb52f1ef6d5014956ed7a1cf38a7aa396bb6cc45247  results/P05/base/M3/n0191.json
7759a11fe725f604af626307489fa11dbc7fd63a303054783be5e25ed463c5a5  results/P05/base/M3/n0192.json
192d57c7c8e8a1e8025f8e2b4f5885dbe97c2c39fd79c5ef76e723382f1256b5  results/P05/base/M3/n0193.json
241534fa8f2a6cef18ad7f7ce6e8ff5367fcfdd8c6bcbf13971d1320901e483d  results/P05/base/M3/n0194.json
176b375e530bc2d0e10713b8b75b5c008471b779c2556c545c16289141175b61  results/P05/base/M3/n0195.json
c61e4866dd4d9c879c1988113e8c84d7fd326e1124db7a382b70b723fda4c462  results/P05/base/M3/n0196.json
d49ac0ba47a1066f2a348dd2add01182bb4935521f2425c4dcb7dab27b9e08c8  results/P05/base/M3/n0197.json
648d21ff8b97f967b190f941b78249cf2377c1ebcfb8b2c450466fa6481c6937  results/P05/base/M3/n0198.json
9794d4b08084ac7dcad6a567ce2a3d936fb16079777756a6144ecfa2130127f3  results/P05/base/M3/n0199.json
7b58192a592a0ad8f9a43c999abac19fdc4ddb0be2195637cce62c01233c77cf  results/P05/base/M3/n0200.json
d030d12aeaf66f12422677cc1177ef633dbbb20e2f3aba892c90994048ca1eb4  results/P05/base/M3/n0201.json
b892079b5fa940d520a3f93f3724a49b3e41b81af5f88aad2d941c33319fc38f  results/P05/base/M3/n0202.json
91079d5a0a26a0a68925a4702cd9c4c2d1fdc89d7756693dfc3d1e3fb6f68916  results/P05/base/M3/n0203.json
e53b36fdff1bd8f101a5de8d66a50ce8f032df4634f5f82c875d8e0c1c58e21c  results/P05/base/M3/n0204.json
c9a28ff6c90d4fe2d80fbc73af21e9c7af21a35b9421bb5b373635b49874ca66  results/P05/base/M3/n0205.json
9a933cf42c810ad2844d49a54e6c87c2ffc2061090a7037e99b0867f768ce054  results/P05/base/M3/n0206.json
52db222808edf677e09aff271a9949c8f5851f8d62d22d776c167369a6625e59  results/P05/base/M3/n0207.json
647b5d5e158cf0304163c6c1f235833a3beee655054e2df8a2c6e75ba2e16f58  results/P05/base/M3/n0208.json
039072fec0a5fa07bad21bd47cadceeb4132ccb97211f1c05b6113ae156582e2  results/P05/base/M3/n0209.json
8f7926d6c0038d0b91bb6809cd8da57fc861a3db0b4f57557db2905d6688e7fe  results/P05/base/M3/n0210.json
6644c13e4472e34e59960179a76ccaad0d32bbf50eeeeff20f9c066f467d4788  results/P05/base/M3/n0211.json
a2bbfa19922291e7e17f4cac87e2cf0919aed7ef05d92d635efb73681b5fee05  results/P05/base/M3/n0212.json
d92c2887f857f9dff9d26655f901604b2e3533e54bed00f488757b4296d99a8e  results/P05/base/M3/n0213.json
4b20efcd29d538a15c7262b64a98915cf0fe3f9070b5497cba9e030aa4d1609a  results/P05/base/M3/n0214.json
477065355101ac9070c2996a1abb1f00d2710964c3366dca60d4d7dcc5e2fecf  results/P05/base/M3/n0215.json
e8833c1bf2b165c49496d44c7a6f12660c2d277f481ffb4c57dc756457f58657  results/P05/base/M3/n0216.json
bce1e1da8d1dd57616df81551fc15aada33f12e4ec1b2b3a1603ed2b8f925902  results/P05/base/M3/n0217.json
978b62938dfff5cc9d7a24cbdda1d61ddc60b9050ef59f155c3e523ed8750711  results/P05/base/M3/n0218.json
65b19ff2feeb41330f22e534c21185d935b14f587287aa154f9a2b33429747c1  results/P05/base/M3/n0219.json
cd6703378c2b1fc48005f00110effb946b87ac25e6b7109b98b41431b83ec384  results/P05/base/M3/n0220.json
f260beaef3c2c0b380befaceae323b3ad8e0b5ca4a3d1c6b176aefebae5fdacf  results/P05/base/M3/n0221.json
34c33495be88f0862f6ecd009266c0b4630b79a6fd748f500a76a6177208b5ee  results/P05/base/M3/n0222.json
7982202bdfb1e017f55ff9a5fe8f24f8cb3963f0b7726b822b1f00a2fbf63538  results/P05/base/M3/n0223.json
dce1fb7bf8d2ca4179690ac259781193e0141af631a85adce0c35f1ea74e0d18  results/P05/base/M3/n0224.json
963ec58df02597548f1f94c3665fb1737640021dd843900736059c2e892a0d91  results/P05/base/M3/n0225.json
16023c31d4ba8a1902fb90067996f170a780e86cc8942ec5969e09cc242057a7  results/P05/base/M3/n0226.json
a83feac68be5b3c0c57e1257a11dba9891c7a174505526639698c7cacf4aa8cb  results/P05/base/M3/n0227.json
5ffc792b76258cbfdab2ec7961a53a8c8439b9bc8da84e8dec59da255845f82a  results/P05/base/M3/n0228.json
5d56a53fcb6ff45ce85ee8db818bc54b8ed251b9848d7b170dc988a182e4a0f0  results/P05/base/M3/n0229.json
11325f70fcea1b86b3f858f380253b4c42684fa4c79317d4825915bf1055aaa0  results/P05/base/M3/n0230.json
791b6f657e7c508f8e1daf7e57213bfc2095cfa1390cc4780d9ec368ae8fa857  results/P05/base/M3/n0231.json
289b78011095583ccab3103ec5dbb3f9abef46a7fdb451481ecb267b5a0460c8  results/P05/base/M3/n0232.json
5712aede134c69850e7e75e2c98beb0dfa543a03289ee622b4e5061d7b3b4d61  results/P05/base/M3/n0233.json
b170c92a797e921d8d7434cda768df0da1544d721c6871b756d027c19c427413  results/P05/base/M3/n0234.json
bbf4a5c12d0887c30460faa9806a863f183d915d25c78b33c5e06369c4c3d05e  results/P05/base/M3/n0235.json
7b540e5c8346073c54e7d1258b26b282526c353fd3ec7b0db413d7b4da0b103e  results/P05/base/M3/n0236.json
0d799a7f5895eea4e1b49b04d4dd142ff41a4f61070a5860e4cadb924c5df0e1  results/P05/base/M3/n0237.json
80e9af8738aaa47e9ce986e9ef976446f90f699fe0f56ea3384d0fa919906e00  results/P05/base/M3/n0238.json
9496cebe55e65c44a35a7f9968c731d8eb6adcc62224a863343f36b953768c45  results/P05/base/M3/n0239.json
cdce7a68b3ee1decfc4243e855c0d4df50e4ad08b4e11798dbb4713d9438f8aa  results/P05/base/M3/n0240.json
8e125f328e8080802a130e55b917a63c9e5b85189860b3049d0112786c0a75f1  results/P05/base/M3/n0241.json
2502aa15f69ae66c44d37de378c644b6e114ebc692412d1539a2d6b4c16a8b15  results/P05/base/M3/n0242.json
86f017d91bfc95f4ae22b9f05ab4af35696de762fe8076ba37255c274908223d  results/P05/base/M3/n0243.json
8fd549ff33c7f262b6ba86621749cb0a2dd85e4502816aa6e83500c52e228a3b  results/P05/base/M3/n0244.json
5634e8293721019d14f6ade1e7ff175c608573a9ff2e711036bf8a2bfec94910  results/P05/base/M3/n0245.json
805d313437f1103cf351ddcf9d62eb5fbe948a402a98c1c284c29e8f55355824  results/P05/base/M3/n0246.json
e69be4c9c4f428ac7c55acbb61134ead4671728320c270944bb247ccdacca4c9  results/P05/base/M3/n0247.json
6731606cd4af458292d6ffbbc152755d63a81c7e407bf0b87a069b72383cea5b  results/P05/base/M3/n0248.json
575cab33e7f146afc56e0528806620ad18a335bec9c6c552363f09c56beb14a3  results/P05/base/M3/n0249.json
5d5a82927ce377c6f514a3940686681d7150b14e6128d836c2a10c2c00aeb7d5  results/P05/base/M3/n0250.json
998e2f45ab84af3de2bf556355887fd8add35f1671ab66d58878fe4bea68ff62  results/P05/base/M3/n0251.json
07afbf4837e4be1ed472341c05f0e02a9cb78dcf733bb623da47004180aeaaca  results/P05/base/M3/n0252.json
b5cda1857507ebfbaa5db5b28e8c7c8c55c834ded6aae8150355e70473326e53  results/P05/base/M3/n0253.json
b10413b1125258ae27090030daf35e86b43658dc486feffc6e5d5f6a416ec5f3  results/P05/base/M3/n0254.json
41708f5bb6c6f3734b846164905998cfb0aeefc592871e246c3f70bc1c7b291e  results/P05/base/M3/n0255.json
51f2b138d52f33ead7f2f2ae6516c3ae7b40cc106ce18e672f25fa4e483a45aa  results/P05/base/M3/n0256.json
6318b0fec346df5e503783e6f46e8e40df109ff765fb4673350be7594abb2003  results/P05/base/M3/n0257.json
a7c29c70489646234777190baf0698deac0ab65237e970f373b032600f5bc724  results/P05/base/M3/n0258.json
dee997488ea7f5e508126bc9be3c0002d9fd73b78ecf58aaac460f8f221acf01  results/P05/base/M3/n0259.json
b2760c810300b8f3a0508633102c9f36da7478337b54a082ce5dd589466a55e9  results/P05/base/M3/n0260.json
4558bd4bf593e30fc6808c27037f874acd050ff405c72f556856d1a6c78dbbdb  results/P05/base/M3/n0261.json
34879c48e295a4407246f4ecf02c65c6dfb73550b80358a263418c0e23a7a3c3  results/P05/base/M3/n0262.json
3284259d88ff1ec65e8c436cfaf4d057370f1077c330ddd453fa207f1cfa8c71  results/P05/base/M3/n0263.json
fbfba80438ab6b18f45c509d7aaa33ea782dd097a93fff94d1601dc3387d4016  results/P05/base/M3/n0264.json
dee40626899d344fa16d6193a7132265a9ce998f6b3e6f62e003dec02e364b1a  results/P05/base/M3/n0265.json
dc4399fb1bcbb18c57fe53ff5c5d5ee9ca9b74677ddd6b4ce8369daab5e54b34  results/P05/base/M3/n0266.json
53c9b7e1539278795c79dedb24a25b4e13a5b66a156cfefb6f82cc00906b4c0e  results/P05/base/M3/n0267.json
3d395203c173ffa914bfd277dab321df5670b388f2339287119d90db9b5b3728  results/P05/base/M3/n0268.json
e0ef72c028142054635a323f61e24101649d189a6d20b716fc96c5247a3e7296  results/P05/base/M3/n0269.json
8f1a5a30f63449fab488e9fb8d35cc2197b879cf1b1a7cef3ae10a272e32c0b7  results/P05/base/M3/n0270.json
ff671abf1c0a54a50286c9ebed8c9ce9ec06d0ea3d6d96de5936f8773addcde4  results/P05/base/M3/n0271.json
9d1c4fbcd74cf802ba898d3ce281b0d56a0f9b0e16337c830d40a2b437fa2172  results/P05/base/M3/n0272.json
9e0c10332cbfbcf197fefe6e20bc0dd085078d87d19b08184676b4d23822364b  results/P05/base/M3/n0273.json
6ed75908509df3f502c2ebeb11e43f83ef74cb233ec1cbacf5321b47c1cb3de1  results/P05/base/M3/n0274.json
3f94bcf1ca6eb841f685edb675ab0a3dce8b61053bc4c9239586492241f0214a  results/P05/base/M3/n0275.json
108a4d7a4a78b7b4085d3bd89f3e9f2cfe6aea3ecf7a6a65b0c7b35c415cf8aa  results/P05/base/M3/n0276.json
1635e77f047f5f3b5d4ab6a365322e1ba346228870621515bb06f2d45551796c  results/P05/base/M3/n0277.json
d8e8b75a7c12958ac137741ef95a00509f241db2a8cde91f09bdb697ba4fd7ac  results/P05/base/M3/n0278.json
ab49106fd27f23d314f7122b95f53501b7744202d6a9cd4f764ec40ee7aac7ac  results/P05/base/M3/n0279.json
fb3420fd984e541229d3c1dde2a53ead48706bcc8743a4ce06bfdab1d4c5d75e  results/P05/base/M3/n0280.json
27679a88799a8dfe641c13c0f8474b6f6fdc3e59e8e7c0262a0b6cd8973d8258  results/P05/base/M3/n0281.json
8cfb1c65675f4a9e9b2dfb5a60d4550c53f72f1c334633f99d76cca5467bb8b6  results/P05/base/M3/n0282.json
df3270216595e6de110771e1c9929ccbf1d666554316fce1473b1f5ecff16ae9  results/P05/base/M3/n0283.json
ac09f96785b8fc95b2e8931e8e2b7a74c1fff1b6fe33e6ceee624e85c888867e  results/P05/base/M3/n0284.json
67bd2d7c917fd8e45f815450e7dd83ae2838c617dc664f5c4c8760c8f1963305  results/P05/base/M3/n0285.json
37536969a8c6c3397df2acf5cdf4896a07b2d9f90c8aebec2b21a2c9caf4705b  results/P05/base/M3/n0286.json
42d268c5b11435c6db255ba8e8897be8f494757b00cba2f55f89509506ea67a9  results/P05/base/M3/n0287.json
9f69a75f133c3fbf4f59aefb89d81ded5dc5111853a4f773973479ee7e967ecf  results/P05/base/M3/n0288.json
1eb5ea164be60003872d8e57205ae85d3d29272ed266eaa9f77f9826456cf72e  results/P05/base/M3/n0289.json
fa138c76132e030cdb6a4aa2d312f524f5a5b8062a14e3bc18732d2388180d3c  results/P05/base/M3/n0290.json
72c1bb511ca0320c857c9ed83a85b1f01522efbd36e63228c9b95f8ca997f8f6  results/P05/base/M3/n0291.json
3aa3578b2c2697ee6e65230b436f4f101f018a2a908b023bbbbdc5b053b511b3  results/P05/base/M3/n0292.json
92b22edff640b40ac82880b8d1d3ee01054a71d775a67a73f3c488b95fa19769  results/P05/base/M3/n0293.json
ab651004f67e55175cb5c0ca88d83b65d76b00e541386b5671d9317bee065541  results/P05/base/M3/n0294.json
b713493d03c3c4c7fcc92880be25e03bc818c0d13ea3f20f494996f24deac49b  results/P05/base/M3/n0295.json
8ed569a2fc286f589353793b942b85168acac45d5b858ce47e358c928d06beaa  results/P05/base/M3/n0296.json
9e12f3e3c98c0df2546e745cf71e7d744c623541e1e497cd577d77324caa68e3  results/P05/base/M3/n0297.json
8238c080f1f4ab0b0bcafb75d7dfe61517cffed636c113c0c0bb5aed36a91bfe  results/P05/base/M3/n0298.json
9ce390702e69fbe8a15a15f8216debaf0617d2d004eda7a57097484bcec32579  results/P05/base/M3/n0299.json
41af1b62846e58c02973f2b542b83f639498dade7d15bb655e8739da0b516276  results/P05/base/M3/n0300.json
3d0210147feb3f4b9c0b6514e4f4f334da5dcc88793b6c7610d57c8d30efff02  results/P05/base/M3/n0301.json
36e37d52fa6f13145d6127aac45a3fc492323900cba05fb2f72bec0573a40750  results/P05/base/M3/n0302.json
485437f9cef81776c203ddacf9fa327fec8de2c842df12af25a39a0104bc480e  results/P05/base/M3/n0303.json
186b5a63cbdd0658f79146d5fbd2941c86e56284da68cfba5a6a188d9192323e  results/P05/base/M3/n0304.json
8c0bc005b40f3338c5ca774329db7de3c2e38398cf6d9d742a44739941abc2fe  results/P05/base/M3/n0305.json
5485fe46aca998574c60e00cabca10ae01f54c606dccce7fab3e9b009bf02cf1  results/P05/base/M3/n0306.json
046dacb07a93d701bdabf9900f070cbd596b265c387e5654d57ab99bee2c586e  results/P05/base/M3/n0307.json
412015ff508efce59809835bbc85f684a4be6510a568ec60f49a21cbbf21f033  results/P05/base/M3/n0308.json
68aaf67819ead10ae778e419b779756f2eedeb8609d7f74dc768e41bcfe496ac  results/P05/base/M3/n0309.json
3b7f23ded5a7c4baf6bc01aff53c464d74f03c0ca24a48cc803c10398329054e  results/P05/base/M3/n0310.json
308b8e4035e17825eefb7b84c326b234760078f087b36a5a094406561a9c3d39  results/P05/base/M3/n0311.json
ed0a2f30085c8b61bb019e73edbd5b20ffea32625da8980d7a1e5bc08317d970  results/P05/base/M3/n0312.json
e10d42ee39bac7edf21a5e1ebfdf79af9951fceebf569221608ff807d64e3b7d  results/P05/base/M3/n0313.json
d1c379347d12883aeae2b49c2f468ab8e08bb6122c24922d66dd018825b8382d  results/P05/base/M3/n0314.json
12417ede6d91e4e974429361e1a624ce9e63d0e8f0eab0e9a4258f024b763f0f  results/P05/base/M3/n0315.json
feb4be9a553bf4a6ab47fee67a7e05b648e44d5c077a1db55a952d2ad2935b32  results/P05/base/M3/n0316.json
14624bec1c967a582435117bba4d6144124b8d14da70953dddd4e300ff15354d  results/P05/base/M3/n0317.json
ad4c95d15acaa5f67d87197fc3708e7840f88310a90b55a58effe8cdc084b19b  results/P05/base/M3/n0318.json
8d78fa4469c14a3d14d38d629fbaeb1bdd6b6d1efbf94f42352ddcc71e840ba1  results/P05/base/M3/n0319.json
6cc33aa6139ddf543e5f1cb44d499873bfaab470283a05969e0d7c151fc9f939  results/P05/base/M3/n0320.json
4aa642e7917eef9c28749fd6cc6e035194daa8441d622dd1872defebef92aa43  results/P05/base/M3/n0321.json
ff6629d7269e0f468b2647875449c2b219eb99bae09e3e1db823a341d226632c  results/P05/base/M3/n0322.json
3f21ecde897f0c07a38298ed93437a3359eb87d9075298c3942703455b335c00  results/P05/base/M3/n0323.json
8f01dbb02f915dddcb1652af5806bb7f512bc7923201f4e852e45a6ee51c7a70  results/P05/base/M3/n0324.json
3f5381c0cc2094f91b2fd01f1f4c97da35b6d2139c115b2824927480a84e0f0c  results/P05/base/M3/n0325.json
7da21d07007a850e01206cfd0a76da098afcafc84cd64dd30eaea1ce6f023944  results/P05/base/M3/n0326.json
```


---

## Appendix B. Audit scripts (verbatim)

These are copies of the files in `/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a4/`. None
of them imports `src/p05`, `verifiers/` or another reviewer's code. `REPO` / `HERE` are hard-coded paths; adjust them to
rerun elsewhere. `m3_lane_masks.py` and `q2_even_check.py` read `masks/L<L>.txt`, which are produced by
`irdcs_masks <L> > masks/L<L>.txt`.

### `deps_check.py` (SHA-256 `195eef2c035d56b133138b01f34654450c026058c75b1f0ad1b2e24b156e1c12`)

```python
# A4: hashes + independent re-check of every certificate file the M3 candidate theorem depends on.
# Written for this audit from the definition only (no import of src/p05, verifiers/, or other audits' code).
#
# Dependency sets (paths relative to the repository root):
#   N3  : results/P05/base/N3/n0041.json .. n0081.json   (41 files)  -- Theorem N base range
#   M3  : results/P05/base/M3/n0109.json .. n0326.json   (218 files) -- Theorem M base range
#   M3x : results/P05/base/M3/n0098.json .. n0107.json   (10 files)  -- the separate range 98..107
# Manifest text = concatenation of lines "<FAM>/nNNNN.json:<sha256 of file bytes>\n" in the stated order.
#
# Two algorithms per file, both must accept:
#   (A) literal: for every x in [1,n] count the pairs (a,m) with (x-a) % m == 0; must be exactly 1;
#       for every pair count x in [1,n] with (x-a) % m == 0; must be >= 2.
#   (B) arithmetic: least positive member s = (a-1) % m + 1; hit count = (n-s)//m + 1 if s <= n else 0;
#       mark the points s, s+m, ... in an array; every x marked exactly once, sum of hit counts == n.
# Plus: n field == file name, family field == directory, integer entries, m >= 2, distinct moduli,
# family predicate (N3: m % 3 != 0; M3: m % 3 == 0).
import hashlib, json, os, sys

REPO = "/home/user/Agentic_maths"
SETS = {
    "N3": [("N3", a) for a in range(41, 82)],
    "M3": [("M3", n) for n in range(109, 327)],
    "M3x": [("M3", n) for n in range(98, 108)],
}


def path(fam, n):
    return f"{REPO}/results/P05/base/{fam}/n{n:04d}.json"


def literal(n, C):
    cnt = [0] * (n + 1)
    for a, m in C:
        h = 0
        for x in range(1, n + 1):
            if (x - a) % m == 0:
                cnt[x] += 1
                h += 1
        if h < 2:
            return False
    return all(cnt[x] == 1 for x in range(1, n + 1))


def arithmetic(n, C):
    mark = [0] * (n + 1)
    total = 0
    for a, m in C:
        s = (a - 1) % m + 1
        h = (n - s) // m + 1 if s <= n else 0
        if h < 2:
            return False
        total += h
        for x in range(s, n + 1, m):
            mark[x] += 1
    return total == n and all(mark[x] == 1 for x in range(1, n + 1))


def check(fam, n):
    raw = open(path(fam, n), "rb").read()
    d = json.loads(raw)
    C = d["classes"]
    probs = []
    if d.get("n") != n: probs.append("n field")
    if d.get("family") != fam: probs.append("family field")
    if not all(isinstance(p, list) and len(p) == 2 and all(type(v) is int for v in p) for p in C):
        probs.append("entries not integer pairs")
        return raw, d, probs
    ms = [m for _, m in C]
    if any(m < 2 for m in ms): probs.append("modulus < 2")
    if len(set(ms)) != len(ms): probs.append("duplicate moduli")
    pred = (lambda m: m % 3 != 0) if fam == "N3" else (lambda m: m % 3 == 0)
    if not all(pred(m) for m in ms): probs.append("family predicate")
    if not probs:
        if not literal(n, C): probs.append("literal check")
        if not arithmetic(n, C): probs.append("arithmetic check")
    return raw, d, probs


out = {"sets": {}, "files": {}}
lines_by_set = {}
for key, lst in SETS.items():
    lines = []
    ok = 0
    maxcls = (0, 0)
    minmod = None
    normalised = 0
    for fam, n in lst:
        raw, d, probs = check(fam, n)
        h = hashlib.sha256(raw).hexdigest()
        rel = f"{fam}/n{n:04d}.json"
        lines.append(f"{rel}:{h}\n")
        out["files"][rel] = {"sha256": h, "classes": len(d["classes"]), "ok": not probs, "problems": probs}
        ok += not probs
        maxcls = max(maxcls, (len(d["classes"]), n))
        mm = min(m for _, m in d["classes"])
        minmod = mm if minmod is None else min(minmod, mm)
        normalised += all(1 <= a <= m for a, m in d["classes"])
    lines_by_set[key] = lines
    out["sets"][key] = {"files": len(lst), "accepted": ok, "max_classes_at": maxcls, "min_modulus": minmod,
                        "all_residues_in_1..m": normalised,
                        "manifest_sha256": hashlib.sha256("".join(lines).encode()).hexdigest()}

# combined manifests
thm = lines_by_set["N3"] + lines_by_set["M3"]                      # n >= 109 part: 259 files
full = lines_by_set["N3"] + lines_by_set["M3x"] + lines_by_set["M3"]  # whole statement: 269 files
out["manifest_THM_259_sha256"] = hashlib.sha256("".join(thm).encode()).hexdigest()
out["manifest_FULL_269_sha256"] = hashlib.sha256("".join(full).encode()).hexdigest()

# consistency with research/P05_PROOF.md section 11.2 manifest over the 351 files of (H): N3 41..81, M3 109..326, P 17..108
H = [("N3", a) for a in range(41, 82)] + [("M3", n) for n in range(109, 327)] + [("P", n) for n in range(17, 109)]
hm = hashlib.sha256()
for fam, n in H:
    hm.update(f"{fam}/n{n:04d}.json:{hashlib.sha256(open(path(fam, n), 'rb').read()).hexdigest()}\n".encode())
out["P05_PROOF_H_351_manifest_sha256"] = hm.hexdigest()

# write manifests (sha256sum -c compatible, paths relative to repo root) and the colon manifests
here = os.path.dirname(os.path.abspath(__file__))
with open(f"{here}/deps_269.sha256", "w") as f:
    for line in full:
        rel, h = line.strip().split(":")
        f.write(f"{h}  results/P05/base/{rel}\n")
with open(f"{here}/manifest_THM_259.txt", "w") as f:
    f.write("".join(thm))
with open(f"{here}/manifest_FULL_269.txt", "w") as f:
    f.write("".join(full))
json.dump(out, open(f"{here}/deps_check.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "files"}, indent=1))
bad = [k for k, v in out["files"].items() if not v["ok"]]
print("bad files:", bad)
sys.exit(1 if bad else 0)
```

### `m3_indep.py` (SHA-256 `8e34f32c008916ceafd88afe32c64318bb53456f6cd1286078bbf45599fec967`)

```python
# A4 (standalone M3 candidate theorem): independent re-implementation of the construction written in
# research/P05_M3_THEOREM.md, from that document only (no import of src/p05, verifiers/, or other audits' code).
#
#   N(a)  : a in [41,81] -> certificate results/P05/base/N3/nNNNN.json
#           a >= 82      -> {(1,2)} u {(2c,2d) : (c,d) in N(floor(a/2))}
#   M(n)  : n in [98,107] u [109,326] -> certificate results/P05/base/M3/nNNNN.json
#           n >= 327     -> {(3,3)} u {(3c-1,3d) : (c,d) in N(floor((n+1)/3))} u {(3c-2,3d) : (c,d) in M(ceil(n/3))}
#
# Checks:
#  (T) lane-length arithmetic and the step thresholds, by brute-force counting of lanes;
#  (L) lane lemma on random data;
#  (C) the constructed cover for every n in [98,107] u [109,HI_LIT] literally, and every n in (HI_LIT, HI_FAST]
#      with an array check; plus spot values up to 10^7 with the array check;
#  (D) decomposition lemma on every M3 certificate: its restriction to each lane mod 3, pulled back, is a
#      cover of the lane (modulus 1 allowed) and the three pulled-back modulus sets are pairwise disjoint;
#  (X) mutation self-test of the checkers.
import json, random, sys, functools
import numpy as np

REPO = "/home/user/Agentic_maths"
HI_LIT, HI_FAST = int(sys.argv[1]), int(sys.argv[2])
sys.setrecursionlimit(10000)


@functools.lru_cache(None)
def cert(fam, n):
    d = json.load(open(f"{REPO}/results/P05/base/{fam}/n{n:04d}.json"))
    assert d["n"] == n and d["family"] == fam
    return tuple((a, m) for a, m in d["classes"])


def ell(n, q, r):                      # lane length by the closed formula
    return (n - r) // q + 1


@functools.lru_cache(None)
def N(a):
    if 41 <= a <= 81:
        return cert("N3", a)
    assert a >= 82
    return ((1, 2),) + tuple((2 * c, 2 * d) for c, d in N(a // 2))


@functools.lru_cache(None)
def M(n):
    if 98 <= n <= 107 or 109 <= n <= 326:
        return cert("M3", n)
    assert n >= 327
    return (((3, 3),) + tuple((3 * c - 1, 3 * d) for c, d in N((n + 1) // 3))
            + tuple((3 * c - 2, 3 * d) for c, d in M(-(-n // 3))))


def literal(n, C, fam):
    """definition check; fam in {'M3','N3','any'}; returns list of problems"""
    bad = []
    ms = [m for _, m in C]
    if len(set(ms)) != len(ms): bad.append("duplicate modulus")
    if any(m < 1 for m in ms): bad.append("modulus < 1")
    if fam == "M3" and any(m % 3 for m in ms): bad.append("modulus not divisible by 3")
    if fam == "N3" and any(m % 3 == 0 or m < 2 for m in ms): bad.append("N3 predicate")
    cnt = [0] * (n + 1)
    for a, m in C:
        h = 0
        for x in range(1, n + 1):
            if (x - a) % m == 0:
                cnt[x] += 1; h += 1
        if h < 2: bad.append(f"class {(a, m)} has {h} hits")
    if any(cnt[x] != 1 for x in range(1, n + 1)): bad.append("not an exact cover")
    return bad


def fast(n, C, fam):
    bad = []
    ms = [m for _, m in C]
    if len(set(ms)) != len(ms): bad.append("duplicate modulus")
    if fam == "M3" and any(m % 3 for m in ms): bad.append("modulus not divisible by 3")
    cnt = np.zeros(n + 1, dtype=np.int32)
    for a, m in C:
        s = (a - 1) % m + 1                      # least positive member
        if s + m > n: bad.append(f"class {(a, m)} has < 2 hits")
        cnt[s::m] += 1
    if not (cnt[1:] == 1).all(): bad.append("not an exact cover")
    return bad


out = {}
# (T) lane arithmetic -----------------------------------------------------------------------------
for q in (2, 3):
    for n in range(q, 3000):
        lanes = {r: [x for x in range(1, n + 1) if x % q == r % q] for r in range(1, q + 1)}
        for r in range(1, q + 1):
            assert len(lanes[r]) == ell(n, q, r)
            assert lanes[r] == [r + q * (t - 1) for t in range(1, ell(n, q, r) + 1)]
for a in range(2, 200000):
    assert ell(a, 2, 1) == (a + 1) // 2 and ell(a, 2, 2) == a // 2
for n in range(3, 200000):
    assert (ell(n, 3, 1), ell(n, 3, 2), ell(n, 3, 3)) == (-(-n // 3), (n + 1) // 3, n // 3)
# N step: a >= 82 => 41 <= floor(a/2) < a and ceil(a/2) >= 2 ; fails at 81
assert all(41 <= a // 2 < a and (a + 1) // 2 >= 2 for a in range(82, 200000)) and 81 // 2 == 40
# M step: n >= 327 => 109 <= ceil(n/3) < n, floor((n+1)/3) >= 41, floor(n/3) >= 2 ; lanes of 326 = (109,109,108)
assert all(109 <= -(-n // 3) < n and (n + 1) // 3 >= 41 and n // 3 >= 2 for n in range(327, 200000))
assert (-(-326 // 3), 327 // 3, 326 // 3) == (109, 109, 108)
# with the other valid base ranges the recursion stays in range: every N-argument >= 41, every M-argument >= 109
out["T_lane_arithmetic"] = "PASS"

# (L) lane lemma, random ------------------------------------------------------------------------------
rng = random.Random(20260924)
for _ in range(20000):
    q = rng.randint(2, 9); r = rng.randint(1, q); n = rng.randint(r, 300); l = ell(n, q, r)
    d = rng.randint(1, 50); c = rng.randint(1, d)
    A, Mo = r + q * (c - 1), q * d
    assert 1 <= A <= Mo
    lhs = {x for x in range(1, n + 1) if (x - A) % Mo == 0}
    rhs = {r + q * (t - 1) for t in range(1, l + 1) if (t - c) % d == 0}
    assert lhs == rhs
out["L_lane_lemma_random_20000"] = "PASS"

# (C) constructed covers ------------------------------------------------------------------------------
fails = []
maxcls = (0, 0)
rng_n = list(range(98, 108)) + list(range(109, HI_FAST + 1))
for n in rng_n:
    C = M(n)
    b = literal(n, C, "M3") if n <= HI_LIT else fast(n, C, "M3")
    if b: fails.append((n, b[:2]))
    if any(not (1 <= a <= m) for a, m in C): fails.append((n, "not normalised"))
    maxcls = max(maxcls, (len(C), n))
for a in range(41, 1001):
    b = literal(a, N(a), "N3")
    if b: fails.append(("N", a, b[:2]))
spot = [10**5, 3**11 - 1, 3**11, 3**11 + 1, 2 * 3**11 + 1, 10**6, 3**13, 10**7, 10**7 + 1]
for n in spot:
    b = fast(n, M(n), "M3")
    if b: fails.append((n, b[:2]))
out["C_constructed"] = {"literal_range": [98, 107, 109, HI_LIT], "fast_range": [HI_LIT + 1, HI_FAST],
                        "N_literal_range": [41, 1000], "spot": spot, "fails": fails,
                        "max_classes_in_range": maxcls,
                        "classes_at_spot": {str(n): len(M(n)) for n in spot}}

# (D) decomposition lemma on the certificates --------------------------------------------------------
dec_fail = []
for n in list(range(98, 108)) + list(range(109, 327)):
    C = cert("M3", n)
    Dsets = []
    for r in (1, 2, 3):
        l = ell(n, 3, r)
        # every class lies in exactly one lane; normalise a into [1,m] first
        lane_cls = [(((a - 1) % m + 1 - r) // 3 + 1, m // 3) for a, m in C if ((a - 1) % m + 1 - r) % 3 == 0]
        b = literal(l, lane_cls, "any")
        if b: dec_fail.append((n, r, b[:2]))
        Dsets.append({d for _, d in lane_cls})
    if Dsets[0] & Dsets[1] or Dsets[0] & Dsets[2] or Dsets[1] & Dsets[2]:
        dec_fail.append((n, "lane modulus sets not disjoint"))
    if sum(len(s) for s in Dsets) != len(C): dec_fail.append((n, "class count"))
out["D_decomposition_on_certificates"] = {"files": 228, "fails": dec_fail}

# (X) mutation self-test -------------------------------------------------------------------------------
mut_ok = True
for n in (98, 108 + 1, 200, 326, 400, 1000):
    C = list(M(n))
    a0, m0 = C[0]
    for Cm in (C[1:], [(a0 + 1, m0)] + C[1:], C + [(1, 3 * 1000003)], [(a0, m0 + 1)] + C[1:]):
        if not literal(n, Cm, "M3") or not fast(n, Cm, "M3"):
            mut_ok = False
out["X_mutations_rejected"] = mut_ok
print(json.dumps(out, indent=1))
ok = not fails and not dec_fail and mut_ok
print("ALL_PASS" if ok else "FAILURES")
sys.exit(0 if ok else 1)
```

### `m3_sat_own.py` (SHA-256 `51206aa75a45bd73aa78571ec2557182288a3760605abc71f3d8293022b4cf2a`)

```python
# A4 (audit of the M3 candidate theorem): does an IRDCS of length n with every modulus divisible by 3 exist?
# Own CNF encoding, written for this audit from the definition only.  It shares no code with src/p05,
# with R2's scripts (r2/sat_family.py uses residue indexing + pysat seqcounter cardinality encodings)
# or with any other file in the repository.
#
# Encoding.  A congruence x = a (mod m) meets [1,n] in {s, s+m, s+2m, ...} where s in [1,m] is its least
# positive member; it has >= 2 points in [1,n] iff s + m <= n.  So the admissible congruences for the
# M3 family are exactly the pairs (s, m) with 3 | m, 1 <= s <= m, s + m <= n (hence m <= n-1).
# One Boolean variable per admissible pair.  Constraints, all written out by hand as plain clauses:
#   (E) every x in [1,n]: at least one selected pair contains x (one clause) and at most one
#       (pairwise binary clauses);
#   (D) every modulus m: at most one selected pair with that modulus (pairwise binary clauses).
# A model is exactly an M3 cover of [1,n]; the model is re-checked literally against the definition.
#
# usage: python3 m3_sat_own.py SOLVER N [N ...]      (SOLVER = cadical195 | kissat404 | ...)
# prints one JSON line per N.  Single-threaded.
import hashlib, json, sys, time
from pysat.solvers import Solver


def build(n):
    var = {}
    for m in range(3, n, 3):
        for s in range(1, m + 1):
            if s + m <= n:
                var[(s, m)] = len(var) + 1
    through = {x: [] for x in range(1, n + 1)}
    for (s, m), v in var.items():
        for x in range(s, n + 1, m):
            through[x].append(v)
    clauses = []
    for x in range(1, n + 1):
        L = through[x]
        clauses.append(list(L))
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                clauses.append([-L[i], -L[j]])
    per_mod = {}
    for (s, m), v in var.items():
        per_mod.setdefault(m, []).append(v)
    for m, L in per_mod.items():
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                clauses.append([-L[i], -L[j]])
    return var, clauses


def dimacs(nv, clauses):
    out = ["p cnf %d %d" % (nv, len(clauses))]
    out += [" ".join(map(str, c)) + " 0" for c in clauses]
    return ("\n".join(out) + "\n").encode()


def literal_check(n, sol):
    # sol: list of (s, m).  Definition check: distinct moduli, all divisible by 3, exact cover, >= 2 hits.
    ms = [m for _, m in sol]
    assert len(set(ms)) == len(ms), "duplicate modulus"
    assert all(m % 3 == 0 and m >= 3 for m in ms), "modulus not divisible by 3"
    for s, m in sol:
        assert sum(1 for x in range(1, n + 1) if (x - s) % m == 0) >= 2, "fewer than 2 hits"
    for x in range(1, n + 1):
        assert sum(1 for s, m in sol if (x - s) % m == 0) == 1, "x=%d not covered exactly once" % x


if __name__ == "__main__":
    solver = sys.argv[1]
    for n in map(int, sys.argv[2:]):
        var, clauses = build(n)
        if any(len(c) == 0 for c in clauses):
            print(json.dumps({"n": n, "solver": solver, "status": "UNSAT_TRIVIAL_EMPTY_CLAUSE"}), flush=True)
            continue
        cnf_sha = hashlib.sha256(dimacs(len(var), clauses)).hexdigest()
        t0 = time.time()
        with Solver(name=solver, bootstrap_with=clauses) as S:
            res = S.solve()
            dt = time.time() - t0
            rec = {"n": n, "solver": solver, "vars": len(var), "clauses": len(clauses),
                   "cnf_sha256": cnf_sha, "sec": round(dt, 2)}
            if res:
                inv = {v: k for k, v in var.items()}
                sol = sorted((inv[l] for l in S.get_model() if l > 0 and l in inv), key=lambda p: p[1])
                literal_check(n, sol)
                rec.update(status="SAT", classes=[[s, m] for s, m in sol], literal_check="PASS")
            else:
                rec.update(status="UNSAT")
        rec["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        print(json.dumps(rec), flush=True)
```

### `irdcs_masks.c` (SHA-256 `9f398cffb328e80d04308c1a9e09965aa49f1a6d202c77d080d7cb8b8cf1664f`)

```c
/* A4: exhaustive enumeration of all IRDCS of length L (written for this audit from the definition only).
 * IRDCS of length L: congruences with pairwise distinct moduli m >= 2, every x in [1,L] in exactly one,
 * every congruence containing >= 2 points of [1,L].
 * Branch on the least uncovered x.  Its class must have x as its least point in [1,L] (a smaller point
 * x - m >= 1 would already be covered by another class), so m >= x; it needs a second point, so
 * x + m <= L.  The class is then {x, x+m, x+2m, ...} and it must avoid covered points.  Every IRDCS is
 * produced exactly once (its classes are listed in the order of their least points).
 * Output: "L count distinct_masks" on stderr; the distinct modulus-set bitmasks (bit m set iff modulus m
 * is used) as decimal numbers, one per line, on stdout (sorted, unique).
 * usage: irdcs_masks L > masks_L.txt
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static int L;
static long long count;
static uint64_t *tab; static size_t tabcap, tabn;   /* open-addressing hash set of masks (0 = empty) */

static void insert(uint64_t k) {
    size_t h = (size_t)((k * 0x9E3779B97F4A7C15ULL) >> 20) & (tabcap - 1);
    while (tab[h]) { if (tab[h] == k) return; h = (h + 1) & (tabcap - 1); }
    tab[h] = k; tabn++;
    if (tabn * 2 > tabcap) {                                  /* grow */
        size_t oc = tabcap; uint64_t *ot = tab;
        tabcap *= 2; tab = calloc(tabcap, sizeof *tab); tabn = 0;
        if (!tab) { fprintf(stderr, "oom\n"); exit(3); }
        for (size_t i = 0; i < oc; i++) if (ot[i]) insert(ot[i]);
        free(ot);
    }
}

static void rec(uint64_t covered, uint64_t used, uint64_t full) {
    if (covered == full) { count++; insert(used); return; }
    int x = __builtin_ctzll(~covered) + 1;            /* least uncovered point (bit x-1) */
    for (int m = (x > 2 ? x : 2); x + m <= L; m++) {
        if (used & (1ULL << m)) continue;
        uint64_t cls = 0; int ok = 1;
        for (int y = x; y <= L; y += m) {
            uint64_t b = 1ULL << (y - 1);
            if (covered & b) { ok = 0; break; }
            cls |= b;
        }
        if (ok) rec(covered | cls, used | (1ULL << m), full);
    }
}

static int cmp(const void *a, const void *b) {
    uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b; return (x > y) - (x < y);
}

int main(int argc, char **argv) {
    if (argc < 2) return 2;
    L = atoi(argv[1]);
    if (L < 1 || L > 62) return 2;
    tabcap = 1 << 16; tab = calloc(tabcap, sizeof *tab);
    uint64_t full = (L == 64) ? ~0ULL : ((1ULL << L) - 1);
    rec(0, 0, full);
    uint64_t *arr = malloc((tabn + 1) * sizeof *arr); size_t k = 0;
    for (size_t i = 0; i < tabcap; i++) if (tab[i]) arr[k++] = tab[i];
    qsort(arr, k, sizeof *arr, cmp);
    for (size_t i = 0; i < k; i++) printf("%llu\n", (unsigned long long)arr[i]);
    fprintf(stderr, "L=%d count=%lld distinct_masks=%zu\n", L, count, k);
    return 0;
}
```

### `m3_lane_masks.py` (SHA-256 `2e8dfd482d16fdc119e02e0bdca3c15fb3da1af663cc09c10359d74f674a79db`)

```python
# A4: third, structurally different check of "no IRDCS of length n with all moduli divisible by 3" for n <= 97,
# via the decomposition lemma of research/P05_M3_THEOREM.md (Lemma 3):
#   an M3 cover of length n (n >= 3) exists  <=>  there are covers K_1, K_2, K_3 of the lane lengths
#   l_1 = ceil(n/3), l_2 = floor((n+1)/3), l_3 = floor(n/3), where modulus 1 is allowed (the one-class cover
#   {(1,1)}, needing l_r >= 2), whose modulus sets are pairwise disjoint.
# A cover of length L with modulus 1 is exactly {(1,1)}; any other cover of length L is an IRDCS of length L
# (all moduli >= 2).  masks/L<L>.txt lists every modulus set (bitmask, bit m <-> modulus m) of an IRDCS of
# length L, produced by the exhaustive enumerator irdcs_masks.c (every IRDCS generated exactly once).
# So M3(n) is non-empty iff three pairwise disjoint masks exist in F(l_1) x F(l_2) x F(l_3), where
# F(L) = masks(L) u {bit 1} (the latter only if L >= 2).
import json, sys
import numpy as np

HERE = "/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a4"
LMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 33


def masks(L):
    return [int(s) for s in open(f"{HERE}/masks/L{L}.txt").read().split()]


F = {}
for L in range(1, LMAX + 1):
    base = masks(L) if L >= 2 else []
    fam = base + ([1 << 1] if L >= 2 else [])
    F[L] = np.array(sorted(set(fam)), dtype=np.uint64)


def exists(n):
    l1, l2, l3 = -(-n // 3), (n + 1) // 3, n // 3
    A, B, C = F[l1], F[l2], F[l3]
    if min(len(A), len(B), len(C)) == 0:
        return None, (l1, l2, l3)
    witness = None
    for i in range(0, len(A), 256):
        Ai = A[i:i + 256]
        ok = (Ai[:, None] & B[None, :]) == 0
        ii, jj = np.nonzero(ok)
        if len(ii) == 0:
            continue
        U = np.unique(Ai[ii] | B[jj])
        for k in range(0, len(U), 2048):
            Uk = U[k:k + 2048]
            hit = ((Uk[:, None] & C[None, :]) == 0)
            if hit.any():
                u_idx, c_idx = np.argwhere(hit)[0]
                u = int(Uk[u_idx]); c = int(C[c_idx])
                # recover a, b
                for a in Ai:
                    for b in B:
                        if int(a) & int(b) == 0 and (int(a) | int(b)) == u:
                            witness = (int(a), int(b), c)
                            break
                    if witness: break
                return witness, (l1, l2, l3)
    return None, (l1, l2, l3)


def bits(x):
    return [m for m in range(64) if x >> m & 1]


res = {}
for n in range(3, 3 * LMAX + 3):
    l1 = -(-n // 3)
    if l1 > LMAX:
        break
    w, lanes = exists(n)
    res[n] = {"lanes": lanes, "exists": w is not None,
              "witness_moduli_d": [bits(x) for x in w] if w else None}
none = [n for n in res if not res[n]["exists"]]
some = [n for n in res if res[n]["exists"]]
print(json.dumps({"LMAX": LMAX, "n_range": [3, max(res)], "M3_empty_for": none, "M3_nonempty_for": some,
                  "witnesses": {n: res[n] for n in some},
                  "family_sizes": {L: int(len(F[L])) for L in F}}, indent=None))
```

### `q2_even_check.py` (SHA-256 `025134d98df4e9221640f40f09668b241bb7fcefaa840eedef6f31e2c15b4627`)

```python
# A4 side check of the remark in research/P05_M3_THEOREM.md: an IRDCS of length n with every modulus even
# exists iff n in {21,22,23} or n >= 33 (from Lemma 3 with q = 2 and E = {11} u [17, oo)).
# Two methods for 2 <= n <= 64: (a) lane masks (Lemma 3, q = 2) from masks/L*.txt;
# (b) direct SAT with the same pairwise encoding as m3_sat_own.py but with "2 | m" (CaDiCaL 1.9.5), n <= 44.
import json, sys
from pysat.solvers import Solver
HERE = "/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/a4"


def fam(L):
    if L < 2: return []
    return [int(s) for s in open(f"{HERE}/masks/L{L}.txt").read().split()] + [1 << 1]


def by_masks(n):
    A, B = fam(-(-n // 2)), fam(n // 2)
    return any(a & b == 0 for a in A for b in B)


def by_sat(n, q=2):
    var = {}
    for m in range(q, n, q):
        for s in range(1, m + 1):
            if s + m <= n: var[(s, m)] = len(var) + 1
    thr = {x: [] for x in range(1, n + 1)}
    for (s, m), v in var.items():
        for x in range(s, n + 1, m): thr[x].append(v)
    cl = []
    for x in range(1, n + 1):
        L = thr[x]
        if not L: return False
        cl.append(L); cl += [[-L[i], -L[j]] for i in range(len(L)) for j in range(i + 1, len(L))]
    pm = {}
    for (s, m), v in var.items(): pm.setdefault(m, []).append(v)
    for L in pm.values(): cl += [[-L[i], -L[j]] for i in range(len(L)) for j in range(i + 1, len(L))]
    with Solver(name="cadical195", bootstrap_with=cl) as S:
        ok = S.solve()
        if ok:
            inv = {v: k for k, v in var.items()}
            sol = [inv[l] for l in S.get_model() if l > 0 and l in inv]
            for x in range(1, n + 1): assert sum((x - s) % m == 0 for s, m in sol) == 1
            assert all(m % q == 0 for _, m in sol) and len({m for _, m in sol}) == len(sol)
            assert all(sum((x - s) % m == 0 for x in range(1, n + 1)) >= 2 for s, m in sol)
        return ok


mk = [n for n in range(2, 67) if by_masks(n)]
sat = [n for n in range(2, 45) if by_sat(n)]
pred = [n for n in range(2, 67) if n in (21, 22, 23) or n >= 33]
print(json.dumps({"masks_exist_2_66": mk, "sat_exist_2_44": sat,
                  "masks_agree_with_claim": mk == pred,
                  "sat_agree_with_claim": sat == [n for n in pred if n <= 44]}))
```
