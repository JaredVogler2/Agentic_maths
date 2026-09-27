# Incongruent restricted disjoint covering systems of every length n ≥ 17 with all moduli at least 3

*Manuscript draft for P05 = MathOverflow question 462981, question Q2. File `research/P05_PAPER_DRAFT.md`. First written
2026-09-25; revised on 2026-09-25 (about 09:35 UTC) with the primary-source prior-art audit [PA3]; revised on 2026-09-26
for the expert-review freeze (status wording, the logical-structure summary in §1, §11 reproducibility, §3 and §12
prior-art update). The 2026-09-26 revision changes no mathematical statement, proof step, base range or certificate.*

**Status (2026-09-26).** This is a **proposed new result, pending independent human expert review and bibliographic
confirmation**. The Main Theorem is a computer-assisted theorem in the usual sense: the proof is complete, and its only
computational input is the finite Lemma (H) of §7, a list of 351 explicit certificates that is verified by a
one-command publication gate on a clean checkout (§11). Repository status: `EXPERT_REVIEW_READY`. The result is not
peer reviewed and not published, and no priority is claimed. A Lean 4 formalisation of the whole proof, including a
kernel check of the 351 certificates, builds in CI (`lean/P05/`; see limitation 4 in §12).

| item | status |
|---|---|
| **Main Theorem (§8)**: an IRDCS with every modulus ≥ 3 exists for every n ≥ 17 | **computer-assisted theorem**: proof complete given Lemma (H); proposed new result pending independent human review |
| Lemma (H) (§7): the 351 certificate files | explicitly verified finite lemma (`VERIFIED_FINITE_RESULT`); pinned by SHA-256 |
| Theorem C (§9.1): every modulus divisible by 3, for 98 ≤ n ≤ 107 and every n ≥ 109 | **secondary, not used by the Main Theorem**: the same proof plus ten further certificates (269 files in all); `PARTIAL_PRIOR_ART`, since some such IRDCS were known (n = 129 [MPS07, MPS09], n = 99 [Ema11]; §3.5) |
| Non-existence (§9.2): no cover at all for n ≤ 10 and 12 ≤ n ≤ 16 | `VERIFIED_FINITE_RESULT` (complete enumerations); used only by Corollary 8.1 |
| Non-existence (§9.2): no all-divisible-by-3 cover for n ≤ 97 and n = 108; no cover without multiples of 3 for 11 ≤ a ≤ 33, a = 35, a = 40 | `TWO_SOLVER_FINITE_RESULT`; not used in the Main Theorem or in Theorems A–C |
| Characterisation (§9.3, optional): all moduli divisible by 3 is possible exactly for n ≥ 98, n ≠ 108 | **candidate characterisation**, kept separate from the headline: its "only if" half rests on solver computations without archived proof certificates |
| Novelty | Main Theorem: apparently new; specialist bibliographic confirmation required (§3.5; no prior statement found in the primary sources or in the searches of 2026-09-25 and 2026-09-26) |
| Publication status | `EXPERT_REVIEW_READY`; not a public solved claim |

**Authorship and review.** This draft was written by an AI agent, another instance of the same LLM that wrote the
proof draft, the programs and the audits it summarises. It is based on the repository documents listed in §11,
and every number in it was re-derived for this draft (Appendix A). No human expert has reviewed the argument. We do
not claim that the question is settled in the literature, and we claim neither priority nor unconditional novelty.
Authorship and AI-disclosure for any submission are a human decision.

---

## Abstract

An *incongruent restricted disjoint covering system* (IRDCS) of length n is a finite set of congruences
x ≡ a_i (mod m_i) with pairwise distinct moduli m_i ≥ 2 such that every integer of [1, n] satisfies exactly one of
them and every congruence is satisfied by at least two integers of [1, n]. Myerson, Poon and Simpson (2009) showed
that IRDCS exist for n = 11 and for every n ≥ 17, and Myerson asked on MathOverflow whether for every n ≥ 17 there is
one with minimum modulus at least 3. We give a computer-assisted proof that the answer is yes. Its finite lemma (H) consists of 351 explicit certificate files (lengths at most 326, at most 58 congruences each). Three separately implemented (AI-written)
verifiers accept these files, all 351 lengths were regenerated from scratch in a clean clone, and a Lean 4
formalisation checks both the argument and the 351 certificates in the Lean kernel. The argument lifts
covers of the residue lanes mod 2 and mod 3 and separates the moduli coming from different lanes by their 3-adic
valuation. It uses two auxiliary families, "no modulus divisible by 3" and "every modulus divisible by 3", which are
closed under the two recursion steps. For n ≥ 109 the covers have every modulus divisible by 3. Ten further
certificates extend this to 98 ≤ n ≤ 107, and two different solvers find no such cover for n ≤ 97 or n = 108, which
gives a candidate characterisation (not used by the main theorem). As in any computer-assisted proof, the finite lemma is checked by machine; the repository contains the certificates, their SHA-256 manifest and a one-command verifier that runs on a clean checkout. The argument has not yet received independent human expert review. A reading of the primary sources found no earlier proof of the Main Theorem. For n ≥ 25 it follows from an unproved
2012 conjecture of Lyman, Morris and Toomey on consecutive moduli 9, 6, 3, whose weak form (all n ≥ 327) we also
prove. Some IRDCS with every modulus divisible by 3 were known before, of lengths 129 (Myerson, Poon and Simpson) and
99 (Emanuel). Both come from a one-step three-lane construction, which our recursion iterates. We make no priority
claim.

---

## 1. Introduction

Let n ≥ 1. Following Myerson, Poon and Simpson [MPS09], an IRDCS of length n is a finite set of congruences
x ≡ a_i (mod m_i) with pairwise distinct moduli m_i ≥ 2 such that

* (i) every integer x ∈ [1, n] satisfies exactly one of the congruences, and
* (ii) every congruence is satisfied by at least two integers of [1, n].

"Restricted" and "disjoint" refer to the interval [1, n]; the congruence classes may meet outside it. MPS showed that
IRDCS exist for n = 11 and for every n ≥ 17 [MPS09]; complete enumeration shows that there are none for the other
lengths (§9.2). In his MathOverflow list of open problems that might benefit from computation [MO], G. Myerson defines
a cover of length n and asks the following. Both are quoted verbatim from answer 499017; the revision history was
read on 2026-09-26 [PA4].

> I'll define an cover of length $n$ to be a finite collection of congruences $x\equiv a_i\bmod{m_i}$,
> $1\le i\le r$, with $m_1<m_2<\dotsb<m_r$, such that every integer from $1$ to $n$, inclusive, satisfies exactly one of
> the congruences, and each of the congruences is satisfied by at least two of the integers, $1,2,\dotsc,n$.
>
> Second question: Is it true that, for every $n\ge17$, there is a cover of length $n$ with $m_1\ge3$?

Since the moduli are listed in increasing order, m_1 ≥ 3 says that every modulus is at least 3. The page was re-read
on 2026-09-25 [PA3] and 2026-09-26 [PA4]. The answer was last edited on 2026-08-17, and Q2 is still listed without an
answer.

**What we prove.** Our main result (§8) is the following.

> **Main Theorem.** For every n ≥ 17 there is an
> IRDCS of length n in which every modulus is at least 3.
>
> The proof uses the computer-verified finite Lemma (H) of §7. In addition, the same construction gives an IRDCS in which every modulus is divisible by 3 for every n ≥ 109.

(H) says that 351 explicit files in the repository contain covers of prescribed lengths and families. Checking it is a
finite computation: the lengths are at most 326 and each file has at most 58 classes. §10 describes how it was done.
Together with the complete enumeration of all IRDCS of length at most 16, the Main Theorem gives a complete
answer to Q2: for n ≥ 1, an IRDCS of length n with every modulus at least 3 exists if and only if n = 11 or n ≥ 17
(Corollary 8.1). As a secondary result that the Main Theorem does not use, the same construction with ten further
certificates (269 files in all) gives an IRDCS with every modulus divisible by 3 for 98 ≤ n ≤ 107 and for every n ≥ 109
(Theorem C, §9). With a non-existence result obtained with two solvers
this gives a candidate characterisation: such an IRDCS exists exactly for n ≥ 98, n ≠ 108. None of the non-existence
results is used in the Main Theorem or in Theorems A–C.

**Method.** The argument has three ingredients.

1. *Lane lemma (§4).* A cover of [1, ℓ], placed on the residue lane {x ∈ [1, n] : x ≡ r (mod q)} by x = r + q(t − 1),
   becomes a set of classes of [1, n] with moduli q·d that keep their hit counts. For q = 3 the lifting already appears
   in Myerson, Poon and Simpson [MPS07, MPS09] and in Emanuel [Ema11]. For q = 4 it is used in the 2026 construction
   of an IRDCS with every modulus divisible by 4 [Q3].
2. *Two families closed under recursion (§5, §6).* N3, the covers with no modulus divisible by 3 (modulus 2 allowed),
   is closed under the doubling {(1, 2)} ∪ 2·C. M3, the covers with every modulus divisible by 3, is closed under a
   step mod 3: the class (3, 3) on one lane, a lifted N3 cover on a second lane and a lifted M3 cover on the third. The
   lifted moduli have 3-adic valuation 1 on the N3 lane and at least 2 on the M3 lane, so moduli from different lanes
   never coincide. [MPS07, MPS09] use this step once, with two covers of equal length whose modulus sets happen to be
   disjoint (§3.1). The families N3 and M3 make the disjointness automatic, so the step can be iterated at every
   length.
3. *Two strong inductions from finite bases (§5–§8).* The bases are N3 for 41 ≤ a ≤ 81 and M3 for 109 ≤ n ≤ 326,
   together with direct certificates for 17 ≤ n ≤ 108.

**Logical structure at a glance.** The whole proof is the following chain; only step 1 uses a computer.

1. **Lemma (H)** (§7; finite, machine-verified). 351 explicit covers: P(n) for 17 ≤ n ≤ 108 (92 files), N3(a) for
   41 ≤ a ≤ 81 (41 files) and M3(n) for 109 ≤ n ≤ 326 (218 files).
2. **Theorem A** (§5; by hand). (H-N) and the doubling step give N3(a) for every a ≥ 41: for a ≥ 82 the even lane has
   length ⌊a/2⌋ ∈ [41, a − 1].
3. **Theorem B** (§6; by hand). (H-M), Theorem A and the three-lane step mod 3 give M3(n) for every n ≥ 109: for
   n ≥ 327 the lanes have lengths ⌈n/3⌉ ∈ [109, n − 1] (M3), ⌊(n + 1)/3⌋ ≥ 109 (N3) and ⌊n/3⌋ ≥ 109 (the class
   (3, 3)); 3-adic valuation keeps the three groups of moduli apart.
4. **M3(n) ⊆ P(n)**, because a multiple of 3 that is at least 2 is at least 3.
5. **Main Theorem** (§8). For 17 ≤ n ≤ 108 use (H-P); for n ≥ 109 use steps 3–4. No non-existence (UNSAT) result, no
   search program and no certificate outside the 351 files is used.

**Status.** Apart from the finite computer-verified Lemma (H), the proof is short and elementary. Several agent audits
and an independent reconstruction found no mathematical error (§10.6). No human expert has yet reviewed it. The theorem
is therefore a proposed new result pending independent expert review and bibliographic confirmation, not an
established literature fact, and we make no priority claim.

**Organisation.** §2 fixes definitions and the reading of Q2. §3 reviews prior work and says what is and is not new.
§4 proves the lane lemma, §5 and §6 the two recursion steps and inductions, §7 states (H), §8 proves the Main Theorem,
and §9 treats the divisible-by-3 statement and the non-existence side. §10–§12 cover verification, reproducibility and
limitations. Appendix A lists the checks re-run for this draft, and Appendix B reproduces its scripts.

---

## 2. Definitions and notation

All letters denote integers, n ≥ 1 and [n] = {1, …, n}. (For n ≤ 0 the empty set would satisfy (C1)–(C3) below
vacuously, so lengths are positive; audit A5, finding H1.) For m ≠ 0, v_3(m) is the exponent of 3 in m.

**Residue pairs, traces, classes.** A *residue pair* is a pair (a, m) with m ≥ 1 and 1 ≤ a ≤ m. It represents the
congruence class x ≡ a (mod m), and every congruence class of ℤ with modulus m has exactly one such representative.
Its *trace* on
[n] and its *hit count* are

  S_n(a, m) = {x ∈ [n] : m | x − a} = {a, a + m, a + 2m, …} ∩ [n],  h_n(a, m) = |S_n(a, m)|.

The second description holds because a is the least positive element of its class. So h_n(a, m) = ⌊(n − a)/m⌋ + 1
when a ≤ n, and **h_n(a, m) ≥ 2 if and only if a + m ≤ n**. A *class* is a residue pair with m ≥ 2.

**Covers.** A *cover of length n* is a finite set C of classes such that

* (C1) the moduli of the classes in C are pairwise distinct;
* (C2) every x ∈ [n] lies in S_n(a, m) for exactly one (a, m) ∈ C;
* (C3) h_n(a, m) ≥ 2 for every (a, m) ∈ C.

We write mod(C) for the set of moduli of C; by (C1), |mod(C)| = |C|. Replacing each a_i of an IRDCS by its
representative in [1, m_i] gives a cover, and conversely, so the IRDCS of length n and the covers of length n are the
same objects. A *weak cover* is defined in the same way with residue pairs in place of classes, so modulus 1 is
allowed. Since S_ℓ(1, 1) = [ℓ], a weak cover of length ℓ that contains a pair of modulus 1 is {(1, 1)}, and then ℓ ≥ 2.
Let E be the set of n ≥ 1 for which a cover of length n exists.

**Families.** For n ≥ 1 let

* **P(n)** be the set of covers of length n with every modulus ≥ 3;
* **N3(n)** be the set of covers of length n with no modulus divisible by 3 (modulus 2 is allowed);
* **M3(n)** be the set of covers of length n with every modulus divisible by 3.

A modulus divisible by 3 is at least 3, because moduli are at least 2. Hence **M3(n) ⊆ P(n)**.

**Reading of the question.** We read Q2 as follows. These are the only assumptions made about the problem statement.

1. "Minimum modulus ≥ 3" means that every modulus is ≥ 3. (MathOverflow lists the moduli as m_1 < … < m_r and asks
   for m_1 ≥ 3.)
2. Exactness (i) and the two-hit condition (ii) refer to [1, n] only. The classes need not be disjoint in ℤ. For
   example, {(1, 6), (2, 9), (3, 3), (4, 4), (5, 5)} is an IRDCS of length 11: the moduli of the classes containing
   x = 1, …, 11 are 6, 9, 3, 4, 5, 3, 6, 4, 3, 5, 9, which is the example of OEIS A123298 [OEIS]. Yet (3, 3) and
   (4, 4) both contain 12.
3. "Incongruent" means (C1). A residue class of ℤ determines its modulus, so distinct moduli give distinct
   congruences. Also, two classes are images of each other under a translation or reflection of ℤ exactly when their
   moduli are equal.

Audit A5 (finding H2) examined the other readings. Two of them are not implied by (C1)–(C3): "residues pairwise
distinct in [0, m − 1]" and "classes pairwise disjoint in ℤ". Both fail for the IRDCS of length 11. MPS assert that
IRDCS of length 11 exist, so neither reading can be their definition.

A third, looser reading appears in the abstract of [MPS07]. It describes an IRDCS as a sequence s_1, …, s_n in which
each value m recurs at every m-th position and appears at least twice. Read literally, this admits the modulus 1 and a
repeated modulus (for example 2, 2, 2, 2 for n = 4). MPS's own counts (no IRDCS for n ≤ 10) show that the class form
with distinct moduli m ≥ 2 is the intended one. Every cover in this paper satisfies both forms.

**Lanes and lifts.** For q ≥ 2 and 1 ≤ r ≤ q ≤ n put

  Λ_r = Λ_r(n, q) = {x ∈ [n] : x ≡ r (mod q)},  ℓ_r = ℓ_r(n, q) = ⌊(n − r)/q⌋ + 1,  φ_r(t) = r + q(t − 1).

For a set K of residue pairs, lift_{q,r}(K) = {(r + q(c − 1), qd) : (c, d) ∈ K}. For example,
lift_{2,2}(K) = {(2c, 2d)} =: 2·K, lift_{3,1}(K) = {(3c − 2, 3d)} and lift_{3,2}(K) = {(3c − 1, 3d)}.

---

## 3. Prior work

Sources and their access status are listed in the References. The prior-art audits of the repository are
`research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md` [PA1] (web-enabled; it read an accessible copy of [MPS09] and the full
text of [Ema12]), `research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md` [PA2] (search snippets only), and the novelty search
of audit A4, §8 of `research/P05_M3_THEOREM.md` [A4] (18 queries, snippets only). The audit
`research/PRIOR_ART_AUDIT_2026-09-25.md` [PA3] read the primary sources on 2026-09-25: [MPS09] (the authors' preprint)
and [MPS07] in full, the relevant chapters of [Ema11], and the current [MO] page. It also queried citation indexes.
Where the earlier audits relied on snippets, this section follows [PA3]. A fresh search on 2026-09-26 [PA4]
(`research/P05_PRIOR_ART_SEARCH_2026-09-26.md`) searched by mathematical substance, including the equivalent
formulation "partition of [1, n] into maximal arithmetic progressions with distinct common differences", re-read
[MPS09] (accepted manuscript), [MPS07], [Ema11] and [Ema12], added the Western Number Theory problem [WCNT06], and
re-read the MathOverflow revision history.

### 3.1 Myerson, Poon and Simpson (2007, 2009)

[MPS09] introduced IRDCS, with the definition of §1. The companion workshop paper [MPS07] describes their enumeration
algorithms and repeats the open problems. According to [PA3], the two papers contain the following.

* **Existence.** Doubling, {S(2m_i, 2a_i)} ∪ {S(2, 1)}, takes an IRDCS of length n to IRDCS of lengths 2n − 1, 2n and
  2n + 1 ([MPS09] §2). With the complete lists for lengths up to 32, this gives IRDCS of every length ≥ 17 ([MPS09]
  Theorem 2.1). Doubling uses the modulus 2, so it does not help with Q2.
* **Least modulus.** Their best example has length 47 and least modulus 10. They ask whether the least modulus can be
  arbitrarily large (also asked as [WCNT06] problem 006:13(iii), whose part (ii), "Is there an IRDCS for [1, n] for all
  n ≥ 17?", is the existence question answered by doubling). They also ask whether an IRDCS can avoid even moduli, or moduli divisible by any of the first k
  primes.
* **Good IRDCS** ([MPS09] §3). A construction with lanes mod 3 takes a "good" IRDCS on [1, n] to one on [1, 3n]:
  * S(3, 0) on one lane;
  * a lifted copy of the original cover on another;
  * moduli 3·2^i and two new classes on the third.

  From their good IRDCS of length 27 it gives covers of lengths 81, 243, … with minimum modulus 3. Not every modulus in
  them is divisible by 3.
* **All moduli divisible by k** ([MPS09] Open Problem (3) = [MPS07] Open Problem (5)). Take two IRDCS on [1, n] with
  disjoint modulus sets, lift them to two lanes mod 3, and add S(3, 0). The result is an IRDCS on [1, 3n] with every
  modulus divisible by 3. They give two such covers of length 43, hence an IRDCS of length 129. They ask for which k an
  IRDCS with every modulus divisible by k exists; doubling gives k = 2.
* **Minimum hits** ([MPS09] Open Problem (4) = [MPS07] Open Problem (6)). Can every congruence be satisfied at least
  k > 2 times? This is question Q1 of [MO].

Neither paper considers minimum modulus ≥ 3 at every length. [PA3] checked their examples by computer. The 2009
preprint has two typos: the class S(2, 1) should be S(19, 18), which [MPS07] prints correctly, and the length-47
example omits the class S(31, 15). Its lift formula is written for 0-based lanes.

### 3.2 Emanuel (2011, 2012)

*Thesis [Ema11], read by [PA3]:* the contents, §2, Chapters 4 and 5 and Appendix A.2, plus full-text searches.

* §2.4.0.1 restates the divisibility question of [MPS09]. It reports that the smallest pair of IRDCS of equal length
  with disjoint modulus sets has length 33. That gives an IRDCS of length 99 with every modulus divisible by 3.
* §2.4.0.2 asks whether there is an N such that every n ≥ N has an IRDCS containing the consecutive moduli 9, 6, 3
  (answered in Remark 9.7).
* §2.4.0.3 shows that an IRDCS whose moduli are all even, without the modulus 2, splits into two IRDCS with disjoint
  modulus sets (compare Remark 9.6).
* Chapter 4: an exhaustive search finds no IRDCS in which every congruence is satisfied at least three times, for
  n ≤ 105.
* Chapter 5 studies the least length of an IRDCS with minimum modulus M (conjecturally 4M − 3), with examples up to
  M = 50. Nothing in it concerns every length.

*Odd IRDCS [Ema12]; full text read by [PA1].* This paper answers MPS question (2). An exhaustive search shows that the
shortest odd IRDCS has length 83 (unique up to reversal, according to a snippet [PA2]), and it has minimum modulus 9.
Odd IRDCS exist for every length 83 ≤ n ≤ 101; for n ≥ 95 they were found with Knuth's Dancing Links. [PA1] found no
statement there about all n ≥ 17 or about moduli divisible by 3.

Our family N3 (no modulus divisible by 3) is the mod-3 analogue of Emanuel's odd family (no modulus divisible by 2).
The difference that makes N3 easy to propagate is that N3 may use the modulus 2. The doubling step of §5 needs exactly
that, and the odd family forbids it.

### 3.2a Lyman, Morris and Toomey (2012)

*[LMT12], an unrefereed Cornell REU report; read in full by the session lead on 2026-09-27 after the pre-freeze
red-team found it through Google Scholar's citing list of [MPS09]. The earlier searches had missed it.*

* They restate Emanuel's 9-6-3 question [Ema11, §2.4.0.2] as an open question. They prove that no 9-6-3 IRDCS exists
  at length 18 (their Theorem 3). Their Theorem 4: an IRDCS of length ≥ 18 using the moduli 3, 6 and 9 is a 9-6-3
  construction or the reversal of one.
* By computer they find 9-6-3 IRDCS for every length 19–23 and 25–490, and none at 24.
* **Conjecture 1** of [LMT12]: a 9-6-3 IRDCS exists for every n ≥ 25. It is unproved.
  * A 9-6-3 IRDCS contains the modulus 3. For n ≥ 6 it therefore cannot contain the modulus 2: S(2, a) ∩ S(3, b) is a
    class mod 6, and so it meets [1, n].
  * Hence **Conjecture 1 implies the Main Theorem for every n ≥ 25**, and their computations give IRDCS with minimum
    modulus 3 at each length 19–23 and 25–490.
* As a "sufficient condition" for infinitely many 9-6-3 lengths, they propose applying the three-lane tripling of
  [MPS09] to two IRDCS of the same length with disjoint modulus sets, one containing the modulus 2 and one containing
  the modulus 3. They leave it as speculation.
  * The N3/M3 recursion of §5–§6 is a realisation of exactly this idea at every length: the (1, 2) of each recursive
    N3 cover and the modulus-3 class of each M3 cover lift to the moduli 6 and 9.
  * Remark 9.7 proves the weak form of their Conjecture 1, with N ≤ 327 in place of 25.

### 3.3 OEIS A123298

[OEIS] counts IRDCS by length, and its example is the length-11 cover of §2. The values seen in search snippets are 2 at
n = 11 and 4, 6, 18, 14, 26, 84 at n = 17, …, 22 [A4]. They agree with the complete enumeration in Table 1 (§9.2).

### 3.4 The 2026 divisible-by-4 construction

MathOverflow question Q3 asks whether some IRDCS has every modulus divisible by 4. According to the dossier, the
MathOverflow answer was updated on 2026-08-09 with a positive answer: an explicit IRDCS of length 344 with 50 classes
[Q3]. [Q3] writes N ∈ [1, 344] as N = 4p + r + 1 with 0 ≤ p < 86 and 0 ≤ r < 4. It lifts a congruence p ≡ a (mod d)
of lane r to N ≡ 4a + r + 1 (mod 4d), so that four exact partitions of [0, 85] with pairwise disjoint moduli lift to an
IRDCS with all moduli divisible by 4. With t = p + 1, and our r equal to their r + 1, this is exactly our map φ_r and
our lift_{4,r}. Lemma 4.2 below is therefore a restatement of their lifting, and Lemma 4.5 of their assembly. According
to its README, the construction was generated with OpenAI Codex. For this draft we decoded its compact certificate and
confirmed that it is an IRDCS of length 344 with 50 distinct moduli, all divisible by 4 (Appendix A). We make no claim
about divisibility by 4.

### 3.5 What is and is not new here

**Not new.**

* The objects, and the existence set E = {11} ∪ [17, ∞) [MPS09].
* Lane lifting and assembly, Lemmas 4.2–4.5. For q = 3 they are in [MPS07, MPS09] and [Ema11]; for q = 4 in [Q3].
* The doubling {(1, 2)} ∪ 2·C [MPS09 §2].
* The existence of *some* IRDCS with every modulus divisible by 3: one of length 129 [MPS07, MPS09] and one of length
  99 [Ema11]. Both come from the one-step three-lane construction that §6 iterates.
* All-even IRDCS (Remark 9.6). The decomposition behind them is stated in [Ema11, §2.4.0.3]. Lanes of unequal lengths
  n and n + 1 are used there too.
* The idea of tripling a modulus-2 cover and a modulus-3 cover with disjoint modulus sets to obtain 9-6-3 IRDCS
  [LMT12]. The conjecture that 9-6-3 IRDCS exist for every n ≥ 25, which implies the Main Theorem for n ≥ 25 [LMT12].
  Minimum-modulus-3 IRDCS at every length 19–23 and 25–490 [LMT12].

**Apparently new, pending expert review.** The AI bibliographic searches ([PA3], [PA4] and the pre-freeze red-team)
found no prior *proof* of the Main Theorem. For n ≥ 25 it was implied by the unproved Conjecture 1 of [LMT12].
Specialist bibliographic confirmation remains a human gate. The items are:

* the Main Theorem (every n ≥ 17), which answers Q2; its only computational input is the verified Lemma (H);
* the families N3 and M3, with the 3-adic separation that keeps them closed under the two steps. This is what turns the
  one-step construction of [MPS07, MPS09] into an induction over every length;
* the all-n form of Theorem C (98 ≤ n ≤ 107 and every n ≥ 109), and the candidate characterisation with its thresholds
  98 and 108. Theorem C as a whole is labelled `PARTIAL_PRIOR_ART`, because some such IRDCS were known;
* the finite certificate set (H) and its verification;
* Remark 9.7, which answers the question of [Ema11, §2.4.0.2] with N ≤ 327, using (H). This is a weak form of
  Conjecture 1 of [LMT12], which predicts N = 25.

The evidence is negative evidence:
* [PA3] found no statement of the Main Theorem, of an all-n divisible-by-3 statement or of a characterisation in
  [MPS07], [MPS09] or [Ema11]. [PA1] found none in [Ema12];
* [MO] still lists Q2 as open: answer 499017 was posted on 2025-08-11, its Q2 text is unchanged in all four
  revisions (the last on 2026-08-17), and no comment or other answer addresses it (re-read 2026-09-26 [PA4]);
* [PA4] found no statement of the Main Theorem, and no partition result for [1, n] into maximal APs with distinct
  differences ≥ 3, in [MPS07], [MPS09], [WCNT06], [Ema11], [Ema12], OEIS, arXiv, zbMATH or Semantic Scholar;
* citation indexes of [MPS09]:
  * Semantic Scholar and zbMATH list only [Ema12];
  * OpenAlex lists two versions of an unrelated 2026 Zenodo deposit on Q1;
  * Google Scholar lists [MPS07], [Ema11], [Ema12] and [LMT12] ([PA4] §4).

  Such indexes miss theses, reports and proceedings, which is why [PA3] read those directly, and why [LMT12] was found
  only through Google Scholar.

**Recommended wording.** To our knowledge the Main Theorem answers affirmatively the second question in Myerson's
MathOverflow answer 499017 (posted 2025-08-11; unresolved as of 2026-09-26). It also proves, for n ≥ 25, a
consequence of the 2012 conjecture of [LMT12]. It is apparently new; specialist bibliographic confirmation is
required, and no priority is claimed.

**The secondhand caveat of the earlier draft is resolved.** The note of [Q3] said that [MPS09] "records the cases
k = 2 and k = 3" of the divisibility question. That is accurate (§3.1). [PA1] had read an accessible copy of [MPS09]
but did not report its Open Problem (3).

**Not addressed.**
* MPS question (1): the constructed covers have minimum modulus exactly 3 for every n ≥ 109 (Remark 6.3(d)).
* Question Q1 of [MO], every congruence satisfied by at least three integers. [Ema11] Chapter 4 excludes it for
  n ≤ 105. 2026 work reports a preliminary exclusion for n ≤ 107 (the `Aperturesurvivor/irdcs-three-hits` project) and
  a certified exclusion at n = 108 (a Zenodo deposit by Manannikov) [PA4].
* Covering systems of ℤ with restricted divisibility, which the novelty search of [A4] also surfaced. That work
  concerns covers of all of ℤ, where overlaps are allowed, a different object.

---

## 4. The lane lemma

Throughout this section, q ≥ 2 and n ≥ q.

**Lemma 4.1 (lanes).**

* (a) For each r ∈ [q], φ_r is an increasing bijection from [ℓ_r] onto Λ_r. In particular |Λ_r| = ℓ_r ≥ 1.
* (b) The lanes Λ_1, …, Λ_q partition [n].
* (c) Write n = qk + s with 0 ≤ s < q. Then ℓ_r = k + 1 for r ≤ s and ℓ_r = k for r > s. In particular
  ℓ_1(a, 2) = ⌈a/2⌉ and ℓ_2(a, 2) = ⌊a/2⌋, and ℓ_1(n, 3) = ⌈n/3⌉, ℓ_2(n, 3) = ⌊(n + 1)/3⌋ and ℓ_3(n, 3) = ⌊n/3⌋.

*Proof.* (a) Let t ∈ [ℓ_r] and x = φ_r(t). Then x ≥ r ≥ 1 and x ≤ r + q⌊(n − r)/q⌋ ≤ n, and x ≡ r (mod q). So φ_r
maps [ℓ_r] into Λ_r, and it is strictly increasing. Conversely, let x ∈ Λ_r and write x − r = qj. Since x ≥ 1 and
r ≤ q, qj ≥ 1 − q > −q, so j ≥ 0. Since x ≤ n, j ≤ (n − r)/q, so j ≤ ⌊(n − r)/q⌋. Hence t = j + 1 ∈ [ℓ_r] and
φ_r(t) = x. Finally ℓ_r ≥ 1 because r ≤ q ≤ n.

(b) Every integer is congruent mod q to exactly one r ∈ [q].

(c) (n − r)/q = k + (s − r)/q. If r ≤ s, then 0 ≤ (s − r)/q < 1 and ℓ_r = k + 1. If r > s, then
−1 ≤ (s − r)/q < 0 and ℓ_r = k. For q = 2 and a = 2k + s: ⌈a/2⌉ = k + s = ℓ_1 and ⌊a/2⌋ = k = ℓ_2. For q = 3 and
n = 3k + s: ⌈n/3⌉ = k + [s ≥ 1] = ℓ_1, ⌊(n + 1)/3⌋ = k + [s ≥ 2] = ℓ_2 and ⌊n/3⌋ = k = ℓ_3. ∎

**Lemma 4.2 (lane lemma).** Let r ∈ [q] and ℓ = ℓ_r(n, q), and let (c, d) be a residue pair (d ≥ 1, 1 ≤ c ≤ d). Put
A = r + q(c − 1) and M = qd. Then:

* (a) (A, M) is a class: M ≥ 2 and 1 ≤ A ≤ M;
* (b) **S_n(A, M) = φ_r(S_ℓ(c, d))**; in particular S_n(A, M) ⊆ Λ_r;
* (c) h_n(A, M) = h_ℓ(c, d).

For (c, d) = (1, 1) this says that the class (r, q) has trace Λ_r and hit count ℓ_r.

*Proof.* (a) M = qd ≥ 2. Also A ≥ r ≥ 1 and A = r + qc − q ≤ qc ≤ qd = M.

(b) Let t ∈ S_ℓ(c, d). By Lemma 4.1(a), x = φ_r(t) ∈ [n]. Moreover x − A = q(t − c), and d | t − c, so qd | x − A;
thus x ∈ S_n(A, M). Conversely, let x ∈ S_n(A, M). Since q | M | x − A and A ≡ r (mod q), we get x ≡ r (mod q), so
x ∈ Λ_r. By Lemma 4.1(a), x = φ_r(t) for a unique t ∈ [ℓ]. Then qd | x − A = q(t − c) gives d | t − c, so
t ∈ S_ℓ(c, d).

(c) This follows from (b), because φ_r is injective. ∎

*Remark 4.3 (representatives).* Replacing c by c + jd replaces A by A + jM, which is the same congruence class. So
lifting is compatible with congruence, and reducing a representative into [1, d] before lifting changes neither the
traces nor the moduli. All certificate files are normalised in any case (§7). (Audit A1, finding F4; audit A5, H3.)

**Corollary 4.4 (lifting a cover).** Let r ∈ [q] and let C be a cover of length ℓ_r(n, q). Then:

* lift_{q,r}(C) is a set of classes, and the map β(c, d) = (r + q(c − 1), qd) is a bijection from C onto it;
* its moduli q·mod(C) are pairwise distinct;
* its traces are contained in Λ_r, are pairwise disjoint and have union Λ_r;
* each of its classes has at least two hits.

*Proof.* Every (c, d) ∈ C is a class, so Lemma 4.2 applies to it. β is injective, and it maps C onto lift_{q,r}(C) by
definition. The d ∈ mod(C) are pairwise distinct by (C1), and d ↦ qd is injective. By (C2), the traces S_ℓ(c, d),
(c, d) ∈ C, are pairwise disjoint with union [ℓ]. The bijection φ_r carries them to pairwise disjoint sets with union
Λ_r, and by Lemma 4.2(b) these are the traces of the lifted classes. The hit counts are preserved by Lemma 4.2(c), and
they are at least 2 by (C3). ∎

**Lemma 4.5 (assembly).** For each r ∈ [q], let F_r be a finite set of classes whose traces are contained in Λ_r, are
pairwise disjoint, have union Λ_r and have at least two points each. If all the moduli occurring in F_1, …, F_q are
pairwise distinct (within each F_r and across different r), then F_1 ∪ … ∪ F_q is a cover of length n.

*Proof.* No class lies in two different F_r and F_r′: its trace has at least two points, and it would lie in
Λ_r ∩ Λ_r′ = ∅. So the hypothesis on the moduli gives (C1), and (C3) is assumed. For (C2), let x ∈ [n]. By Lemma 4.1(b)
x lies in exactly one lane Λ_r, and it lies in exactly one trace of a class of F_r. It lies in no trace of a class of
F_r′ for r′ ≠ r, because those traces are contained in Λ_r′. ∎

**Lemma 4.6 (decomposition, the converse).** Let C be a cover of length n in which every modulus is divisible by q.
For r ∈ [q], let K_r be the set of residue pairs (c, d) with (r + q(c − 1), qd) ∈ C. Then:

* C = lift_{q,1}(K_1) ∪ … ∪ lift_{q,q}(K_q);
* each K_r is a weak cover of length ℓ_r;
* the sets mod(K_1), …, mod(K_q) are pairwise disjoint.

Consequently at most one K_r equals {(1, 1)}, the other K_r are covers, and at least q − 1 of the lengths ℓ_r lie
in E.

*Proof.* Let (A, D) ∈ C, and let r ∈ [q] with A ≡ r (mod q). Put d = D/q and c = (A − r)/q + 1. These are integers,
and d ≥ 1 because D ≥ 2 and q | D. From A ≥ 1 and r ≤ q we get A − r > −q, so c ≥ 1. From A ≤ D = qd and r ≥ 1 we get
A − r < qd, so c ≤ d. Hence (c, d) is a residue pair with (A, D) = (r + q(c − 1), qd), and (c, d) ∈ K_r. Since the
lifts of the K_r lie in C by definition, C = ∪_r lift_{q,r}(K_r). The map (r, c, d) ↦ (r + q(c − 1), qd) is injective
on r ∈ [q], 1 ≤ c ≤ d, because r is the residue of A mod q, d = D/q, and then c is determined.

By Lemma 4.2(b), the trace of every class of lift_{q,r}(K_r) lies in Λ_r. By (C2) for C, each x ∈ Λ_r lies in the
trace of exactly one class of C, and that class is a lift from K_r, because the lifts from K_r′ (r′ ≠ r) have their
traces in Λ_r′. So the traces of the classes of lift_{q,r}(K_r) are pairwise disjoint with union Λ_r. Pulling back
along the bijection φ_r (Lemma 4.2(b)), the traces S_{ℓ_r}(c, d), (c, d) ∈ K_r, are pairwise disjoint with union
[ℓ_r]. By Lemma 4.2(c) and (C3) for C, each of them has at least two points.

Now let (c, d) ∈ K_r and (c′, d) ∈ K_r′ be different pairs with the same second entry. Their lifts would be two
different classes of C with the same modulus qd, which contradicts (C1) for C. So each K_r satisfies (C1), and is
therefore a weak cover of length ℓ_r, and the sets mod(K_r) are pairwise disjoint. Finally, a weak cover that contains
the modulus 1 is {(1, 1)}. By disjointness at most one K_r contains the modulus 1. Every other K_r is a cover, so its
length lies in E. ∎

The Main Theorem uses Lemmas 4.1–4.5. Lemma 4.6 is used only in §9 (non-existence, and remarks).

---

## 5. The N3 construction (doubling)

**Lemma 5.1 (moduli of the doubling).** Let D be a finite set of integers ≥ 2, none divisible by 3. Then {2} ∪ 2D
consists of |D| + 1 pairwise distinct integers, none of them divisible by 3.

*Proof.* d ↦ 2d is injective, and 2 ∉ 2D because 2d ≥ 4 for d ≥ 2 (this is where m ≥ 2 is used). 3 ∤ 2, and since
gcd(2, 3) = 1, 3 | 2d would force 3 | d. ∎

**Proposition 5.2 (N3 step).** Let a ≥ 2 and {r, r′} = {1, 2}. Assume ℓ_{r′}(a, 2) ≥ 2 and C ∈ N3(ℓ_r(a, 2)). Then

  {(r′, 2)} ∪ lift_{2,r}(C) ∈ N3(a).

With (r, r′) = (2, 1) this is the *doubling* 𝔇(C) = {(1, 2)} ∪ {(2c, 2d) : (c, d) ∈ C} ∈ N3(a), for C ∈ N3(⌊a/2⌋),
whenever ⌈a/2⌉ ≥ 2.

*Proof.* Apply Lemma 4.5 with q = 2 and n = a ≥ 2, F_{r′} = {(r′, 2)} and F_r = lift_{2,r}(C). By Lemma 4.2 with
(c, d) = (1, 1), the class (r′, 2) has trace Λ_{r′} with ℓ_{r′} ≥ 2 points. By Corollary 4.4, F_r satisfies the
hypotheses of Lemma 4.5 for the lane Λ_r. The moduli are {2} ∪ 2·mod(C). They are pairwise distinct (Corollary 4.4
within the lift, Lemma 5.1 across the two lanes), and none is divisible by 3 (Lemma 5.1). ∎

**Theorem A.** N3(a) ≠ ∅ for every a ≥ 41. (Finite input: (H-N), the 41 N3 files of Proposition 7.1.)

*Proof.* We use strong induction on a. For 41 ≤ a ≤ 81, (H-N) gives a certificate. Let a ≥ 82, and assume that
N3(a′) ≠ ∅ for all 41 ≤ a′ < a. By Lemma 4.1(c), ℓ_2(a, 2) = ⌊a/2⌋ satisfies 41 ≤ ⌊a/2⌋ ≤ a/2 < a, because a ≥ 82.
Also ℓ_1(a, 2) = ⌈a/2⌉ ≥ 41 ≥ 2. The induction hypothesis gives C ∈ N3(⌊a/2⌋), and Proposition 5.2 gives
𝔇(C) ∈ N3(a). ∎

**Remarks 5.3.**

* (a) *The bases are sufficient, not minimal.* With lane r = 2, ⌊a/2⌋ ≥ 41 holds exactly when a ≥ 82, and
  ⌊81/2⌋ = 40, so 81 must be a base for this lane choice. With the other choice (r, r′) = (1, 2) at a = 81 (lanes of
  lengths 41 and 40), Proposition 5.2 gives {(2, 2)} ∪ lift_{2,1}(C) ∈ N3(81) for C ∈ N3(41). For the certificate
  N3/41 this is a 16-class N3 cover (audit A2, finding A2-1; re-checked here). So bases on [41, 80] would suffice. The
  file N3/82 exists on disk, but it is not used.
* (b) *The lower end.* Consider an induction of this form whose least length is L. With lane 2 fixed, every
  a ∈ [L, 2L − 1] must be a base; if either lane may be used, every a ∈ [L, 2L − 2] must be; and L itself must always
  be one. Assume the non-existence statement (F_N) of §9.2: N3(a) = ∅ for a ≤ 33, a = 35 and a = 40. Then every
  L ≤ 40 has a forced base without an N3 cover: L itself if L ≤ 33, and the length 40 if 34 ≤ L ≤ 40. So L = 41 is the
  least possible choice (A2-4). This remark is not used in any proof.
* (c) *Closed form.* For a ≥ 82, let j ≥ 1 be least with ⌊a/2^j⌋ ≤ 81, and let B be the certificate for ⌊a/2^j⌋.
  Unwinding, using ⌊⌊a/2^i⌋/2⌋ = ⌊a/2^{i+1}⌋, gives the cover
  {(2^{i−1}, 2^i) : 1 ≤ i ≤ j} ∪ {(2^j c, 2^j d) : (c, d) ∈ B} ∈ N3(a).

---

## 6. The M3 construction (3-adic separation)

**Lemma 6.1 (3-adic separation).** Let D_N and D_M be finite sets of integers ≥ 2 such that 3 ∤ d for every d ∈ D_N
and 3 | d for every d ∈ D_M. Then:

* the sets {3}, 3D_N and 3D_M are pairwise disjoint;
* multiplication by 3 is injective on D_N and on D_M;
* every element of {3} ∪ 3D_N ∪ 3D_M is divisible by 3.

*Proof.* v_3(3) = 1. For d ∈ D_N, v_3(3d) = 1 and 3d ≥ 6. For d ∈ D_M, v_3(3d) ≥ 2. So 3D_N ∩ 3D_M = ∅ and
{3} ∩ 3D_M = ∅ by valuation, and {3} ∩ 3D_N = ∅ by size. ∎

What the step really needs is weaker: {3} ∪ 3D_N ∪ 3D_M has no repeated element exactly when D_N ∩ D_M = ∅ and 1 is in
neither set (audit A2, §3). The two families make this disjointness automatic at every level of the recursion.

**Proposition 6.2 (M3 step).** Let n ≥ 3 and {r_s, r_i, r_v} = {1, 2, 3}. Assume ℓ_{r_s}(n, 3) ≥ 2,
C_N ∈ N3(ℓ_{r_i}(n, 3)) and C_M ∈ M3(ℓ_{r_v}(n, 3)). Then

  𝔖 = {(r_s, 3)} ∪ lift_{3,r_i}(C_N) ∪ lift_{3,r_v}(C_M) ∈ M3(n).

*Proof.* Apply Lemma 4.5 with q = 3, F_{r_s} = {(r_s, 3)}, F_{r_i} = lift_{3,r_i}(C_N) and F_{r_v} = lift_{3,r_v}(C_M).
The single class has trace Λ_{r_s} with ℓ_{r_s} ≥ 2 points (Lemma 4.2 with (c, d) = (1, 1)). The two lifts satisfy the
hypotheses of Lemma 4.5 by Corollary 4.4. The moduli are {3} ∪ 3·mod(C_N) ∪ 3·mod(C_M). They are pairwise distinct by
Corollary 4.4 (within each lift) and Lemma 6.1 (across the three groups), and all of them are divisible by 3. ∎

**Theorem B.** M3(n) ≠ ∅ for every n ≥ 109. (Finite input: (H-N) and (H-M), the 41 N3 files and the 218 M3 files
of Proposition 7.1.)

*Proof.* We use strong induction on n. For 109 ≤ n ≤ 326, (H-M) gives a certificate. Let n ≥ 327, and assume that
M3(n′) ≠ ∅ for all 109 ≤ n′ < n. Use (r_v, r_i, r_s) = (1, 2, 3). By Lemma 4.1(c), ℓ_1 = ⌈n/3⌉, ℓ_2 = ⌊(n + 1)/3⌋ and
ℓ_3 = ⌊n/3⌋, with ℓ_3 ≤ ℓ_2 ≤ ℓ_1. Since n ≥ 327, ℓ_3 ≥ 109. Hence:

* M3 lane: 109 ≤ ℓ_1 ≤ (n + 2)/3 < n, so the induction hypothesis gives C_M ∈ M3(ℓ_1);
* N3 lane: ℓ_2 ≥ 109 ≥ 41, so Theorem A gives C_N ∈ N3(ℓ_2);
* single-class lane: ℓ_3 ≥ 109 ≥ 2.

Proposition 6.2 gives {(3, 3)} ∪ {(3c − 1, 3d) : (c, d) ∈ C_N} ∪ {(3c − 2, 3d) : (c, d) ∈ C_M} ∈ M3(n). ∎

**Remarks 6.3.**

* (a) *The bases are sufficient, not minimal.* The step needs only 109 ≤ ℓ_1 < n, ℓ_2 ≥ 41 and ℓ_3 ≥ 2. With the lanes
  above these hold for every n ≥ 325, because ⌈n/3⌉ ≥ 109 exactly when n ≥ 325. The lanes are (109, 108, 108) at
  n = 325 and (109, 109, 108) at n = 326. So the bases [109, 324] suffice, and M3/325 and M3/326 are redundant; the
  step rebuilds both, with 43 classes each (audit A2, finding A2-2; re-checked here). Within (H), the unique minimal
  subset that still yields every n ≥ 17 has 349 files when the lanes are fixed as in Theorems A and B, and 348 files if
  the N3 lane may also be chosen at a = 81 (A2, §4). We keep (H) with 351 files, because that is the set that was
  verified and hashed.
* (b) *The lower end.* Consider an induction of this form whose least length is K. Every n ∈ [K, 3K − 3] must be a
  base, because all lanes of such an n are shorter than K, and K itself must always be one. Assume (F) of §9.2. Then
  every K ≤ 108 fails: for K ≤ 97 the length K itself has no M3 cover, and for 98 ≤ K ≤ 108 the length 108 lies in
  [K, 3K − 3]. So K = 109 is the least possible choice (A2-4). This remark is not used in any proof.
* (c) *Why two families.* A P cover lifted into a lane mod 3 has moduli 3d with d ≥ 3, and v_3(3d) = 1 is possible, so
  its moduli can collide with lifted N3 moduli. N3 and M3 keep the lanes' modulus sets disjoint at every level. The
  modulus 2 of an N3 cover becomes 6 after lifting, so the final cover never contains the modulus 2.
* (d) *An observation.* Every M3 certificate of (H) contains the modulus 3, and so does each of M3/98–107, while no N3
  certificate of (H) contains the modulus 2 (A2-6; re-checked here). The proofs use neither fact. It follows that the
  constructed M3 covers have minimum modulus exactly 3 for every n ≥ 109.

---

## 7. The finite-base proposition (H)

(H) is a statement about the following 351 files; paths are relative to the repository root.

| part | family | lengths | files | count |
|---|---|---|---|---|
| (H-N) | N3 | 41 ≤ a ≤ 81 | `results/P05/base/N3/n0041.json` … `n0081.json` | 41 |
| (H-M) | M3 | 109 ≤ n ≤ 326 | `results/P05/base/M3/n0109.json` … `n0326.json` | 218 |
| (H-P) | P | 17 ≤ n ≤ 108 | `results/P05/base/P/n0017.json` … `n0108.json` | 92 |

**Proposition 7.1 (the finite hypothesis (H); `VERIFIED_FINITE_RESULT`).** For every row (F, n) of the table, the file
`results/P05/base/F/nNNNN.json` (NNNN is n written with four digits) holds a JSON object with `n` = NNNN, `family` = F,
`min_hits` = 2 and a list `classes` of integer pairs [a, m] that satisfies:

* (V1) m ≥ 2 and 1 ≤ a ≤ m for every pair;
* (V2) the moduli are pairwise distinct;
* (V3) the family predicate holds for every modulus: 3 ∤ m (N3), 3 | m (M3), m ≥ 3 (P);
* (V4) every x ∈ [n] satisfies x ≡ a (mod m) for exactly one pair;
* (V5) every pair has at least two solutions x ∈ [n].

That is, the set of pairs is an element of F(n).

**Manifests.** For an ordered list I of files, let M(I) be the SHA-256 of the concatenation of the ASCII lines
`F/nNNNN.json:<hex SHA-256 of the file's bytes>` + `\n`, one per file, in the stated order. The values below were
recomputed for this draft.

| set | order | SHA-256 |
|---|---|---|
| **(H), 351 files** | N3 41..81, M3 109..326, P 17..108 | **`f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b`** |
| (H-N) | N3 41..81 | `e536f352cbe77c17caddcded9205477e4824c45ca5ac765bef2bae3f2c86bc9c` |
| (H-M) | M3 109..326 | `79ca0368fd735f4b1434c458807cedbdf37a70d7c9eafff244731e647e6ddafd` |
| (H-P) | P 17..108 | `404984d4165e2376bfc3fe391e2506e1e675ade7981c938678b96725dbec770e` |
| (H-M′), used only in §9 | M3 98..107 | `7b1a9a6aceff320b842712a8ffb758ad19135ebf278a209dd44a9f72b3066937` |
| (H-N) + (H-M), 259 files | N3 41..81, M3 109..326 | `b3ffefdee99323a39a031a1705a7d24c48afd01a4e45bfa22b8a086a278ccca8` |
| (H-N) + (H-M′) + (H-M), 269 files | N3 41..81, M3 98..107, M3 109..326 | `a4a2362c1460f59481a94cc3bf7988a0545cdc4f12e080a1cdeafd1524f9b664` |

The SHA-256 of every single file of (H) is frozen in `results/P05/verification/H351_manifest.sha256` (351 lines in
`sha256sum` format; this is the file the publication gate of §11 checks, and it lists exactly the 351 paths of the table
above). The same per-file hashes also appear in `results/P05/2026-09-24_candidate/candidate.json` (`base_set_manifest`)
and in Appendix A of `research/P05_M3_THEOREM.md`.

**Data** (re-checked here). The files have at most 29 classes for N3 (only at a = 78), 58 for M3 (only at n = 322)
and 42 for P (only at n = 105). The largest modulus is 279 (in M3/296 and M3/297). The smallest moduli are 4 (N3), 3 (M3) and
3 (P). All pairs are normalised, and every header matches its file name and directory.

**Provenance (irrelevant to validity).** Every file was written by `src/p05/base_search.py`, and only after four
internal checks had accepted it. Its SHA-256 equals the `cert_sha256` of a SAT line of `results/P05/ledger.jsonl`.
The certificates were found as follows (§10.1):

* N3: 41 by the exact CP-SAT model, 40 of them with a solution hint;
* M3: 172 by the exact model (92 with a hint) and 46 by the lane-split search;
* P: 92 by the exact model.

The certificates are not canonical. Audit A3 regenerated all 351 from scratch, and 156 of the regenerated ones differ
from the committed files (P 9, N3 33, M3 114), all of them valid (§10.4). (H) refers to the committed files, which are
pinned by the manifest above.

**How (H) was checked** (details in §10.3). All 351 files are accepted by:

* the C and Python verifiers, which check the definition with a minimum modulus of 2 (N3) or 3 (M3 and P);
* the Rust verifier, with `--family-check --path-check --require-normalized`;
* literal checkers that include the family predicates, by the proof writer, audits A3, A4 and A5, and this draft.

Since each file has n ≤ 326 and at most 58 classes, a referee can check (H) without software; it is tedious but
elementary.

---

## 8. Main theorem and proof

**Main Theorem (computer-assisted; proposed new result pending independent human review).** P(n) ≠ ∅ for every
n ≥ 17. That is, for every n ≥ 17 there is an IRDCS of length n in which every modulus is at least 3. Moreover, M3(n) ≠ ∅ for
every n ≥ 109.

*Proof.* If 17 ≤ n ≤ 108, (H-P) gives an element of P(n). If n ≥ 109, Theorem B gives C ∈ M3(n), and
M3(n) ⊆ P(n). ∎

The only computational input is Lemma (H) (Proposition 7.1): 351 explicit certificates, verified as described in
§10 and reproducible with one command (§11).

No non-existence (INFEASIBLE, UNSAT or UNKNOWN) result is used in this proof, or in the proofs of Theorems A and B.

**Corollary 8.1 (complete answer to Q2).** In addition to (H), use two finite facts, both
`VERIFIED_FINITE_RESULT` (§9.2):

* (E16) E ∩ [1, 16] = {11};
* (U11) the two covers of length 11 both have the modulus set {3, 4, 5, 6, 9}.

Then, for n ≥ 1, P(n) ≠ ∅ if and only if n = 11 or n ≥ 17.

*Proof.* For n ≥ 17 use the Main Theorem. For n = 11, the covers of (U11) have every modulus ≥ 3;
`results/P05/base/P/n0011.json` is one of them. For n ≤ 10 and for 12 ≤ n ≤ 16 there is no cover at all, by (E16). ∎

Labels: computer-assisted, through (H) and the complete enumerations (E16) and (U11) (`VERIFIED_FINITE_RESULT`).

### 8.2 Explicit construction and size

Unwinding the inductions gives the proof's **fixed rule**. Let B_N(a), B_M(n) and B_P(n) be the certificates of (H).
Then:

* N(a) = B_N(a) for 41 ≤ a ≤ 81, and N(a) = {(1, 2)} ∪ 2·N(⌊a/2⌋) for a ≥ 82;
* M(n) = B_M(n) for 109 ≤ n ≤ 326, and
  M(n) = {(3, 3)} ∪ lift_{3,2}(N(⌊(n + 1)/3⌋)) ∪ lift_{3,1}(M(⌈n/3⌉)) for n ≥ 327;
* the cover of length n is B_P(n) for 17 ≤ n ≤ 108, and M(n) for n ≥ 109.

**Proposition 8.2 (size).** Let β_N = 29 and β_M = 58 be the largest numbers of classes in (H-N) and (H-M), and let
c_N(a) = |N(a)| and c_M(n) = |M(n)|. Then:

* (a) c_N(a) ≤ β_N + log_2(a/41) for every a ≥ 41;
* (b) c_M(n) ≤ β_M + log_3((n − 1)/108) · (1 + β_N + log_2(n/41)) for every n ≥ 109.

So the constructed covers have O(log² n) classes.

*Proof.* (a) For a ≤ 81 the bound holds because log_2(a/41) ≥ 0. For a ≥ 82 we have
c_N(a) = 1 + c_N(⌊a/2⌋) ≤ 1 + β_N + log_2(a/82) = β_N + log_2(a/41), by induction.

(b) Let J(n) = 0 for 109 ≤ n ≤ 326 and J(n) = 1 + J(⌈n/3⌉) for n ≥ 327. First, J(n) ≤ log_3((n − 1)/108) by
induction: for n ≤ 326 the right side is ≥ 0, and for n ≥ 327, ⌈n/3⌉ ≤ (n + 2)/3 gives
J(n) ≤ 1 + log_3(((n + 2)/3 − 1)/108) = log_3((n − 1)/108).

Next, c_M(n) ≤ β_M + J(n)(1 + β_N + log_2(n/41)), again by induction. For n ≤ 326, J(n) = 0 and c_M(n) ≤ β_M. For
n ≥ 327, both ⌊(n + 1)/3⌋ and ⌈n/3⌉ lie in [109, n], so part (a) and the induction hypothesis give

  c_M(n) = 1 + c_N(⌊(n + 1)/3⌋) + c_M(⌈n/3⌉) ≤ β_M + (1 + J(⌈n/3⌉))(1 + β_N + log_2(n/41)),

and 1 + J(⌈n/3⌉) = J(n). ∎

**Table 2.** Class counts of the fixed rule, and the bound of Proposition 8.2(b).

| n | 10^3 | 10^4 | 10^5 | 10^6 | 10^7 | 10^9 | 10^18 | 10^100 |
|---|---|---|---|---|---|---|---|---|
| c_M(n) | 61 | 122 | 184 | 255 | 328 | 495 | 1599 | 37722 |
| bound of 8.2(b) | 128.1 | 214.3 | 314.5 | 428.6 | 556.6 | 854.4 | 2883.6 | 73326.4 |

Over 17 ≤ n ≤ 10^5, the largest constructed cover has 193 classes. This maximum is attained exactly at the 162 lengths
75655 ≤ n ≤ 75816. The direct P certificates have at most 42 classes. For n = 10^100 the recursion writes the cover
down with 37,722 classes, but the cover cannot be checked by stepping through [n]; for such n its correctness rests on
the proof.

*A second valid rule.* The repository's `src/p05/construct.py` implements a different, **base-first** rule: it uses
any verified certificate on disk (N3 up to 100, M3 98–107 and 109–340) before it recurses. Its covers are other valid
instances of Propositions 5.2 and 6.2, with different class counts: 281 classes at n = 10^6, and at most 224 over
17 ≤ n ≤ 10^5 (at n = 75655). Class counts quoted without qualification refer to the fixed rule.

---

## 9. Secondary results (not used by the Main Theorem): the divisible-by-3 theorem and the candidate characterisation

### 9.1 Theorem C

Let **(H-M′)** be the statement that the ten files `results/P05/base/M3/n0098.json` … `n0107.json` satisfy the
conditions of Proposition 7.1 with F = M3 (manifest `7b1a9a6a…3066937`; `VERIFIED_FINITE_RESULT`). They were accepted
by the C, Python and Rust verifiers, the latter with the family check, and by literal checks in audit A4 and in this
draft.

**Theorem C (secondary; not used by the Main Theorem; finite input (H-N), (H-M) and (H-M′), 269 files, manifest
`a4a2362c…f9b664`).** M3(n) ≠ ∅ for 98 ≤ n ≤ 107 and for every n ≥ 109. That is, for these n there is an IRDCS of
length n in which every modulus is divisible by 3.

*Proof.* For 98 ≤ n ≤ 107 use (H-M′). For n ≥ 109 use Theorem B. ∎

A standalone write-up of Theorem C, with its own proofs, per-file hashes and the non-existence side, is
`research/P05_M3_THEOREM.md` (audit A4, no error found). Some IRDCS with every modulus divisible by 3 were known before
Theorem C: n = 129 [MPS07, MPS09] and n = 99 [Ema11]. What appears to be new is the statement for every n in the stated
range (§3.5).

*Example (n = 98).* The certificate M3/98 has 20 classes, with moduli 3, 6, 12, 18, 24, 27, 30, 33, 36, 39, 42, 45,
48, 51, 54, 63, 66, 69, 72, 75. By Lemma 4.6 it splits into lanes of lengths 33, 33 and 32:

* lane 1 (length 33) carries a cover with modulus set {2, 8, 10, 12, 16, 18, 22, 24};
* lane 2 (length 33) carries a cover with modulus set {4, 6, 9, 11, 13, 14, 15, 17, 21, 23, 25};
* lane 3 (length 32) carries {(1, 1)}, which lifts to the class (3, 3).

So it consists of two covers of length 33 with disjoint modulus sets, plus the class (3, 3). This is the three-lane
construction of [MPS07, MPS09], with lanes of lengths 33, 33 and 32 instead of three equal lengths. [Ema11, §2.4.0.1]
reports that 33 is the smallest length of two equal-length covers with disjoint modulus sets, which gives n = 99.

### 9.2 Non-existence statements

None of these statements is used in the Main Theorem or in Theorems A–C. They are used only in Corollary 8.1 ((E16)
and (U11)), in Corollary 9.4, and in Remarks 5.3(b) and 6.3(b).

**Table 1.** Number of covers of length n (sets of classes with ≥ 2 hits each). Two independent complete
enumerations (a brute force and CP-SAT solution enumeration, `tests/p05/test_verifiers.py`; the table is also in
`verifiers/P05_VERIFIERS.md`) give this table for 3 ≤ n ≤ 24. The zeros were reproduced by reviewer R2's C enumerator
and by a CaDiCaL model count, and the whole table (1 ≤ n ≤ 24) by this draft's enumerator (`enum_pw.c`, Appendix B).

| n | 1–10 | 11 | 12–16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all covers (moduli ≥ 2) | 0 | 2 | 0 | 4 | 6 | 18 | 14 | 26 | 84 | 88 | 46 |
| P covers (moduli ≥ 3) | 0 | 2 | 0 | 4 | 6 | 18 | 14 | 24 | 80 | 86 | 46 |

The two covers of length 11 are the example of §2 and its reflection x ↦ 12 − x, which is
{(3, 3), (4, 4), (2, 5), (5, 6), (1, 9)}. Both have modulus set {3, 4, 5, 6, 9}. This gives (E16) and (U11), labelled
`VERIFIED_FINITE_RESULT`. For n ≤ 2 no class has two hits, since a + m ≥ 3 > n.

**(F) M3(n) = ∅ for 1 ≤ n ≤ 97 and for n = 108.** Label: `TWO_SOLVER_FINITE_RESULT`. The evidence:

1. OR-Tools CP-SAT 9.15.6755, exact model of `src/p05/base_search.py`: INFEASIBLE for 17 ≤ n ≤ 97 and n = 108 (82
   ledger lines).
2. CaDiCaL 1.5.3 via pysat, with reviewer R2's residue encoding and sequential-counter cardinality constraints: UNSAT
   for 3 ≤ n ≤ 97 and n = 108. This was re-run on 2026-09-24 (646 s), and one ledger line per n was appended.
3. Audit A4's direct pairwise CNF: UNSAT for 3 ≤ n ≤ 97 and n = 108 with CaDiCaL 1.9.5, and for n = 108 also with
   Kissat 4.0.4 (482 s).
4. For 3 ≤ n ≤ 97, a method that uses no SAT solver (A4): Lemma 4.6 together with an exhaustive enumeration of the
   modulus sets of all IRDCS of length ≤ 33 (Remark 9.3).
5. For n ≤ 49, the proof by hand of Proposition 9.2 below, from (E16) and (U11).
6. For this draft: an independently written implementation of the direct pairwise encoding (`fam_sat.py`, Appendix B),
   run with CaDiCaL 1.9.5. It gives UNSAT for every 3 ≤ n ≤ 97 and for n = 108 (972 variables, 55,089 clauses,
   283 s), and SAT for every 98 ≤ n ≤ 107, with each model re-checked literally. This re-implements A4's encoding; it
   adds reproducibility, not a new encoding.

No DRAT/LRAT certificate is part of the repository. An unmerged re-run of audit A4 (scratch directory `a4/run3/`, not
reviewed) reports DRAT proofs checked by drat-trim for every n = 3, …, 97 and n = 108; all 96 check logs end with
`s VERIFIED`. A checked DRAT proof certifies the CNF, not that the CNF encodes M3(n) correctly. The label therefore
stays `TWO_SOLVER_FINITE_RESULT` until this material has been reviewed and archived.

**(F_N) N3(a) = ∅ for 1 ≤ a ≤ 33, a = 35 and a = 40.** For a ≤ 10 this follows from (E16). For 11 ≤ a ≤ 33, 35 and 40
the label is `TWO_SOLVER_FINITE_RESULT`. The evidence:

* CP-SAT (ledger);
* CaDiCaL 1.5.3 with R2's encoding, and reviewer R1's complete C enumeration, both re-run on 2026-09-24 and recorded in
  the ledger;
* for this draft, `fam_sat.py` with CaDiCaL 1.9.5 for 3 ≤ a ≤ 45: UNSAT exactly for 3 ≤ a ≤ 33, a = 35 and a = 40, and
  SAT for 34, 36–39 and 41–45 (models re-checked literally). `enum_pw.c` finds no N3 cover for a ≤ 30.

**Proposition 9.2 ((F) for n ≤ 49 by hand; `PROOF_DRAFT` conditional on (E16) and (U11)).** M3(n) = ∅ for every
1 ≤ n ≤ 49.

*Proof.* For n ≤ 2 there is no cover at all. Let 3 ≤ n ≤ 49 and suppose C ∈ M3(n). By Lemma 4.6 with q = 3, at least
two of K_1, K_2, K_3 are covers, and their lengths lie in E and their modulus sets are disjoint. The lane lengths
ℓ_1 = ⌈n/3⌉, ℓ_2 = ⌊(n + 1)/3⌋ and ℓ_3 = ⌊n/3⌋ lie in {k, k + 1} for k = ℓ_3, and ℓ_3 ≤ ℓ_2 ≤ ⌊50/3⌋ = 16. At least
one of the two genuine lanes is lane 2 or lane 3, so by (E16) its length is 11. Then every lane length lies in
{10, 11, 12}. Since 10, 12 ∉ E, both genuine lanes have length 11. By (U11), both of their modulus sets equal
{3, 4, 5, 6, 9}, which contradicts disjointness. ∎

*Remark 9.3 (the thresholds 98 and 108).* Audit A4 enumerated all IRDCS of length ≤ 33; its counts agree with reviewer
R2's independent enumerator for every length 2..33, with 25,384 IRDCS of length 33. The enumeration shows that two
IRDCS whose lengths differ by at most 1 and whose modulus sets are disjoint exist only for the lengths (33, 33). With
Lemma 4.6, this gives M3(n) = ∅ for 3 ≤ n ≤ 97, and it explains why 98 is the least M3 length: it is the least n with
two lanes of length 33. (This enumeration was not re-run for this draft.) No structural explanation is known for the
exception n = 108, whose lanes have lengths 36, 36 and 36.

### 9.3 The candidate characterisation

**Corollary 9.4 (candidate characterisation).** Assume (H-N), (H-M), (H-M′) and (F). Then, for n ≥ 1, an IRDCS of
length n with every modulus divisible by 3 exists if and only if n ≥ 98 and n ≠ 108.

*Proof.* "If" is Theorem C. "Only if" is (F). ∎

Labels: the "if" half is Theorem C (269 verified certificates, `VERIFIED_FINITE_RESULT`, and the proofs above); the "only if"
half is a `TWO_SOLVER_FINITE_RESULT`. The whole statement is a **candidate characterisation**. Of it, only existence at
particular lengths (99 and 129) was known before (§3.5).

*Remark 9.5 (N3).* The files N3/34 and N3/36–39 are on disk and verified. Together with (F_N) and Theorem A, they
suggest that N3(a) ≠ ∅ exactly for a ∈ {34, 36, 37, 38, 39} and for a ≥ 41. This is conditional and is not used.

*Remark 9.6 (all moduli even, for comparison).* By Lemmas 4.5 and 4.6 with q = 2, an IRDCS of length n ≥ 2 with every
modulus even exists if and only if ⌈n/2⌉ ∈ E or ⌊n/2⌋ ∈ E. For "if", put the class (r′, 2) on the other lane, which
then has length ≥ 10. Since E = {11} ∪ [17, ∞), this happens exactly for n ∈ {21, 22, 23} and n ≥ 33. Audit A4 checked
this with lane masks for n ≤ 66 and with CaDiCaL for n ≤ 44. [Ema11, §2.4.0.3] states the underlying decomposition:
an IRDCS with all moduli even and without the modulus 2 consists of two covers with disjoint modulus sets. For q = 3,
by contrast, two lanes must carry covers with disjoint modulus sets. That is why small n fail, and why the N3/M3
recursion is needed.

*Remark 9.7 (a question of Emanuel and a conjecture of Lyman–Morris–Toomey; uses (H); not used elsewhere).*
[Ema11, §2.4.0.2] asks whether there is an N such that every length n ≥ N has an IRDCS whose alternate notation
contains the consecutive moduli 9, 6, 3. [LMT12] conjecture that N = 25 works (their Conjecture 1), after computing
such IRDCS for 19–23 and 25–490. The fixed-rule construction of §8.2 answers the question with N ≤ 327. This is the
weak form of their conjecture, obtained by the modulus-2/modulus-3 tripling they propose (§3.2a). Let n ≥ 327. Then M(n) contains three
classes:

* the class (3, 3);
* the lift (2, 6) of the class (1, 2) of N3(⌊(n+1)/3⌋), which exists because ⌊(n+1)/3⌋ ≥ 82;
* a class (a, 9) with a ∈ {1, 4, 7}. It is the lift of the modulus-3 class of M3(⌈n/3⌉). This class exists by
  induction on n. If 109 ≤ ⌈n/3⌉ ≤ 326, every M3 base certificate contains a modulus-3 class (all 218 checked). If
  ⌈n/3⌉ ≥ 327, the class (3, 3) is added by the step itself, and then a = 7.

The positions x, x + 1, x + 2 then carry the moduli 9, 6, 3, with x = 1, 7 or 13 for a = 1, 7 or 4. [PA3] §4 gives the
details and checks the constructed covers for every 327 ≤ n ≤ 20000.

---

## 10. Computational-verification methodology

### 10.1 Search

**Exact model.** Base certificates were searched with OR-Tools CP-SAT 9.15.6755 (2 workers, 120 s per length), using
the exact model of `src/p05/base_search.py`:

* one Boolean per admissible class (a, m), that is, with 1 ≤ a ≤ m, m allowed by the family, and a + m ≤ n;
* ExactlyOne over the classes through each point x ∈ [n];
* AtMostOne over the classes of each modulus.

Some runs were given a solution hint. A SAT answer is written as a certificate only after four internal checks: a
literal definition check with the family predicate, a byte-array check, `verifiers/p04_verify.py` run as a subprocess,
and its `verify` function called in-process.

**Lane-split search.** For M3 there is also an incomplete lane-split search (`--method lanesplit`): the single class
(r_s, 3) on one lane mod 3, a small cover on a second lane, and a cover avoiding its moduli on the third, assembled by
Lemma 4.5. It reports only SAT or UNKNOWN. It supplied the 46 M3 certificates for n = 279–282, 284 and 286–326; at
279–282, 284 and 286 the exact model had returned UNKNOWN at 120 s.

**Ledger.** Every run appends a line to `results/P05/ledger.jsonl`. The explored domain is:

* P, n = 11–330: SAT at 11 and 17–330; INFEASIBLE at 12–16;
* N3, a = 11–100: SAT at 34, 36–39 and 41–100; INFEASIBLE at 11–33, 35 and 40;
* M3, exact model, n = 17–286: SAT at 98–107, 109–278, 283 and 285; INFEASIBLE at 17–97 and 108; UNKNOWN at 279–282,
  284 and 286;
* M3, lane split, n = 279–282, 284 and 286–340: SAT.

The ledger has 853 lines: the original 741, plus 112 lines appended on 2026-09-24 that relabel the INFEASIBLE rows
after reproduction (P 5, N3 25, M3 82). There are 622 certificate files on disk: P at 11 and 17–330, N3 at 34, 36–39 and
41–100, and M3 at 98–107 and 109–340. Only the 351 files of (H) are used by the Main Theorem.

How a certificate was found is irrelevant. Only its direct check against the definition matters.

### 10.2 The verifiers

| verifier | algorithm |
|---|---|
| `verifiers/p05_verify.py` (Python, stdlib only) | Default mode is definition-only: for every x ∈ [1, n] and every class it tests (x − a) mod m = 0, which is O(n·r). `--fast` steps through the points of each class in a saturating byte array, which is O(n + r). |
| `verifiers/p05_verify.c` (C99, no dependencies) | Its own strict JSON parser, with integers kept as digit strings and residues of any size reduced exactly mod m. It sorts the moduli to find duplicates, walks each class over two bitsets ("hit once" and "hit twice"), and cross-checks each hit count against ⌊(n − t)/m⌋ + 1. |
| `verifiers/p05_verify_rs` (Rust, no external crates; third author, reviewer R3) | Its own strict JSON parser and SHA-256, and exact integer arithmetic with overflow checks. Coverage is decided by up to three algorithms that must agree: array marking, pairwise CRT (Σ h = n, and no two classes meet in [1, n]) and literal counting. Options: `--family-check`, `--path-check`, `--require-normalized`. |

The C and Python verifiers were written from the definition alone, without reading the solver code. R3 wrote the Rust
verifier without reading the other verifiers, `src/p05` or `tests/p05`. The C and Python verifiers check a *minimum
modulus*, not divisibility by 3. The family predicates, which Lemmas 5.1 and 6.1 need, are therefore checked by the
Rust verifier (`--family-check`) and by the literal checkers.

`tests/p05/test_verifiers.py` exercises the C and Python verifiers with:

* a hand-checked cover of length 17;
* a pinned corpus of positive, negative and malformed files;
* mutations and random inputs, compared against a set-based reference;
* 30,000 byte-level JSON fuzz mutants;
* sanitizer builds;
* a bug-injection study, in which all 18 deliberately broken verifier copies were caught (`verifiers/P05_VERIFIERS.md`).

### 10.3 Checks of (H)

* **Proof writer (2026-09-23).** An own literal check with header and family predicates, plus the C verifier and the
  Python verifier in definition mode: 351/351. The same three paths accept all 622 files on disk.
* **Mass verification** (`results/P05/verification/`). The C verifier, the Python verifier (definition mode and
  `--fast`), and a family-predicate and metadata check accept all 622 files. The file hashes equal the ledger's
  `cert_sha256` values (622/622).
* **Reviewer R3 (Rust).** All 351 files of (H) and all 622 files on disk pass, with `--path-check --family-check
  --require-normalized`. R3 also made 2,808 mutants of the (H) files, and the verifier's verdict agreed with a
  brute-force oracle on every one of them.
* **Audit A3 (clean clone, §10.4).** The C, Python and Rust verifiers and A3's own fresh checker accept 351/351, and
  the manifest matches.
* **Audit A4.** The 269 files of Theorem C are accepted by two algorithms of A4's own (literal and arithmetic) and by
  the Rust verifier with `--methods-required 3`.
* **Audit A5.** A literal check with family predicates accepts all 351 files and all 622 files on disk.
* **Manifest.** Audits A2, A4 and A5 each recomputed the manifest and found the same value.
* **This draft (2026-09-24/25 UTC).** It recomputed the manifests; ran a literal check with headers, normalisation and
  family predicates on the 351 files and on M3/98–107; and ran the C and Python verifiers (351/351) and the Rust
  verifier (41 + 218 + 92 and 10 ACCEPT, `--methods-required 3`).

### 10.4 Clean-clone regeneration of all 351 certificates (audit A3)

**Setup.** A3 worked in a fresh `git clone` at commit `5adbcfc`. The P05 sources, verifiers and results there are
byte-identical to those later audited. A3 regenerated every (H) length with `python3 -m src.p05.base_search`, using 2
workers, seed 0, no hint files and an empty output directory.

**Result.** All 351 lengths succeeded:

* P, 92 lengths, all by the exact model (8.1 s of solver time);
* N3, 41 lengths, all by the exact model (13.3 s);
* M3, 218 lengths: 172 by the exact model and 46 by the lane-split search (3,609 s for the successful runs).

The exact model returned UNKNOWN at 120 s for n = 279–282, 284 and 286. Those lengths, and 287–326, were then
obtained with the lane-split method. A second lane-split run with seed 1 found 46 different valid certificates.

**Verification.** Every regenerated certificate was accepted by four checkers (C, Python, Rust and A3's fresh
checker), and the orchestrator re-checked the set with a literal checker. The regenerated set alone lets
`src/p05/construct.py` reach every n ∈ [17, 5000].

**Re-checked for this draft.** 156 of the regenerated certificates differ from the committed files (P 9, N3 33,
M3 114). All pass a literal check. The regenerated manifest is
`0667eee2ad99527676021eade30333082cc324ddf08062583396c2ad5df0052b`
(`results/P05/reproduction/regenerated_H.jsonl`).

This regeneration used the repository's own search code. It shows that the documented pipeline reproduces valid
certificates; it is not an independent search method.

### 10.5 Checks of the construction

These checks cover finitely many n. They support the implementation of the proof; they do not replace the proof.

* **Base-first rule** (`src/p05/construct.py`; `results/P05/verification/`). For every n ∈ [17, 10^5], the C verifier
  accepts all 99,984 covers in stream mode. The Python verifier accepts them in definition mode for n ≤ 5000 and in
  `--fast` mode for all n ≤ 10^5. Single covers are accepted at n = 10^6, 10^7 and 5·10^7, and at 10^8. Reviewer R3's
  Rust verifier accepts the output for every n ∈ [17, 30,000] and at 181 further values up to 10^8 + 1. For this draft
  the sweep up to 10^5 was re-run: the stream has the same SHA-256 (`c4fc6e64…`), and all 99,984 covers are accepted.
  The covers at 10^7, 5·10^7 and 10^8 (363, 428 and 464 classes) were also accepted again.
* **Fixed rule** (§8.2), five times:
  * the proof writer's `proof_construct.py` for every n ∈ [17, 60,000] (literal check up to 4000);
  * `tests/p05/cleanroom_construct.py` for every n ∈ [17, 30,000], with the C verifier, and with the Rust verifier in
    R3's run;
  * audit A4 for [98, 107] ∪ [109, 30,000] and nine spot values up to 10^7 + 1;
  * audit A5 for every n ≤ 1000 literally, and for 238 random and boundary n ≤ 10^6. A5 also showed that for every
    n ∈ [17, 10^7], and for 2000 random n up to 10^100, the case split requests exactly the files of (H), and never
    a length below 41 (N3) or 109 (M3);
  * this draft's own implementation (`fixed_rule.py`): every n ∈ [17, 60,000] and every N3 length a ∈ [41, 60,000],
    with an exact numpy count, and n = 10^6, 3^13, 10^7 and 10^8 with the C verifier (255, 264, 328 and 414 classes).

  The class counts of Table 2 were recomputed by `sizes_check.py`.
* **Why full sweeps.** Audit A5 (finding H5) showed that six plausible slips in the lane arithmetic of one M3 step
  still give valid covers at 25–91 % of the lengths in [330, 3000], but each slip fails somewhere in that range. This
  is why the construction was checked over full ranges, not only at spot values.

### 10.6 The lemmas and the audits

**The five audits.** All were run by agents; none is a human expert review. None found a mathematical error.

| audit | scope | verdict |
|---|---|---|
| A1 (`research/P05_AUDIT_LEMMAS.md`) | independent proofs of §2–§4 of the proof draft, written before reading its proofs | `MINOR_ISSUES` (report: `SOUND_WITH_MINOR_ISSUES`); 4 minor, 7 info |
| A2 (`research/P05_AUDIT_THRESHOLDS.md`) | induction thresholds and the 3-adic separation | `MINOR_ISSUES`; 2 minor, 4 info |
| A3 (`results/P05/reproduction/`) | clean-clone regeneration of (H) | `NO_ERROR_FOUND` |
| A4 (`research/P05_M3_THEOREM.md`) | standalone rewrite of Theorem C, including the converse Lemma 4.6 and the non-existence side | `NO_ERROR_FOUND`; 1 minor, 2 info |
| A5 (`research/P05_AUDIT_HIDDEN_ASSUMPTIONS.md`) | hidden assumptions and falsification | `MINOR_ISSUES`; 1 minor, 5 info |

**Machine checks of the lemmas** (supporting evidence only):

* A1 checked the lane lemma exhaustively: 9,740,505 tuples with q ≤ 12 and n ≤ 300, compared as sets by two
  implementations, and 44,603,511 tuples up to n ≤ 500 in C. It proved the lane lemma with z3 for q = 2, q = 3 and
  symbolic q, and checked Propositions 5.2 and 6.2 (4.1 and 4.2 of the proof draft) for every lane assignment.
* A2 reduced every threshold inequality, per residue class, to a polynomial in j ≥ 0 with non-negative coefficients.
  It also found the base ranges sufficient but not minimal (Remarks 5.3, 6.3).
* A5 checked the alternative readings of the definition and the degenerate cases.

**Findings.** The audits' minor findings concern sentence-level imprecision, such as missing domain hypotheses, the
role of normalisation, and sharpness remarks. They were applied to the proof draft on 2026-09-24. This paper
incorporates them.

**Later passes (2026-09-26).** Two further agent passes targeted the headline dependency chain only, again without
finding a mathematical error:

* a red-team that re-derived the chain from scratch (`research/P05_FINAL_AUTONOMOUS_REDTEAM_2026-09-26.md`);
* an independent reconstruction (`research/P05_INDEPENDENT_RECONSTRUCTION_2026-09-26.md`) with a new program,
  `tests/p05/reconstruct_independent.py`, that imports no repository code. It re-checks (H) literally, proves every
  step inequality and the modulus separation for all n with Z3 (and checks that the off-by-one variants are refuted),
  confirms that H351 alone reaches every n ≤ 10^6 with the fixed rule, shows that deleting any endpoint of any base
  range leaves some n uncovered, checks constructed covers up to n = 10^15 with a CRT-based exactness test, and
  rejects 159 corrupted covers. It is step 10 of the publication gate (§11.2). This pass also found and fixed one
  verification-infrastructure defect: a reviewer-facing script that did not fail on a bad certificate (it now does,
  and it runs in CI). No mathematical statement changed.

### 10.7 What is and is not computer-dependent

| statement | depends on computation? |
|---|---|
| Lemmas 4.1–4.6, 5.1, 6.1; Propositions 5.2, 6.2 and 8.2 | No: proved by hand. Machine checks are supporting evidence only. |
| Theorems A and B, Main Theorem | Only through (H): 351 finite checks. |
| Corollary 8.1 | Through (H), and through (E16) and (U11), which are complete enumerations (`VERIFIED_FINITE_RESULT`). |
| Theorem C | Through (H-N), (H-M) and (H-M′): 269 finite checks. |
| Proposition 9.2 | Through (E16) and (U11). |
| (F), (F_N), and the "only if" half of Corollary 9.4 | Entirely: solvers and enumerations (`TWO_SOLVER_FINITE_RESULT`). |
| Remarks 5.3(b) and 6.3(b) (the lower ends are forced) | Through (F) and (F_N). Not used in any proof. |
| Class counts (Table 2) | Computed; illustration only. |

No INFEASIBLE, UNSAT or UNKNOWN solver outcome is used in the Main Theorem or in Theorems A–C.

### 10.8 Independence caveats

* **Same LLM.** Every program (the search, all three verifiers, the audit checkers and this draft's scripts) and every
  document was written by instances of the same LLM. The independence lies in the code, the language, the algorithms
  and what each author was allowed to read, not in the underlying model. A misreading of the definition shared by all
  instances would propagate. Mitigations:
  * the definition is short;
  * the verifier tests use a hand-checked example;
  * the counts of Table 1 agree with the values of [OEIS] seen in snippets;
  * (H) can be checked by hand.
* **External solvers, LLM-written encodings.** CP-SAT, CaDiCaL, Kissat and the compilers are third-party tools, but all
  encodings were written by instances of the same LLM. For (F), two encodings (R2's residue encoding with sequential
  counters, and A4's direct pairwise encoding) and two solver families agree, and for n ≤ 97 a method without SAT
  solvers agrees as well.
* **Regeneration.** A3's regeneration reuses the repository's search code (§10.4).
* **Family predicates.** The C and Python verifiers do not check them (§10.2).
* **Review coverage.** Audits A1, A2 and A5 audited the proof text with SHA-256
  `64cd04aa0ad294ac4f78690f4307f781a4d2d63446ff4a7b4f8c8d40e085d344`, and A4 wrote its own version. The revision of
  2026-09-24 (SHA-256 `649f0abc…d5503` when this was written) applied sentence-level fixes that no audit has re-read.
  This paper is a new text by another instance of the same LLM, and it has not been audited.

---

## 11. Reproducibility statement

### 11.1 Repository and environment

* **Repository.** `JaredVogler2/Agentic_maths`, branch `main`. The frozen expert-review snapshot (commit SHA, GitHub
  Actions run ID and tag) is recorded in §7 of `research/P05_EXPERT_REVIEW_PACKET.md`. Certificates:
  `results/P05/base/{P,N3,M3}/`. Code: `src/p05/`. Verifiers: `verifiers/`. Tests and audits: `tests/p05/`. Full proof
  draft: `research/P05_PROOF.md`. Standalone Theorem C: `research/P05_M3_THEOREM.md`.
* **Publication gate.** `bash scripts/p05/verify_publication.sh` runs every check the Main Theorem needs, plus the
  supporting audits, and exits non-zero on any failure (§11.2). `.github/workflows/p05-publication.yml` runs it on a
  clean `ubuntu-24.04` GitHub runner with pinned tools: Python 3.11.16; `numpy==2.1.3`, `sympy==1.13.3`,
  `mpmath==1.3.0`, `z3-solver==4.13.3.0` (`scripts/p05/requirements-publication.txt`; the script refuses to run with
  other versions); Rust 1.85.1 (`--locked --offline`, no crate dependencies); the runner's C compiler with
  `-Wall -Wextra -Werror`. SymPy and Z3 are required, not optional: the symbolic audits fail rather than skip if they
  are missing. OR-Tools is not needed; the only CP-SAT computation (a minimum-base-count optimisation) is not a theorem
  dependency and is switched off with `--no-disk-min`.
* **Drafting environment (2026-09-24/25).** The numbers in Appendix A were produced with Python 3.11.15, numpy 2.4.6,
  OR-Tools 9.15.6755, python-sat 1.9.dev15 (CaDiCaL 1.5.3 and 1.9.5, Kissat 4.0.4), gcc 13.3.0 (Ubuntu
  13.3.0-6ubuntu2~24.04.1) and rustc/cargo 1.94.1 on Linux 6.18.44 with 4 shared Intel Xeon CPUs, on branch
  `claude/optimistic-euler-em45dv` (HEAD `aba814b2a4d53728496823269b8d63d3e8489fa4` plus the P05 revision of
  2026-09-24, since merged into `main`). All times are approximate.

### 11.2 Commands

Run these from the repository root. The expected results are in the comments; they are the results obtained for this
draft.

**One command for everything the Main Theorem depends on** (about 10 minutes on a GitHub runner):

```sh
python3 -m pip install -r scripts/p05/requirements-publication.txt
rustup toolchain install 1.85.1 --profile minimal
bash scripts/p05/verify_publication.sh          # last line: P05_PUBLICATION_VERIFY_PASS; exit status 0
```

It (1) builds the C verifier and builds and tests the Rust verifier; (2) checks the exact 351-file set against
`results/P05/verification/H351_manifest.sha256` with a standard-library definition-level checker
(`scripts/p05/check_h351.py`, following `research/P05_FINITE_LEMMA_SPEC.md`), including adversarial manifest and
certificate mutations, and it refuses any manifest other than the frozen one; (3) re-checks every H351 file with the
Python, C and Rust verifiers, builds constructed covers **from a directory holding only the 351 H351 files** and checks
every 17 ≤ n ≤ 100000 and n = 10^6 and 10^7, and requires six corrupted covers to be rejected by all three verifiers.
(The C and Python verifiers check the IRDCS definition with a minimum modulus only; the N3/M3 family predicates are
checked by the Rust verifier with `--family-check`, by `check_h351.py`, by step 10 and by the Lean kernel.) (4) cross-checks the 622-file exploratory corpus (not a dependency); (5)–(7) runs the full lemma, threshold
and hidden-assumption audits, including the Z3 and SymPy proofs; (8) runs an H351-only clean-room construction; (9) runs
the minimal reviewer check below; and (10) runs an independent reconstruction from the definitions
(`tests/p05/reconstruct_independent.py`: H351, the lane lemma, Z3 proofs of every step inequality for all n,
reachability of every n ≤ 10^6 from H351 alone, sensitivity of every base-range endpoint, covers up to n = 10^15, and
negative controls). Evidence JSON files are uploaded as a CI artifact.

**Reviewer-sized checks** (standard library only; seconds):

```sh
python3 scripts/p05/check_h351.py                                # {"status": "H351_EXACT_PASS", "files": 351, ...}
python3 results/P05/verification/minimal_independent_check.py    # ends with "bad 0 closure ok"; exit status 0
```

**Individual commands used for this draft:**

```sh
# (H) manifest -> f0768e6c739066810df7dfeeb2f1e5414a2fc51288d3840a66ba86ebccee6f8b
python3 - <<'EOF'
import hashlib
H = [("N3", a) for a in range(41, 82)] + [("M3", n) for n in range(109, 327)] + [("P", n) for n in range(17, 109)]
h = hashlib.sha256()
for f, n in H:
    p = f"results/P05/base/{f}/n{n:04d}.json"
    h.update(f"{f}/n{n:04d}.json:{hashlib.sha256(open(p, 'rb').read()).hexdigest()}\n".encode())
print(h.hexdigest())
EOF
sha256sum -c --quiet results/P05/verification/base_manifest.sha256        # all 622 base files; silent on success

# (H) with the C and Python verifiers: 351/351 ACCEPT each (about 11 s)
gcc -O2 -Wall -Wextra -o /tmp/p05_verify verifiers/p05_verify.c
for a in $(seq 41 81); do f=results/P05/base/N3/n$(printf %04d $a).json
  /tmp/p05_verify --min-hits 2 --min-modulus 2 $f && python3 verifiers/p05_verify.py --min-hits 2 --min-modulus 2 $f; done
for n in $(seq 109 326) $(seq 17 108); do [ $n -ge 109 ] && F=M3 || F=P; f=results/P05/base/$F/n$(printf %04d $n).json
  /tmp/p05_verify --min-hits 2 --min-modulus 3 $f && python3 verifiers/p05_verify.py --min-hits 2 --min-modulus 3 $f; done

# (H) and M3/98-107 with the Rust verifier: 41, 218, 92 and 10 ACCEPT
(cd verifiers/p05_verify_rs && CARGO_TARGET_DIR=/tmp/p05rs cargo build --release --offline)
V=/tmp/p05rs/release/p05_verify_rs; O="--quiet --path-check --family-check --require-normalized --methods-required 3"
$V --min-modulus 2 $O results/P05/base/N3/n00{41..81}.json
$V --min-modulus 3 $O results/P05/base/M3/n0{109..326}.json
$V --min-modulus 3 $O results/P05/base/P/n00{17..99}.json results/P05/base/P/n0{100..108}.json
$V --min-modulus 3 $O results/P05/base/M3/n00{98..99}.json results/P05/base/M3/n0{100..107}.json

# fixed rule, clean-room implementation in the repository: "ALL_OK": true (about 4 s)
python3 tests/p05/cleanroom_construct.py --hi 2000 --nrandom 10 --out /tmp/p05_cleanroom

# base-first rule, every n <= 10^5: 99,984 ACCEPT; stream SHA-256 c4fc6e64...e46b; index check: no problems
python3 -m src.p05.construct --range 17 100000 > /tmp/p05_sweep.jsonl
/tmp/p05_verify --stream --quiet --min-modulus 3 --min-hits 2 /tmp/p05_sweep.jsonl
python3 results/P05/verification/index_check.py /tmp/p05_sweep.jsonl 17 100000
# (the complete mass verification: bash results/P05/verification/run_all.sh /tmp/p05_mass, about 220 s)

# test suites
python3 tests/p05/test_verifiers.py --quick      # Ran 23 tests, OK
python3 tests/p05/test_construct.py              # Ran 16 tests, OK (needs OR-Tools: drafting environment only)
python3 tests/p05/audit_lemmas.py --quick        # Ran 20 tests, OK
python3 tests/p05/audit_thresholds.py --quick    # 158 checks, 0 failed
python3 tests/p05/audit_hidden.py --quick        # 36 checks, 0 failed

# this draft's scripts (Appendix B), copied to a scratch directory $S
python3 $S/sizes_check.py                        # beta_N 29, beta_M 58, Table 2, max 193 on 75655..75816
python3 $S/fixed_rule.py sweep 17 60000          # "sweep ok 17 60000" (about 20 s)
python3 $S/fixed_rule.py $S 1000000 1594323 10000000 && /tmp/p05_verify --min-modulus 3 $S/fixed_1000000.json
gcc -O2 -Wall -o $S/enum_pw $S/enum_pw.c && $S/enum_pw 1 24 2 0 && $S/enum_pw 1 24 3 0   # Table 1
python3 $S/fam_sat.py N3 cadical195 $(seq 3 45)  # (F_N): SAT exactly at 34, 36-39, 41-45
python3 $S/fam_sat.py M3 cadical195 $(seq 3 108) # (F): UNSAT 3..97 and 108, SAT 98..107 (about 7 min)
```

**Other procedures.**

* Regenerating (H) from scratch (A3; about 1.2 h of wall time with 2 workers): see `results/P05/reproduction/README.md`.
  Use a scratch `--base-dir` and `--ledger`.
* The non-existence re-runs of 2026-09-24 with R1's and R2's scripts: `results/P05/2026-09-24_candidate/README.md` §4.
  The scripts are reproduced verbatim in its appendix.

### 11.3 Hashes

These are the SHA-256 values at the time of writing. The certificates are pinned by the manifests of §7.

| file | SHA-256 |
|---|---|
| `verifiers/p05_verify.c` | `0ea30a3a7de572ba9ca481fe86429b5dfe7fd9bed653f1b0c6df8d881a0db5fa` |
| `verifiers/p05_verify.py` | `73c22ab2a56b47bf9fb6ac25c205179649d359abe388cf071401c0b82b24b2fc` |
| `verifiers/p05_verify_rs/src/main.rs` | `8dd1da5cf35eee1159cce57f3e6d2a61d247e44650a6175fde4858490597f3a1` |
| `verifiers/p05_verify_rs/Cargo.toml` | `ca23d9a5e2b03a293eb1b397e1f5bb37da91c42d9895bdbfe3737599b21ca388` |
| `src/p05/base_search.py` | `627c9fd48b81f87564b5d2e33aa4f5df55bd712214c5ae23c5e8d1a8d8e7c802` |
| `src/p05/families.py` | `4e9e474c467f3c10395f623ef9df0732e4439aba3d1ccd60ba1c0fe28a31988f` |
| `src/p05/construct.py` | `c386dbfd56c98922adb641cee1f2529c26f8e58e621c0e1886655ac500cb393c` |
| `results/P05/verification/base_manifest.sha256` (all 622 base files) | `5ec3d957886c575122f355566b72b69a564194905e088e9d0e759ff98b3b7b07` |
| `results/P05/reproduction/regenerated_H.jsonl` | `804388221b70515ab897d939ece53e53e1c22c76f32f90dd0e7f294a95cd35b8` |
| `results/P05/ledger.jsonl` (853 lines) | `0972216403b03886cdb84e4df239e3669ed8dbc02b353ee09e5c637a9678de93` |
| `research/P05_PROOF.md` (revision of 2026-09-24) | `649f0abc307f9cbc33941203b0c312e66b3c81dc91d7f9851025f42d305d5503` |
| `research/P05_M3_THEOREM.md` (revision of 2026-09-24) | `b5d5604f7c9c203980895f82e834b452b064eff05ea0c7306dd700464cc33f6b` |
| `tests/p05/test_verifiers.py` | `773d03d88ca1f262fb4fa96bb4190be1db4180be197f5891a4bdbe8ec2ffba92` |
| `tests/p05/test_construct.py` | `f09a6b959f5ed442a39e0549ac1d5a2dd1e97c520a8f6118f4a1cfa376f6b922` |
| `tests/p05/cleanroom_construct.py` | `5a0dc21f41cd621202882cf11f60a6d036dec7be8f5e25ed284b2517a232d9d6` |
| output of `construct --range 17 100000` | `c4fc6e6430b93bc02b915832837de096f84415f5e134f9264801569c9d04e46b` |
| output of `construct --n 1000000` (base-first, 281 classes) | `52144554e63c7b337dd9ea92aaeaa4965138bb232a0ae4288729b85570220e30` |
| [Q3] `README.md` | `d3f33abce9854cc3ad554563b8f991eaece746b646da89ee8f9f02eccfa53a26` |
| [Q3] `PROVENANCE.md` | `4bb90f8754b8edc36d5c762ebbfb9080cd19084a1b377c3f41775ed1421b11b3` |
| [Q3] `build_note.py` | `cefd483b9d86ca9b68942ed37abe6892e331ffb2b12e59dd7105087038f5d880` |
| this draft's `sizes_check.py` | `8e1908a911a230144de081d2b68d3c8d717e026d71bb798734b2b9778b70c01b` |
| this draft's `fixed_rule.py` | `90838d1aa1c5064f5857118d8cc7c54186eef2a051af29730de0d69bcca7f843` |
| this draft's `enum_pw.c` | `baacfb765817fe8703b39d023a5dd1b52c437b1b141fcd73e53bf668dc3134a7` |
| this draft's `fam_sat.py` | `4290047928049e11bd61afe3d0edc30ac6101fd6bad088bd5ec2cef01c5301f4` |

The three [Q3] files were fetched from `raw.githubusercontent.com` on 2026-09-25. Their hashes match those recorded on
2026-09-24 in `results/P05/2026-09-24_candidate/README.md` §9.

---

## 12. Limitations

1. **No external expert review.** The argument has been read only by AI agents (five audits, a red-team, an
   independent reconstruction and this draft), all of them instances of the same LLM family. A human referee should
   read §4–§8. They are short and elementary.
2. **Bibliographic search ([PA3] 2026-09-25; [PA4] 2026-09-26).** [PA3] read:
   * [MPS09] (authors' preprint) and [MPS07] in full;
   * the relevant chapters of [Ema11];
   * the current [MO] page.

   It also ran citation searches (Semantic Scholar, OpenCitations, OpenAlex) and an arXiv search. [PA4] repeated the
   search by substance, added [WCNT06], zbMATH Open and the equivalent AP-partition formulation, and re-read the
   MathOverflow revision history. Neither found a statement of the Main Theorem; [PA3] confirmed the partial prior art
   for Theorem C (§3.5). Gaps that remain (a human gate):
   * MathSciNet was not accessed;
   * the published journal version of [MPS09] was not read; only the accepted manuscript, the preprint and [MPS07]
     were. It evidently differs slightly from the manuscript, but its co-author posed Q2 as open in 2025, and it is in
     Elsevier's open archive for a human reader;
   * the unrefereed [LMT12] was missed by [PA3] and [PA4] and found only by the pre-freeze red-team through Google
     Scholar. Other grey literature may be missing as well.
3. **Non-existence results are not certified, and not needed.** (F) and (F_N) rest on solvers and enumerations, with no
   reviewed proof certificate in the repository. They are not used by the Main Theorem or by Theorems A–C. They matter
   only for the characterisation (Corollary 9.4) and for the remarks on why the base ranges start where they do.
   (Corollary 8.1 uses only the complete enumerations for n ≤ 16.)
4. **Formalisation and its trust boundary.** `lean/P05/` (added 2026-09-26; `research/P05_LEAN_FORMALISATION_2026-09-26.md`)
   proves `P05.main : ∀ n, 17 ≤ n → HasP n` in Lean 4 v4.24.0 (core library only). It formalises the lane lemma, both
   steps, both inductions and the assembly, and it checks the 351 certificates of (H) in the Lean kernel
   (`decide +kernel`) with a checker whose soundness is proved in Lean. It uses only the axioms `propext`,
   `Classical.choice` and `Quot.sound`, and CI builds it (`.github/workflows/p05-lean.yml`). Two limits remain:
   * the Lean definitions (`IsCover`, `HasP`; about 15 lines) were written by the same model family, and a human must
     confirm that they state the intended notion;
   * the Python, C and Rust checkers of (H) are AI-authored too; they are computational cross-checks, not independent
     human verification.
5. **The reading of the question.** The theorem is about the reading of §2. If Q2 intended something else, for
   example exactness in ℤ, the theorem does not apply. The two readings that are not automatic are refuted as MPS's
   definition by MPS's own existence claims.
6. **Bases and certificates.** The base ranges are sufficient, not minimal, and the certificates are not canonical.
   For n beyond the checked ranges, for example n = 10^100, the correctness of a constructed cover rests on the proof
   alone.
7. **Scope.** Nothing here addresses divisibility by 4 or by any other k ≠ 3, MPS question (1) (large least modulus),
   or MathOverflow Q1 (at least three hits).

---

## References

Access status is given for each source. Only sources recorded in the repository's prior-art files and dossier are
cited.

* **[MPS09]** G. Myerson, J. Poon, J. Simpson, *Incongruent restricted disjoint covering systems*, Discrete Mathematics
  309 (2009) 4428–4434. DOI 10.1016/j.disc.2009.02.002;
  https://www.sciencedirect.com/science/article/pii/S0012365X09000399. Authors' preprint (TeX output 2007-05-22,
  11 pp.): https://core.ac.uk/download/195642612.pdf. *Access:*
  * read by [PA1] on 2026-09-23;
  * the preprint was read in full by [PA3] on 2026-09-25 (SHA-256 `d79a8c02…aee8d7`);
  * the journal version was not read. [Ema11] cites it for the same Open Problem (3);
  * the accepted manuscript in Curtin's repository
    (https://curate.curtin.edu.au/articles/Incongruent_restricted_disjoint_covering_systems/31494919) was read in full
    by [PA4] on 2026-09-26. MR2519179, Zbl 1209.11032.
* **[LMT12]** L. Lyman, T. Morris, B. Toomey, *Incongruent Restricted Disjoint Covering Systems*, report of the Cornell
  SMI REU (advisor M. Kozek), 17 September 2012, 23 pp.,
  https://www.laura-lyman.com/uploads/3/9/7/4/39745896/correctirdcspaper.pdf. *Access:* read in full on 2026-09-27
  (PDF SHA-256 `91d13196e6fb8ed5c25f861900f44b21cce468be20bf113482a1c51f010f5682`); unrefereed.
* **[WCNT06]** G. Myerson, J. Simpson, problem 006:13, Western Number Theory Problems, December 2006,
  https://westcoastnumbertheory.org/wp-content/uploads/2017/09/wcnt-problems-2006.pdf. *Access:* read by [PA4] on
  2026-09-26.
* **[MPS07]** G. Myerson, J. Poon, J. Simpson, *Computing incongruent restricted disjoint covering systems*,
  Proceedings of the International Workshop on Combinatorial Algorithms (IWOCA 2007), pp. 137–142. Proceedings PDF:
  https://www.mimuw.edu.pl/~rytter/MYPAPERS/IWOCA2007.pdf. *Access:* read in full by [PA3] on 2026-09-25.
* **[Ema11]** P. R. Emanuel, *Covering systems*, PhD thesis, Macquarie University, 2011 (repository copy 2022).
  DOI 10.25949/19441907; https://figshare.mq.edu.au/articles/thesis/Covering_systems/19441907. *Access:* the
  figshare PDF (`02whole.pdf`, 229 pp.). [PA3] read its contents, §2, Chapters 4–5 and Appendix A.2 on 2026-09-25,
  with full-text searches of the rest.
* **[Ema12]** P. R. Emanuel, *Odd incongruent restricted disjoint covering systems*, Integers 12A (2012), A8; also
  Integers 12(6) (2012) 1239–1245. DOI 10.1515/integers-2012-0038;
  https://math.colgate.edu/~integers/a8self/a8self.pdf;
  https://www.degruyterbrill.com/document/doi/10.1515/integers-2012-0038/html. *Access:* full text read by [PA1];
  snippets [PA2].
* **[OEIS]** The On-Line Encyclopedia of Integer Sequences, A123298 (numbers of IRDCS of length n),
  https://oeis.org/A123298. *Access:* described by [PA1]; values from search snippets ([A4] §8.1).
* **[MO]** G. Myerson, answer to "Open problems which might benefit from computational experiments", MathOverflow
  question 462981, https://mathoverflow.net/questions/462981/open-problems-which-might-benefit-from-computational-experiments.
  *Access:*
  * observed on 2026-09-23 (answer edited 2026-08-17), according to `research/P04_SOURCE_DOSSIER.md`;
  * re-read by [PA3] on 2026-09-25. The answer (id 499017) was still last edited 2026-08-17, and Q1 and Q2 had no
    answer;
  * revision history read by [PA4] on 2026-09-26 (https://mathoverflow.net/posts/499017/revisions): posted 2025-08-11
    (community wiki), revisions of 2026-08-09, 2026-08-16 and 2026-08-17; the Q2 text is unchanged throughout.
* **[Q3]** GitHub repository `Aperturesurvivor/irdcs-divisible-by-4`, *An IRDCS whose moduli are all divisible by 4*,
  https://github.com/Aperturesurvivor/irdcs-divisible-by-4. Its README says the construction was generated with OpenAI
  Codex. *Access:* README, `PROVENANCE.md` and `build_note.py` read on 2026-09-24 and again on 2026-09-25 (hashes in
  §11.3); the certificate was re-verified (Appendix A).

Repository documents:

* [PA1] `research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md`;
* [PA2] `research/P05_PRIOR_ART_WEBSEARCH_2026-09-24.md`;
* [PA3] `research/PRIOR_ART_AUDIT_2026-09-25.md` (primary sources read in full, 2026-09-25);
* [PA4] `research/P05_PRIOR_ART_SEARCH_2026-09-26.md` (fresh search by substance, 2026-09-26) and the claim-by-claim
  matrix `research/P05_NOVELTY_MATRIX_EXPERT_2026-09-26.md`;
* the dossier, `research/P04_SOURCE_DOSSIER.md`;
* the audits: [A1] `research/P05_AUDIT_LEMMAS.md`, [A2] `research/P05_AUDIT_THRESHOLDS.md`,
  [A3] `results/P05/reproduction/README.md`, [A4] `research/P05_M3_THEOREM.md`,
  [A5] `research/P05_AUDIT_HIDDEN_ASSUMPTIONS.md`;
* the proof draft `research/P05_PROOF.md` (§13 is the audit trail);
* the package `results/P05/2026-09-24_candidate/`;
* the verifier documentation `verifiers/P05_VERIFIERS.md` and `verifiers/p05_verify_rs/README.md`;
* the mass verification `results/P05/verification/README.md`.

---

## Appendix A. Checks re-run for this draft (2026-09-24 23:50 – 2026-09-25 00:10 UTC)

| quantity | value | how it was re-derived |
|---|---|---|
| files in (H) | 351 = 41 N3 + 218 M3 + 92 P | enumeration of the file names |
| files on disk | 622: P 315 (11, 17–330), N3 65 (34, 36–39, 41–100), M3 242 (98–107, 109–340) | `glob`, and `sha256sum -c` of `base_manifest.sha256` |
| manifests of §7 | all seven values in the table of §7 | recomputed from the file bytes |
| validity of (H) and of M3/98–107 | 361/361 pass | own literal check: headers, normalisation, distinct moduli, family predicate, exactness, hits |
| C and Python verifiers on (H) | 351/351 ACCEPT each | commands of §11.2 |
| Rust verifier | 41 + 218 + 92 + 10 ACCEPT, 0 REJECT | `--path-check --family-check --require-normalized --methods-required 3` |
| largest class counts | 29 (N3, a = 78 only), 58 (M3, n = 322 only), 42 (P, n = 105 only) | own scan |
| moduli | largest 279 (M3/297); smallest 4 (N3), 3 (M3), 3 (P); modulus 3 in all 218 + 10 M3 files; modulus 2 in no N3 file of (H) | own scan |
| provenance of (H) | N3 41 exact (40 hinted); M3 172 exact (92 hinted) + 46 lane split; P 92 exact | ledger SAT lines matched by file hash |
| ledger | 853 lines = 741 + 112 (P 5, N3 25, M3 82) | own count |
| regenerated set (A3) | 351 lines; 156 differ (P 9, N3 33, M3 114); 0 literal failures; manifest `0667eee2…` | own comparison and hash |
| Table 2, bounds, 3^11 → 200, 3^13 → 264 | as stated | `sizes_check.py` |
| largest cover, 17 ≤ n ≤ 10^5 | 193 classes, exactly on 75655..75816 (162 lengths) | `sizes_check.py` |
| fixed rule | valid for every n ∈ [17, 60,000] and every N3 a ∈ [41, 60,000]; 255 / 264 / 328 / 414 classes at 10^6 / 3^13 / 10^7 / 10^8, accepted by C (and at 10^6 by Rust and by Python `--fast`) | `fixed_rule.py` |
| base-first rule | 281 classes at 10^6 (SHA-256 `52144554…`); every n ≤ 10^5 accepted (stream `c4fc6e64…`, largest 224 at n = 75655); 363 / 428 / 464 classes at 10^7 / 5·10^7 / 10^8, accepted | `construct.py`, C verifier, `index_check.py` |
| thresholds | ⌊a/2⌋ ≥ 41 ⇔ a ≥ 82; ⌊n/3⌋ ≥ 109 ⇔ n ≥ 327; ⌈n/3⌉ ≥ 109 ⇔ n ≥ 325; lanes (109, 108, 108) at 325, (109, 109, 108) at 326, (108, 108, 108) at 324; step inequalities of Theorems A and B for all a, n < 10^6 | direct computation |
| A2's alternative covers | N3(81) via lane 1: 16 classes; M3(325) and M3(326) via the step: 43 classes each; all valid | built and checked |
| Table 1, (E16), (U11) | as stated | `enum_pw.c`, and a literal check of the length-11 cover and its reflection |
| (F), (F_N) | as in §9.2, item 6 and the last bullet of (F_N) | `fam_sat.py` (CaDiCaL 1.9.5), `enum_pw.c` |
| M3/98 | 20 classes; lanes 33, 33, 32 with the modulus sets of §9.1 | own decomposition |
| [Q3] certificate | 50 distinct moduli, all divisible by 4; exact on [1, 344]; each class has ≥ 2 hits | decoding as described in [Q3] and the dossier |
| test suites | 23 OK; 16 OK; 20 OK; 158 checks, 0 failed; 36 checks, 0 failed; clean room `ALL_OK` (1984 + 1960 covers accepted) | commands of §11.2 |
| git status | unchanged by these runs, apart from this file | `git status --short` before and after |

The DRAT observation of §9.2 (96 logs ending in `s VERIFIED`) was read from the unmerged scratch directory `a4/run3/`;
it was not reproduced.

---

## Appendix B. This draft's scripts (verbatim)

The scripts live in the scratch directory
`/tmp/claude-0/-home-user/0379b1f0-8050-5818-9e5d-05f3c6b3b765/scratchpad/paper/`, which is not part of the
repository. They import nothing from `src/p05`; they read only `results/P05/base/`.

### `sizes_check.py`

```python
# Paper writer's independent class-count recursion for the proof's fixed rule (bases exactly (H)).
import functools, json, math, sys
sys.setrecursionlimit(100000)
REPO="/home/user/Agentic_maths"
@functools.lru_cache(None)
def base(fam,n): return len(json.load(open(f"{REPO}/results/P05/base/{fam}/n{n:04d}.json"))["classes"])
@functools.lru_cache(None)
def cN(a):
    assert a>=41
    return base("N3",a) if a<=81 else 1+cN(a//2)
@functools.lru_cache(None)
def cM(n):
    assert n>=109
    return base("M3",n) if n<=326 else 1+cN((n+1)//3)+cM(-(-n//3))
def cP(n): return base("P",n) if n<=108 else cM(n)
bN=[base("N3",a) for a in range(41,82)]; bM=[base("M3",n) for n in range(109,327)]; bP=[base("P",n) for n in range(17,109)]
out={"beta_N":max(bN),"beta_N_at":[a for a in range(41,82) if base("N3",a)==max(bN)],
     "beta_M":max(bM),"beta_M_at":[n for n in range(109,327) if base("M3",n)==max(bM)],
     "beta_P":max(bP),"beta_P_at":[n for n in range(17,109) if base("P",n)==max(bP)]}
def bound(n): return out["beta_M"]+math.log((n-1)/108,3)*(1+out["beta_N"]+math.log2(n/41))
for e in (3,4,5,6,7,9,18,100):
    N=10**e; out[f"1e{e}"]=(cM(N),round(bound(N),1))
for n in (3**11,3**13): out[str(n)]=cM(n)
vals=[(cP(n),n) for n in range(17,100001)]
mx=max(v for v,_ in vals); out["max_cP_17_1e5"]=mx
arg=[n for v,n in vals if v==mx]; out["argmax"]=(min(arg),max(arg),len(arg))
# bound check (Prop 9.1) on the ranges used in the proof
ok=all(cN(a)<=out["beta_N"]+math.log2(a/41)+1e-9 for a in range(41,200000)) and all(cM(n)<=bound(n)+1e-9 for n in range(109,200000))
out["bounds_hold_to_2e5"]=ok
print(json.dumps(out))
```

Output: `{"beta_N": 29, "beta_N_at": [78], "beta_M": 58, "beta_M_at": [322], "beta_P": 42, "beta_P_at": [105],
"1e3": [61, 128.1], "1e4": [122, 214.3], "1e5": [184, 314.5], "1e6": [255, 428.6], "1e7": [328, 556.6],
"1e9": [495, 854.4], "1e18": [1599, 2883.6], "1e100": [37722, 73326.4], "177147": 200, "1594323": 264,
"max_cP_17_1e5": 193, "argmax": [75655, 75816, 162], "bounds_hold_to_2e5": true}`. (The comment's "Prop 9.1" is
Proposition 8.2 of this paper.)

### `fixed_rule.py`

```python
# Paper writer's own implementation of the proof's fixed rule; writes JSON covers; numpy exactness check.
import json, sys, functools
import numpy as np
REPO="/home/user/Agentic_maths"
sys.setrecursionlimit(100000)
@functools.lru_cache(None)
def load(fam,n):
    c=json.load(open(f"{REPO}/results/P05/base/{fam}/n{n:04d}.json")); assert c["n"]==n and c["family"]==fam
    return tuple(tuple(x) for x in c["classes"])
def lift(C,q,r): return [(r+q*(c-1),q*d) for c,d in C]
def N3(a):
    assert a>=41
    return list(load("N3",a)) if a<=81 else [(1,2)]+lift(N3(a//2),2,2)
def M3(n):
    assert n>=109
    return list(load("M3",n)) if n<=326 else [(3,3)]+lift(N3((n+1)//3),3,2)+lift(M3(-(-n//3)),3,1)
def P(n): return list(load("P",n)) if n<=108 else M3(n)
def check(n,C,fam):
    ms=[m for a,m in C]
    assert len(set(ms))==len(ms)
    assert all(1<=a<=m for a,m in C)
    if fam=="M3": assert all(m%3==0 for m in ms)
    if fam=="N3": assert all(m%3 for m in ms)
    assert min(ms)>=(2 if fam=="N3" else 3)
    cnt=np.zeros(n+1,dtype=np.int32)
    for a,m in C:
        assert len(range(a,n+1,m))>=2
        cnt[a::m]+=1
    assert (cnt[1:]==1).all()
if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="sweep":
        lo,hi=int(sys.argv[2]),int(sys.argv[3])
        for n in range(lo,hi+1):
            check(n,P(n),"M3" if n>=109 else "P")
        for a in range(41,hi+1): check(a,N3(a),"N3")
        print("sweep ok",lo,hi)
    else:
        for n in map(int,sys.argv[2:]):
            C=P(n); check(n,C,"M3" if n>=109 else "P")
            json.dump({"n":n,"classes":[list(x) for x in C]},open(f"{sys.argv[1]}/fixed_{n}.json","w"))
            print(n,len(C),min(m for a,m in C),max(m for a,m in C),all(m%3==0 for a,m in C))
```

### `enum_pw.c`

```c
/* Paper writer's small enumerator (from the definition): count covers of [1,n] with distinct moduli,
   each class >= 2 hits, exact; family filter: 0 any (m >= M), 1 N3 (3 !| m), 2 M3 (3 | m).
   The class through the least uncovered x has least member x in [1,n] (smaller members are covered
   by other classes), so it is {x, x+m, ...} with m >= x (else x-m >= 1 lies in it) and x+m <= n. */
#include <stdio.h>
#include <stdlib.h>
typedef unsigned long long u64;
static int n, M, fam; static long long cnt; static int used[70];
static void rec(u64 cov){
  u64 full=(n==64)?~0ULL:((1ULL<<n)-1);
  if(cov==full){cnt++;return;}
  int x=__builtin_ctzll(~cov)+1;
  for(int m=(M>x?M:x); x+m<=n; m++){
    if(used[m]) continue;
    if(fam==1 && m%3==0) continue;
    if(fam==2 && m%3!=0) continue;
    u64 p=0; int ok=1;
    for(int y=x;y<=n;y+=m){u64 b=1ULL<<(y-1); if(cov&b){ok=0;break;} p|=b;}
    if(!ok) continue;
    used[m]=1; rec(cov|p); used[m]=0;
  }
}
int main(int c,char**v){int lo=atoi(v[1]),hi=atoi(v[2]);M=atoi(v[3]);fam=c>4?atoi(v[4]):0;
  for(n=lo;n<=hi;n++){cnt=0;rec(0);printf("%d:%lld ",n,cnt);fflush(stdout);} printf("\n");return 0;}
```

The runs used were `enum_pw 1 24 2 0`, `enum_pw 1 24 3 0` (Table 1), `enum_pw 1 30 2 1` (no N3 cover for a ≤ 30) and
`enum_pw 1 40 3 2` (no M3 cover for n ≤ 40).

### `fam_sat.py`

```python
# Paper writer's own CNF for family-restricted covers (written from the definition; pairwise encodings).
# Variables: one per admissible class (s, m): family predicate on m, 1 <= s <= m, s + m <= n (>= 2 hits).
# Clauses: each x in [1, n] in at least one chosen class, pairwise at most one; each modulus at most once.
import itertools, json, sys, time, hashlib
from pysat.solvers import Solver
def run(fam, n, solver):
    ok = {"M3": lambda m: m % 3 == 0, "N3": lambda m: m % 3 != 0, "P": lambda m: m >= 3}[fam]
    var = {}
    for m in range(2, n):
        if not ok(m): continue
        for s in range(1, m + 1):
            if s + m <= n: var[(s, m)] = len(var) + 1
    cl = []
    through = {x: [] for x in range(1, n + 1)}
    for (s, m), v in var.items():
        for y in range(s, n + 1, m): through[y].append(v)
    for x in range(1, n + 1):
        L = through[x]; cl.append(list(L))
        cl += [[-p, -q] for p, q in itertools.combinations(L, 2)]
    bym = {}
    for (s, m), v in var.items(): bym.setdefault(m, []).append(v)
    for vs in bym.values(): cl += [[-p, -q] for p, q in itertools.combinations(vs, 2)]
    h = hashlib.sha256("\n".join(" ".join(map(str, c)) for c in cl).encode()).hexdigest()[:16]
    t = time.time()
    if any(len(c) == 0 for c in cl):
        return {"fam": fam, "n": n, "sat": False, "vars": len(var), "clauses": len(cl), "cnf16": h, "sec": 0.0, "empty_clause": True}
    with Solver(name=solver, bootstrap_with=cl) as S:
        sat = S.solve(); model = S.get_model() if sat else None
    if sat:
        inv = {v: k for k, v in var.items()}
        C = [inv[l] for l in model if l > 0 and l in inv]
        ms = [m for s, m in C]; assert len(set(ms)) == len(ms) and all(ok(m) for m in ms)
        for x in range(1, n + 1): assert sum((x - s) % m == 0 for s, m in C) == 1
        for s, m in C: assert sum((x - s) % m == 0 for x in range(1, n + 1)) >= 2
    return {"fam": fam, "n": n, "sat": sat, "vars": len(var), "clauses": len(cl), "cnf16": h, "sec": round(time.time() - t, 1)}
if __name__ == "__main__":
    fam, solver = sys.argv[1], sys.argv[2]
    for n in map(int, sys.argv[3:]): print(json.dumps(run(fam, n, solver)), flush=True)
```

For 3 ≤ n ≤ 5 (M3) some point has no admissible class, which gives an empty clause and hence UNSAT. The M3 run for
3 ≤ n ≤ 108 took 410 s of solver time in total.
