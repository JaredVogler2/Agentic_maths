# Incongruent restricted disjoint covering systems with arbitrarily large minimum modulus

**Draft manuscript, 2026-10-03.** *Status: proposed new result pending independent expert review and bibliographic
confirmation.* It has not been peer reviewed or published, and no priority is claimed. No human has yet checked the
mathematics. All text, proofs and programs were produced by AI agents (Anthropic Claude models; an OpenAI Codex agent
produced the F02 length-family extension and one audit) under the direction of Jared Vogler; see the draft AI-use
disclosure (§10). Authorship is the owner's decision (human gate).

**Review status (2026-10-03).** A hostile agent referee pass on this manuscript
(`red_team/REFEREE_MANUSCRIPT_2026-10-03.md`, with an independently written checker) and a statement/citation fidelity
audit (`red_team/MANUSCRIPT_FIDELITY_2026-10-03.md`) found no fatal or major mathematical error; their minor
presentation and citation findings are applied in this version. Both were done by the same model family as the
authors, so they are correlated evidence, not independent human verification.

**Claim labels used throughout.** **[proved]**: complete written proof in this document. **[certified]**:
computationally certified, meaning an exact integer check of a finite set of objects or inequalities by the
clean-checkout gate (§7). **[observed]**: seen in computation or in the sources, not proved and not part of the claim.

---

## Abstract

An *incongruent restricted disjoint covering system* (IRDCS) of the interval [1, n] is a finite set of congruence
classes with pairwise distinct moduli such that every integer in [1, n] lies in exactly one class and every class
contains at least two integers of [1, n]. Myerson, Poon and Simpson asked whether the smallest modulus of an IRDCS
can be arbitrarily large. We answer this affirmatively with an explicit family: for every integer t ≥ 5 with
gcd(t, 6) = 1 and h = (t − 1)/2, there is an IRDCS of [1, 45t] whose classes have two or three points and whose
moduli are exactly the integers 12t − h, …, 31t + h. Its minimum modulus is (23t + 1)/2, so the ratio of length to
minimum modulus stays below 90/23 ≈ 3.913. The construction blows up a 45-block "coarse" cover by a factor t. It
uses three gadgets (pair blocks, a "queens" triple block whose third points are smeared across neighbouring blocks,
and a run absorber built from four interval reversals), and a finite plan whose inequalities are checked by hand.
The proof is elementary and needs no computer. Computer checks are reported only as corroboration.

---

## 1. Introduction

Covering systems of the integers go back to Erdős (UNVERIFIED_FROM_MEMORY: no source for this attribution has been
read or recorded in this folder; to be cited before submission), and the minimum modulus problem for covering
systems of ℤ with
distinct moduli was settled negatively by Hough [H15]: the least modulus of such a covering system is bounded (as
recorded in our audit from the abstract only; see §8). Myerson, Poon and Simpson [MPS09, MPS07] introduced a finite
analogue, in which ℤ is replaced by an interval [1, n], every point must be covered exactly once, and every class must
meet the interval at least twice. They called these objects incongruent restricted disjoint covering systems.

In the open-problems section of [MPS09] (author copy, p. 10, §5 "Open Problems") they ask:

> "(1) Do there exist IRDCS with all moduli odd? Can the smallest modulus of an IRDCS be arbitrarily large?"

and earlier in the same paper (p. 4, §2):

> "A natural question to ask concerning IRDCS is whether they exist with the least modulus arbitrarily large. As
> noted above the same question is asked about (unrestricted) incongruent covering systems. The best example we have
> found in this direction is the following length 47 IRDCS … whose least modulus is 10."

The same question appears as problem (3) of [MPS07] ("(3) Can the smallest modulus of an IRDCS be arbitrarily
large?") and as Western Number Theory problem 006:13(iii) [WCNT06] ("(iii) Are there IRDCS with arbitrarily large
values of m1?"). Emanuel's thesis [Ema11, Ch. 5] quotes it from the published version of [MPS09] as "Can the
smallest modulus of an IRDCS be arbitrarily large?". The first sentence of problem (1), on odd moduli, was answered by
Emanuel [Ema12] and is not addressed here.

*Source note.* The copy of [MPS09] we read is the Curtin University repository copy (figshare file 62384035, md5
`3d9f464f8244f0c62603b9cfb547b199`). Its PDF metadata dates it to May 2007, so it may be a preprint rather than the
accepted manuscript. We have **not** read the published Discrete Mathematics text (access was refused, HTTP 403).
Problem numbering differs between versions, so we cite the question as *the second part of Problem (1) of [MPS09]
(Problem (3) of [MPS07]; WCNT 006:13(iii))*. The published §5 wording and number still need checking (owner action).

**Main result.** We answer the question affirmatively, with an explicit family whose moduli form an interval.

> **Theorem M.** Let t ≥ 5 be an integer with gcd(t, 6) = 1, and let h = (t − 1)/2. There is an IRDCS of [1, 45t]
> in which every class has 2 or 3 points and the set of moduli is exactly {12t − h, 12t − h + 1, …, 31t + h}. In
> particular its minimum modulus is 12t − h = (23t + 1)/2.  **[proved]**

> **Corollary 1 (second part of MPS Problem (1)).** The smallest modulus of an IRDCS can be arbitrarily large.
> **[proved]**

*Proof of Corollary 1.* Take t = 6r + 1 with r ≥ 1: then (23t + 1)/2 → ∞. ∎

*On the hypothesis t ≥ 5.* No lemma uses t ≥ 5 (Remark 1 in §6), and the construction also works at t = 1 (checked by
computer, not part of the claim). We keep t ≥ 5 only so that the statement coincides with the frozen research document
and the hashed verification manifest (§7); dropping it would give the same theorem for all t with gcd(t, 6) = 1.

The family has n / (minimum modulus) = 45t / ((23t + 1)/2) = 90t/(23t + 1) < 90/23 ≈ 3.913. **[proved]**

**What is not claimed.** We do not prove Conjecture 5.1 of [Ema11] (attributed there to the published [MPS09]): "For
all sufficiently large M there exists an IRDCS of length 4M − 3 with minimum modulus M". Theorem M reaches only the
minimum moduli M = (23t + 1)/2 for admissible t, and only at length 45t, which differs from 4M − 3 = 46t − 1. We also
do not prove that every integer M is the minimum modulus of some IRDCS, nor anything about lengths other than 45t
(see §9). For the values of M it reaches, Theorem M does show that IRDCS with minimum modulus M exist at length
45t < 4M − 3. **[proved]**

**Method in one paragraph.** We cut [1, 45t] into 45 blocks of t consecutive integers and build the cover from
"coarse objects" that each use whole blocks. A coarse object with *coarse difference* c contributes t classes (or
uses two halves of one) whose moduli are exactly the t integers in [ct − h, ct + h]. If the coarse differences of the
objects are the 20 distinct integers 12, …, 31, the moduli are distinct and fill [12t − h, 31t + h]. Pairs blow up
exactly (Lemmas 1 and 2). Triples cannot blow up with all three points in whole blocks (§6.3), so the third points
are smeared over three consecutive blocks (Lemma 3). Running five triples with consecutive windows cancels the smear
except at the two ends of the run (Lemma 4). The two ends are absorbed by pairs from two low blocks, whose moduli are
again two full intervals (Lemma 5). A finite plan for 45 blocks (§5) satisfies every hypothesis.

---

## 2. Definitions and conventions

Throughout, n ≥ 2 is an integer and [1, n] = {1, 2, …, n}.

**Definition (IRDCS) [MPS09, p. 1; WCNT06].** (Quotations from [MPS09] below are from the author copy described in
§1, which may be a preprint; the definition in the published Discrete Mathematics text has not been read.)
For integers m ≥ 2 and a, write
S(a, m) = {x ∈ [1, n] : x ≡ a (mod m)}, the *trace* of the class a (mod m) on [1, n]. An *incongruent restricted
disjoint covering system* of [1, n] (or *of length n*) is a finite set of classes a_i (mod m_i), i = 1, …, r, such
that

* (D1, *incongruent*) the moduli m_1, …, m_r are pairwise distinct integers ≥ 2;
* (D2, *disjoint covering*) every x ∈ [1, n] lies in exactly one trace S(a_i, m_i);
* (D3, *restricted*) every trace has at least two elements.

The *minimum modulus* of the system is min_i m_i. Classes are considered only through their traces on [1, n]; two
classes may meet outside [1, n].

[MPS09] words the definition as "a set of congruence classes such that each integer in the interval [1, n] belongs to
exactly one class, and each class contains at least two members of the interval … incongruent if the moduli are
distinct". [WCNT06] requires 1 < m_1 < … < m_t explicitly. Both agree with (D1)–(D3). Irredundancy (no class can be
deleted) is not part of the definition. It follows from (D2) and (D3), since disjoint non-empty traces each contain a
point covered by no other class.

**The question answered.** "Can the smallest modulus of an IRDCS be arbitrarily large?" means: for every B there is
some n and some IRDCS of [1, n] whose minimum modulus exceeds B. The length n is free.

**Conventions for the construction.** Fix t odd with 3 ∤ t, h = (t − 1)/2 (so t = 2h + 1), K = 45, n = Kt and
N = n + 1.

* For all integers b and o, put P(b, o) = bt + 1 + o. (Offsets o outside [0, t) are allowed; then P(b, o) lies in a
  neighbouring block.)
* For 0 ≤ b < K, *block b* is {P(b, o) : 0 ≤ o < t} = [bt + 1, (b + 1)t]. The blocks partition [1, n].
* For an integer c, I(c) = [ct − h, ct + h], an interval of exactly t integers. Intervals I(c) for distinct c are
  disjoint, and I(c), I(c + 1), …, I(c′) tile [ct − h, c′t + h].
* The mirror is μ(x) = N − x. It maps [1, n] onto itself, and μ(P(b, o)) = P(K − 1 − b, t − 1 − o).

**Fact 0 (full classes).** Let d ≥ 1, k ≥ 2, and let a < a + d < … < a + (k − 1)d all lie in [1, n]. Then this
progression equals S(a, d) if and only if a ≤ d and a + kd ≥ N. In particular, a pair {x < y} is a full trace (of
modulus y − x) iff 2x ≤ y and 2y − x ≥ N, and a triple (f, f + d, f + 2d) is a full trace iff f ≤ d and
f + 3d ≥ N. **[proved]**

*Proof.* The trace S(a, d) is the progression extended in both directions within [1, n]. It adds no point below a
iff a − d < 1, i.e. a ≤ d, and none above a + (k − 1)d iff a + kd > n, i.e. a + kd ≥ N. ∎

The mirror μ maps the trace S(a, d) to a trace of the same modulus d with the same number of points, because it is
an affine bijection of [1, n] with slope −1.

---

## 3. Gadgets

### 3.1 Pair blocks

**Lemma 1 (Z-type pair block).** Let 0 ≤ X < Y < K with Y ≥ 2X + 1 and 2Y − X ≥ K + 1, and let π(j) = (2j + 1) mod t.
Then the t pairs {P(X, j), P(Y, π(j))}, 0 ≤ j < t, are full traces, they partition block X ∪ block Y, and their
moduli are exactly the t integers of I(Y − X). **[proved]**

*Proof.* Because t is odd, π is a permutation of [0, t). Explicitly π(j) = 2j + 1 for j < h, π(h) = 0, and
π(j) = 2j + 1 − t for j > h. Hence the pairs partition the two blocks. The modulus of pair j is
(Y − X)t + δ(j), where δ(j) = π(j) − j equals j + 1 ∈ [1, h] for j < h, −h for j = h, and j + 1 − t ∈ [1 − h, 0] for
j > h. So δ is a bijection from [0, t) onto [−h, h], and the moduli are exactly I(Y − X).

Full trace (Fact 0) with x = Xt + 1 + j and y = Yt + 1 + π(j):
* 2x ≤ y reads (Y − 2X)t ≥ 1 + 2j − π(j). The right side is 0 for j < h and t for j ≥ h, so Y ≥ 2X + 1 suffices.
* 2y − x ≥ N reads (2Y − X − K)t + 2π(j) − j ≥ 0. Since 2Y − X − K ≥ 1 and j < t, the left side is
  ≥ t − j > 0. ∎

**Lemma 2 (W-type pair block).** Let 0 ≤ X < Y < K with 2Y − X ≥ K and Y ≥ 2X + 2. Let X′ = K − 1 − Y and
Y′ = K − 1 − X. Then the mirror image under μ of the Z-type block on (X′, Y′), i.e. the pairs
{N − P(Y′, π(j)), N − P(X′, j)}, 0 ≤ j < t, partitions block X ∪ block Y into full traces with moduli exactly
I(Y − X). **[proved]**

*Proof.* Substitution gives Y′ ≥ 2X′ + 1 ⇔ 2Y − X ≥ K and 2Y′ − X′ ≥ K + 1 ⇔ Y ≥ 2X + 2, so Lemma 1 applies to
(X′, Y′). The mirror maps blocks X′, Y′ to blocks Y, X, preserves full traces and moduli, and Y′ − X′ = Y − X. ∎

### 3.2 The queens triple block

Put ρ(j) = 2j mod t (a permutation of [0, t), as t is odd) and o_j = ρ(j) + j − h for 0 ≤ j < t.

**Lemma 3 (queens triple block).** Let S, D be integers with 2D ≥ S + 1, S + 2D ≥ K + 1, S ≥ D and S + D ≤ K − 2.
For 0 ≤ j < t put d_j = Dt − h + j and s_j = P(S, ρ(j)), and consider the triple (s_j − d_j, s_j, s_j + d_j). Then:

1. each triple is a full trace of modulus d_j, and the moduli d_0, …, d_{t−1} are exactly I(D);
2. the middle points s_j are exactly block S;
3. the first points s_j − d_j are exactly block S − D;
4. the third points are s_j + d_j = P(S + D, o_j). **[proved]**

*Proof.* (1) d_j runs over Dt − h, …, Dt + h. (2) ρ is a permutation. (3) We have ρ(j) − j = j ∈ [0, h] for j ≤ h
and ρ(j) − j = j − t ∈ [−h, −1] for j > h, a bijection onto [−h, h]. Then
s_j − d_j = (S − D)t + 1 + h + (ρ(j) − j) = P(S − D, h + ρ(j) − j), and h + ρ(j) − j runs over [0, 2h] = [0, t).
(4) is direct.

Full trace (Fact 0 with k = 3, f = s_j − d_j):
* f ≤ d_j reads (S − 2D)t + 1 + 2h + ρ(j) − 2j ≤ 0, i.e. (S − 2D + 1)t + (ρ(j) − 2j) ≤ 0. Since ρ(j) − 2j ∈ {0, −t},
  2D ≥ S + 1 suffices.
* f + 3d_j ≥ N, i.e. (third) + d_j ≥ N, reads (S + 2D − K)t − (t − 1) + ρ(j) + 2j ≥ 0, which holds since
  S + 2D − K ≥ 1.
* The points lie in [1, n]: the first is in block S − D ≥ 0 (as S ≥ D). For the third, o_j ≤ 2t − 3 − h (maximum
  at j = t − 1, below), so the third is at most (S + D + 2)t − 2 − h ≤ n, as S + D ≤ K − 2. ∎

**The thirds pattern.** From the formula, o_j = 3j − h for j ≤ h and o_j = 3j − t − h for j > h. So
−h ≤ o_j ≤ 2t − 3 − h, and o_j ≡ 3j − h (mod t). Because 3 ∤ t, the residues o_j mod t run over [0, t) exactly
once. (This is the only place where 3 ∤ t is used.) Define

* lo = {o_j + t : o_j < 0} (these thirds fall in block S + D − 1),
* mid = {o_j : 0 ≤ o_j < t} (block S + D),
* hi = {o_j − t : o_j ≥ t} (block S + D + 1).

Since the residues are distinct and exhaust [0, t), the sets lo, mid and hi partition [0, t). For j ≤ h, o_j ≤ 2h < t,
and for j > h, o_j ≥ 2 > 0, so lo comes only from j ≤ h and hi only from j > h. Solving the inequalities gives the
closed forms **[proved]**:

* t = 6k + 1 (h = 3k): lo = {h + 1 + 3i : 0 ≤ i < k} (from j = i < k) and hi = {1 + 3i : 0 ≤ i < k} (from
  j = 5k + 1 + i);
* t = 6k + 5 (h = 3k + 2): lo = {h + 1 + 3i : 0 ≤ i ≤ k} (from j = i ≤ k) and hi = {3i : 0 ≤ i ≤ k} (from
  j = 5k + 4 + i).

In both cases |lo| = |hi|, lo ⊂ [h + 1, 2h] and hi ⊂ [0, h − 1]. Example: t = 5 gives lo = {3}, hi = {0}; t = 7 gives
lo = {4}, hi = {1}.

### 3.3 Runs of triples

**Lemma 4 (runs).** Suppose triple blocks as in Lemma 3 have windows S + D equal to s, s + 1, …, e, each exactly once,
with e ≥ s + 1. Then their third points occupy exactly: the offsets lo in block s − 1; mid ∪ lo in block s; all of
blocks s + 1, …, e − 1; hi ∪ mid in block e; hi in block e + 1. So the points of blocks s − 1, …, e + 1 *not* used by
these thirds are, as offsets, [0, t) \ lo in block s − 1, hi in block s, lo in block e, and [0, t) \ hi in block e + 1:
2t points in all. **[proved]**

*Proof.* Block b receives the offsets mid from window b, lo from window b + 1 and hi from window b − 1, and no others,
since every o_j lies in (−t, 2t). For s < b < e this is lo ∪ mid ∪ hi = [0, t). The free counts are
(t − |lo|) + |hi| + |lo| + (t − |hi|) = 2t. ∎

### 3.4 The run absorber

Measure the free points at the left end of the run from P(s − 1, 0), and those at the right end from P(e, 0):

* B = ([0, t) \ lo) ∪ (hi + t) (free points of blocks s − 1 and s, relative to P(s − 1, 0));
* T′ = lo ∪ (([0, t) \ hi) + t) (free points of blocks e and e + 1, relative to P(e, 0)).

Then B and T′ are disjoint and B ∪ T′ = [0, 2t), with |B| = |T′| = t.

Let 0 < a₁ < t < a₃ < 2t, where (a₁, a₃) = (h, t + h + 1) if t ≡ 1 (mod 6) and (a₁, a₃) = (h + 1, t + h) if t ≡ 5
(mod 6). Let σ be the permutation of [0, 2t) that reverses each of the four intervals [0, a₁), [a₁, t), [t, a₃),
[a₃, 2t): on an interval [a, b) it is y ↦ a + b − 1 − y. Then σ is an involution. Put D(y) = y − σ(y).

**Lemma 5 (absorber values).** The values D(y), y ∈ B, are exactly the integers −h, …, h, each once; the same holds
for y ∈ T′. **[proved]**

*Proof.* On a reversed interval [a, b), D(y) = 2y − (a + b − 1), which runs in steps of 2.

*Case t ≡ 1 (mod 6).* On [0, h), D takes 1 − h, 3 − h, …, h − 1; on [h, t), D(y) = 2y − 3h takes −h, 2 − h, …, h.
These have opposite parities, so D([0, t)) = [−h, h], each value once. Likewise on [t, t + h + 1),
D(y) = 2y − 2t − h takes −h, …, h in steps of 2, and on [t + h + 1, 2t), D takes 1 − h, …, h − 1. So
D([t, 2t)) = [−h, h], each once. Now lo = {h + 1 + 3i : i < k} ⊂ [h + 1, 2h − 2] ⊂ [h, t) and hi + t = {t + 1 + 3i : i < k} ⊂
[t, t + h + 1) (as t + 1 + 3(k − 1) ≤ t + h). On these points D(h + 1 + 3i) = 2 − h + 6i = D(t + 1 + 3i). So
removing lo from [0, t) and adding hi + t does not change the multiset of D-values: D(B) = D([0, t)) = [−h, h].
Symmetrically D(T′) = D([t, 2t)) − D(hi + t) + D(lo) = [−h, h].

*Case t ≡ 5 (mod 6).* On [0, h + 1), D(y) = 2y − h takes −h, …, h in steps of 2; on [h + 1, t), D(y) = 2y − 3h − 1
takes 1 − h, …, h − 1. On [t, t + h), D takes 1 − h, …, h − 1; on [t + h, 2t), D takes −h, …, h. Here
lo = {h + 1 + 3i : i ≤ k} ⊂ [h + 1, t) and hi + t = {t + 3i : i ≤ k} ⊂ [t, t + h) (as 3k ≤ h − 1), and
D(h + 1 + 3i) = 1 − h + 6i = D(t + 3i). The conclusion follows as before. ∎

**Corollary (absorbing a run).** Let the run of Lemma 4 have ends s, e, and let X be a block with
s − 1 ≥ 2X + 4, 2(s − 1) − X − 2 ≥ K and e + 1 ≤ K − 1. For 0 ≤ x < 2t let y = σ(x) and form the pair

  {P(X, 0) + x, P(s − 1, 0) + y} if y ∈ B,  or  {P(X, 0) + x, P(e, 0) + y} if y ∈ T′.

These 2t pairs are full traces. They partition block X ∪ block X + 1 together with the 2t free points of Lemma 4,
and their moduli are exactly I(s − 1 − X) ∪ I(e − X). **[proved]**

*Proof.* The low points P(X, 0) + x, 0 ≤ x < 2t, are exactly blocks X and X + 1. Since σ is a bijection of [0, 2t)
and B ⊔ T′ = [0, 2t), the high points are exactly the free points of Lemma 4, each once. The modulus of a pair with
y ∈ B is (s − 1 − X)t + y − x = (s − 1 − X)t + D(y), because x = σ(y) (σ is an involution); by Lemma 5 these are
exactly I(s − 1 − X). Likewise the pairs with y ∈ T′ give exactly I(e − X).

Full traces (Fact 0 for pairs): every low point satisfies x′ ≤ (X + 2)t, and every high point satisfies
(s − 1)t + 1 ≤ y′ ≤ (e + 2)t. Then 2x′ ≤ 2(X + 2)t ≤ (s − 1)t < y′ by s − 1 ≥ 2X + 4, and
2y′ − x′ ≥ 2(s − 1)t + 2 − (X + 2)t ≥ Kt + 2 > N by 2(s − 1) − X − 2 ≥ K. Finally y′ ≤ (e + 2)t ≤ Kt = n by
e + 1 ≤ K − 1. ∎

(The third condition, e + 1 ≤ K − 1, is implicit in the canonical write-up
`research/P05_MPS1_CONSTRUCTION_2026-10-02.md`; it was made explicit after the reconstruction audit
`red_team/RECONSTRUCTION_2026-10-03.md` §4.)

---

## 4. Why three-point classes are smeared

If all t triples of a blown-up coarse triple had their first, middle and third points in whole blocks, with offsets
α(j), σ(j), γ(j) (permutations of [0, t)), then the arithmetic-progression condition forces α + γ = 2σ pointwise.
Summing squares, Σ(α + γ)² = 4Σσ² = 2Σα² + 2Σγ², i.e. Σ(α − γ)² = 0, so α = γ = σ and all t moduli would coincide.
That is why Lemma 3 smears the third points over three blocks, and why runs (Lemma 4) and an absorber (Lemma 5) are
needed. **[proved]** (This explains the design. The proof of Theorem M does not use it.)

---

## 5. The plan for K = 45

**Table 1.** Every block 0, …, 44 is used by exactly one object.

| object | parameters | blocks used | coarse difference c |
|---|---|---|---|
| Z-type pair blocks (Lemma 1), (X, Y) | (0,31) (1,29) (2,32) (3,25) (5,28) (6,26) (12,41) (13,30) (16,42) (17,44) (18,43) (19,40) | X, Y | 31, 28, 30, 22, 23, 20, 29, 17, 26, 27, 25, 21 |
| W-type pair block (Lemma 2), (X, Y) | (9,27) | 9, 27 | 18 |
| queens triple blocks (Lemma 3), (S, D) | (20,16) (21,14) (22,12) (23,15) (24,13) | firsts S − D = 4, 7, 10, 8, 11; middles S = 20, …, 24 | 16, 14, 12, 15, 13 |
| run of thirds (Lemma 4) | windows S + D = 36, 35, 34, 38, 37, i.e. s = 34, e = 38 | 33, 34, …, 38, 39 | — |
| absorber (Corollary to Lemma 5) | X = 14 | 14, 15 | s − 1 − X = 19, e − X = 24 |

**Lemma 6 (the plan is valid).** **[proved by hand; also certified]**

1. *Z blocks:* each satisfies Y ≥ 2X + 1 and 2Y − X ≥ 46. The only tight Z case is (6, 26), with 2Y − X = 46.
   (The nearest other case, (19, 40), has Y = 40 ≥ 2X + 1 = 39, slack 1; it is not tight.)
2. *W block (9, 27):* 2Y − X = 45 ≥ 45 (tight) and 27 ≥ 20.
3. *Triples:* each satisfies 2D ≥ S + 1, S + 2D ≥ 46, S ≥ D and S + D ≤ 43. (20,16): 32 ≥ 21, 52, 36. (21,14): 28 ≥ 22,
   49, 35. (22,12): 24 ≥ 23, 46 (tight), 34. (23,15): 30 ≥ 24, 53, 38. (24,13): 26 ≥ 25, 50, 37.
4. *Run:* the windows are {34, 35, 36, 37, 38}, each once, so s = 34, e = 38 and e ≥ s + 1.
5. *Absorber (X = 14):* s − 1 = 33 ≥ 2X + 4 = 32; 2(s − 1) − X − 2 = 50 ≥ 45; e + 1 = 39 ≤ 44.
6. *Blocks:* Z uses 24 blocks, W 2, the triples' firsts and middles 10, the run region 33..39 seven, the absorber 2:
   45 in total, and the list is a permutation of 0, …, 44 (direct inspection of Table 1).
7. *Coarse differences:* the 20 values 31, 28, 30, 22, 23, 20, 29, 17, 26, 27, 25, 21, 18, 16, 14, 12, 15, 13, 19, 24
   are exactly 12, 13, …, 31.

Exactly three plan inequalities are tight: Z (6, 26) (2Y − X = 46 = K + 1), W (9, 27) (2Y − X = 45 = K) and the triple
(22, 12) (S + 2D = 46 = K + 1).

The run region (blocks 33..39) receives thirds only from the five triples listed, and the only other objects meeting
it are the absorber's partners: no other object uses blocks 33..39. This is the "no other windows nearby" assumption
of Lemma 4, and it follows from Lemma 6(6), since every block is used by exactly one object.

---

## 6. Proof of Theorem M

Let t ≥ 5 with gcd(t, 6) = 1 (so t is odd and 3 ∤ t). Take the objects of Table 1. By Lemma 6 every hypothesis of
Lemmas 1, 2, 3 and 4 and of the Corollary to Lemma 5 holds. Hence:

* every class produced is a full trace (Fact 0) with exactly 2 points (pairs) or 3 points (triples), so (D3) holds;
* the 12 Z blocks and the W block partition their 26 blocks; the triples' first and middle points are exactly their
  10 blocks; their third points together with the absorber's high points are exactly blocks 33..39 (Lemma 4 and
  the Corollary), and no other object uses blocks 33..39 because, by Lemma 6(6), each block belongs to exactly one
  object of Table 1; the absorber's low points are exactly blocks 14, 15. By Lemma 6(6), every x ∈ [1, 45t] is covered
  exactly once, so (D2) holds;
* an object with coarse difference c contributes moduli exactly I(c) (Lemmas 1, 2, 3; the absorber contributes I(19)
  and I(24)). By Lemma 6(7) the coarse differences are the distinct integers 12, …, 31, so the moduli are pairwise
  distinct and form I(12) ∪ … ∪ I(31) = [12t − h, 31t + h]. All of them are ≥ 12t − h ≥ 58 ≥ 2, so (D1) holds.

The number of classes is 20t (13t pairs from Z and W blocks, 5t triples, 2t absorber pairs). Counting points,
26t + 15t + 4t = 45t = n. The minimum modulus is 12t − h = 12t − (t − 1)/2 = (23t + 1)/2. ∎

**Remarks.**
1. *Where the hypotheses are used.* t odd: h is an integer and π, ρ are permutations. 3 ∤ t: the thirds bijection.
   t ≥ 5 is not used by any lemma. The construction also gives an IRDCS of [1, 45] with moduli 12, …, 31 at t = 1.
   **[certified for t = 1; outside the stated theorem]**
2. *Off-by-one sensitivity.* Three plan inequalities are tight (Lemma 6): Z (6, 26), W (9, 27) and triple (22, 12). Reading (9, 27) as a Z block violates
   2Y − X ≥ K + 1 by exactly one, and the resulting object is not an IRDCS **[certified at t = 5, 7, 11, 13]**.
3. *Worked example.* Appendix A lists the t = 5 instance (n = 225, moduli 58..157) explicitly.

---

## 7. The computer-assisted part, and exactly what it certifies

**The proof of Theorem M does not depend on any computation.** Every step above is a finite set of hand-checkable
integer inequalities (Lemma 6) plus elementary arguments that are parametric in t. Computations were used to find the
plan and to corroborate the proof. A clean-checkout gate certifies the following (stages from
`verification/verify_publication.sh`; specification with pseudocode in `verification/SPEC.md`):

| certified statement | range | stage |
|---|---|---|
| The object built from the written statement is an IRDCS (D1–D3, plus irredundancy) of [1, 45t], with 20t classes of size 2 or 3, moduli exactly [12t − h, 31t + h], minimum (23t + 1)/2, every listed progression a full trace, every coarse object filling I(c), and the lo/hi closed forms equal to their definitions | every admissible t, 5 ≤ t ≤ 4000 (1332 objects, 119,939,940 covered points) | 2 |
| Same, beyond the base range | t = 10007, 20011, 50003, 100001, 100003 | 7 |
| The 9 committed certificates (`results/P05/mps1_construction/certs_explicit/`, t = 5, 7, 11, 13, 17, 19, 25, 49, 97) are valid IRDCS and equal the object built from the statement | 9 files, SHA-256 in `verification/manifest.sha256` | 1, 3 |
| A C checker that knows nothing about Theorem M, the original generator, and a reconstruction written from the research document only, all agree | C: 102 objects; generator: 102 certificates; reconstruction: every admissible t ≤ 2000 | 4 |
| Mutated objects are rejected for the expected reason | 617 mutations rejected, 14 positive controls accepted (10 rejection clauses), CI run 37133112965 | 5 |
| The 51 plan inequalities of Lemmas 1–5 hold (3 tight); the blocks are used once; the coarse differences are 12..31; Lemmas 1–3 hold for every parameter pair their hypotheses allow at 8 values of t, and fail when a hypothesis is violated by one; Lemma 5 for 100 values of t; inadmissible t (3 ∣ t or t even) rejected; off-by-one plan perturbations rejected | as stated | 6 |

The exact dependency is the 18 files in `verification/manifest.sha256` (the research document, the specification,
the checkers, the generator and the 9 certificates), verified by hash in stage 1.

**What the computations do not certify.** They do not prove Theorem M for all t (that is the written proof), and they
are not independent human verification: the construction, the proof and every checker were written by AI agents
(Anthropic Claude models; an OpenAI Codex agent only for the F02 extension and one audit), so their agreement is
correlated evidence.

Outside the gate, an earlier reconstruction run checked every admissible t ≤ 10000 and t = 100001, 100003
(`verification/reconstruct_2026-10-03/full_run_t5_10000.log`), and the original generator was run for every admissible
t ≤ 999 and t = 1001, 2003. **[certified, outside the gate]**

---

## 8. Relation to prior work

Inspection levels are those recorded in `literature/PRIOR_ART_AUDIT_2026-10-03.md` and
`literature/STATEMENT_FIDELITY_2026-10-03.md` (access date 2026-10-03 unless stated).

* **[MPS09]** (author copy, full text). Defines IRDCS, poses the question (p. 4 and §5 (1)), and gives an IRDCS of
  length 47 with least modulus 10 as "the best example we have found". The published version was not read. In the
  copy we read, the printed length-47 example lists 16 classes and leaves 15 and 46 uncovered; adding the class
  15 (mod 31) gives
  a valid IRDCS with least modulus 10 **[observed, red-team replication; may be fixed in the published text]**.
* **[MPS07]** (full text). Problem (3) is the question. The paper gives algorithms only.
* **[WCNT06]** (full text of the problem). Problem 006:13(iii) is the question. (A tripling construction of "good
  IRDCS" on three lanes mod 3, with least modulus 3 and hence not an answer, is attributed by the repository's
  2026-09-26 audit to [MPS09] §3, not to WCNT06; whether the WCNT remarks also contain it has not been re-read.)
* **[Ema11]** (full text downloaded; Ch. 1, Ch. 5 and §5.2 read). **The closest prior work.** It reports least lengths
  for small minimum moduli, verifies Conjecture 5.1 for M < 20, and gives hand constructions with minimum modulus 40
  and 50 by a manual block method using blocks of consecutive moduli and some 3-point classes. §5.2.1 says the method
  "requires some luck" and asks whether it can be improved "to guarantee finding an IRDCS with given minimum modulus".
  Our block-and-interval approach has this ad hoc precursor, which we credit. Its Lemma 5.1 gives n ≥ 2M + 6.
* **[Ema12]** (full text in an earlier audit). Answers the odd-moduli half of Problem (1) (lengths 83–101, least
  modulus 9). It does not address large least modulus.
* **[LMT12]** (Lyman, Morris, Toomey, Cornell REU report, unrefereed; full text). 9-6-3 constructions with least
  modulus 3. It mentions the minimum modulus problem only for covering systems of ℤ. Not an answer.
* **MathOverflow answer 499017** by G. Myerson to question 462981 (full text via the StackExchange API, all four
  revisions). It asks four other questions about the same objects and does not ask or answer this one.
* **[H15]** Hough, *Solution of the minimum modulus problem for covering systems*, Ann. of Math. 181 (2015),
  arXiv:1307.0874 (**abstract/snippet only**). For covering systems of ℤ with distinct moduli the least modulus is
  bounded. The interval version behaves the opposite way, so Theorem M is a contrast to Hough's theorem, not an
  analogue.
* Langford and Skolem sequences (pair partitions of an interval with distinct gaps) are a related family that
  [MPS09, p. 2] mentions. They have no full-trace condition. The modular "queens" permutation j ↦ 2j mod t is classical
  (UNVERIFIED_FROM_MEMORY; to be cited from a source that has been read).

**Novelty status.** No prior answer to the question was found in the recorded searches (citation indexes OpenAlex,
Semantic Scholar, Crossref; arXiv; Zenodo; web; MathOverflow). Google Scholar and MathSciNet/zbMATH could not be
queried on 2026-10-03. Status: *proposed new result pending independent expert review and bibliographic
confirmation.* Not finding something does not prove novelty.

---

## 9. Limitations and open questions

1. **Only lengths 45t, and only minimum moduli (23t + 1)/2.** All large n, and all M, remain open here.
   **[observed]** Other coarse plans give further lengths. Explicit plans give lengths 61t and 65t with minimum
   moduli (31t + 1)/2 and (33t + 1)/2, with plan inequalities checked exactly and 102 values of t checked per family
   (`findings/F02_additional-length-families/FINDING.md`; same lemmas, proof draft, not part of this paper's claim).
   Plans for K = 46, 49, 50, 53, 54, 57, 58 exist in the repository's search output; we make no claim for them.
2. **Not Conjecture 5.1 and not "every M"** (see §1).
3. **Best ratio.** Theorem M gives n/M < 90/23 ≈ 3.913. A separate repository result (Theorem LB, formalised in Lean;
   `research/P05_LB_LEAN_FORMALISATION_2026-10-02.md`) states that every IRDCS of [1, n] has a modulus m with
   120m ≤ 31(n + 1) + 260, i.e. n/M ≳ 3.871. It is not part of this paper's claim, and it has had no human review.
   With it, the best linear rate for these lengths lies between 1/3.913 and about 1/3.871. Six bounded solver searches
   for better ratios timed out (UNKNOWN, not infeasible). **[observed]**
4. **Correlated verification.** Every audit, reconstruction and checker is the work of AI agents, almost all
   Anthropic Claude models (an OpenAI Codex agent did the F02 extension and one audit); the hostile referee pass on
   this manuscript (`red_team/REFEREE_MANUSCRIPT_2026-10-03.md`) is the same model family as the authors. A shared
   misreading would not be caught. No human has checked the proof.
5. **Bibliography.** The published Discrete Mathematics text of [MPS09], Google Scholar "cited by" and
   MathSciNet/zbMATH were not consulted on 2026-10-03.
6. **No Lean formalisation of Lemmas 1–5 yet.** The statement is parametric in t, but the lemmas are linear integer
   arithmetic, so this is feasible.
7. **Toolchain.** The gate pins Python 3.11.16. The gcc version is recorded but not pinned. Everything else is
   standard library.

---

## 10. Reproducibility, data and code availability, AI-use disclosure

**Reproduce.** The verified commit is `7b9dd28d9ddde2b7df1f7b49eb39a3c1fd10bd73` of the project repository (GitHub
`JaredVogler2/Agentic_maths`). It is reachable only through `refs/pull/143/head` until the owner pushes the tag
`ps-l055-expert-review-v1`, so a plain clone followed by `git checkout 7b9dd28` fails. PR #143 was squash-merged as
`main` commit `1c217edcb99f5bb9b491df969ce3406df212e62d`, whose tree is identical to that of 7b9dd28 (`git diff` empty,
checked 2026-10-03). Either check out `1c217edc` after a plain clone, or fetch the PR ref first
(`git fetch origin pull/143/head`), then run:

```sh
bash publication_scout/opportunities/PS-L055_irdcs-large-min-modulus/verification/verify_publication.sh
# about 4 minutes on 2 cores; prints PS_L055_PUBLICATION_VERIFY_PASS last, exit 0
```

Requirements: Python ≥ 3.8 (CI pins 3.11.16), gcc and sha256sum. No third-party Python packages.

**CI.** The workflow `.github/workflows/ps-l055-publication.yml` passed on a clean `ubuntu-24.04` runner for commit
`7b9dd28`: Actions run **37133112965** (pull_request event, conclusion success; GitHub runs pull_request workflows on
the PR merge ref, and the evidence artifact 11277558646 is named `ps-l055-verification-df92615edc36e4c9ed506eeb3c8cf22dd34697cf`)
and run **37133102441** (push event on `7b9dd28` itself, success). The same workflow also passed on `main` commit
`1c217edc` (identical tree): run **37134217129** (push event, success). Status of all three checked with `gh run view`
on 2026-10-03. As of 2026-10-03, `main` (`1c217edc`) has no file changes relative to `7b9dd28`. The PS-L055 status
edits (LOG, README, STATUS, opportunity.json) are on an unmerged commit, and this manuscript and the expert-review
files are not yet committed. None of the 18 manifest files differs. This paragraph must be restated against the actual
commit once the manuscript is committed.

**Data and code.** All code, certificates, logs and evidence JSON are in the repository at the paths above. The
repository's public availability, and any archival deposit (e.g. Zenodo), are the owner's decisions. A public
release is a public disclosure.

**Hand-checkable data.** Appendix A gives the t = 5 instance in full.

**Draft AI-use disclosure (for the owner to edit; not final).** "The construction, proofs, verification code and the
text of this paper were produced by AI agents (Anthropic Claude models, with an extension explored by an OpenAI Codex
agent) operating under the direction of [author]. The plan was found by constraint-programming search (CP-SAT) run by
the agents; the agents then wrote the elementary proofs of the gadget lemmas. [Author] [describe the human
contribution: problem selection, direction, review]. All computational claims are reproducible with the code
provided. No human has independently verified [state what was or was not verified before submission]." The authorship
and disclosure decision follows the chosen venue's policy, which must be read on the venue's own pages.

---

## References (as recorded, with inspection level)

* [MPS09] G. Myerson, J. Poon, J. Simpson, *Incongruent restricted disjoint covering systems*, Discrete Math. 309 (2009)
  4428–4434, doi:10.1016/j.disc.2009.02.002. Read: Curtin repository copy (figshare 31494919, file 62384035), full text.
  Published version not read.
* [MPS07] G. Myerson, J. Poon, J. Simpson, *Computing incongruent restricted disjoint covering systems*, IWOCA 2007
  proceedings, pp. 137–142. Full text.
* [WCNT06] G. Myerson (ed.), Western Number Theory Problems, 18 & 20 Dec 2006, problem 006:13 (Myerson and Simpson).
  Full text of the problem.
* [Ema11] P. R. Emanuel, *Covering systems*, PhD thesis, Macquarie University, 2011, doi:10.25949/19441907. Full text;
  Ch. 1, 5 read.
* [Ema12] P. R. Emanuel, *Odd incongruent restricted disjoint covering systems*, Integers 12 (2012), A8,
  doi:10.1515/integers-2012-0038. Full text (2026-09-26 audit). Repository records disagree on the volume and pages
  ("12A (2012) A8" in the 2026-10-03 audit; "12 (2012), A8 / 12(6) 1239–1245" in `research/P05_M3_THEOREM.md`);
  volume, issue and pages are to be confirmed from the DOI landing page before submission.
* [LMT12] L. Lyman, T. Morris, B. Toomey, *Incongruent Restricted Disjoint Covering Systems*, report of the 2012
  Cornell SMI REU, 17 September 2012, 23 pp., https://www.laura-lyman.com/uploads/3/9/7/4/39745896/correctirdcspaper.pdf
  (PDF SHA-256 `91d13196e6fb8ed5c25f861900f44b21cce468be20bf113482a1c51f010f5682`, fetched 2026-09-27). Full text
  (as recorded in `research/P05_PRIOR_ART_SEARCH_2026-09-26.md`). Unrefereed.
* [H15] R. Hough, *Solution of the minimum modulus problem for covering systems*, Ann. of Math. 181 (2015),
  arXiv:1307.0874. Abstract/snippet only.
* G. Myerson, MathOverflow answer 499017 to question 462981 (2025-08-11, last edited 2026-08-17). Full text via API.

---

## Appendix A. The instance t = 5 (n = 225, moduli 58, …, 157)

Here h = 2, lo = {3}, hi = {0}, and (a₁, a₃) = (3, 7) since 5 ≡ 5 (mod 6). The 100 classes, written a(m) for
x ≡ a (mod m) with a the least element of the trace (so 1 ≤ a ≤ m), sorted by modulus:

53(58) 54(59) 55(60) 51(61) 52(62) 58(63) 59(64) 60(65) 56(66) 57(67) 38(68) 39(69) 40(70) 36(71) 37(72) 43(73)
44(74) 45(75) 41(76) 42(77) 23(78) 24(79) 25(80) 21(81) 22(82) 68(83) 69(84) 70(85) 66(86) 67(87) 50(88) 48(89)
46(90) 49(91) 47(92) 73(93) 77(94) 72(95) 74(96) 71(97) 33(98) 34(99) 35(100) 31(101) 32(102) 98(103) 99(104)
100(105) 96(106) 97(107) 18(108) 19(109) 20(110) 16(111) 17(112) 28(113) 29(114) 30(115) 26(116) 27(117) 80(118)
75(119) 79(120) 76(121) 78(122) 93(123) 94(124) 95(125) 91(126) 92(127) 83(128) 84(129) 85(130) 81(131) 82(132)
88(133) 89(134) 90(135) 86(136) 87(137) 8(138) 9(139) 10(140) 6(141) 7(142) 63(143) 64(144) 65(145) 61(146) 62(147)
13(148) 14(149) 15(150) 11(151) 12(152) 3(153) 4(154) 5(155) 1(156) 2(157)

A reader can check this with a few lines of code, or by hand for any sample of classes: each a(m) has trace
{a, a + m, a + 2m, …} ∩ [1, 225], and the traces must partition [1, 225]. For example, 71(97) has trace {71, 168},
and 71 ≤ 97, 168 + 97 = 265 > 225. This list equals, as a set of congruences, the committed certificate
`results/P05/mps1_construction/certs_explicit/irdcs_n225_t5.json`; it was regenerated on 2026-10-03 from the formulas
of this manuscript by a short standard-library script written from this text, which also re-checked Theorem M for
every admissible t < 400 and for t = 1 **[certified; same-model caveat]**.
