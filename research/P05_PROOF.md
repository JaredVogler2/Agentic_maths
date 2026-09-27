# P05: covers of every length n ≥ 17 with minimum modulus ≥ 3

| item | label |
|---|---|
| Main Theorem (§8), Theorems A and B | **computer-assisted theorem, proposed new result pending independent human expert review**: the proof is complete given the finite Lemma (H), and (H) is explicitly verified (next row). Status `EXPERT_REVIEW_READY` (2026-09-26) |
| (H): the 351 certificate files of §5 | `VERIFIED_FINITE_RESULT` |
| Non-existence results (§10.2) | not used in the proof; P: `VERIFIED_FINITE_RESULT`; M3 and N3: `DRAT_CERTIFIED_FINITE_RESULT` (2026-09-27, `research/P05_DRAT_CERTIFICATION_2026-09-27.md`) |
| Novelty (§12) | Main Theorem: `NO_PRIOR_STATEMENT_FOUND_2026-09-25`, hence `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW`; the divisible-by-3 statement of §10.1: `PARTIAL_PRIOR_ART` |
| Publication status | `EXPERT_REVIEW_READY` (2026-09-26): all autonomous gates closed (`research/P05_AUTONOMOUS_HANDOFF_CHECKLIST.md`); not peer reviewed, not priority-confirmed, not a public solved claim |

The argument has **not** had independent human expert review. Five agent audits (A1–A5, §13) found no
mathematical error; the revision of 2026-09-24 applies their sentence-level fixes and changes no mathematical
content. The prior-art review was completed from the primary sources on 2026-09-25
(`research/PRIOR_ART_AUDIT_2026-09-25.md`; §10.1, §12). Do not call the result `SOLVED`, and do not claim priority or
unconditional novelty.

Problem source: `research/P04_SOURCE_DOSSIER.md` (question Q2) and
`prompts/P05_EXACT_CONGRUENCE_COVER_MIN_MODULUS.md`. Code: `src/p05/`. Certificates:
`results/P05/base/{P,N3,M3}/`. Verifiers: `verifiers/p05_verify.{py,c}` and the Rust verifier
`verifiers/p05_verify_rs` (a third author, with a same-LLM caveat; §11.2). Discovery package:
`results/P05/2026-09-24_candidate/`. Standalone write-up of the stronger all-moduli-divisible-by-3
statement: `research/P05_M3_THEOREM.md`.

---

## 0. Statement and outline

**Main Theorem.** For every integer n ≥ 17 there is a cover of length n (definition in §1) whose
moduli are all ≥ 3. For every n ≥ 109 there is even such a cover whose moduli are all divisible by 3.

**Optional stronger statement — not a dependency of the Main Theorem (§10.1, `research/P05_M3_THEOREM.md`).** A cover whose moduli are all divisible
by 3 exists for 98 ≤ n ≤ 107 and for every n ≥ 109. Together with the non-existence results of §10.2
(a `TWO_SOLVER_FINITE_RESULT`) this gives the candidate characterisation: for n ≥ 1, such a cover exists
exactly when n ≥ 98 and n ≠ 108.

The only computational input is the finite Lemma **(H)** of §5, which is explicitly verified. (H) says that 351 explicit finite
certificates are valid covers: N3 for 41 ≤ a ≤ 81, M3 for 109 ≤ n ≤ 326 and P for 17 ≤ n ≤ 108.
Each certificate can be checked mechanically, and all of them have been checked by several
independent programs and regenerated from scratch (§11). These base ranges are sufficient, not
minimal (§6, §7, §10.3). The logic of the proof is:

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

Throughout, [n] = {1, 2, …, n}. All lower-case letters denote integers. Lengths of covers are
positive: n ≥ 1. (For n ≤ 0, [n] = ∅ and the empty set of classes would satisfy (C1)–(C3) below
vacuously; audit A5, finding H1.)

**Classes.** A *class* is a pair (a, m) with m ≥ 2 and 1 ≤ a ≤ m. It stands for the congruence
x ≡ a (mod m). Every congruence with modulus m ≥ 2 has exactly one such representative a.
Inside [n] the class is

  S_n(a, m) = {x ∈ [n] : x ≡ a (mod m)} = {a, a + m, a + 2m, …} ∩ [n].

The equality holds because 1 ≤ a ≤ m: the least positive element of the residue class is a. The
*hit count* is h_n(a, m) = |S_n(a, m)|, and h_n(a, m) = ⌊(n − a)/m⌋ + 1 when a ≤ n. We use the
notations S_n(a, m) and h_n(a, m) for every pair with m ≥ 1 and 1 ≤ a ≤ m; the case m = 1, where
S_n(1, 1) = [n], occurs only in Lemma 2.3 with d = 1 (audit A1, finding F3). A class always has m ≥ 2.

**Covers.** A *cover of length n* (n ≥ 1) is a finite set C of classes such that:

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

**How the question is read (the assumptions, stated explicitly).** The proof assumes the following
reading of Q2 and of the term IRDCS ("incongruent restricted disjoint covering system") of
Myerson–Poon–Simpson (MPS):

* "minimum modulus ≥ 3" means that **every** modulus is ≥ 3;
* exactness and the two-hit condition refer to [1, n] only ("restricted", "disjoint"): every
  x ∈ [n] satisfies exactly one congruence. The classes need **not** be disjoint in ℤ. For example,
  the cover {(1, 6), (2, 9), (3, 3), (4, 4), (5, 5)} of length 11 (moduli 6, 9, 3, 4, 5, 3, 6, 4, 3,
  5, 9 at x = 1, …, 11, the OEIS A123298 example) has (3, 3) and (4, 4) meeting at 12, and three of
  its classes are of the form 0 mod m;
* "incongruent" is (C1), distinct moduli. A residue class of ℤ determines its modulus, and two
  classes are translates or reflections of each other exactly when their moduli agree. Readings that
  ask only that the congruences be distinct or not nested follow from (C2)+(C3).

Audit A5 (finding H2) checked these readings. The two readings that are not automatic, residues
pairwise distinct in [0, m − 1] and disjointness in ℤ, are refuted as MPS's definition by MPS's own
existence claims (both covers of length 11 violate them).

---

## 2. Lanes and the lane lemma

Fix q ≥ 2 and r with 1 ≤ r ≤ q. For n ≥ r define

  Λ_r = Λ_r(n, q) = {x ∈ [n] : x ≡ r (mod q)},  ℓ_r = ℓ_r(n, q) = ⌊(n − r)/q⌋ + 1,

  φ_r : [ℓ_r] → Λ_r,  φ_r(t) = r + q(t − 1).

**Lemma 2.1 (lanes).**

* (a) φ_r is a bijection from [ℓ_r] onto Λ_r, so |Λ_r| = ℓ_r.
* (b) Suppose n ≥ q. Then the q lanes Λ_1, …, Λ_q partition [n], and ℓ_1 + … + ℓ_q = n.
* (c) Suppose n ≥ q. Then every lane length satisfies ⌊n/q⌋ ≤ ℓ_r ≤ ⌈n/q⌉. Also
  ℓ_1 ≥ ℓ_2 ≥ … ≥ ℓ_q.

*Proof.*

(a) Let t ∈ [ℓ_r] and x = φ_r(t). Then x ≥ r ≥ 1, and x ≤ r + q⌊(n − r)/q⌋ ≤ n. Also
x ≡ r (mod q). So φ_r maps [ℓ_r] into Λ_r, and it is injective because q ≠ 0.

For surjectivity, let x ∈ Λ_r. Then q | x − r, and x − r ≥ 1 − q > −q, so x − r = q(t − 1) with
t ≥ 1. Moreover t − 1 = (x − r)/q ≤ (n − r)/q, and t − 1 is an integer, so t − 1 ≤ ⌊(n − r)/q⌋.
Hence t ≤ ℓ_r and x = φ_r(t).

(b) Every x ∈ [n] is congruent mod q to exactly one r ∈ {1, …, q}. The count identity follows
from (a). The hypothesis n ≥ q is what makes every ℓ_r (1 ≤ r ≤ q) defined, so that (a) applies to
every lane; it also makes every lane non-empty, since r ∈ Λ_r.

(c) Write n = qk + s with 0 ≤ s < q. For r ≤ s we have (n − r)/q = k + (s − r)/q with
0 ≤ (s − r)/q < 1, so ℓ_r = k + 1. For s < r ≤ q we have (n − r)/q = k − (r − s)/q with
0 < (r − s)/q ≤ 1, so ℓ_r = k. In both cases k ≤ ℓ_r ≤ k + 1, and ℓ_r = k + 1 exactly when
r ≤ s. So ℓ_r is non-increasing in r. Also ⌊n/q⌋ = k. If s = 0 then all ℓ_r equal k = n/q.
If s > 0 then ⌈n/q⌉ = k + 1. ∎

**Lemma 2.2 (the lane lengths used below).** The proof of 2.1(c) with q = 2 (for a ≥ 2) and q = 3
(for n ≥ 3), so that k ≥ 1 in every row, gives:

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

* (a) 1 ≤ A ≤ M, so (A, M) is a normalised class (note M = qd ≥ 2);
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

*Remark 2.3′ (representatives; audit A1, finding F4, and audit A5, finding H3).* The normalisation
1 ≤ c ≤ d is used only in Lemma 2.3(a). Replacing c by c + jd replaces A by A + jM, which is the same
congruence class of ℤ, so lift_{q,r} is compatible with congruence. Hence reducing a representative
into [1, d] before lifting changes neither the sets S_n nor the moduli. All certificate files of (H)
are already normalised (§5).

**Corollary 2.4 (lifting a cover).** Let q ≥ 2, 1 ≤ r ≤ q and n ≥ r, and let C be a cover of length
ℓ = ℓ_r(n, q). Then:

* (i) lift_{q,r}(C) consists of normalised classes;
* (ii) its moduli are q·mod(C), which are pairwise distinct, and (c, d) ↦ (r + q(c−1), qd) is a
  bijection C → lift_{q,r}(C);
* (iii) the sets S_n(A, M), (A, M) ∈ lift_{q,r}(C), partition Λ_r, and each of them is contained
  in Λ_r;
* (iv) every lifted class has h_n(A, M) = h_ℓ(c, d) ≥ 2.

*Proof.*

(i) Every (c, d) ∈ C is a class, so d ≥ 2 and 1 ≤ c ≤ d, and Lemma 2.3(a) applies. (In addition
M = qd ≥ 2q ≥ 4.)

(ii) The moduli d of C are pairwise distinct by (C1), and m ↦ qm is injective. So the moduli qd
are pairwise distinct, and hence the lifted classes are pairwise distinct. This shows that the map
(c, d) ↦ (r + q(c − 1), qd) is injective on C; it is onto lift_{q,r}(C) by the definition of the lift.

(iii) By (C2), the sets S_ℓ(c, d) partition [ℓ]. The bijection φ_r carries this partition to a
partition of Λ_r, and Lemma 2.3(b) identifies the image sets with the S_n(A, M).

(iv) follows from Lemma 2.3(c) and (C3). ∎

**Lemma 2.5 (single lane class).** Let q ≥ 2, 1 ≤ r ≤ q and n ≥ r. The class (r, q) is
normalised, S_n(r, q) = Λ_r by the definition of Λ_r, and so h_n(r, q) = |Λ_r| = ℓ_r by
Lemma 2.1(a). ∎ (This is the case (c, d) = (1, 1) of Lemma 2.3.)

**Lemma 2.6 (assembly).** Let n ≥ q. For each r ∈ [q], let F_r be a finite set of normalised
classes such that:

* (i) every S_n(A, M) with (A, M) ∈ F_r is contained in Λ_r; the sets S_n(A, M), (A, M) ∈ F_r,
  are pairwise disjoint, and their union is Λ_r;
* (ii) h_n(A, M) ≥ 2 for every (A, M) ∈ F_r;
* (iii) all the moduli occurring in F_1 ∪ … ∪ F_q are pairwise distinct. This means distinct
  within each F_r and across different r.

Then C = F_1 ∪ … ∪ F_q is a cover of length n.

*Proof.* (C1) is (iii), and (C3) is (ii). (Hypothesis (iii) also rules out a class lying in two
different F_r, because its modulus would then repeat across r.) For (C2), take x ∈ [n]. By
Lemma 2.1(b), x lies in exactly one lane Λ_r. By (i) it lies in exactly one class of F_r. It lies in
no class of F_{r'} for r' ≠ r, because every such class meets [n] only inside Λ_{r'}, and
Λ_{r'} ∩ Λ_r = ∅. ∎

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

*Proof.* Apply Lemma 2.6 with q = 2, F_{r_s} = {(r_s, 2)} and F_r = lift_{2,r}(C). It applies because
n = a ≥ 2 = q, and because F_{r_s} and F_r are finite sets of normalised classes (Lemma 2.5 and
Corollary 2.4(i)). (The hypothesis a ≥ 2 is in fact implied by ℓ_{r_s}(a, 2) ≥ 2; audit A1,
finding F10.)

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

As in Proposition 4.1, the hypothesis n ≥ 3 is implied by ℓ_{r_s}(n, 3) ≥ 2, and the proof works for
all six lane assignments; audit A1 (finding F11) checked each. In the construction the single-class
lane is long (ℓ_{r_s} ≥ 41 in Theorem A, ≥ 109 in Theorem B), so the hypothesis ℓ_{r_s} ≥ 2 is never
binding there (audit A5, finding H4).

*Remark 4.3.* What the proof of Proposition 4.2 really needs is weaker: mod(C_N) and mod(C_M)
must be disjoint. The value 1 lies in neither set, because all moduli are ≥ 2. Then
{3} ∪ 3·mod(C_N) ∪ 3·mod(C_M) has no repeated element. The 3-adic families N3 and M3 are one way
to guarantee this disjointness *recursively*. So two lanes carrying arbitrary covers (modulus 2
allowed) with disjoint modulus sets, plus a single class on the third lane, also give an M3
cover. This is how the structured "lane-split" base search in `src/p05/base_search.py`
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

0. The JSON header matches the file: `n` equals the number NNNN in the file name, `family` equals
   the directory name (`N3`, `M3` or `P`), and `min_hits` = 2.
1. Every pair (a, m) ∈ C consists of integers with m ≥ 2 and 1 ≤ a ≤ m, so C is a set of classes in
   the sense of §1. All 351 files satisfy this: the Rust verifier accepted them with
   `--require-normalized` (§11.2), and audits A1 and A5 checked it independently for all 622 files
   on disk. (A representative outside [1, m] would denote the same congruence; by Remark 2.3′,
   reducing it into [1, m] changes neither S_n nor the moduli and commutes with lift_{q,r}, so
   normalisation is a convenience, not a restriction.)
2. The moduli are pairwise distinct.
3. The family predicate holds for every modulus:
   * N3: m mod 3 ≠ 0;
   * M3: m mod 3 = 0;
   * P: m ≥ 3.
4. Every x ∈ [n] satisfies exactly one congruence.
5. Every congruence is satisfied by at least two x ∈ [n].

How (H) was checked, and by which programs, is in §11. The repository holds more certificates than
(H) needs; the rest are redundant for the proof (§10.3). Conversely, (H) itself is sufficient but not
minimal: M3/325 and M3/326 are redundant, and so is N3/81 if the lane of Proposition 4.1 may be chosen
at a = 81 (§6, §7, §10.3).

*Which certificates.* The certificates are the ones the searches happened to return. No canonical
certificate (for example the lexicographically least one) was produced for any length. A
regeneration from scratch in a clean clone (audit A3, `results/P05/reproduction/`) found a valid
certificate for each of the 351 lengths; 156 of them differ from the committed files (P 9, N3 33,
M3 114). Any valid certificate serves the proof. (H) refers to the committed files, which are pinned
by the manifest hash of §11.2.

---

## 6. Theorem A: N3 covers for every a ≥ 41

**Theorem A.** N3(a) ≠ ∅ for every a ≥ 41. (Uses (H-N) of §5.)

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

*Sharpness of the case split.* With Theorem A's lane choice r = 2, ℓ_2(a, 2) = ⌊a/2⌋ ≥ 41 holds
exactly when a ≥ 82, and ℓ_2(81, 2) = 40. So, **for this lane choice**, 81 is the largest length that
must be a base. The base range is sufficient but not minimal for Proposition 4.1 as stated: with the
other lane choice r = 1, r_s = 2 at a = 81 (lanes ℓ_1 = 41, ℓ_2 = 40),
N3(81) = {(2, 2)} ∪ lift_{2,1}(N3(41)), so N3 bases on [41, 80] = [L, 2L − 2] would suffice (audit A2,
finding A2-1, built and checked this cover: 16 classes).

**Adaptation (stated explicitly).** The candidate proof asked for N3 bases on [41, 82]; this proof
uses only [41, 81]. The certificate `n0082.json` exists, but it is not used, because a = 82 is
obtained from N3(41).

The lower end 41 is forced by the data, not by the argument. In an induction of this form whose
least length is L, a length a can come from the step only if its recursion lane has length in
[L, a − 1]. So every a ∈ [L, 2L − 1] must be a base when the lane r = 2 is fixed (then ⌊a/2⌋ < L),
every a ∈ [L, 2L − 2] must be one when either lane may be used (then ⌈a/2⌉ < L), and L itself always
must. Suppose the non-existence results N3(a) = ∅ for 11 ≤ a ≤ 33, a = 35 and a = 40 (§10.2,
`TWO_SOLVER_FINITE_RESULT`) are correct. Then for every 1 ≤ L ≤ 40 some forced base has no N3 cover:

* for L ≤ 10, L itself: no cover of length ≤ 10 exists at all. This is trivial for 1 ≤ n ≤ 2 and a
  `VERIFIED_FINITE_RESULT` for 3 ≤ n ≤ 10 (§10.2);
* for 11 ≤ L ≤ 33, L itself;
* for 34 ≤ L ≤ 40, the length 40, which lies in [L, 2L − 2] ⊆ [L, 2L − 1].

So L = 41 is the smallest possible choice for this form of induction, with either lane rule. (Audit
A2, finding A2-4, recomputed the forced bases for every L ≤ 41 under both rules. The earlier text of
this remark used the range [L, 2L]; the conclusion is the same.)

---

## 7. Theorem B: M3 covers for every n ≥ 109

**Theorem B.** M3(n) ≠ ∅ for every n ≥ 109. (Uses (H-N) and (H-M) of §5.)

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

*Sharpness of the case split.* ⌊n/3⌋ ≥ 109 holds exactly when n ≥ 327. That is why the step is
stated for n ≥ 327: then every lane has length ≥ 109, and the verification is uniform. The step itself
needs less, namely 109 ≤ ℓ_1 < n on the M3 lane, ℓ_2 ≥ 41 on the N3 lane and ℓ_3 ≥ 2 on the
single-class lane. With the lanes used above these hold for every n ≥ 325, because
ℓ_1 = ⌈n/3⌉ ≥ 109 exactly when n ≥ 325; the lanes are (109, 108, 108) at n = 325 and (109, 109, 108) at
n = 326. So the base range [109, 326] = [K, 3K − 1] is **sufficient but not minimal**: [109, 324] =
[K, 3K − 3] would do, and the certificates M3/325 and M3/326 are redundant. Audit A2 (finding A2-2)
built M3(325) and M3(326) by this step, from M3/109 and N3(108) or N3(109), and checked them (43
classes each); no other lane assignment does better. We keep (H) as stated, with 351 files, because it
was verified and hashed in that form. The minimal subsets of (H) are given in §10.3.

The lower end is again forced by the data. In an induction of this form whose least length is K, a
length n can come from the step only if its M3 lane has length in [K, n − 1]. Every lane of n has
length ≤ ⌈n/3⌉, so every n ∈ [K, 3K − 3] must be a base, whatever the lane assignment, and K itself
always must. Suppose the non-existence results M3(n) = ∅ for n ≤ 97 and for n = 108 (§10.2,
`TWO_SOLVER_FINITE_RESULT`) are correct. Then for every 1 ≤ K ≤ 108 some forced base has no M3
cover:

* for K ≤ 16, K itself. This uses only the complete enumerations (`VERIFIED_FINITE_RESULT`, §10.2):
  no cover of length ≤ 10 or of length 12, …, 16 exists at all, and both covers of length 11 contain
  the moduli 4 and 5, which are not multiples of 3;
* for 17 ≤ K ≤ 97, K itself;
* for 98 ≤ K ≤ 108, the length 108, which lies in [K, 3K − 3].

So K = 109 is the smallest possible choice for this form of induction (audit A2, finding A2-4; the
earlier text of this remark used the range [K, 3K − 1], with the same conclusion). The M3 certificates
for 98 ≤ n ≤ 107 are valid (§10.1), but they play no role in Theorem B.

---

## 8. Main Theorem

**Main Theorem.** P(n) ≠ ∅ for every n ≥ 17 (the finite input is Lemma (H) of §5). That is, for every n ≥ 17 there
is a cover of length n with minimum modulus ≥ 3.

*Proof.*

* If 17 ≤ n ≤ 108, (H) gives a P certificate directly.
* If n ≥ 109, Theorem B gives C ∈ M3(n). Every modulus of C is a positive multiple of 3, hence
  ≥ 3, so C ∈ P(n). ∎

**Corollary 8.1 (complete answer to Q2).** Use (H) and the finite non-existence
table for n ≤ 24 in `verifiers/P05_VERIFIERS.md`. Then, for n ≥ 1, a cover of length n with minimum
modulus ≥ 3 exists **if and only if n = 11 or n ≥ 17**.

The table is labelled `VERIFIED_FINITE_RESULT` there: two independent complete enumerations, a
brute force and CP-SAT solution enumeration, agree that no such cover exists for 3 ≤ n ≤ 10 or
12 ≤ n ≤ 16. Two further methods agree: reviewer R2's C enumerator and a CaDiCaL model count, both
re-run on 2026-09-24 and recorded in `results/P05/ledger.jsonl` (§10.2). For 1 ≤ n ≤ 2 no cover
exists at all: a class (a, m) with m ≥ 2 and a ≥ 1 has a + m ≥ 3 > n, so it has at most one hit in
[n]. The certificate `results/P05/base/P/n0011.json` gives n = 11.

---

## 9. The construction explicitly; size of the covers

Unwinding the inductions gives an explicit algorithm (independently re-implemented in the
scratch script `proof_construct.py`, §11.3).

*Which construction.* This section, and every class count in this document, refers to the proof's
**fixed rule**: bases exactly (H), lanes as in Theorems A and B, and the direct P certificates for
17 ≤ n ≤ 108. This is the canonical construction of the Main Theorem. It was re-implemented
separately in the scratch `proof_construct.py` (Appendix), in `tests/p05/cleanroom_construct.py`, in
audit A4 (`m3_indep.py`, reproduced in `research/P05_M3_THEOREM.md`) and in audit A5
(`tests/p05/audit_hidden.py`). The repository's `src/p05/construct.py` implements a different,
**base-first** rule: it uses any verified base certificate on disk (N3 up to 100, M3 for 98–107 and
109–340) before recursing, and otherwise the first admissible lane assignment in a fixed order. Every
cover it outputs is another valid instance of Propositions 4.1–4.2, but its covers and class counts
differ from those below (for example 281 classes at n = 10^6 against 255, and at most 224 classes over
17 ≤ n ≤ 10^5 against 193). Its output was checked by the independent verifiers for every
n ≤ 10^5 and at n = 10^6, 10^7, 5·10^7 and 10^8 (`results/P05/verification/`). Finite checks of
either rule do not replace the proof.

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
β_N = 29 (at a = 78) and β_M = 58 (at n = 322).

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

Measured sizes: the table below comes from `sizes.py` (§11.3), which also checks the bounds
of Proposition 9.1 for every 41 ≤ a < 2·10^5 and every 109 ≤ n < 2·10^5.

| n | 10^3 | 10^4 | 10^5 | 10^6 | 10^9 | 10^18 | 10^100 |
|---|---|---|---|---|---|---|---|
| classes of M3(n), c_M(n) | 61 | 122 | 184 | 255 | 495 | 1599 | 37722 |
| bound of 9.1(b) | 128.1 | 214.3 | 314.5 | 428.6 | 854.4 | 2883.6 | 73326.4 |

Over 17 ≤ n ≤ 10^5, the largest constructed P cover has 193 classes; this maximum is attained at all
162 lengths 75655 ≤ n ≤ 75816 (audit A5, finding H6). The direct P certificates for 17 ≤ n ≤ 108 have
at most 42 classes.

The covers are therefore tiny compared with n. A certificate for n = 10^100 can be written down
with about 3.8·10^4 classes, although it cannot be checked by stepping through [n]. For such n,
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

This stronger statement is written up on its own, with its own proof, file hashes (269 files: N3
41–81, M3 98–107 and M3 109–326; manifest `a4a2362c…f9b664`) and the non-existence side, in
`research/P05_M3_THEOREM.md` (audit A4, no error found). With the non-existence results of §10.2 it
gives the **candidate characterisation**: for n ≥ 1, a cover of length n with every modulus divisible
by 3 exists if and only if n ≥ 98 and n ≠ 108. The "if" half is a `PROOF_DRAFT` conditional on those
certificates; the "only if" half is a `TWO_SOLVER_FINITE_RESULT`.

*Prior art for this statement (`PARTIAL_PRIOR_ART`; resolved 2026-09-25 from the primary sources,
`research/PRIOR_ART_AUDIT_2026-09-25.md`).* A third-party note, from the divisible-by-4 repository
`github.com/Aperturesurvivor/irdcs-divisible-by-4`, said that Myerson, Poon and Simpson (2009) "records the cases
k = 2 and k = 3" of the question whether an IRDCS with every modulus divisible by k exists. That is accurate:
* Open Problem (3) of MPS 2009 (= Open Problem (5) of their IWOCA 2007 paper) takes two IRDCS of length 43 with
  disjoint modulus sets. It lifts them to two lanes mod 3 and adds S(3, 0). This gives an IRDCS of length 129 with
  every modulus divisible by 3; doubling gives k = 2;
* Emanuel's thesis (2011, §2.4.0.1) reports that the smallest such pair of equal-length covers has length 33, which
  gives n = 99.

So the existence of **some** cover with every modulus divisible by 3 is prior art, and so is the one-step three-lane
construction. No source read states the all-n form, the thresholds 98 and 108, or the characterisation. The families N3
and M3 of §3–§7 are what turn the one-step construction into a statement about every length.

*Observation (audit A2, finding A2-6).* Every M3 certificate of (H), and each of M3/98–107,
contains the modulus 3, and no N3 certificate of (H) contains the modulus 2. The proof uses neither
fact.

*Consequence (`PROOF_DRAFT`, uses (H); `research/PRIOR_ART_AUDIT_2026-09-25.md` §4).* Every M3 base certificate
contains a modulus-3 class, and every recursive M3 cover contains the class (3, 3). Hence, by induction, for n ≥ 327
the cover M3(n) of §9 contains:
* (3, 3);
* (2, 6), the lift of (1, 2) ∈ N3(⌊(n+1)/3⌋);
* a class (a, 9) with a ∈ {1, 4, 7}.

So it has the moduli 9, 6, 3 at three consecutive positions. This answers the question of Emanuel's thesis
(§2.4.0.2) whether there is an N such that every n ≥ N has an IRDCS containing the run 9, 6, 3: N ≤ 327.
Lyman, Morris and Toomey (2012 Cornell REU report; `research/P05_PRIOR_ART_SEARCH_2026-09-26.md` §3) conjectured
N = 25 (their Conjecture 1) after computing such IRDCS for 19–23 and 25–490, and proposed the same modulus-2/modulus-3
tripling as a route to infinitely many lengths. The statement here is the weak form of their conjecture. Their
conjecture implies the Main Theorem for n ≥ 25, since an IRDCS with modulus 3 and n ≥ 6 cannot contain modulus 2. The
proof uses nothing of this.

The mod-3 lanes admit exactly the valuation trick used here: the unique class of modulus 3, the
v_3 = 1 moduli 3·(non-multiples of 3), and the v_3 ≥ 2 moduli. We have not examined whether a
similar recursion gives "all moduli divisible by 4" for all large n.

### 10.2 Non-existence statements: finite computations, not used in the proof

**None of these is used in the proof** of the Main Theorem or of Theorems A and B. They explain why the
base ranges start where they do (§6, §7), and they give the "only if" halves of Corollary 8.1 and of
the characterisation in §10.1. The earlier version of this section called the M3 and N3 results
single-solver `EXPERIMENTAL_SIGNAL`; they have since been reproduced (audit A4, finding A4-1; reviewer
R2; the re-runs of 2026-09-24).

| statement | label | evidence |
|---|---|---|
| no cover at all (any moduli ≥ 2) for 1 ≤ n ≤ 10 and 12 ≤ n ≤ 16; in particular no P cover | `VERIFIED_FINITE_RESULT` | trivial for n ≤ 2. For 3 ≤ n ≤ 24: two independent complete enumerations, a brute force and CP-SAT solution enumeration (`tests/p05/test_verifiers.py`, table in `verifiers/P05_VERIFIERS.md`); reviewer R2's C enumerator `enum_x.c` and a CaDiCaL 1.5.3 model count `sat_count.py`, both re-run on 2026-09-24 (0 covers at 12–16 and at 3–10, 2 at n = 11) and recorded in the ledger; the enumerations of audits A1, A4 and A5 |
| M3(n) = ∅ for n ≤ 97 and n = 108 | `DRAT_CERTIFIED_FINITE_RESULT` (2026-09-27; previously `TWO_SOLVER_FINITE_RESULT`) | CP-SAT, OR-Tools 9.15 (ledger; 17 ≤ n ≤ 97 and 108). CaDiCaL 1.5.3 with R2's residue encoding (3 ≤ n ≤ 97 and 108; re-run on 2026-09-24 and recorded in the ledger, one appended line per n). Audit A4's own CNF with CaDiCaL 1.9.5 (3..97, 108) and Kissat 4.0.4 (108). For 3 ≤ n ≤ 97 also a method with no SAT solver (lane masks, `research/P05_M3_THEOREM.md` §6.3), and for n ≤ 49 a short proof by hand from two finite facts. For n ≤ 16 it follows from the first row, since both covers of length 11 contain the moduli 4 and 5 |
| N3(a) = ∅ for 11 ≤ a ≤ 33, a = 35 and a = 40 | `DRAT_CERTIFIED_FINITE_RESULT` (2026-09-27; previously `TWO_SOLVER_FINITE_RESULT`) | CP-SAT (ledger). CaDiCaL 1.5.3 with R2's residue encoding, and reviewer R1's complete C enumeration, both re-run on 2026-09-24 and recorded in the ledger; within 11 ≤ a ≤ 40 both find N3 non-empty exactly at a = 34 and 36–39 |

No UNSAT proof certificate (DRAT/LRAT) is part of the repository. An unmerged re-run of audit A4
(scratch directory `a4/run3/`, 2026-09-24, about 18:26–18:42 UTC; not committed and not reviewed)
reports DRAT proofs, checked by drat-trim, for M3(n) = ∅ at every n = 3, …, 97 and n = 108; its n = 108
CNF has the SHA-256 `8837513649…fbe4a98` cited in `research/P05_M3_THEOREM.md` §6.2. Until that material
is reviewed and archived, the labels above stay as they are.

### 10.3 Redundancy and alternative case splits

* The repository contains P certificates for every n in 17 … 330 and N3 certificates for
  34, 36–39 and 41–100. It also contains M3 certificates for 98–107 and 109–340. Only the
  351 files of (H) are used.
* The direct P certificates for 109 ≤ n ≤ 330 give a second, independent route for those n.
* The M3 base range can be shrunk by using other lane assignments of Proposition 4.2.
  * For n ≤ 326, every lane length is ≤ 109. So the M3 lane would need a certificate of length
    in [98, 107] ∪ {109}.
  * For 109 ≤ n ≤ 291, every lane mod 3 has length ≤ ⌈291/3⌉ = 97. A base certificate is
    therefore unavoidable there with this recursion.
  * For 292 ≤ n ≤ 326, every n except n = 324 (lanes 108, 108, 108) has a lane of admissible
    length for the M3 recursion.

  So the M3 base set {98, …, 107} ∪ [109, 291] ∪ {324}, together with Theorem A, would also
  suffice. The scratch script `alt_bases.py` checks this: with that set, Proposition 4.2 with
  some lane assignment reaches every n ∈ [109, 2000). Once [109, 326] is reached, the uniform
  step of Theorem B applies. We did not optimise the base set, because a contiguous range
  gives the simplest induction.
* Two corrections from audit A2 (findings A2-2 and A2-3):
  * the first shrinking step does not need other lane assignments: with Theorem B's own lanes the
    step already works for every n ≥ 325 (§7), so M3/325 and M3/326 are redundant;
  * the set {98, …, 107} ∪ [109, 291] ∪ {324} needs "some lane assignment". With Theorem B's fixed
    lanes it would also need M3/322 and M3/323.
* Minimal subsets (audit A2, §4). Within (H), the unique minimal subset that still yields every
  n ≥ 17 is (H) minus {M3/325, M3/326}, with 349 files, when the lanes are fixed as in Theorems A
  and B; if the lane may be chosen at each step, it is (H) minus {M3/325, M3/326, N3/81}, with 348
  files. Every retained file has a witness length n ≤ 648 that loses its cover without it. Over all
  622 files on disk, the smallest sufficient subsets have 314 files (fixed lanes) and 309 files (any
  lanes). We keep (H) with 351 files, since that is the set that was verified and hashed.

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

**Production (build agent).** Every file in (H) was written by `src/p05/base_search.py`. It was
written only after four checks accepted it:

* `families.definition_check`, a literal check that includes the family predicate;
* `families.fast_check`;
* `verifiers/p04_verify.py --min-hits 2`, run as a subprocess;
* `p04_verify.verify(min_modulus = 2 or 3)`.

For **each** of the 351 files, `results/P05/ledger.jsonl` has a `SAT` line whose `cert_sha256`
equals the file's current SHA-256. The proof writer re-checked this. The files were found as
follows (this is irrelevant to validity):

* N3: 41 by exact CP-SAT, 40 of them with a solution hint;
* M3: 172 by exact CP-SAT (92 hinted) and 46 by the lane-split search of Remark 4.3;
* P: 92 by exact CP-SAT.

**Re-check by the proof writer (2026-09-23, about 23:13 UTC; scratch script `verify_H.py`).** Each
of the 351 files was run through three separate paths:

1. an own literal check. It checks that the `n` and `family` fields match the file name, that
   every m ≥ 2, that the moduli are distinct, and the family predicate (m mod 3 ≠ 0 for N3,
   m mod 3 = 0 for M3, m ≥ 3 for P). It then tests every x ∈ [n] against every class by
   (x − a) mod m, and requires exactly one hit per x and at least two hits per class;
2. the independent C verifier `verifiers/p05_verify.c` (built with `gcc -O2 -Wall -Wextra`),
   with `--min-hits 2` and `--min-modulus 2` for N3 or 3 for M3 and P;
3. the independent Python verifier `verifiers/p05_verify.py` in its definition-only mode, with
   the same options.

Result: **351/351 files accepted by all three paths**. The largest class counts are 29 for N3
(a = 78), 58 for M3 (n = 322) and 42 for P (n = 105).

The same three checks, run by `verify_all_certs.py` on **all 622** certificate files then in
`results/P05/base/`, also accept every file. These are:

* P: 11 and 17–330;
* N3: 34, 36–39 and 41–100;
* M3: 98–107 and 109–340.

This includes the files used only in the remarks: M3 98–107 in §10.1, and the redundant P and N3
files in §10.3.

The C and Python verifiers check a *minimum* modulus, not divisibility by 3. The family
predicates of N3 and M3 are therefore checked by other code paths: path 1,
`families.definition_check`, and (later) the Rust verifier's `--family-check`. These predicates
matter, because Lemma 3.2 needs them.

**Later checks of (H) by other agents (2026-09-24).**

* **Rust verifier, third author.** Reviewer R3 wrote `verifiers/p05_verify_rs` from the definition,
  without reading the other verifiers, `src/p05` or `tests/p05`. It is written in a different
  language, has its own JSON parser, and decides coverage with up to three algorithms (array, pairwise
  CRT, literal) that must agree. With `--path-check --family-check --require-normalized` it accepted
  all 351 files of (H), and all 622 files on disk. **Caveat:** its author is another instance of the
  same LLM, so what is independent is the code and the algorithms, not the underlying model. The
  same caveat applies to every checker in this section.
* **Clean-clone reproduction (audit A3, `results/P05/reproduction/`).** In a fresh `git clone`, the
  committed 351 files were accepted by four checkers: the C, Python and Rust verifiers and a fresh
  checker written by A3. All 351 certificates were then regenerated from scratch by
  `src/p05/base_search.py` with no solution hints. Every length succeeded, every regenerated
  certificate was accepted by all four checkers, and the regenerated set alone lets the construction
  reach every n ∈ [17, 5000]. The regenerated manifest is `0667eee2…df0052b` (a different, equally valid
  certificate set; see §5, "Which certificates").
* **Re-hashing.** Audits A2, A4 and A5 recomputed the manifest below and found the same value. Audit A4
  also accepted the 259 files of (H) that Theorems A and B use, together with M3/98–107, with two
  algorithms of its own and with the Rust verifier.
* **Packaging re-run (2026-09-24, about 23:40 UTC).** The C and Python verifiers accepted all 351
  files again, and so did the Rust verifier with `--path-check --family-check --require-normalized`;
  the commands are in `results/P05/2026-09-24_candidate/README.md` §4.

Manifest SHA-256 of the checked set: `f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`.
It is the SHA-256 of the lines `FAM/nNNNN.json:<sha256 of file>\n`, in the order N3 41..81,
M3 109..326, P 17..108. If any file of (H) is regenerated later, (H) must be re-checked.

### 11.3 Independent sanity checks by the proof writer

These are scratch scripts in
`/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/p05-proof/`. They do not
import `src/p05`. The scratch directory is not part of the repository, so the scripts are
reproduced verbatim in the Appendix. The environment was Python 3.11.15, numpy 2.4.6 and
gcc 13.3.0, at repository commit `56226f5` plus the certificate files present at about
23:13 UTC on 2026-09-23.

* `lanes_check.py` re-derives every lane-length statement in this document by brute force:
  * Lemma 2.1 and Lemma 2.2 for q ∈ {2, 3, 4, 5, 9} and n < 1500, point by point;
  * the q = 2 closed forms for a < 20000, and the q = 3 closed forms for n = 3k, 3k + 1, 3k + 2
    with k < 20000;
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

  Results:
  * the literal check passes for the constructed cover of **every** n ∈ [17, 4000], with M3
    membership asserted for n ≥ 109: 0 failures;
  * the numpy slice-count check (exactness, at least two hits, distinct moduli, family
    predicate) passes for every n ∈ [4001, 60000]: 0 failures;
  * spot checks pass at n = 99991, 10^5, 2^17, 2^17 + 1, 3^11 − 1, 3^11, 3^11 + 1, 2·3^11 + 1,
    10^6, 3^13, 10^7 and 10^7 + 1;
  * the covers for n = 10^6, 3^13 = 1594323 and 10^7 were written out as JSON. They have 255, 264
    and 328 classes, all with moduli divisible by 3. `verifiers/p05_verify.c` accepts them, and
    `p05_verify.py --fast` accepts the one for 10^6;
  * the closed forms of §9 agree with the recursion for 82 ≤ a < 20000 and 327 ≤ n < 5000;
  * a mutation self-test passes: a shifted residue or a dropped class is rejected at
    n ∈ {17, 108, 109, 500, 3000, 12345}.

The repository's own implementation (`src/p05/construct.py`, `tests/p05/test_construct.py`) is a
separate code path that uses a slightly more flexible rule (it prefers any available base
certificate). It is a different valid instance of the same recursion (§9, "Which construction").
Its test suite checks `build_P(n)` for every n ≤ 3000, among other things, and its output was
verified for every n ≤ 10^5 (`results/P05/verification/`). That code and these scratch scripts share
no code.

These checks ran over full ranges of n, not only at spot values. That matters: audit A5 (finding H5)
showed that plausible slips in the lane arithmetic of one M3 step still give valid covers at 25–91 %
of the lengths in [330, 3000], but each slip fails somewhere in that range, so full sweeps catch it.

---

## 12. Caveats and novelty

* **Prior art: status and what is still required.** The draft was written offline. The openness
  claim first rested on the dossier's reading of the MathOverflow page (Gerry Myerson's answer to "Open
  problems which might benefit from computational experiments", edited 2026-08-17, observed
  2026-09-23). Since then:
  * `research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md`, a web-enabled audit, read an accessible copy
    of Myerson–Poon–Simpson (MPS), *Incongruent restricted disjoint covering systems*, Discrete Math.
    309 (2009) 4428–4434, and the full text of Emanuel's 2012 paper on odd IRDCS. It found no
    statement of the Main Theorem;
  * `research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md` (search snippets only) and audit A4
    (`research/P05_M3_THEOREM.md` §8, 18 queries, snippets only) found nothing matching either the
    Main Theorem or the all-n divisible-by-3 statement;
  * `research/PRIOR_ART_AUDIT_2026-09-25.md` read the primary sources: MPS 2009 (authors' preprint) and
    MPS, IWOCA 2007, in full; the relevant chapters of Emanuel's 2011 thesis; and the current
    MathOverflow page. It also queried citation indexes. Findings:
    * **the Main Theorem appears in none of them**: `NO_PRIOR_STATEMENT_FOUND_2026-09-25`. MPS reach every n ≥ 17 only
      through doubling, which uses modulus 2. Q2 is still open on MathOverflow (answer last edited 2026-08-17);
    * the secondhand note of §10.1 is **confirmed**. Some IRDCS with every modulus divisible by 3 were known (n = 129,
      MPS; n = 99, Emanuel), so the §10.1 statement is `PARTIAL_PRIOR_ART`;
    * MPS define IRDCS exactly as §1 does: distinct moduli, every integer of [1, n] in exactly one class, and every
      class with at least two members;
    * MathOverflow Q3 asks for k = 4 without comment (audit A4, finding A4-2). Presumably this is because MPS already
      record k = 2 and k = 3 (inference, not stated on the page);
    * citations (as of 2026-09-25): Semantic Scholar lists one citation of MPS 2009 (Emanuel 2012), and OpenCitations
      and OpenAlex list none.
  * **Update 2026-09-26/27** (`research/P05_PRIOR_ART_SEARCH_2026-09-26.md`; pre-freeze red-team):
    * zbMATH lists one citation (Emanuel 2012);
    * OpenAlex lists two, both versions of an unrelated 2026 Zenodo deposit on Q1;
    * Google Scholar lists five, among them the unrefereed 2012 Cornell REU report of **Lyman, Morris and Toomey**. It
      conjectures 9-6-3 IRDCS for every n ≥ 25, which would imply the Main Theorem for n ≥ 25; it is unproved, and it is
      credited in §10.1;
    * no proof of the Main Theorem was found;
    * MathSciNet and the published MPS text were not read.

  Labels: Main Theorem apparently new (no prior proof found; for n ≥ 25 it was implied by the unproved LMT
  conjecture); specialist bibliographic confirmation required. The §10.1 statement is `PARTIAL_PRIOR_ART`. Publication
  status: `EXPERT_REVIEW_READY` (not a public solved claim). Still required before any public claim:
  * obtain expert review, and contact a subject expert before any priority claim. G. Myerson, who posed Q2 and
    supervised Emanuel's thesis, is the natural first reader;
  * specialist bibliographic review (MathSciNet, zbMATH reviews, the published MPS text, grey literature).
* **Known ingredients.**
  * Lane lifting is exactly the method of the public Q3 construction. In the dossier's 0-based
    notation N = 4p + r + 1, the lane congruence p ≡ a (mod d) lifts to N ≡ 4a + r + 1
    (mod 4d); our φ_r is the same map with 1-based t and r. See `research/P04_SOURCE_DOSSIER.md`
    and `research/P04_SOLVED_NEIGHBOR_Q3.md`.
  * For q = 3, the lane lifting is also in MPS 2009 (§3, the "good IRDCS" family; Open Problem (3))
    and MPS 2007 (Open Problem (5)). Their three-lane step, S(3, 0) plus two lifted covers with
    disjoint modulus sets, is the step of Proposition 4.2 in the weaker form of Remark 4.3, used once.
  * The doubling {(1, 2)} ∪ 2·C is how MPS 2009 obtain covers of every length ≥ 17 (their §2 and
    Theorem 2.1; confirmed 2026-09-25).

  The part that appears to be new is the **3-adic separation**. Putting N3 on one lane mod 3, M3 on another,
  and the single class (r_s, 3) on the third makes the disjointness automatic: MPS exhibit one suitable pair
  of covers, while here it holds at every step. That turns their one-step construction into a recursion whose
  output never uses modulus 2, while keeping all moduli distinct. It is simple enough that an expert may
  regard it as routine. The bibliographic checks found no earlier use of it (2026-09-25), and expert review
  remains.
* **Scope of the certificates.** (H) was checked by programs, not by hand. The checks are
  independent of each other (§11.2), and each is a direct evaluation of the finite definition. All
  of the programs were written by instances of the same LLM (§11.2). A referee who wants no trust in
  software at all would have to check 351 finite covers, with n up to 326 and at most 58 classes
  each. That is tedious but elementary.
* **Formalisation.** Since 2026-09-26 the proof, including (H), is formalised in Lean 4 and kernel-checked
  (`lean/P05/`, `research/P05_LEAN_FORMALISATION_2026-09-26.md`). The Lean definitions were written by the same model
  family and must still be read by a human. The written proof has been audited by several agents (§13) but has not had
  independent human review.
* **Labels.**
  * Lemmas 2.1–3.2, Propositions 4.1–4.2, Theorems A and B, the Main Theorem and Proposition 9.1:
    complete written proofs (`PROOF_DRAFT` in the sense of "not yet human-refereed"). The Main Theorem is a
    **computer-assisted theorem** whose only computational input is the explicitly verified finite Lemma (H); it is a
    proposed new result pending independent human expert review and bibliographic confirmation.
  * The certificates of (H): `VERIFIED_FINITE_RESULT`.
  * Non-existence (§10.2): no P cover for 1 ≤ n ≤ 10 and 12 ≤ n ≤ 16: `VERIFIED_FINITE_RESULT`.
    M3(n) = ∅ for n ≤ 97 and n = 108, and N3(a) = ∅ for 11 ≤ a ≤ 33, 35, 40:
    `TWO_SOLVER_FINITE_RESULT`. None of these is used in the Main Theorem.
  * Corollary 8.1: `PROOF_DRAFT` plus a `VERIFIED_FINITE_RESULT` for n ≤ 24.
  * The characterisation of §10.1: **candidate characterisation**, conditional on the M3
    certificates and on the `TWO_SOLVER_FINITE_RESULT` above.
  * Novelty: Main Theorem apparently new, pending specialist bibliographic confirmation. No prior proof was found; for
    n ≥ 25 it was implied by the unproved 2012 conjecture of Lyman, Morris and Toomey. The statement of §10.1 is
    `PARTIAL_PRIOR_ART` (existence at n = 99 and n = 129 was known). The consequence in §10.1 (runs 9, 6, 3) is a
    `PROOF_DRAFT` and a weak form of LMT Conjecture 1. Publication status: `EXPERT_REVIEW_READY`, not a public solved
    claim.
  * Nothing here is `SOLVED`, and no priority or unconditional novelty is claimed.

---

## 13. Audit trail and revision log

**Audits of this draft** (all by agents; none is a human expert review). A1, A2 and A5 audited the
version with SHA-256 `64cd04aa0ad294ac4f78690f4307f781a4d2d63446ff4a7b4f8c8d40e085d344` (commit
`23e84b4`). None found a mathematical error.

| audit | report | verdict |
|---|---|---|
| A1: independent proofs of the lemmas of §1–§4 | `research/P05_AUDIT_LEMMAS.md`, `tests/p05/audit_lemmas.py` | `MINOR_ISSUES` (4 minor, 7 info) |
| A2: induction thresholds and the 3-adic separation | `research/P05_AUDIT_THRESHOLDS.md`, `tests/p05/audit_thresholds.py` | `MINOR_ISSUES` (2 minor, 4 info) |
| A3: clean-clone regeneration of all 351 (H) certificates | `results/P05/reproduction/` | `NO_ERROR_FOUND` |
| A4: standalone write-up of the M3 statement | `research/P05_M3_THEOREM.md` | `NO_ERROR_FOUND` (1 minor, 2 info) |
| A5: hidden assumptions, falsification | `research/P05_AUDIT_HIDDEN_ASSUMPTIONS.md`, `tests/p05/audit_hidden.py` | `MINOR_ISSUES` (1 minor, 5 info) |

Earlier: reviewers R1–R3 (scratch; R3 wrote `verifiers/p05_verify_rs`), the mass verification
`results/P05/verification/`, and the clean-room construction `tests/p05/cleanroom_construct.py`.

**Revision of 2026-09-24.** Sentence-level fixes only; no statement, proof step, base range or
certificate changed.

* A1: F1 (domains in Lemmas 2.1(c) and 2.2), F2 (role of n ≥ q), F3 (S_n for m = 1, §1), F4 and A5 H3
  (Remark 2.3′ and §5 item 1), F5 and F6 (Corollary 2.4), F7 (Lemma 2.5), F8 and F9 (Lemma 2.6), F10
  (Proposition 4.1), F11 (after Proposition 4.2).
* A2: A2-1 (§6), A2-2 (§7, §5, §10.3), A2-3 (§10.3), A2-4 (§6, §7), A2-6 (§10.1). A2-5 needs no
  change: it concerns the audit request, not a claim here. The optional restatement of (H) with 349
  or 348 files was not made (§10.3).
* A4: A4-1 (§10.2, §6, §7). A4-2 is listed in §12 as an open item. A4-3 (a checked DRAT/LRAT proof
  for n = 108) was not produced by this revision; see the note at the end of §10.2.
* A5: H1 (§1, §8), H2 (§1), H3 (with F4), H4 (after Proposition 4.2), H5 (§11.3), H6 (§9).
* Earlier review findings: the P non-existence for 12 ≤ n ≤ 16 is labelled `VERIFIED_FINITE_RESULT`
  throughout, with ledger lines appended (§8, §10.2); the CP-SAT and CaDiCaL agreement on the M3 and
  N3 non-existence results is recorded and kept out of the Main Theorem (§10.2); the sharpness
  remarks say the bases are sufficient, not minimal (§6, §7, §10.3); the "which construction" notes
  (§9, §11.3); normalised residues and matching JSON headers in (H) (§5); the reading of Q2 (§1);
  canonical certificates were not produced (§5); the Rust verifier as a third-author checker of (H)
  (§11.2).
* New since the audits: the secondhand MPS divisibility caveat (§10.1, §12), found by an unmerged
  re-run of audit A4 and re-read by the fixer on 2026-09-24 from the divisible-by-4 repository.

**Revision of 2026-09-25 (prior art).** This was made by the repository-review session, following
`research/PRIOR_ART_AUDIT_2026-09-25.md`. It changed:
* the novelty row of the label table;
* the prior-art paragraph of §10.1, where the secondhand caveat is now confirmed: `PARTIAL_PRIOR_ART` for the
  divisible-by-3 statement;
* a new consequence in §10.1: runs 9, 6, 3 for n ≥ 327, answering a question of Emanuel's thesis;
* §12 (prior-art status, known ingredients, labels).

No statement, proof step, base range or certificate changed.

**Revisions of 2026-09-26/27 (expert-review freeze).** Status wording only:
* the header table and §0 now describe the Main Theorem as a computer-assisted theorem whose only computational input
  is the verified (H), and Theorems A/B/Main no longer say "Assume (H)";
* §12 was updated with the Lean 4 formalisation (`lean/P05/`, PR #95) and with the 2026-09-26 prior-art search;
* §10.1 credits Lyman–Morris–Toomey (2012) and gives the induction for the modulus-3 class of recursive M3 covers.

Supporting records: `research/P05_INDEPENDENT_RECONSTRUCTION_2026-09-26.md` (new from-definitions check, gate step
10) and the two pre-freeze red-teams `research/P05_PREFREEZE_REDTEAM_2026-09-26.md` (A) and
`research/P05_PREFREEZE_REDTEAM_B_2026-09-27.md` (B) (six lenses each; their confirmed findings were documentation, prior-art
and gate-hardening issues, with no mathematical error). No statement, proof step, base range or certificate changed.

---

## Appendix: the proof writer's scratch scripts (verbatim)

Run them from any directory. They read `results/P05/base/` from `/home/user/Agentic_maths`
(the `REPO` constant); `verify_H.py` expects the compiled C verifier `./p05_verify` next to it
(`gcc -O2 -Wall -Wextra -o p05_verify verifiers/p05_verify.c`).
`verify_all_certs.py` is `verify_H.py` with the list `H` replaced by every `results/P05/base/*/n*.json`.
Commands used: `python3 lanes_check.py`, `python3 lane_lemma_check.py`, `python3 verify_H.py`,
`python3 proof_construct.py 17 4000 def`, `python3 proof_construct.py 4001 60000 fast`,
`python3 sizes.py`, `python3 alt_bases.py`.

### `lanes_check.py`

```python
# Independent sanity checks of every lane-length identity / inequality stated in research/P05_PROOF.md.
import random
def ell(n,q,r): return (n-r)//q+1
def ell_bf(n,q,r): return sum(1 for x in range(1,n+1) if x%q==r%q)
N=20000
# (L1) formula = brute count, lanes partition [n], phi_r bijection
for q in (2,3,4,5,9):
    for n in range(q,1500):
        assert sum(ell(n,q,r) for r in range(1,q+1))==n
        for r in range(1,q+1):
            assert ell(n,q,r)==ell_bf(n,q,r)
            pts=[r+q*(t-1) for t in range(1,ell(n,q,r)+1)]
            assert pts==[x for x in range(1,n+1) if x%q==r%q]
        L=[ell(n,q,r) for r in range(1,q+1)]
        assert all(L[i]>=L[i+1] for i in range(q-1)) and L[0]-L[-1]<=1
# (L2) q=2: l1=ceil(a/2), l2=floor(a/2); q=3 explicit forms
for a in range(2,N):
    assert ell(a,2,1)==(a+1)//2 and ell(a,2,2)==a//2
for k in range(1,N):
    assert [ell(3*k,3,r) for r in (1,2,3)]==[k,k,k]
    assert [ell(3*k+1,3,r) for r in (1,2,3)]==[k+1,k,k]
    assert [ell(3*k+2,3,r) for r in (1,2,3)]==[k+1,k+1,k]
# (N) N3 induction: for a>=82 (r=2 recursion lane, r_s=1 single lane): 41<=l2<a, l1>=2 ; a=81 fails
for a in range(82,N):
    l1,l2=ell(a,2,1),ell(a,2,2)
    assert 41<=l2<a and l1>=2 and l1>=41 and (a<83 or l1>=42)
assert ell(81,2,2)==40 and ell(81,2,1)==41
# a=2k (k>=42) and a=2k+1 (k>=41) forms for a>=83
for k in range(42,N): assert (ell(2*k,2,1),ell(2*k,2,2))==(k,k)
for k in range(41,N): assert (ell(2*k+1,2,1),ell(2*k+1,2,2))==(k+1,k)
# (M) M3 induction: n>=327, r_v=1, r_i=2, r_s=3: 109<=l1<n, l2>=109>=41, l3>=2 ; n=326 fails
for n in range(327,N):
    l1,l2,l3=(ell(n,3,r) for r in (1,2,3))
    assert 109<=l1<n and l2>=109 and l3>=109 and l3>=2 and l1<=(n+2)//3
assert [ell(326,3,r) for r in (1,2,3)]==[109,109,108]
# every lane >= floor(n/3) and <= ceil(n/3)
for n in range(3,N):
    for r in (1,2,3):
        assert n//3<=ell(n,3,r)<=-(-n//3)
# floor(n/3)>=109 iff n>=327 ; floor(a/2)>=41 iff a>=82
assert min(n for n in range(1,N) if n//3>=109)==327 and min(a for a in range(1,N) if a//2>=41)==82
# ceil(ceil(n/3)/3)=ceil(n/9), floor(floor(a/2)/2)=floor(a/4) iteration identities
for n in range(1,N):
    assert -(-(-(-n//3))//3)==-(-n//9) and (n//2)//2==n//4
# ceil(n/3)<n for n>=2, floor(a/2)<a for a>=1
print("lane arithmetic: all checks passed")
```

### `lane_lemma_check.py`

```python
# brute-force check of the lane lemma (b): S_n(r+q(c-1), qd) == phi_r(S_l(c,d)), plus normalization
import random
rng=random.Random(12345)
def S(n,a,m): return {x for x in range(1,n+1) if (x-a)%m==0}
cnt=0
for _ in range(20000):
    q=rng.randint(2,12); r=rng.randint(1,q); n=rng.randint(r,400)
    l=(n-r)//q+1
    d=rng.randint(1,60); c=rng.randint(1,d)
    A,M=r+q*(c-1),q*d
    assert 1<=A<=M
    img={r+q*(t-1) for t in S(l,c,d)}
    assert S(n,A,M)==img
    assert all(x%q==r%q for x in S(n,A,M))
    cnt+=1
# single class (r,q) is the whole lane
for q in range(2,10):
    for r in range(1,q+1):
        for n in range(r,200):
            assert S(n,r,q)=={x for x in range(1,n+1) if x%q==r%q}
print("lane lemma brute force OK on",cnt,"random classes")
```

### `verify_H.py`

```python
# Check hypothesis (H) of research/P05_PROOF.md: 351 named files, each a valid cover of its family.
# Three paths: (1) own literal check here, (2) verifiers/p05_verify.c, (3) verifiers/p05_verify.py (definition-only).
# Family predicates (3 | m or 3 ∤ m) are checked here, since the verifiers only check a min modulus.
import hashlib, json, os, subprocess, sys
REPO="/home/user/Agentic_maths"; HERE=os.path.dirname(os.path.abspath(__file__))
H=[("N3",n) for n in range(41,82)]+[("M3",n) for n in range(109,327)]+[("P",n) for n in range(17,109)]
assert len(H)==351
def pred(fam,m): return {"N3":m%3!=0,"M3":m%3==0,"P":m>=3}[fam]
man=hashlib.sha256(); bad=[]; maxcls={}; n_ok=0
for fam,n in H:
    p=f"{REPO}/results/P05/base/{fam}/n{n:04d}.json"
    if not os.path.exists(p): bad.append((fam,n,"missing")); continue
    raw=open(p,"rb").read(); man.update(f"{fam}/n{n:04d}.json:{hashlib.sha256(raw).hexdigest()}\n".encode())
    c=json.loads(raw); C=c["classes"]
    probs=[]
    if c["n"]!=n: probs.append("n mismatch")
    if c.get("family")!=fam: probs.append("family field mismatch")
    ms=[m for _,m in C]
    if any((not isinstance(m,int)) or m<2 for m in ms): probs.append("m<2")
    if len(set(ms))!=len(ms): probs.append("dup moduli")
    if not all(pred(fam,m) for m in ms): probs.append("family predicate")
    cnt=[0]*(n+1)
    for a,m in C:
        h=0
        for x in range(1,n+1):
            if (x-a)%m==0: cnt[x]+=1; h+=1
        if h<2: probs.append(f"class {(a,m)} hits {h}")
    if any(cnt[x]!=1 for x in range(1,n+1)): probs.append("not exact")
    # path 2: C verifier; path 3: python verifier (definition-only)
    mm="2" if fam=="N3" else "3"
    rc=subprocess.run([f"{HERE}/p05_verify","--min-hits","2","--min-modulus",mm,p],capture_output=True,text=True)
    if rc.returncode!=0 or not rc.stdout.startswith("ACCEPT"): probs.append("C verifier: "+rc.stdout[:80])
    rp=subprocess.run([sys.executable,f"{REPO}/verifiers/p05_verify.py","--min-hits","2","--min-modulus",mm,p],capture_output=True,text=True)
    if rp.returncode!=0 or not rp.stdout.startswith("ACCEPT"): probs.append("py verifier: "+rp.stdout[:80])
    if probs: bad.append((fam,n,probs))
    else: n_ok+=1
    maxcls[fam]=max(maxcls.get(fam,(0,0)),(len(C),n))
print(json.dumps({"files":len(H),"ok":n_ok,"bad":bad[:20],"max_classes":maxcls,"manifest_sha256":man.hexdigest()}))
```

### `proof_construct.py`

```python
# Independent re-implementation of the construction EXACTLY as written in research/P05_PROOF.md
# (fixed lane choices, fixed base ranges), with its own checker.  Does not import src/p05.
import json, math, os, random, sys
REPO="/home/user/Agentic_maths"
NB=(41,81); MB=(109,326); PB=(17,108)
import functools
@functools.lru_cache(None)
def load(fam,n):
    p=f"{REPO}/results/P05/base/{fam}/n{n:04d}.json"
    if not os.path.exists(p): return None
    c=json.load(open(p)); assert c["n"]==n
    return tuple(tuple(x) for x in c["classes"])
def pred(fam,m):
    return {"N3":m>=2 and m%3!=0,"M3":m%3==0 and m>=3,"P":m>=3}[fam]
def check(n,C,fam):
    """literal definition check; returns list of problems"""
    bad=[]
    ms=[m for _,m in C]
    if len(set(ms))!=len(ms): bad.append("dup moduli")
    for a,m in C:
        if not (1<=a<=m): bad.append(f"not normalized {(a,m)}")
        if not pred(fam,m): bad.append(f"family {fam} violated by m={m}")
    cnt=[0]*(n+1); hits={}
    for a,m in C:
        h=0
        for x in range(1,n+1):
            if (x-a)%m==0: cnt[x]+=1; h+=1
        if h<2: bad.append(f"class {(a,m)} has {h} hits")
    if any(cnt[x]!=1 for x in range(1,n+1)): bad.append("not exact")
    return bad
def check_fast(n,C,fam):
    bad=[]
    ms=[m for _,m in C]
    if len(set(ms))!=len(ms): bad.append("dup moduli")
    import numpy as np
    cnt=np.zeros(n+1,dtype=np.int64)
    for a,m in C:
        if not (1<=a<=m) or not pred(fam,m): bad.append(f"bad class {(a,m)}")
        if len(range(a,n+1,m))<2: bad.append("hits")
        cnt[a::m]+=1
    if not (cnt[1:]==1).all(): bad.append("not exact")
    return bad
def ell(n,q,r): return (n-r)//q+1
def lift(C,q,r): return [(r+q*(c-1),q*d) for c,d in C]
missing=set()
def N3(a):
    if a<NB[0]: raise ValueError(a)
    if a<=NB[1]:
        C=load("N3",a)
        if C is None: missing.add(("N3",a)); raise KeyError(("N3",a))
        return list(C)
    # a>=82: recursion on lane r=2 (length floor(a/2)), single class (1,2) on lane 1
    return [(1,2)]+lift(N3(ell(a,2,2)),2,2)
def M3(n):
    if n<MB[0]: raise ValueError(n)
    if n<=MB[1]:
        C=load("M3",n)
        if C is None: missing.add(("M3",n)); raise KeyError(("M3",n))
        return list(C)
    # n>=327: r_v=1 (M3), r_i=2 (N3), r_s=3 (single class (3,3))
    return [(3,3)]+lift(N3(ell(n,3,2)),3,2)+lift(M3(ell(n,3,1)),3,1)
def P(n):
    if n>=MB[0]: return M3(n)
    C=load("P",n)
    if C is None: missing.add(("P",n)); raise KeyError(("P",n))
    return list(C)
if __name__=="__main__":
    lo,hi=int(sys.argv[1]),int(sys.argv[2]); mode=sys.argv[3] if len(sys.argv)>3 else "fast"
    fails=0; skipped=0; maxc=(0,0)
    for n in range(lo,hi+1):
        try: C=P(n)
        except KeyError: skipped+=1; continue
        fam="M3" if n>=MB[0] else "P"
        b=(check if mode=="def" else check_fast)(n,C,fam)
        if b: fails+=1; print("FAIL",n,b[:3])
        maxc=max(maxc,(len(C),n))
    print(json.dumps({"range":[lo,hi],"mode":mode,"fails":fails,"skipped_missing_base":skipped,
                      "missing":sorted(missing)[:50],"max_classes":maxc}))
```

### `sizes.py`

```python
# class counts of the construction of §6-§8 (count only, recursion on lengths; no cover materialised)
import functools, json, math, sys
sys.setrecursionlimit(10000)
REPO="/home/user/Agentic_maths"
@functools.lru_cache(None)
def base(fam,n): return len(json.load(open(f"{REPO}/results/P05/base/{fam}/n{n:04d}.json"))["classes"])
@functools.lru_cache(None)
def cN(a): return base("N3",a) if a<=81 else 1+cN(a//2)
@functools.lru_cache(None)
def cM(n): return base("M3",n) if n<=326 else 1+cN((n+1)//3)+cM(-(-n//3))
bN=max(base("N3",a) for a in range(41,82)); bM=max(base("M3",n) for n in range(109,327)); bP=max(base("P",n) for n in range(17,109))
def bound(n): return bM+math.log((n-1)/108,3)*(1+bN+math.log2(n/41))
# check Prop 9.1 bounds
for a in range(41,200000): assert cN(a)<=bN+math.log2(a/41)+1e-9
for n in range(109,200000): assert cM(n)<=bound(n)+1e-9, n
out={"beta_N":bN,"beta_M":bM,"beta_P":bP}
for e in (3,4,5,6,9,12,18,30,100):
    N=10**e
    out[f"1e{e}"]={"cM":cM(N),"bound":round(bound(N),1)}
out["max_c_P_17_1000"]=max(((base("P",n) if n<=108 else cM(n)),n) for n in range(17,1001))
out["max_c_P_17_1e5"]=max(((base("P",n) if n<=108 else cM(n)),n) for n in range(17,100001))
print(json.dumps(out))
```

### `alt_bases.py`

```python
# Which n in [109,326] are obtainable by Prop 4.2 (ANY lane assignment) if M3 bases are only 98..107 and [109,X]?
from itertools import permutations
def ell(n,q,r): return (n-r)//q+1
inN3=lambda a: a>=41 or a in (34,36,37,38,39)
Mb=set(range(98,108))|set(range(109,292))|{324}
dom=set(Mb)
for n in range(109,2000):
    if n in dom: continue
    L={r:ell(n,3,r) for r in (1,2,3)}
    if any(L[rs]>=2 and inN3(L[ri]) and L[rv]<n and L[rv] in dom for rv,ri,rs in permutations((1,2,3))):
        dom.add(n)
print("missing from dom in [109,2000):",[n for n in range(109,2000) if n not in dom])
print("derivable in [292,326]:",sorted(n for n in dom if 292<=n<=326 and n not in Mb))
```
