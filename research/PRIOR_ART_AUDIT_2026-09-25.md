# Web-enabled prior-art audit, 2026-09-25: P05 and P04

**Session:** repository-review session, branch `claude/gracious-meitner-rgc4mg`, 2026-09-25, about 08:55–09:40 UTC,
with open web access. This is the first audit in the repository that could read the primary sources in full.

**Why.** It resolves the P05 blockers recorded in `RESEARCH_STATUS.md` and in `research/P05_PAPER_DRAFT.md` §3.5:
* Myerson–Poon–Simpson (2009) had not been re-read against a secondhand claim about divisibility by 3;
* Emanuel's thesis and the MathOverflow page had not been read in full.

It also runs the openness and novelty check that P04 never had (`results/P04/REPORT.md` §2).

**Labels** follow `prompts/00_VERIFICATION_PROTOCOL.md` and `prompts/00_NOVELTY_AND_OPENNESS_GATE.md`. Nothing here is
`SOLVED`, and no mathematical claim of P05 or P04 is withdrawn. The findings change **prior-art** labels only.

---

## 0. Findings

| # | finding | consequence | label |
|---|---|---|---|
| F1 | Myerson–Poon–Simpson (MPS) give an IRDCS of length 129 with **every modulus divisible by 3**: Open Problem (3) of the 2009 paper and Open Problem (5) of their IWOCA 2007 paper. It is built from two IRDCS of length 43 with disjoint modulus sets plus S(3,0). They ask whether every k is possible, noting that doubling gives k = 2. | The secondhand caveat of `research/P05_PAPER_DRAFT.md` §3.5 is **confirmed**. For Theorem C (all moduli divisible by 3), existence for some n is prior art (2007/2009), and so is the one-step three-lane construction. The all-n statement (98 <= n <= 107 and n >= 109) and the characterisation are not in these sources. | `PARTIAL_PRIOR_ART` (Theorem C) |
| F2 | Emanuel's 2011 thesis (§2.4.0.1) repeats the construction. It reports that the smallest pair of equal-length IRDCS with disjoint modulus sets has length 33, which gives n = 99. | M3(99) was known in 2011. This agrees with `research/P05_M3_THEOREM.md` Prop. 6.2: (33, 33) is the only admissible pair of nearly equal lengths <= 33. M3(98) (lanes 33, 33, 32) is not in the thesis. | prior art |
| F3 | No source states that **every** n >= 17 has an IRDCS with minimum modulus >= 3, or anything implying it. The sources checked are MPS 2007, MPS 2009, Emanuel 2011, Emanuel 2012 and MathOverflow. MPS reach every n >= 17 only through doubling, which uses modulus 2. Their minimum-modulus->=3 constructions cover special lengths only: 27·3^k (the "good IRDCS" family) and 129 (Open Problem (3)). Emanuel's Chapter 5 studies the *least* length for each minimum modulus M. | **P05 Main Theorem: no prior statement found.** | `NO_PRIOR_STATEMENT_FOUND_2026-09-25` |
| F4 | Emanuel 2011 §2.4.0.2 asks whether there is an N such that every n >= N has an IRDCS whose sequence of moduli contains the consecutive moduli 9, 6, 3. The P05 construction gives such an IRDCS for **every n >= 327** (§4). | Emanuel's question is answered with N <= 327, conditional on (H) of `research/P05_PROOF.md`. | `PROOF_DRAFT` (new observation; novelty unverified) |
| F5 | MathOverflow 462981, answer 499017 (G. Myerson, community wiki), fetched 2026-09-25: last edit 2026-08-17. Q1 and Q2 are stated with no solution. Q3 (moduli divisible by 4) was answered 2026-08-09, and the heft question was updated 2026-08-16. | Q1 (P04) and Q2 (P05) are publicly open. | `OPEN_CONFIRMED_AS_OF_2026-09-25` |
| F6 | Citation search. Semantic Scholar: MPS 2009 is cited once (by Emanuel 2012), and Emanuel 2012 not at all. OpenCitations (COCI) and OpenAlex: no citations of either. arXiv search for "restricted disjoint covering": no results. Web search: no later work on IRDCS minimum modulus. | No later literature found. The indexes miss theses and workshop proceedings, which is why both were read directly. | – |
| F7 | Emanuel 2011 Chapter 4 says that "an exhaustive search has thus far shown that there are no IRDCS with minhits ≥3 for lengths up to and including 105". It also gives a positional constraint and order bounds for minhits 3. | P04's finite non-existence result is prior art for n <= 105. P04's new part is n = 106..108 (two code bases) and 109..114 (one), together with the first multi-solver re-verification, including checked SAT proofs for n <= 84. | prior art (P04) |

---

## 1. Sources read

Every file was fetched on 2026-09-25 and hashed on receipt.

| source | where | read | SHA-256 of the file read |
|---|---|---|---|
| G. Myerson, J. Poon, J. Simpson, *Incongruent restricted disjoint covering systems*, Discrete Math. 309 (2009) 4428–4434, DOI 10.1016/j.disc.2009.02.002 [MPS09] | authors' preprint (TeX output 2007-05-22, 11 pp.), <https://core.ac.uk/download/195642612.pdf> | in full | `d79a8c029c5baa365101c11293d1cc9d18e7eacf058386cefcf0a3cfdcaee8d7` |
| G. Myerson, J. Poon, J. Simpson, *Computing incongruent restricted disjoint covering systems*, Proc. IWOCA 2007, pp. 137–142 [MPS07] | full proceedings, <https://www.mimuw.edu.pl/~rytter/MYPAPERS/IWOCA2007.pdf> | the paper in full | `95bcb011528bce6b3b732bdf80cd9078e836551f255c3ea0b27b03816baff094` (proceedings) |
| P. R. Emanuel, *Covering systems*, PhD thesis, Macquarie University, 2011 [Ema11] | figshare, DOI 10.25949/19441907: `01front.pdf`, `02whole.pdf` (229 pp.) | contents, §2.1, §2.4, Ch. 4, Ch. 5 (text), App. A.2; full-text searches for divisibility, least or minimum modulus, "all lengths", minhits | `0f62b85e8180916614251538b96b8308c3ae8e1247b1facf70ee700b97068a52`, `0d1f003a77a02f33a58705c90ca590c86dd27db8052741bf3c3f8b6084a980c8` |
| MathOverflow question 462981 [MO] | <https://mathoverflow.net/questions/462981> (HTML at 09:01 UTC) | answers 499014 and 499017, with their comments | `72ee0ca94737b6f6e05e7602d28d9cee5b1c361b23205013f3b2bf47c0f249e0` |
| citation indexes | Semantic Scholar Graph API, OpenCitations COCI, OpenAlex; arXiv search; WebSearch | queries in §6 | – |

**Not read in this audit:**
* The journal PDF of MPS09. [Ema11] cites the journal version for the length-43 pair and the divisibility question
  (§2.4.0.1, reference [23] = Discrete Math. 309 (2009) 4428–4434). So Open Problem (3) is in the published paper.
* P. R. Emanuel, *Odd incongruent restricted disjoint covering systems*, Integers 12 (2012). The audit of
  2026-09-23 (`research/P05_WEB_PRIOR_ART_AUDIT_2026-09-23.md`) read it in full.

---

## 2. MPS07 and MPS09

* **Doubling** (MPS09 §2). If A = {S(m_i, a_i)} is an IRDCS on [1, n], then {S(2m_i, 2a_i)} ∪ {S(2, 1)} is an IRDCS
  on [1, 2n + 1]. Removing the end 2s gives lengths 2n and 2n − 1. Theorem 2.1 (every length > 16) follows by
  iterating. Every modulus of a doubled system is even: this is the "k = 2" case.
* **Least modulus** (MPS09 §2, end). The best example is a length-47 IRDCS with least modulus 10. As printed, the class
  list omits S(31, 15); with it, the system is valid (checked, Appendix A). They add: "One can also ask whether an
  IRDCS exists in which no modulus is even, or in which no modulus is divisible by any of the first k primes."
* **Good IRDCS** (MPS09 §3). A good IRDCS on [1, n] yields one on [1, 3n], built from four sets of classes:
  * A = {S(3, 0)};
  * B: the original classes, except the class of 1, lifted into the lane of residue 1 mod 3;
  * C: classes with moduli 3·2^i on the lane of residue 2 mod 3;
  * D: two classes with moduli ≡ 1 and 2 (mod 3), both larger than 2n.

  The worked example n = 27 → 81 is valid, with minimum modulus 3 (Appendix A). Iterating gives minimum modulus >= 3
  at the lengths 27·3^k. Not every modulus is divisible by 3.
* **Open Problem (3) of MPS09 = Open Problem (5) of MPS07.** Two IRDCS of length 43 with disjoint modulus sets:

  {S(24,1), S(2,2), S(4,3), S(36,5), S(12,9), S(16,13), S(20,17)} and
  {S(25,1), S(33,2), S(7,3), S(8,4), S(9,5), S(21,6), S(18,7), S(13,8), S(10,9), S(11,11), S(27,13), S(15,15),
  S(26,16), S(19,18)}.

  "Generally", two IRDCS on [1, n] with disjoint modulus sets give {S(3m_i, 3a_i + 1)} ∪ {S(3n_i, 3b_i + 2)} ∪
  {S(3, 0)}, "an IRDCS for [1, 3n] in which every modulus is divisible by 3". The question follows: "does an IRDCS
  exist with every modulus divisible by k for any value of k? Doubling produces one for k = 2 and the example above
  for k = 3" (MPS09 wording).

  Checks (Appendix A):
  * the 2009 preprint prints the last class of the second system as S(2, 1). This is a typo for S(19, 18), which is
    what MPS07 prints. With S(19, 18) both systems are IRDCS of length 43 with disjoint modulus sets;
  * the printed lift is exact on [4, 132], because it uses 0-based lanes. It is a translate of an IRDCS on [1, 129];
  * the 1-based lift {S(3m, 3a − 2)} ∪ {S(3m′, 3b − 1)} ∪ {S(3, 0)} is exact on [1, 129], and every modulus is divisible
    by 3.
* **Open Problem (4) of MPS09 = Open Problem (6) of MPS07:** "Do analogous systems exist in which each congruence is
  satisfied at least k times for values of k exceeding 2?" This is P04's question (MathOverflow Q1).
* **Scope.** MPS give no construction with minimum modulus >= 3 for every length. The three-lane construction needs two
  IRDCS of the same length n with disjoint modulus sets, and gives the single length 3n.

## 3. Emanuel 2011 (thesis)

* **§2.4.0.1 "Moduli Divisibility".** It repeats the MPS question and construction. It adds that "the smallest
  examples are for length 33 IRDCS", in compact notation:
  * 24, 2, 16, 8, 10, 22, 12, 18;
  * 21, 17, 11, 4, 6, 25, 14, 9, 23, 13, 15.

  This gives an all-divisible-by-3 IRDCS of length 99.
* **§2.4.0.2.** A recap of good IRDCS, then a new question. "Any IRDCS with 963 somewhere in its alternate notation
  looks like …" (a periodic pattern). The thesis asks "whether there exists some N such for all n ≥ N there exists a
  length n IRDCS using this 963 construction." See §4.
* **§2.4.0.3.** An even IRDCS without modulus 2 splits into two IRDCS with disjoint modulus sets, of lengths (n, n) or
  (n, n + 1). The first example has n = 66. This is the q = 2 case of the lane decomposition in
  `research/P05_M3_THEOREM.md` (Lemma 3(c) and §7.2, where it was expected to be folklore).
* **Chapter 4 (minimum hits 3 and higher).** Three results:
  * exhaustive search finds no IRDCS with minhits >= 3 for n <= 105;
  * a constraint on the "primary positions" of the author's backtracking search: (n+2)/3 <= x <= (2n+1)/3;
  * order bounds t <= ⌊(31n + 111)/100⌋ for minhits 3, and about 0.218n + 1.915 for minhits 4.

  Theorems A, B, B6 and C of P04 (a modulus <= n/5 or <= n/6, and the 2t + P bound) do not appear, although the
  hit-counting over the modulus ranges (n/(k+1), n/k] is related.
* **Chapter 5 (large minimal modulus).**
  * The least length with minimum modulus M, for M = 3..15: 11, 17, 18, 22, 26, 30, 34, 37, 41, 45, 49, 53, 57.
  * Conjecture 5.1: length 4M − 3 for all large M.
  * Lemma 5.1: n >= 2M + 6.
  * A manual method gives examples up to M = 40, and M = 50.

  Nothing states existence for every length.
* **MathOverflow.** The 2026-08-16 update of the answer records that Emanuel computed every cover of length up to 50.

## 4. The 9, 6, 3 observation (F4)

**Observation** (`PROOF_DRAFT`, conditional on (H) of `research/P05_PROOF.md`). For every n >= 327, the cover M3(n)
constructed in `research/P05_PROOF.md` §7 has classes of moduli 9, 6 and 3 at three consecutive positions x, x + 1,
x + 2, with x ∈ {1, 7, 13}. So its alternate notation contains the run 9, 6, 3.

*Proof.* Let n >= 327, ℓ₁ = ⌈n/3⌉ and ℓ₂ = ⌊(n+1)/3⌋, so ℓ₁, ℓ₂ >= 109. Then
M3(n) = {(3,3)} ∪ lift_{3,2}(N3(ℓ₂)) ∪ lift_{3,1}(M3(ℓ₁)).

1. Since ℓ₂ >= 82, N3(ℓ₂) = {(1,2)} ∪ 2·N3(⌊ℓ₂/2⌋) contains (1, 2). Its lift is (3·1 − 1, 3·2) = (2, 6).
2. M3(ℓ₁) contains a class (c, 3) of modulus 3:
   * if ℓ₁ >= 327, it contains (3, 3) by construction;
   * if 109 <= ℓ₁ <= 326, the base certificate has one. All 218 files `results/P05/base/M3/n0109.json` … `n0326.json`
     were checked; `research/P05_M3_THEOREM.md` §7.1 records the same check.

   Its lift is (3c − 2, 9), with a := 3c − 2 ∈ {1, 4, 7}. It is the only class of modulus 9, since moduli are distinct.
3. Put x = 1, 7 or 13 for a = 1, 7 or 4 respectively. Then:
   * x ≡ a (mod 9);
   * x + 1 ≡ 2 (mod 6);
   * x + 2 ≡ 0 (mod 3);
   * x + 2 <= 15 <= n.

   The classes of a cover partition [1, n], so positions x, x + 1, x + 2 lie in the classes (a, 9), (2, 6) and (3, 3).
   ∎

**Computation** (Appendix B). For every 327 <= n <= 20000, the constructed cover passes a literal partition check and
satisfies the argument. For 17 <= n <= 326, 305 of the 310 constructed covers (direct certificates or bases) contain no
run 9, 6, 3. With the current certificates, N = 327 is what the construction gives. A smaller N would need new
certificates.

**Scope.** The question appears only in the thesis. No citing work was found (F6), so whether it was answered
elsewhere is unknown.

## 5. Consequences and recommended wording

The P05 and P04 files belong to their sessions, so this audit does not edit them. It recommends the following.

**P05** (`research/P05_PROOF.md`, `research/P05_M3_THEOREM.md`, `research/P05_PAPER_DRAFT.md`,
`results/P05/2026-09-24_candidate/`):
* **Main Theorem** (minimum modulus >= 3 for every n >= 17): prior-art status `NO_PRIOR_STATEMENT_FOUND_2026-09-25`.
  The bibliographic part of the pending review is done; the novelty label can become
  `APPARENTLY_NOVEL_PENDING_EXPERT_REVIEW`.
* **Theorem C / Theorem M3** (every modulus divisible by 3): `PARTIAL_PRIOR_ART`.
  * Existence is known at n = 129 [MPS07, MPS09] and at n = 99 [Ema11].
  * The three-lane step (S(3,0) plus two lanes with disjoint modulus sets) is MPS's.
  * Not found anywhere: the statement for every n >= 109 and for 98 <= n <= 107, and the characterisation
    "exactly n >= 98, n ≠ 108".
* **Credit for the method.** Doubling [MPS09 §2] and the mod-3 three-lane step [MPS07, MPS09] are due to MPS. The step
  that seems to be new is the pair of 3-adic families N3/M3. They are closed under the two steps, which turns the
  one-shot construction into an induction over every length.
* **`research/P05_PAPER_DRAFT.md` §3.5:** replace the secondhand caveat by citations of MPS07 Open Problem (5), MPS09
  Open Problem (3), and [Ema11] §2.4.0.1–§2.4.0.3. §4 above could be added as a remark.
* **Openness:** Q2 is publicly open as of 2026-09-25 (F5).

**P04** (`results/P04/REPORT.md` §2 and §3(a)):
* Cite [Ema11] Ch. 4 for "no IRDCS with minhits >= 3 for n <= 105". Present P04's finite result as an independent
  multi-solver re-verification of that range, plus an extension to n <= 108 (two code bases) and n <= 114 (one).
* Compare the positional lemma with Emanuel's primary-position constraint. Theorems A, B, B6 and C were not found in
  the sources read.
* **Openness:** Q1 has been open since MPS07/MPS09 and is still open on MathOverflow as of 2026-09-25 (F5).

## 6. Reproduction

Fetch commands, as run:

```sh
curl -sSL -o mps2009.pdf https://core.ac.uk/download/195642612.pdf
curl -sSL -o iwoca2007.pdf https://www.mimuw.edu.pl/~rytter/MYPAPERS/IWOCA2007.pdf       # paper on pp. 137-142
curl -sS https://api.figshare.com/v2/articles/19441907                                  # file list of the thesis
curl -sSL -o emanuel_02whole.pdf https://ndownloader.figshare.com/files/34541747
curl -sSL -o emanuel_01front.pdf https://ndownloader.figshare.com/files/34541744
curl -sSL -o mo462981.html https://mathoverflow.net/questions/462981
```

Text was extracted with PyMuPDF 1.28.2. The citation queries were:
* `https://api.semanticscholar.org/graph/v1/paper/DOI:<doi>/citations`;
* `https://opencitations.net/index/coci/api/v1/citations/<doi>`;
* `https://api.openalex.org/works/doi:<doi>`;

each for `10.1016/j.disc.2009.02.002` and `10.1515/integers-2012-0038`. The arXiv search was
`https://arxiv.org/search/?query="restricted disjoint covering"&searchtype=all` (0 results; "IRDCS" matches only
astronomy papers on infrared dark clouds).

Scripts (Python 3.11, standard library only; run from the repository root):

| script | output |
|---|---|
| Appendix A, `mps_check.py` | every example of §2 checked as stated |
| Appendix B, `check_963.py 20000` | `M3 bases (109..326) with a modulus-3 class: 218 / 218`; `n in [17,20000] whose constructed cover lacks 9,6,3: 305; largest: 326`; `structural argument holds for every n in [327,20000]: True` |

## Appendix A. `mps_check.py`

```python
"""Check the examples of Myerson-Poon-Simpson (preprint of Discrete Math. 309 (2009)) by the definition.
S(m, a) = {x : x = a mod m}. A system is an IRDCS on [1,n] iff moduli distinct (>=2), every x in [1,n]
in exactly one class, every class >= 2 points of [1,n]."""
def check(n, classes):
    mods = [m for m, a in classes]
    cnt = [0] * (n + 1); hits = []
    for m, a in classes:
        h = 0
        for x in range(1, n + 1):
            if (x - a) % m == 0:
                cnt[x] += 1; h += 1
        hits.append(h)
    bad = [x for x in range(1, n + 1) if cnt[x] != 1]
    return dict(distinct=len(set(mods)) == len(mods), min_mod=min(mods), exact=not bad,
                uncovered_or_multi=bad[:8], min_hits=min(hits))

ex11 = [(6, 1), (9, 2), (3, 0), (4, 0), (5, 0)]
ex47 = [(26, 1), (30, 2), (10, 3), (17, 4), (12, 5), (24, 6), (19, 7), (14, 8), (11, 9), (15, 10), (13, 11),
        (16, 12), (21, 14), (18, 16), (29, 18), (20, 19)]
ex27 = [(19, 1), (13, 2), (9, 3), (5, 4), (6, 5), (10, 6), (11, 7), (17, 8), (12, 10), (14, 13)]
A43 = [(24, 1), (2, 2), (4, 3), (36, 5), (12, 9), (16, 13), (20, 17)]
B43_as_printed = [(25, 1), (33, 2), (7, 3), (8, 4), (9, 5), (21, 6), (18, 7), (13, 8), (10, 9), (11, 11),
                  (27, 13), (15, 15), (26, 16), (2, 1)]
B43_fixed = B43_as_printed[:-1] + [(19, 18)]
print("Example 1.1  n=11 :", check(11, ex11))
print("length-47 example :", check(47, ex47))
print("length-47 example + S(31,15):", check(47, ex47 + [(31, 15)]))
print("Example 3.1  n=27 :", check(27, ex27))
print("P(3) set A  n=43  :", check(43, A43))
print("P(3) set B printed:", check(43, B43_as_printed))
print("P(3) set B, last class S(19,18):", check(43, B43_fixed))
mA, mB = {m for m, _ in A43}, {m for m, _ in B43_fixed}
print("modulus sets disjoint:", mA.isdisjoint(mB), sorted(mA), sorted(mB))
# Open Problem (3) construction on [1, 3n], n = 43. As printed: S(3m, 3a+1), S(3m', 3b+2), S(3,0).
n = 43
printed = [(3 * m, 3 * a + 1) for m, a in A43] + [(3 * m, 3 * a + 2) for m, a in B43_fixed] + [(3, 0)]
print("OP(3) as printed on [1,129]:", check(3 * n, printed))
# 1-based lane lift: x = 3t-2 (lane 1), x = 3t-1 (lane 2)
lifted = [(3 * m, 3 * a - 2) for m, a in A43] + [(3 * m, 3 * a - 1) for m, a in B43_fixed] + [(3, 0)]
r = check(3 * n, lifted)
print("OP(3) with 1-based lift on [1,129]:", r, "| every modulus divisible by 3:", all(m % 3 == 0 for m, _ in lifted))
# the printed formula is exact on the shifted interval [4, 3n+3] (0-based lanes); check that too
def check_iv(lo, hi, classes):
    cnt = {x: 0 for x in range(lo, hi + 1)}
    for m, a in classes:
        for x in range(lo, hi + 1):
            if (x - a) % m == 0: cnt[x] += 1
    return all(v == 1 for v in cnt.values())
print("OP(3) as printed is exact on [4,132]:", check_iv(4, 132, printed))
# Section 3 algorithm applied to Example 3.1 (n=27 -> 81): classes A,B,C,D as in the paper's worked example
A = [(3, 0)]
B = [(39, 4), (27, 7), (15, 10), (18, 13), (30, 16), (33, 19), (51, 22), (36, 28), (42, 37)]
C = [(6, 32), (12, 35), (24, 41), (48, 53)]
D = [(76, 1), (29, 29)]
print("Section 3 worked example on [1,81]:", check(81, A + B + C + D))
```

Output (2026-09-25):

```
Example 1.1  n=11 : {'distinct': True, 'min_mod': 3, 'exact': True, 'uncovered_or_multi': [], 'min_hits': 2}
length-47 example : {'distinct': True, 'min_mod': 10, 'exact': False, 'uncovered_or_multi': [15, 46], 'min_hits': 2}
length-47 example + S(31,15): {'distinct': True, 'min_mod': 10, 'exact': True, 'uncovered_or_multi': [], 'min_hits': 2}
Example 3.1  n=27 : {'distinct': True, 'min_mod': 5, 'exact': True, 'uncovered_or_multi': [], 'min_hits': 2}
P(3) set A  n=43  : {'distinct': True, 'min_mod': 2, 'exact': True, 'uncovered_or_multi': [], 'min_hits': 2}
P(3) set B printed: {'distinct': True, 'min_mod': 2, 'exact': False, 'uncovered_or_multi': [1, 3, 5, 7, 9, 11, 13, 15], 'min_hits': 2}
P(3) set B, last class S(19,18): {'distinct': True, 'min_mod': 7, 'exact': True, 'uncovered_or_multi': [], 'min_hits': 2}
modulus sets disjoint: True [2, 4, 12, 16, 20, 24, 36] [7, 8, 9, 10, 11, 13, 15, 18, 19, 21, 25, 26, 27, 33]
OP(3) as printed on [1,129]: {'distinct': True, 'min_mod': 3, 'exact': False, 'uncovered_or_multi': [2], 'min_hits': 2}
OP(3) with 1-based lift on [1,129]: {'distinct': True, 'min_mod': 3, 'exact': True, 'uncovered_or_multi': [], 'min_hits': 2} | every modulus divisible by 3: True
OP(3) as printed is exact on [4,132]: True
Section 3 worked example on [1,81]: {'distinct': True, 'min_mod': 3, 'exact': True, 'uncovered_or_multi': [], 'min_hits': 2}
```

## Appendix B. `check_963.py`

```python
"""Emanuel (2011), thesis Sec. 2.4.0.2: is there an N such that every length n >= N has an IRDCS whose alternate
notation contains the consecutive moduli 9, 6, 3?  Test the construction of research/P05_PROOF.md (bases N3 41..81,
M3 109..326, P 17..108) and the structural argument of the audit.  Run from the repository root."""
import json, sys
from functools import lru_cache
ROOT = "results/P05/base"
HI = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
def load(fam, n):
    return tuple(tuple(c) for c in json.load(open(f"{ROOT}/{fam}/n{n:04d}.json"))["classes"])
@lru_cache(None)
def N3(a):
    return load("N3", a) if a <= 81 else ((1, 2),) + tuple((2 * c, 2 * d) for c, d in N3(a // 2))
@lru_cache(None)
def M3(n):
    if n <= 326:
        return load("M3", n)
    return ((3, 3),) + tuple((3 * c - 1, 3 * d) for c, d in N3((n + 1) // 3)) \
        + tuple((3 * c - 2, 3 * d) for c, d in M3(-(-n // 3)))
def P(n):
    return load("P", n) if n <= 108 else M3(n)
def alt(n, C):  # alternate notation, with an exact-partition and >= 2 hits check
    s = [0] * (n + 1)
    for a, m in C:
        xs = range((a - 1) % m + 1, n + 1, m)
        assert len(xs) >= 2
        for x in xs:
            assert s[x] == 0
            s[x] = m
    assert all(s[1:])
    return s[1:]
def has963(seq):
    return any(seq[i:i + 3] == [9, 6, 3] for i in range(len(seq) - 2))
def structural(n):  # (3,3), (2,6), one modulus-9 class (a,9), a in {1,4,7}; then 9,6,3 at x, x+1, x+2
    C = set(M3(n))
    nine = [a for a, m in C if m == 9]
    if (3, 3) not in C or (2, 6) not in C or len(nine) != 1 or nine[0] not in (1, 4, 7):
        return False
    x = {1: 1, 7: 7, 4: 13}[nine[0]]
    return alt(n, M3(n))[x - 1:x + 2] == [9, 6, 3]
print("M3 bases (109..326) with a modulus-3 class:", sum(any(m == 3 for _, m in load("M3", n)) for n in range(109, 327)), "/ 218")
without = [n for n in range(17, HI + 1) if not has963(alt(n, P(n)))]
print(f"n in [17,{HI}] whose constructed cover lacks 9,6,3: {len(without)}; largest: {max(without) if without else None}")
bad = [n for n in range(327, HI + 1) if not structural(n)]
print(f"structural argument holds for every n in [327,{HI}]:", not bad)
```
