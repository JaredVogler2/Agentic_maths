# MPS open problem (1): an explicit IRDCS family with minimum modulus → ∞

Scheduled run, 2026-10-02 (session `session_01QqUN5gzN9GHQqX4A4FHaJ3`). P05 side result; the frozen P05 package is
unchanged. Status: **`PROOF_DRAFT` + `VERIFIED_FINITE_RESULT`**. The proof below is complete and elementary, but it has
had no human review. An adversarial agent audit (fresh context, own implementation) found no mathematical error; see "Verification". Artifacts:
`results/P05/mps1_construction/` (generator `explicit_k45.py`, plan check `coarse_check_k45.py`, certificates
`certs_explicit/`, search code that found the plan).

## Statement

An IRDCS of [1, n] is a set of congruence classes a (mod m) with pairwise distinct moduli m ≥ 2, such that every
x in [1, n] lies in exactly one class and every class contains at least two points of [1, n].

**Theorem M.** Let t ≥ 5 with gcd(t, 6) = 1, and h = (t − 1)/2. There is an IRDCS of [1, 45t] in which every class has
2 or 3 points and the moduli are exactly the integers in [12t − h, 31t + h]. In particular its minimum modulus is
(23t + 1)/2.

**Corollary (MPS open problem (1)).** The minimum modulus of an IRDCS can be arbitrarily large. For n = 45t the
construction has n / (minimum modulus) = 90t/(23t + 1) < 90/23 ≈ 3.913. Theorem LB (Lean-verified, `lean/P05LB/`)
shows that every IRDCS of [1, n] has a modulus m with 120m ≤ 31(n + 1) + 260, so n/m ≳ 3.871. The best linear
rate is therefore between 1/3.913 and 1/3.871 (for these lengths).

Myerson, Poon and Simpson asked question (1) in 2007/2009. Emanuel's thesis (2011) and the repository's least-length
table (minimum modulus up to 95) give only finitely many cases. The quick web searches of 2026-10-02 found no
answer. A full novelty audit is still to be done; see "Open items".

## Notation

K = 45, n = Kt, N = n + 1. P(b, o) = bt + 1 + o for all integers b, o (offsets outside [0, t) are used for the
smeared thirds). Block b (0 ≤ b < K) is {P(b, o) : 0 ≤ o < t}. For an integer
c, I(c) = [ct − h, ct + h]; these intervals are pairwise disjoint for distinct c.

**Fact 0.** A progression a, a + d, …, a + (m − 1)d in [1, n] (m ≥ 2) is the full residue class a (mod d) of [1, n]
iff a ≤ d and a + md ≥ N. The mirror μ(x) = N − x maps [1, n] onto itself and full classes to full classes with the
same modulus; μ(P(b, o)) = P(K − 1 − b, t − 1 − o).

## Gadgets

**Lemma 1 (pair block, Z-type).** Let 0 ≤ X < Y < K with Y ≥ 2X + 1 and 2Y − X ≥ K + 1, and let π(j) = (2j + 1) mod t.
Then the t pairs {P(X, j), P(Y, π(j))} (0 ≤ j < t) are full classes, they partition blocks X ∪ Y, and their moduli are
exactly I(Y − X).
*Proof.* δ(j) = π(j) − j equals j + 1 for j < h, −h for j = h and j + 1 − t for j > h, so δ is a bijection onto
[−h, h], and the moduli are (Y − X)t + δ(j). The condition a ≤ d reads (Y − 2X)t ≥ 1 + 2j − π(j); the right side is
0 for j < h and t otherwise, so Y ≥ 2X + 1 suffices. The condition 2y − x ≥ N reads (2Y − X − K)t + 2π(j) − j ≥ 0,
which holds because (2Y − X − K)t ≥ t > j. ∎

**Lemma 2 (pair block, W-type).** If 2Y − X ≥ K and Y ≥ 2X + 2, the mirror μ of the Z-type block on
(K − 1 − Y, K − 1 − X) is a partition of blocks X ∪ Y into full pairs with moduli exactly I(Y − X). (The two
conditions are those of Lemma 1 for the mirrored blocks.) ∎

**Lemma 3 (queens triple block).** Let 2D ≥ S + 1, S + 2D ≥ K + 1, S ≥ D and S + D ≤ K − 2. For 0 ≤ j < t put
d_j = Dt − h + j and s_j = P(S, ρ(j)) with ρ(j) = 2j mod t. Then the triples (s_j − d_j, s_j, s_j + d_j) are full
classes with moduli exactly I(D); the middles are block S; the firsts are block S − D; the thirds are
P(S + D, o_j) with o_j = ρ(j) + j − h.
*Proof.* ρ(j) − j equals j for j ≤ h and j − t for j > h, a bijection onto [−h, h]; so s_j − d_j = P(S − D, h + ρ(j) − j)
runs over block S − D. First ≤ modulus: (S − 2D + 1)t + (ρ(j) − 2j) ≤ 0, true because ρ(j) − 2j ∈ {0, −t}. Third +
modulus ≥ N: (S + 2D − K)t − (t − 1) + ρ(j) + 2j ≥ 0, true because S + 2D − K ≥ 1. Third ≤ n: o_j ≤ 2t − 3 − h and
S + D ≤ K − 2. ∎

**Thirds pattern.** o_j = 3j − h for j ≤ h and 3j − t − h for j > h, so −h ≤ o_j ≤ 2t − 3 − h, and o_j ≡ 3j − h
(mod t) runs over all residues once (3 ∤ t). Let lo = {o_j + t : o_j < 0}, mid = {o_j : 0 ≤ o_j < t},
hi = {o_j − t : o_j ≥ t}; they partition [0, t). Directly from the formula:
* t = 6k + 1 (h = 3k): lo = {h + 1 + 3i : 0 ≤ i < k}, hi = {1 + 3i : 0 ≤ i < k};
* t = 6k + 5 (h = 3k + 2): lo = {h + 1 + 3i : 0 ≤ i ≤ k}, hi = {3i : 0 ≤ i ≤ k}.

(`explicit_k45.py` asserts these closed forms against the definition of o_j for every t it builds; it was run for every admissible t ≤ 999.)

**Lemma 4 (runs).** Suppose triple blocks as in Lemma 3 have thirds windows S + D equal to s, s + 1, …, e (each once,
e ≥ s + 1). Then the thirds occupy exactly: lo in block s − 1; mid ∪ lo in block s; all of blocks s + 1, …, e − 1;
hi ∪ mid in block e; hi in block e + 1. So the free points of blocks s − 1, …, e + 1 are
([0, t) \ lo) in s − 1, hi in s, lo in e, and ([0, t) \ hi) in e + 1 (as offsets): 2t points in all.
*Proof.* Block b receives mid from window b, lo from window b + 1 and hi from window b − 1. ∎

**Lemma 5 (run absorber).** Let B = ([0, t) \ lo) ∪ (hi + t) and T′ = lo ∪ (([0, t) \ hi) + t). Then B ⊔ T′ = [0, 2t).
Let σ reverse each of the four intervals [0, a₁), [a₁, t), [t, a₃), [a₃, 2t), where (a₁, a₃) = (h, t + h + 1) if
t ≡ 1 (mod 6) and (h + 1, t + h) if t ≡ 5 (mod 6). With D(y) = y − σ⁻¹(y), the values D(y) for y ∈ B are exactly
[−h, h], each once, and the same holds for y ∈ T′.
*Proof (t ≡ 1).* On a reversed interval [a, b − 1], D(y) = 2y − (a + b − 1). On [0, h − 1] D takes the values
−h + 1, …, h − 1 in steps of 2, and on [h, 2h] the values −h, …, h in steps of 2; so D([0, t)) = [−h, h] once each.
In the same way D([t, 2t)) = [−h, h] once each. Since lo ⊂ [h, 2h] and hi + t ⊂ [t, t + h],
D(h + 1 + 3i) = 2 − h + 6i = D(t + 1 + 3i). So exchanging lo for hi + t does not change the multiset of D-values:
D(B) = D([0, t)) and D(T′) = D([t, 2t)). *(t ≡ 5.)* Same computation with the other cuts: D(lo_i) = 1 − h + 6i =
D(hi_i + t). ∎

**Absorbing a run.** Take low blocks X, X + 1. Pair P(X, 0) + x with P(s − 1, 0) + σ(x) if σ(x) ∈ B, and with
P(e, 0) + σ(x) if σ(x) ∈ T′ (0 ≤ x < 2t). By Lemma 4 the targets are exactly the free points of the run; by Lemma 5
the moduli are exactly I(s − 1 − X) ∪ I(e − X). Every pair is a full class whenever s − 1 ≥ 2X + 4 and
2(s − 1) − X − 2 ≥ K: then every low point x ≤ (X + 2)t and every high point y ≥ (s − 1)t + 1 satisfy 2x ≤ y and
2y − x ≥ N, which is Fact 0 for pairs.

## The plan (K = 45)

| object | blocks | coarse difference c |
|---|---|---|
| Z-type pair blocks (X, Y) | (0,31) (1,29) (2,32) (3,25) (5,28) (6,26) (12,41) (13,30) (16,42) (17,44) (18,43) (19,40) | 31 28 30 22 23 20 29 17 26 27 25 21 |
| W-type pair block | (9,27) | 18 |
| triple blocks (S, D) → firsts S − D, window S + D | (20,16)→4,36; (21,14)→7,35; (22,12)→10,34; (23,15)→8,38; (24,13)→11,37 | 16 14 12 15 13 |
| run [34, 38] absorbed by low blocks 14, 15 | 33, 34–38, 39, 14, 15 | 19, 24 |

`coarse_check_k45.py` prints every inequality of Lemmas 1–5 for these objects (all hold) and checks that the blocks are
used exactly once and that the coarse differences are distinct: they are exactly 12, 13, …, 31.

*Proof of Theorem M.* By the lemmas every class is a full class with 2 or 3 points, the classes partition the 45
blocks, and the moduli of an object with coarse difference c fill I(c) exactly. The coarse differences are the 20
distinct integers 12, …, 31, so the moduli are pairwise distinct and form [12t − h, 31t + h]. ∎

## Verification

* `explicit_k45.py` (standard library only, no solver) builds the cover from the formulas above and checks the literal
  definition for every admissible t ≤ 999 and for t = 1001, 2003 (`explicit_k45_check_5_999.log`): 20t classes,
  minimum modulus (23t + 1)/2 and maximum 31t + h every time.
* All three independent P05 verifiers (`verifiers/p05_verify.py`, `p05_verify.c`, `p05_verify_rs`) accept the
  certificates for every admissible t ≤ 199 and t = 1001 (67 files, generated during the run), with `--min-modulus`
  set to the claimed value. The committed sample `certs_explicit/` (t = 5, 7, 11, 13, 17, 19, 25, 49, 97) was
  re-checked, see `certs_explicit/VERIFY.log`.
* Agent red-team (`research/P05_MPS1_REDTEAM_2026-10-02.md`): every lemma and plan inequality re-derived by hand;
  an implementation written only from this document (`results/P05/mps1_construction/redteam/indep_check.py`) checks the
  definition for all 166 admissible t ≤ 500 and agrees class-by-class with `explicit_k45.py` for t ≤ 301; negative
  controls fail as expected. Two cosmetic issues were fixed.
* Same-LLM caveat: the construction, the proof and all checkers were written by instances of the same model.

## How it was found (for the reviewer)

`research/P05_MPS1_EXPLORATION_2026-10-02.md` §6 describes the search: blow up a "coarse" cover on K blocks by a
factor t. Pairs blow up exactly (Lemma 1). Triples cannot: if firsts, middles and thirds were all whole blocks, then
α + γ = 2σ for permutations α, γ, σ of [0, t), and Cauchy–Schwarz forces α = γ, so all moduli would coincide. The
thirds are therefore smeared over three blocks. Consecutive windows cancel the smear except at the two ends of a run
(Lemma 4), and the two ends are absorbed by two low blocks with two full moduli intervals (Lemma 5; the four-reversal
form was found by maximizing regularity with CP-SAT and then proved). The plan itself was found by CP-SAT
(`coarse6.py`; plans for K = 45, 46, 49, 50, 53, 54, 57, 58 in `plans/`).

## Open items

1. Human expert review (an agent red-team found no error: `research/P05_MPS1_REDTEAM_2026-10-02.md`).
2. Novelty: full literature audit for MPS (1) (MPS 2007/2009, Emanuel 2011/2012, later citing papers, MathOverflow
   462981).
3. Lean formalisation (the statement is parametric in t; the gadget lemmas are linear arithmetic over ℤ).
4. Lengths n not of the form 45t, and the best constant: other plans (K = 46, 49, …) give other lengths; combined with
   Conjecture C23 this suggests every large n.
