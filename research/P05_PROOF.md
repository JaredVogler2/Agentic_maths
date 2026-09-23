# P05: covers of every length n ≥ 17 with minimum modulus ≥ 3

**Label: `PROOF_DRAFT`**, resting on a finite set of certificates labelled `VERIFIED_FINITE_RESULT`.
The argument has **not** had independent expert review. This session was **offline**, so the
prior-art and openness check in §12 is still **required** before any public claim. Do not call
the result `SOLVED` until both are done.

Problem source: `research/P04_SOURCE_DOSSIER.md` (question Q2) and
`prompts/P05_EXACT_CONGRUENCE_COVER_MIN_MODULUS.md`. Code: `src/p05/`. Certificates:
`results/P05/base/{P,N3,M3}/`. Independent verifiers: `verifiers/p05_verify.{py,c}`.

---

## 0. Statement and outline

**Main Theorem.** For every integer n ≥ 17 there is a cover of length n (definition in §1) whose
moduli are all ≥ 3. For every n ≥ 109 there is even such a cover whose moduli are all divisible by 3.

The theorem is conditional on hypothesis **(H)** of §5. (H) says that 351 explicit finite
certificates are valid covers. Each certificate can be checked mechanically, and all of them have
been checked by several independent programs (§11). The logic of the proof is:

1. **Lane lemma (§2).** Take the residue class ("lane") Λ_r of [1, n] mod q. A cover of
   [1, |Λ_r|] can be copied onto Λ_r by x = r + q(t − 1). Each copied class is a *full*
   congruence class of [1, n] with modulus q·d, and it keeps its hit count.
2. **Valuation separation (§3).** We use two families:
   * N3: no modulus is divisible by 3; modulus 2 is allowed.
   * M3: every modulus is divisible by 3.

   Two recursions assemble a cover from lane covers. They put moduli with different 3-adic
   valuations (or different sizes) on different lanes, so no two moduli ever coincide.
   * N3(a) = {(1,2)} ∪ 2·N3(⌊a/2⌋).
   * M3(n) = {(3,3)} ∪ lift_{3,2}(N3(ℓ_2)) ∪ lift_{3,1}(M3(ℓ_1)).
3. **Two strong inductions (§6, §7).**
   * N3 covers exist for every a ≥ 41, from bases 41 ≤ a ≤ 81.
   * M3 covers exist for every n ≥ 109, from bases 109 ≤ n ≤ 326.
4. **Finite range (§8).** Direct certificates cover 17 ≤ n ≤ 108. Every M3 cover is a P cover.

No non-existence (INFEASIBLE) result is used anywhere in the proof.

---

## 1. Definitions and conventions

Throughout, [n] = {1, 2, …, n}. All letters denote integers.

**Classes.** A *class* is a pair (a, m) with m ≥ 2 and 1 ≤ a ≤ m. It stands for the congruence
x ≡ a (mod m). Every congruence with modulus m ≥ 2 has exactly one such representative a.
Inside [n] the class is

  S_n(a, m) = {x ∈ [n] : x ≡ a (mod m)} = {a, a + m, a + 2m, …} ∩ [n].

The equality holds because 1 ≤ a ≤ m: the least positive element of the residue class is a. The
*hit count* is h_n(a, m) = |S_n(a, m)|, and h_n(a, m) = ⌊(n − a)/m⌋ + 1 when a ≤ n.

**Covers.** A *cover of length n* is a finite set C of classes such that:

* (C1) the moduli of the classes in C are pairwise distinct;
* (C2) every x ∈ [n] lies in S_n(a, m) for exactly one (a, m) ∈ C, so the sets S_n(a, m),
  (a, m) ∈ C, partition [n];
* (C3) h_n(a, m) ≥ 2 for every (a, m) ∈ C.

Write mod(C) = {m : (a, m) ∈ C}. By (C1), |mod(C)| = |C|.

**Families.** A cover C of length n belongs to

* **P(n)** if every m ∈ mod(C) satisfies m ≥ 3 (this is the target);
* **N3(n)** if no m ∈ mod(C) is divisible by 3 (modulus 2 is allowed);
* **M3(n)** if every m ∈ mod(C) is divisible by 3.

"N3(a) exists" means that N3(a) ≠ ∅, and so on. Since every modulus is ≥ 2, a multiple of 3
among the moduli is ≥ 3. Therefore **every M3 cover is a P cover**: M3(n) ⊆ P(n).

**Relation to the MathOverflow formulation.** The dossier (Q2) asks for finitely many congruences
x ≡ a_i (mod m_i) with distinct moduli m_1 < … < m_r such that every integer of [n] satisfies
exactly one of them and each is satisfied by at least two integers of [n]. It then asks whether
m_1 ≥ 3 is possible for every n ≥ 17. The two formulations match as follows:

* sort the moduli of a set of normalised classes with distinct moduli, and replace each
  congruence by its normalised representative;
* "minimum modulus ≥ 3" means "every modulus ≥ 3".

Whether the original definition admits modulus 1 does not matter for Q2, because Q2 requires
m_1 ≥ 3. In our auxiliary family N3 the requirement m ≥ 2 **is** used (Lemma 3.1), which is why
it is part of the definition of a class.

---

## 2. Lanes and the lane lemma

Fix q ≥ 2 and r with 1 ≤ r ≤ q. For n ≥ r define

  Λ_r = Λ_r(n, q) = {x ∈ [n] : x ≡ r (mod q)},  ℓ_r = ℓ_r(n, q) = ⌊(n − r)/q⌋ + 1,

  φ_r : [ℓ_r] → Λ_r,  φ_r(t) = r + q(t − 1).

**Lemma 2.1 (lanes).**

* (a) φ_r is a bijection from [ℓ_r] onto Λ_r, so |Λ_r| = ℓ_r.
* (b) Suppose n ≥ q. Then the q lanes Λ_1, …, Λ_q partition [n], and ℓ_1 + … + ℓ_q = n.
* (c) Every lane length satisfies ⌊n/q⌋ ≤ ℓ_r ≤ ⌈n/q⌉. Also ℓ_1 ≥ ℓ_2 ≥ … ≥ ℓ_q.

*Proof.*

(a) Let t ∈ [ℓ_r] and x = φ_r(t). Then x ≥ r ≥ 1, and x ≤ r + q⌊(n − r)/q⌋ ≤ n. Also
x ≡ r (mod q). So φ_r maps [ℓ_r] into Λ_r, and it is injective because q ≠ 0.

For surjectivity, let x ∈ Λ_r. Then q | x − r, and x − r ≥ 1 − q > −q, so x − r = q(t − 1) with
t ≥ 1. Moreover t − 1 = (x − r)/q ≤ (n − r)/q, and t − 1 is an integer, so t − 1 ≤ ⌊(n − r)/q⌋.
Hence t ≤ ℓ_r and x = φ_r(t).

(b) Every x ∈ [n] is congruent mod q to exactly one r ∈ {1, …, q}. The count identity follows
from (a).

(c) Write n = qk + s with 0 ≤ s < q. For r ≤ s we have (n − r)/q = k + (s − r)/q with
0 ≤ (s − r)/q < 1, so ℓ_r = k + 1. For s < r ≤ q we have (n − r)/q = k − (r − s)/q with
0 < (r − s)/q ≤ 1, so ℓ_r = k. In both cases k ≤ ℓ_r ≤ k + 1, and ℓ_r = k + 1 exactly when
r ≤ s. If s = 0 then all ℓ_r equal k = n/q. If s > 0 then ⌈n/q⌉ = k + 1. ∎

**Lemma 2.2 (the lane lengths used below).** The proof of 2.1(c) with q = 2 and q = 3 gives:

| length | ℓ_1 | ℓ_2 | ℓ_3 |
|---|---|---|---|
| a = 2k | k | k | – |
| a = 2k + 1 | k + 1 | k | – |
| n = 3k | k | k | k |
| n = 3k + 1 | k + 1 | k | k |
| n = 3k + 2 | k + 1 | k + 1 | k |

So ℓ_1(a, 2) = ⌈a/2⌉ and ℓ_2(a, 2) = ⌊a/2⌋. Also ℓ_1(n, 3) = ⌈n/3⌉, ℓ_2(n, 3) = ⌊(n+1)/3⌋ and
ℓ_3(n, 3) = ⌊n/3⌋. ∎

**Lemma 2.3 (lane lemma, one class).** Let q ≥ 2, 1 ≤ r ≤ q, n ≥ r and ℓ = ℓ_r(n, q). Let (c, d)
satisfy d ≥ 1 and 1 ≤ c ≤ d. Put

  A = r + q(c − 1),  M = q d.

Then:

* (a) 1 ≤ A ≤ M, so (A, M) is a normalised class whenever M ≥ 2;
* (b) **S_n(A, M) = φ_r(S_ℓ(c, d))**. In particular, the full congruence class x ≡ A (mod M)
  meets [n] only inside the lane Λ_r;
* (c) h_n(A, M) = h_ℓ(c, d).

*Proof.*

(a) A ≥ r ≥ 1. Also A = r + qc − q ≤ q + qc − q = qc ≤ qd = M, using r ≤ q and c ≤ d.

(b) First take t ∈ S_ℓ(c, d), so t ∈ [ℓ] and d | t − c. By Lemma 2.1(a), x = φ_r(t) ∈ [n]. Then
x − A = q(t − c), and d | t − c gives qd | q(t − c). So x ∈ S_n(A, M).

Conversely, take x ∈ S_n(A, M). Since q | M and A ≡ r (mod q), we get x ≡ A ≡ r (mod q), so
x ∈ Λ_r. This is the step that rules out any point of [n] outside the lane. By Lemma 2.1(a),
x = φ_r(t) for a unique t ∈ [ℓ]. Now qd | x − A = q(t − c), and q ≠ 0, so d | t − c. Hence
t ∈ S_ℓ(c, d).

(c) This follows from (b), because φ_r is injective. ∎

For a set C of classes, define the *lift*

  lift_{q,r}(C) = {(r + q(c − 1), q d) : (c, d) ∈ C}.

In particular lift_{2,2}(C) = {(2c, 2d)} = 2·C, lift_{3,1}(C) = {(3c − 2, 3d)} and
lift_{3,2}(C) = {(3c − 1, 3d)}.

**Corollary 2.4 (lifting a cover).** Let C be a cover of length ℓ = ℓ_r(n, q). Then:

* (i) lift_{q,r}(C) consists of normalised classes;
* (ii) its moduli are q·mod(C), which are pairwise distinct, and (c, d) ↦ (r + q(c−1), qd) is a
  bijection C → lift_{q,r}(C);
* (iii) the sets S_n(A, M), (A, M) ∈ lift_{q,r}(C), partition Λ_r, and each of them is contained
  in Λ_r;
* (iv) every lifted class has h_n(A, M) = h_ℓ(c, d) ≥ 2.

*Proof.*

(i) follows from Lemma 2.3(a), since qd ≥ 2q ≥ 4.

(ii) The moduli d of C are pairwise distinct by (C1), and m ↦ qm is injective. So the moduli qd
are pairwise distinct, and hence the lifted classes are pairwise distinct.

(iii) By (C2), the sets S_ℓ(c, d) partition [ℓ]. The bijection φ_r carries this partition to a
partition of Λ_r, and Lemma 2.3(b) identifies the image sets with the S_n(A, M).

(iv) follows from Lemma 2.3(c) and (C3). ∎

**Lemma 2.5 (single lane class).** For 1 ≤ r ≤ q ≤ n, the class (r, q) is normalised and
S_n(r, q) = Λ_r, so h_n(r, q) = ℓ_r. ∎ (This is the definition of Λ_r.)

**Lemma 2.6 (assembly).** Let n ≥ q. For each r ∈ [q], let F_r be a finite set of normalised
classes such that:

* (i) every S_n(A, M) with (A, M) ∈ F_r is contained in Λ_r, and these sets partition Λ_r;
* (ii) h_n(A, M) ≥ 2 for every (A, M) ∈ F_r;
* (iii) all the moduli occurring in F_1 ∪ … ∪ F_q are pairwise distinct. This means distinct
  within each F_r and across different r.

Then C = F_1 ∪ … ∪ F_q is a cover of length n.

*Proof.* (C1) is (iii), and (C3) is (ii). For (C2), take x ∈ [n]. By Lemma 2.1(b), x lies in
exactly one lane Λ_r. By (i) it lies in exactly one class of F_r. It lies in no class of F_{r'}
for r' ≠ r, because every such class meets [n] only inside Λ_{r'}, and Λ_{r'} ∩ Λ_r = ∅. ∎

---

## 3. Valuation separation

Let v_3(m) be the exponent of 3 in m (so v_3(m) ≥ 1 exactly when 3 | m).

**Lemma 3.1 (moduli in the N3 step).** Let D be a finite set of integers ≥ 2, none divisible by 3.
Then {2} ∪ 2D consists of |D| + 1 pairwise distinct integers, none divisible by 3.

*Proof.* d ↦ 2d is injective. Also 2 ∉ 2D, because 2d ≥ 4 when d ≥ 2 (this is where m ≥ 2 is
used). Since gcd(2, 3) = 1, 3 | 2d would force 3 | d, which is false. Finally, 3 ∤ 2. ∎

**Lemma 3.2 (moduli in the M3 step).** Let D_N and D_M be finite sets of integers ≥ 2 such that
3 ∤ d for every d ∈ D_N and 3 | d for every d ∈ D_M. Then the three sets

  {3},  3D_N,  3D_M

are pairwise disjoint, each of them is injectively indexed, and every element of their union is
divisible by 3 (so it is ≥ 3).

*Proof.*

* Every element is 3 times an integer.
* For d ∈ D_N, v_3(3d) = 1 and 3d ≥ 6. For d' ∈ D_M, v_3(3d') ≥ 2. Also v_3(3) = 1.
* 3D_N ∩ 3D_M = ∅ because the valuations differ.
* {3} ∩ 3D_M = ∅ because the valuations differ.
* {3} ∩ 3D_N = ∅ because 3d ≥ 6 > 3.
* Multiplication by 3 is injective. ∎

---

## 4. The two recursion steps

**Proposition 4.1 (N3 step).** Let a ≥ 2 and {r, r_s} = {1, 2}. Suppose that ℓ_{r_s}(a, 2) ≥ 2,
and that C ∈ N3(ℓ_r(a, 2)). Then

  C' = {(r_s, 2)} ∪ lift_{2,r}(C) ∈ N3(a).

*Proof.* Apply Lemma 2.6 with q = 2, F_{r_s} = {(r_s, 2)} and F_r = lift_{2,r}(C).

* Condition (i): for F_{r_s} this is Lemma 2.5; for F_r it is Corollary 2.4(iii).
* Condition (ii): h_a(r_s, 2) = ℓ_{r_s} ≥ 2, and the lifted classes satisfy Corollary 2.4(iv).
* Condition (iii): the moduli are {2} ∪ 2·mod(C). They are pairwise distinct by
  Corollary 2.4(ii) and Lemma 3.1 (with D = mod(C)).

Lemma 3.1 also shows that no modulus is divisible by 3. ∎

With the choice r = 2, r_s = 1 used below: C' = {(1, 2)} ∪ 2·C, where 2·C = {(2c, 2d)}. This is
the classical doubling (odd numbers form one class, and the even numbers 2t carry a scaled copy
of a cover of [⌊a/2⌋]).

**Proposition 4.2 (M3 step).** Let n ≥ 3 and {r_s, r_i, r_v} = {1, 2, 3}. Suppose that
ℓ_{r_s}(n, 3) ≥ 2, that C_N ∈ N3(ℓ_{r_i}(n, 3)), and that C_M ∈ M3(ℓ_{r_v}(n, 3)). Then

  C' = {(r_s, 3)} ∪ lift_{3,r_i}(C_N) ∪ lift_{3,r_v}(C_M) ∈ M3(n).

*Proof.* Apply Lemma 2.6 with q = 3, F_{r_s} = {(r_s, 3)}, F_{r_i} = lift_{3,r_i}(C_N) and
F_{r_v} = lift_{3,r_v}(C_M).

* Conditions (i) and (ii): as in Proposition 4.1, using Lemma 2.5, Corollary 2.4 and
  ℓ_{r_s} ≥ 2.
* Condition (iii): the moduli are {3} ∪ 3·mod(C_N) ∪ 3·mod(C_M). They are pairwise distinct by
  Corollary 2.4(ii) (within each lift) and Lemma 3.2 (across the three groups), with
  D_N = mod(C_N) and D_M = mod(C_M).

Every modulus is divisible by 3 by Lemma 3.2. ∎

*Remark 4.3.* The only property of the three modulus sets used in Proposition 4.2 is that
{1}, mod(C_N) and mod(C_M) are pairwise disjoint. Two lanes carrying arbitrary covers (modulus 2
allowed) with disjoint modulus sets, plus a single class on the third lane, therefore also give an
M3 cover. This is how the structured "lane-split" base search in `src/p05/base_search.py`
(`--method lanesplit`) finds some M3 base certificates. The proof never relies on how a
certificate was found: every base certificate is checked directly against the definition (§11).

---

## 5. The finite hypothesis (H)

(H) is the statement that each of the following 351 files contains a valid cover of the stated
length and family:

| family | lengths | count | files |
|---|---|---|---|
| N3 | 41 ≤ a ≤ 81 | 41 | `results/P05/base/N3/n0041.json` … `n0081.json` |
| M3 | 109 ≤ n ≤ 326 | 218 | `results/P05/base/M3/n0109.json` … `n0326.json` |
| P | 17 ≤ n ≤ 108 | 92 | `results/P05/base/P/n0017.json` … `n0108.json` |

For a file with length n, family F and class list C, "valid" means that the following finitely
many checks all hold:

1. every pair (a, m) ∈ C has m ≥ 2. (Normalisation 1 ≤ a ≤ m is not required: a representative
   outside [1, m] denotes the same congruence, and the verifiers reduce it mod m.)
2. The moduli are pairwise distinct.
3. The family predicate holds for every modulus:
   * N3: m mod 3 ≠ 0;
   * M3: m mod 3 = 0;
   * P: m ≥ 3.
4. Every x ∈ [n] satisfies exactly one congruence.
5. Every congruence is satisfied by at least two x ∈ [n].

How (H) was checked, and by which programs, is in §11. The repository holds more certificates than
(H) needs; the rest are redundant for the proof (§10.3).

---

## 6. Theorem A: N3 covers for every a ≥ 41

**Theorem A.** Assume (H). Then N3(a) ≠ ∅ for every a ≥ 41.

*Proof.* We use strong induction on a.

**Base, 41 ≤ a ≤ 81.** (H) gives the certificate.

**Step, a ≥ 82.** Assume N3(a') ≠ ∅ for all 41 ≤ a' < a. Apply Proposition 4.1 with r = 2 and
r_s = 1, so the induction recurses on lane 2 and puts the single class (1, 2) on lane 1. By
Lemma 2.2 the lane lengths are:

* a = 2k, with k ≥ 41 because a ≥ 82: ℓ_2 = k and ℓ_1 = k.
  * 41 ≤ k = ℓ_2 < 2k = a;
  * ℓ_1 = k ≥ 41 ≥ 2.
* a = 2k + 1, with k ≥ 41 because a ≥ 83: ℓ_2 = k and ℓ_1 = k + 1.
  * 41 ≤ k = ℓ_2 < 2k + 1 = a;
  * ℓ_1 = k + 1 ≥ 42 ≥ 2.

In both cases 41 ≤ ℓ_2 < a, so the induction hypothesis gives C ∈ N3(ℓ_2). Also ℓ_1 ≥ 2, so
Proposition 4.1 gives {(1, 2)} ∪ 2·C ∈ N3(a). ∎

*Sharpness of the case split.* ℓ_2(a, 2) = ⌊a/2⌋ ≥ 41 holds exactly when a ≥ 82, and
ℓ_2(81, 2) = 40. So 81 is the largest length that must be a base. This is one less than the
range [41, 82] originally proposed. The certificate `n0082.json` exists but is not used, because
a = 82 is obtained from N3(41).

---

## 7. Theorem B: M3 covers for every n ≥ 109

**Theorem B.** Assume (H). Then M3(n) ≠ ∅ for every n ≥ 109.

*Proof.* We use strong induction on n.

**Base, 109 ≤ n ≤ 326.** (H) gives the certificate.

**Step, n ≥ 327.** Assume M3(n') ≠ ∅ for all 109 ≤ n' < n. Apply Proposition 4.2 with r_v = 1,
r_i = 2 and r_s = 3: M3 on lane 1, N3 on lane 2, and the single class (3, 3) on lane 3. By
Lemma 2.2 the lane lengths are:

| n | k | ℓ_1 (M3 lane) | ℓ_2 (N3 lane) | ℓ_3 (single class) |
|---|---|---|---|---|
| 3k | k ≥ 109 (since n ≥ 327) | k | k | k |
| 3k + 1 | k ≥ 109 (since n ≥ 328) | k + 1 | k | k |
| 3k + 2 | k ≥ 109 (since n ≥ 329) | k + 1 | k + 1 | k |

In every row:

* **M3 lane:** 109 ≤ k ≤ ℓ_1 ≤ k + 1 < 3k ≤ n. The inequality k + 1 < 3k holds because k ≥ 1.
  So the induction hypothesis gives C_M ∈ M3(ℓ_1).
* **N3 lane:** ℓ_2 ≥ k ≥ 109 ≥ 41, so Theorem A gives C_N ∈ N3(ℓ_2). This step does not use the
  induction on M3.
* **Single-class lane:** ℓ_3 = k ≥ 109 ≥ 2.

Proposition 4.2 then gives

  {(3, 3)} ∪ {(3c − 1, 3d) : (c, d) ∈ C_N} ∪ {(3c − 2, 3d) : (c, d) ∈ C_M} ∈ M3(n). ∎

*Sharpness of the case split.* ⌊n/3⌋ ≥ 109 holds exactly when n ≥ 327, and n = 326 has lane
lengths (109, 109, 108). So 326 is the largest length at which a uniform "every lane ≥ 109"
argument can fail, and the base range [109, 326] is exactly [K, 3K − 1] with K = 109. The lower
end is forced by the data, not by the argument. M3(108) is reported INFEASIBLE by CP-SAT
(single-solver, not used), so no M3 base can start below 109 unless it includes 108. The M3
certificates for 98 ≤ n ≤ 107 are true but play no role in Theorem B.

---

## 8. Main Theorem

**Main Theorem.** Assume (H). Then P(n) ≠ ∅ for every n ≥ 17. That is, for every n ≥ 17 there
is a cover of length n with minimum modulus ≥ 3.

*Proof.*

* If 17 ≤ n ≤ 108, (H) gives a P certificate directly.
* If n ≥ 109, Theorem B gives C ∈ M3(n). Every modulus of C is a positive multiple of 3, hence
  ≥ 3, so C ∈ P(n). ∎

**Corollary 8.1 (complete answer to Q2, conditional).** Assume (H) and the finite non-existence
table for n ≤ 24 in `verifiers/P05_VERIFIERS.md`. Then a cover of length n with minimum modulus
≥ 3 exists **if and only if n = 11 or n ≥ 17**.

The table is labelled `VERIFIED_FINITE_RESULT` there: two independent complete enumerations, a
brute force and CP-SAT solution enumeration, agree that no such cover exists for 3 ≤ n ≤ 10 or
12 ≤ n ≤ 16. For n ≤ 2 no cover exists at all, since n = 1 cannot be hit twice, and n = 2 would
need a single class covering both points, i.e. modulus 1. The certificate
`results/P05/base/P/n0011.json` gives n = 11.

---

## 9. The construction explicitly; size of the covers

Unwinding the inductions gives an explicit algorithm (independently re-implemented in the
scratch script `proof_construct.py`, §11.3).

* **N3(a), a ≥ 82.** Let j ≥ 1 be least with a_j := ⌊a/2^j⌋ ≤ 81. The identity
  ⌊⌊a/2^i⌋/2⌋ = ⌊a/2^{i+1}⌋ shows that the iterated step has this closed form:

    N3(a) = {(2^{i−1}, 2^i) : 1 ≤ i ≤ j} ∪ {(2^j c, 2^j d) : (c, d) ∈ B_N(a_j)},

  where B_N(a_j) is the base certificate for a_j. The moduli 2^i are pairwise distinct. They
  differ from every 2^j d, because d ≥ 2, 3 ∤ d and 2^j d = 2^i would force d = 2^{i−j} with
  i > j, which is impossible for i ≤ j. This is only a consistency check; Lemma 3.1 already
  covers it.
* **M3(n), n ≥ 327.**

    M3(n) = {(3, 3)} ∪ lift_{3,2}(N3(⌊(n+1)/3⌋)) ∪ lift_{3,1}(M3(⌈n/3⌉)).

  The M3 argument follows the sequence n_0 = n, n_{i+1} = ⌈n_i/3⌉ = ⌈n/3^{i+1}⌉ until
  n_J ≤ 326.

**Proposition 9.1 (size).** Let β_N be the largest number of classes in an N3 base certificate
(41 ≤ a ≤ 81), and β_M the same for M3 (109 ≤ n ≤ 326). Let c_N(a) and c_M(n) be the numbers of
classes of the covers built above. Then:

* (a) c_N(a) ≤ β_N + log_2(a/41) for all a ≥ 41;
* (b) c_M(n) ≤ β_M + log_3((n − 1)/108) · (1 + β_N + log_2(n/41)) for all n ≥ 109.

In particular, the constructed covers have O(log² n) classes. With the current certificates,
β_N = __BETA_N__ and β_M = __BETA_M__.

*Proof.*

(a) We use induction.

* For 41 ≤ a ≤ 81 the bound holds, since log_2(a/41) ≥ 0.
* For a ≥ 82, c_N(a) = 1 + c_N(⌊a/2⌋) ≤ 1 + β_N + log_2(⌊a/2⌋/41) ≤ 1 + β_N + log_2(a/82)
  = β_N + log_2(a/41).

(b) Let J(n) = 0 for 109 ≤ n ≤ 326, and J(n) = 1 + J(⌈n/3⌉) for n ≥ 327.

First we show J(n) ≤ log_3((n − 1)/108), by induction.

* For 109 ≤ n ≤ 326 the right side is ≥ 0.
* For n ≥ 327, ⌈n/3⌉ ≤ (n + 2)/3 gives J(n) ≤ 1 + log_3(((n + 2)/3 − 1)/108)
  = 1 + log_3((n − 1)/324) = log_3((n − 1)/108).

Next we show c_M(n) ≤ β_M + J(n)·(1 + β_N + log_2(n/41)), again by induction.

* For 109 ≤ n ≤ 326 this holds since J(n) = 0.
* For n ≥ 327, both lane lengths ℓ_1 and ℓ_2 are ≤ n. Then c_M(n) = 1 + c_N(ℓ_2) + c_M(ℓ_1)
  ≤ 1 + β_N + log_2(n/41) + β_M + J(ℓ_1)(1 + β_N + log_2(n/41)). This equals the bound, since
  J(ℓ_1) + 1 = J(n). ∎

Measured maximum sizes: __SIZE_TABLE__

The covers are therefore tiny compared with n. A certificate for n = 10^100 can be written down
with a few thousand classes, although it cannot be checked by stepping through [n]. For such n,
correctness rests on the proof, not on a direct check.

---

## 10. Remarks

### 10.1 All moduli divisible by 3 (analogue of the solved Q3)

Theorem B, together with the certificates `results/P05/base/M3/n0098.json` … `n0107.json`, shows
(assuming (H) and those ten files) that **covers with every modulus divisible by 3 exist for every
n ≥ 109 and for 98 ≤ n ≤ 107**. This is the mod-3 analogue of the dossier's Q3. Q3 asked for
*some* cover with every modulus divisible by 4, and it was answered on MathOverflow in August 2026
by one certificate with n = 344, built by lane lifting mod 4. Our statement is of a different kind
(all large n, divisibility by 3), and we make no claim about divisibility by 4.

The mod-3 lanes admit exactly the valuation trick used here: the unique class of modulus 3, the
v_3 = 1 moduli 3·(non-multiples of 3), and the v_3 ≥ 2 moduli. We have not examined whether a
similar recursion gives "all moduli divisible by 4" for all large n.

### 10.2 Non-existence statements are single-solver results, not proofs

These appear in the ledger `results/P05/ledger.jsonl` as CP-SAT `INFEASIBLE`. Each comes from one
solver (OR-Tools 9.15, single model) and has **not** been independently reproduced:

* M3(n) = ∅ for 17 ≤ n ≤ 97 and for n = 108 (for n < 17 the M3 question was not run);
* N3(a) = ∅ for 11 ≤ a ≤ 33, a = 35 and a = 40.

They are `EXPERIMENTAL_SIGNAL` only. **None of them is used in the proof.** They only explain why
the base ranges start where they do.

The P non-existence for 12 ≤ n ≤ 16, and for 3 ≤ n ≤ 10, is different. It is a
`VERIFIED_FINITE_RESULT` (two independent complete enumerations, see `verifiers/P05_VERIFIERS.md`),
and it is used only in Corollary 8.1, not in the Main Theorem.

### 10.3 Redundancy and alternative case splits

* The repository contains P certificates for every n in 17 … 330 and N3 certificates for
  34, 36–39 and 41–100. It also contains M3 certificates for 98–107 and 109–__M3_MAX__. Only the
  351 files of (H) are used.
* The direct P certificates for 109 ≤ n ≤ 330 give a second, independent route for those n.
* The M3 base range can be shrunk by using other lane assignments of Proposition 4.2. For
  n ≤ 326, every lane length is ≤ 109, so the M3 lane would need a certificate of length in
  [98, 107] ∪ {109}. __M3_RECURSION_REMARK__ We did not optimise the base set, because a
  contiguous range [K, 3K − 1] gives the simplest induction.

### 10.4 Why a naive lift of P covers does not work

A P cover lifted into a lane mod 3 has moduli 3d with d ≥ 3, and v_3(3d) may equal 1. Such moduli
can collide with the lifted N3 moduli. The families N3 and M3 are needed to keep the lanes'
modulus sets disjoint. The N3 family in turn needs the doubling with the modulus-2 class (1, 2).
This is harmless: the modulus-2 class becomes modulus 6 after lifting into a mod-3 lane, and the
final cover never contains modulus 2.

---

## 11. What is computational and how it is verified

### 11.1 Exactly what the proof takes from computation

The proof uses computation **only** through hypothesis (H), a list of 351 explicit finite
certificates (§5). Everything else is:

* the lane lemma, the valuation lemmas, Propositions 4.1–4.2, Theorems A and B, and the size
  bound, all proved above by hand;
* elementary lane-length arithmetic, stated in Lemma 2.2 and re-checked by script (§11.3).

No INFEASIBLE or UNKNOWN solver outcome is used. How a certificate was found is irrelevant
(CP-SAT exact model, solution hints, or lane-split search). Only its direct check matters.

### 11.2 How the certificates of (H) were checked

__H_VERIFICATION__

### 11.3 Independent sanity checks by the proof writer

These are scratch scripts in
`/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/p05-proof/`. They do not
import `src/p05`, and the directory is not part of the repository.

* `lanes_check.py` re-derives every lane-length statement in this document by brute force:
  * Lemma 2.1 and Lemma 2.2 for q ∈ {2, 3, 4, 5, 9} and n < 1500, point by point;
  * the q = 2 and q = 3 closed forms for all lengths < 20000;
  * the Theorem A step inequalities for 82 ≤ a < 20000, and the failure at a = 81;
  * the Theorem B step inequalities for 327 ≤ n < 20000, and the lane lengths (109, 109, 108) at
    n = 326;
  * the thresholds "⌊a/2⌋ ≥ 41 ⇔ a ≥ 82" and "⌊n/3⌋ ≥ 109 ⇔ n ≥ 327";
  * the iteration identities used in §9.

  Result: all checks pass.
* `lane_lemma_check.py` checks Lemma 2.3(a),(b) by brute force on 20000 random (q, r, n, c, d),
  with q ≤ 12, n ≤ 400 and d ≤ 60, plus Lemma 2.5 for q < 10 and n < 200. Result: all pass.
* `proof_construct.py` is a from-scratch implementation of **exactly** the construction of
  §6–§8. It has fixed lane choices, fixed base ranges, and its own literal checker, which tests
  (x − a) mod m for every x and every class and checks the family predicate.

  Results: __CONSTRUCT_RESULTS__

The repository's own implementation (`src/p05/construct.py`, `tests/p05/test_construct.py`) is a
separate code path that uses a slightly more flexible rule (it prefers any available base
certificate). Its test suite checks `build_P(n)` for every n ≤ 3000, among other things. That
code and these scratch scripts share no code.

---

## 12. Caveats and novelty

* **Prior-art check still required.** This session had no web access. The openness claim rests on
  the dossier's reading of the MathOverflow page (Gerry Myerson's answer to "Open problems which
  might benefit from computational experiments", edited 2026-08-17, observed 2026-09-23). A
  web-enabled check must confirm, before any public claim, that:
  * Q2 is still open and was not answered after 2026-09-23;
  * the exact definitions match ours (distinct moduli, exactly one congruence per x, at least two
    hits per congruence, and minimum modulus ≥ 3 meaning every modulus ≥ 3);
  * nothing equivalent appears in the literature: Myerson–Poon–Simpson, *Incongruent restricted
    disjoint covering systems*, Discrete Math. 309 (2009) 4428–4434, and the papers citing it.
* **Known ingredients.**
  * Lane lifting (p ≡ a (mod d) ↦ N ≡ qa + r + 1 (mod qd)) is exactly the method of the public
    Q3 construction (`research/P04_SOURCE_DOSSIER.md`, `research/P04_SOLVED_NEIGHBOR_Q3.md`).
  * The doubling {(1, 2)} ∪ 2·C is the standard way to extend ordinary covers. We expect,
    without having checked offline, that it or something close to it is how the 2009 paper
    obtains covers for all large n.

  The part that may be new is the **3-adic separation**. Putting N3 on one lane mod 3, M3 on
  another, and the single class (r_s, 3) on the third turns lane lifting into a recursion whose
  output never uses modulus 2, while keeping all moduli distinct. It is simple enough that an
  expert may regard it as routine, or it may already be known. The novelty question is open until
  the prior-art check is done.
* **Scope of the certificates.** (H) was checked by programs, not by hand. The checks are
  independent of each other (§11.2), and each is a direct evaluation of the finite definition. A
  referee who wants no trust in software at all would have to check 351 finite covers, with n up
  to 326 and at most __BETA_MAX__ classes each. That is tedious but elementary.
* **No formalisation.** Nothing here is formalised in Lean. The written proof is short and
  conventional, but it has not had independent human review.
* **Labels.**
  * Lemmas 2.1–3.2, Propositions 4.1–4.2, Theorems A and B, the Main Theorem and Proposition 9.1:
    `PROOF_DRAFT`.
  * The certificates of (H): `VERIFIED_FINITE_RESULT`.
  * The single-solver non-existence results of §10.2: `EXPERIMENTAL_SIGNAL`.
  * Corollary 8.1: `PROOF_DRAFT` plus a `VERIFIED_FINITE_RESULT` for n ≤ 24.
  * Nothing here is `SOLVED`.
