# PS-A01 red-team report — conjecture (2.34) on Birnbaum importance of Lin/Con/k/n:F systems

**Date:** 2026-09-27. **Author:** red-team subagent (adversarial replication, proof review, novelty audit).
**Order of work:** the replication (§2) was written from the problem statement only; the project files (`README.md`,
`PROOF_DRAFT.md`, `ATTACK_PLAN.md`, `verify/*`, `certificates/*`, `notes/*`, `DEEP_DIVES/PS-L032_*`) were read
only afterwards. Yao's thesis was read in full text (chapters 1–2) from the TRACE repository, PDF sha256
`4880fb38…45dd68`. Three files appeared in the project at 12:15 UTC, after my reading:
`verify/exact_threshold.py`, its outputs, and `certificates/exact_threshold_k3-12.json`. They were only spot-checked
(finding 10). Nothing here is peer reviewed and no human has checked it.
**Code and logs:** `RED_TEAM/PS-A01_replication/` (see its `README.md`). No project file was modified; no git command
that changes state was run.

## 1. Summary verdict

| item | verdict |
|---|---|
| (a) finite counterexamples, k = 3..40 | **Replicated independently.** All five named witnesses are strict reversals I_n(i) < I_n(j) at p = 1/2, confirmed by a counting DP that does not use the project's product formula. The smallest failing n for every k = 3..40 equals the project's certificates **under the reading n ≥ 2i**. |
| k = 3, n = 71 has no violation | **True under n ≥ 2i** (145 pairs checked). **False under i ≤ ⌈n/2⌉**, the reading Yao states in the same sentence: n = 71 fails with (i, j) = (36, 34), and the smallest failing n for k = 3 becomes 65. |
| (b) Theorem: (2.34) holds for k = 2 and fails for every k ≥ 3 and all large n | **The proof is correct in substance.** I found no FATAL error. The k ≥ 3 argument (Lemmas 2, 4–6, Theorem 1) is sound; Lemma 3 is correct but can be replaced by a two-line explicit formula. The k = 2 part is outside the conjecture's stated scope (2 < k < n/2) and already follows from known uniform patterns. |
| Interpretation of (2.34) | ≻c = strict BI inequality at p = 1/2 is **confirmed** from Yao 2011, p. 3. Strictness, F versus G, and a narrow "same k-interval" reading of i do not affect the disproof. The first-half convention (floor versus ceiling) changes 14 of the 38 smallest-n values. The original 2002 statement was **not read**. |
| Most serious open issue | Yao reports that Chang et al. (2002) computed k = 3..8 at n = 60, 70, …, 200. That grid contains 8,106 violating pairs under our reading. A plain double-precision computation finds every one of them, with no false flags, at n = 80–110 for k = 3 and n = 80–120 for k = 4. The project says floating-point studies could not see the failures; for k = 3 and 4 that explanation does not hold. So either Chang et al. did not test these pairs, used a tolerance, or stated (2.34) differently from Yao's restatement. Only the 2002 paper can settle this. |
| Novelty | `OPENNESS_UNCONFIRMED` (see `ACTIVE_PROJECTS/PS-A01_birnbaum_234/NOVELTY_AUDIT.md`). No prior-art collision was found in any source I could read, but the 2002 original, the 2012 journal version, and the 2012 Kuo–Zhu book chapter were all blocked. |

## 2. Independent replication

### 2.1 Method (derived before reading project code)

At p = 1/2 every state has weight 2^{−n}, and d/dp_i of p_i^{x_i}(1 − p_i)^{1−x_i} is 2x_i − 1. So
2^{n−1} I_n(i) = #{working states with x_i = 1} − #{working states with x_i = 0} =: D_n(i), an integer.
I computed D_n(i) three ways (`rt_bi.py`):

* **A (definition):** enumerate all 2^n states. For general p, R is multilinear, so the exact symmetric difference
  quotient in p_i equals the derivative (checked with two step sizes).
* **B (counting DP):** a transfer matrix over the current run of failures, with x_i forced to 1 or to 0. This uses no
  product formula.
* **C (closed form):** D_n(i) = 2 N(i−1) N(n−i) − N(n). Here N(m) counts binary strings of length m with no k
  consecutive zeros, so N(m) = F^{(k)}_{m+2}, the k-bonacci numbers.

Cross-validation (`rt_run_checks.log`):

* A = B = C on 680 cases (k = 2..6, n ≤ 16, all i).
* A = weighted DP for general p on 405 cases (p ∈ {1/2, 1/3, 4/5}).
* B = C on 670 larger cases.
* The symmetry I_n(i) = I_n(n+1−i) holds.
* The G system has the same BI as the F system at p = 1/2 (k = 2..4, n ≤ 13). This matters because Yao states (2.34)
  for "either F or G".

### 2.2 The named witnesses

Each witness was checked with method C and independently with method B; the two agree.

| (k, n, i, j = tk+1) | t | exact result | log10((I(j) − I(i))/I(j)) |
|---|---|---|---|
| (3, 72, 36, 34) | 11 | 2^{71}I(i) = 3055959636680796705 < 2^{71}I(j) = 3055959636680856699 (difference 59,994) | −13.71 |
| (4, 78, 39, 37) | 9 | strict reversal | −13.83 |
| (5, 96, 48, 46) | 9 | strict reversal | −15.97 |
| (12, 298, 149, 145) | 12 | strict reversal | −44.19 |
| (40, 3127, 1563, 1561) | 39 | strict reversal | −463.53 |

All five are strict, so the conjecture also fails in the non-strict form i ≽c tk+1.

### 2.3 Minimality and n = 71

* **k = 3 at n = 71, reading n ≥ 2i:** no violation. All 145 pairs (t ≥ 2, 3t+1 < i ≤ 35) satisfy i ≻c 3t+1. The
  smallest failing n is 72, found by both method C and the DP-only method B.
* **Smallest failing n for k = 3..40:** my scan agrees with all 38 project certificates under the reading n ≥ 2i
  (`rt_nmin_table.log`). Methods B and C agree for k = 3, 4, 5.
* **Failing sets are not always intervals.** For k = 11 (n ≥ 2i), n = 257..269 have no violation after n_min = 256.
  This fits the project's note that the k = 11 witness uses t = 11, where e(121) < 0.
  * No other gaps exist up to n_min + 3000 for k = 3..12, 13, 20, 30, 40, or up to n_min + 600 for the other k ≤ 40.
  * Under the ceiling reading, k = 3 has gaps at n = 66..70.
* **k = 2:** no violation for n ≤ 4000 under both readings.
* **Smallest t:** every violation for k = 3..12 and n ≤ 1200 has t ≥ 9 (`rt_min_t.log`).

### 2.4 Mutation tests (my checker)

Each of these perturbed witnesses is rejected, for the reason shown:

| mutant | rejected because |
|---|---|
| swap i and j | j is not of the form tk+1 |
| (3, 71, 36, 34) | i is outside the first half |
| (3, 71, 35, 34), (3, 72, 35, 34), (3, 72, 36, 31) | no violation |
| j ≢ 1 (mod k) | j is not of the form tk+1 |
| i > n/2 | i is outside the first half |
| t = 1 | t < 2 |
| k = 4: n = 77 or other j | no violation |
| k = 5: n = 95 or i = 47 | no violation |
| k = 12: n = 297 or j = 133 | no violation |
| k = 40: n = 3126 or i = 1562 | outside the first half, or no violation |
| k = 2 | no violation |

My initial mutant list also contained (3, 73, 36, 34). It is **not** rejected, because it is itself a violation: the
same pair also fails at n = 73. It is kept as a positive control.

## 3. Proof review (`PROOF_DRAFT.md`)

Lemma 0, (0.1), Lemma 1, Proposition 1, Lemma 2 (a)–(f), Lemma 4, Lemma 5, Lemma 6 and Theorem 1 were checked line by
line. The logical chain for k ≥ 3 is valid:

* roots of Φ(y) = y^{k+1} − 2y^k + 1;
* Rouché on |y| = 1 + ε;
* tangency of |y| = 1 and |y − 2| = 1 at y = 1;
* Pisot-type irreducibility;
* circle intersection giving at most one conjugate pair per modulus;
* the negative real root having the smallest modulus;
* w_j = (2 − φ)/(2 − y_j);
* step size |θ| < π/2 < 2π/3 forcing infinitely many visits to the arc where cos > 1/2;
* fixed j = tk+1 with e(tk) > 0, and i = ⌊n/2⌋ → ∞.

I also re-derived the Vajda-type identity and the parameter choice in Proposition 1: c = 2t+2, r = i−2t−1,
s = n−i−2t ≥ 2.

Severity scale: FATAL (claim false or proof irreparable), MAJOR (a headline statement is wrong or unsupported as
worded, or a scope issue a referee would reject), MINOR (a local error that is easy to fix), NOTE (presentation or
strengthening).

1. **MAJOR — The first-half convention decides the smallest-n numbers and the n = 71 statement.**
   * Yao 2011, p. 10 says: "the BI is discussed for the first half components i ≤ ⌈n/2⌉ … i.e., n ≥ 2i". The two
     halves of that sentence differ for odd n, where the middle component is admissible under ⌈n/2⌉ only.
   * The project silently adopts n ≥ 2i.
   * Under i ≤ ⌈n/2⌉, the smallest failing n drops for 14 of the 38 values of k: k = 3, 4, 5, 7, 11, 12, 14, 16, 20,
     28, 29, 30, 31, 32. Examples:
     * k = 3: n = 65, with i = 33 (the middle component) and j = 31 = 3·10+1; 2^{64}(I(j) − I(i)) = 8,126.
     * k = 4: n = 77.
     * k = 5: n = 95.
   * Under this reading, n = 71 fails for k = 3.
   * Theorem 1 is unaffected, because i = ⌊n/2⌋ is admissible under both readings. Proposition 1 also holds under both:
     for n = 2i − 1, s = i − 1 − 2t ≥ 1.
   * *Fix:* state the convention as a choice. Tabulate n_min under both readings (`rt_nmin_table.log`), and do not
     write "n = 71 has no violation" without the qualifier.

2. **MAJOR — The account of why the counterexamples were missed is not supported for k = 3 and 4.**
   * PROOF_DRAFT §3 says: "This is why floating-point grid studies did not detect the failures".
   * The deep dive says the gaps are "below double precision for k ≥ 5, which explains why grid studies in floating
     point could not see them".
   * Yao, p. 35, reports that Chang et al. (2002) computed k = 3..8, n ≤ 50 and n = 60, 70, …, 200.
   * On that grid there are 8,106 violating (t, i) pairs under our reading (`rt_float_detectability.log`).
   * A textbook double-precision computation finds all exact violations with no spurious flags for:
     * k = 3 at n = 80–110: 8, 25, 50, 83 violations;
     * k = 4 at n = 80–120.
     Gaps of about 2 × 10^{-14} are resolvable in double precision; for k ≥ 5, double precision is noisy.
   * So for k = 3 and 4 the stated explanation does not work. Either Chang et al. did not compare these pairs, used a
     print or tolerance threshold, or the original statement of (2.34) differs from Yao's restatement (for example, a
     restricted n- or t-range).
   * *Fix:* delete or qualify the explanation. Read Chang–Chen–Hwang (2002) before writing any history. See the
     residual risks in §6.

3. **MINOR — README says the first failing t is k − 1 for k ≥ 13.**
   * The README says: "for k ≥ 13 this t is k − 1". The project's own certificates and `lemma_checks_output.txt` give
     t = 13, 14, 15 for k = 13, 14, 15. In the computed range (k ≤ 41; t ≤ 40 was certified) the value equals k − 1
     exactly for 16 ≤ k ≤ 41. For k ≥ 42 it lies beyond the certified range.
   * *Fix:* change "k ≥ 13" to "16 ≤ k ≤ 41 (as computed)".

4. **MINOR — PROOF_DRAFT §3 persistence remark has exceptions.**
   * The remark says: "for every t in these positive runs, the failure I_n(⌊n/2⌋) < I_n(3t+1) holds for every n from
     its onset up to 600".
   * This is false for t = 37, 49, 62, 63 and 88. Each has e(3t) > 0, yet each has non-failing n just after onset:
     * t = 37: n = 227;
     * t = 49: n = 300, 301;
     * t = 62: n = 380;
     * t = 63: n = 383;
     * t = 88: n = 533.
     Source: `rt_interpretation_checks.log` part (D). The project's own probe prints "False" for these t.
   * The run "37/38..48 positive" should be 37..49 (e(147) ≈ +3·10^{-61}; mpmath, 200 digits, not certified).
   * *Fix:* restate exactly, or restrict to "for all n ≥ onset + 4".

5. **MINOR — Failing sets are not up-sets.**
   * For k = 11 (n ≥ 2i), n = 257–269 do not fail. For k = 3 (ceiling reading), n = 66–70 do not fail.
   * No project file claims "fails for all n ≥ n_min", but the manuscript must not either.
   * *Fix:* add one sentence and the gap lists.

6. **MINOR — Scope and credit for k = 2 and k = 1.**
   * Yao, p. 15: "The rest of this chapter investigates the BI patterns for the Lin/Con/k/n systems with 2 < k < n/2
     because the BI patterns for the cases of k ≤ 2 or n ≤ 2k have been completely identified". The conjecture list in
     §2.3 therefore concerns k ≥ 3.
   * Proposition 1 is correct. However, (2.34) for k = 2 follows at once from the known uniform k = 2 patterns in Yao's
     Lemma 1(ii), p. 11: 2t+1 ≻u 2t−1 and 2t ≻u 2t−1. Together these give i ≻u 2t+1 for all i > 2t+1 in the first
     half, which implies ≻c.
   * *Fix:* present Proposition 1 as a remark with that attribution. Word the corollary as "(2.34) fails for every
     k ≥ 3" and drop "holds for k = 2" from the headline. Mark the k = 1 remark as out of scope.

7. **NOTE — Lemma 3 can be simplified.**
   * With B(x) = 1 + x + … + x^{k−1} (which is what the generating function gives), partial fractions give
     C_j = y_j^{k−1}B(1/y_j)/ψ'(y_j).
   * Since y^k(y − 1) = y^k − 1 at every root, this equals **y_j^k / ψ'(y_j)**, which is nonzero because y_j ≠ 0.
   * C_1 > 0 because ψ'(φ) > 0.
   * The project's `lemma_checks.py` already uses this formula; I checked numerically that it reproduces N(m) for
     k = 2..8.
   * *Fix:* replace the Galois argument. This removes the "number theorist must confirm the Galois step" item and makes
     the conjugate symmetry needed in Lemma 5 explicit (see finding 9).

8. **NOTE — Lemma 2(b) implicitly uses that φ is a simple root.**
   * Only then does exactly one factor vanish at φ. Simplicity follows from the Rouché count (one root outside the
     closed disc, with multiplicity).
   * *Fix:* one sentence.

9. **NOTE — Lemma 5 uses d(ȳ*) = conj(d(y*)) without stating it.**
   * *Fix:* one sentence, citing the rational form of C_j.

10. **NOTE — Theorem 1 as written in PROOF_DRAFT.md is not effective.**
    * n_0(k, t) is not computed.
    * An explicit bound |e(m)| ≤ Σ_{j≥2} |d_j| (|y_j|/φ)^m, together with exact scans, would turn the observed "every
      n ≥ n_min fails" (k ≠ 11) into proved statements for specific k, such as "k = 3: every n ≥ 72".
    * *Update during this review.* Files timestamped 12:15 UTC, after I had read the project, add exactly this:
      `verify/exact_threshold.py`, its outputs, and `certificates/exact_threshold_k3-12.json`. I did not review them
      in full. I spot-checked them read-only:
      * The inequality Δ(n) ≤ −e(j−1) + D r^{i−1} + D r^{n−i} + D² r^{n−1} + D r^{n−j}(1 + D r^{j−1}) follows from
        N(m) = C_1φ^m(1 + e(m)) and |e(m)| ≤ D r^m.
      * With i = ⌊n/2⌋ each term is non-increasing in n, so a single n' with bound < e(tk) covers all n ≥ n'.
      * Re-running a copy in a temporary directory reproduces their k = 3..12 output exactly.
      * Their exact Part 1 and Part 3 results agree with my independent scans, including the k = 11 gap 257–269.
    * *Robustness nit.* `others` keeps the roots whose ball has |y| < 1, but nothing asserts `len(others) == k − 1`.
      A root ball straddling 1 would be dropped silently and make D and r too small. Add the assertion.
    * The script hard-codes the n ≥ 2i reading. Under the ceiling reading the failing set for k = 3 is {65} ∪ [71, ∞)
      (my scan; the tail bound still applies because i = ⌊n/2⌋ is admissible).

11. **NOTE — Theorem 1 does not cover a narrow reading of i.**
    * Under a reading that compares tk+1 only with i in its own k-interval (tk+1 < i ≤ (t+1)k), Theorem 1 (which uses
      i = ⌊n/2⌋) does not apply.
    * The finite disproof survives this reading:
      * all 38 minimal witnesses have i ≤ (t+1)k (max i − j = 7);
      * computationally, the narrow reading fails for every n from n_min to 2500 for k = 3..10, with identical n_min.
    * *Fix:* add a remark. An all-large-n version needs some t with e(tk) > 0 and some i in (tk+1, (t+1)k] with
      e(i−1) < e(tk); then fix i and j and let n → ∞ (Lemma 6 generalises directly).

12. **NOTE — Two magnitudes are both called the "relative size" of a violation.**
    * PROOF_DRAFT §3 says the relative size is "about |e(tk)|, which is below 10^{−14} for k = 3".
    * The relative gap in P is 10^{−14.4}, but the relative gap in BI is 10^{−13.7} ≈ 2·10^{−14} at the minimal witness.
      The deep dive reports up to 2.4·10^{−14}.
    * *Fix:* say which quantity is meant.

13. **NOTE — Notation clashes and citation locations.**
    * α and β denote the golden-ratio roots in Lemma 1, while α is a phase in Lemma 5. ψ denotes the k-bonacci
      polynomial.
    * The first-half convention is in the Chapter 2 preamble (thesis p. 10), not §2.1. The ≻c definition is on thesis
      p. 3 (§1.1).
    * The IIE journal paper is titled *Patterns of the Birnbaum importance in linear consecutive-k-out-of-n systems*
      (IIE Trans. 44(4):277–290). The title given in the task statement is the thesis title.
    * *Fix:* rename symbols and correct the citations.

14. **NOTE — Standard ingredients should not be presented as the contribution.**
    * The reduction at p = 1/2 to counts of binary strings without k-runs of zeros, and Lemma 0 itself, are standard in
      this literature. Lin–Kuo–Hwang (1999) and Chang–Cui–Hwang (1999/2000) work with such counts; this attribution is
      UNVERIFIED_FROM_MEMORY, and the sources were not read.
    * The contribution is the sign analysis of e(tk) and the resulting disproof.

**No FATAL findings.** The mathematics of Theorem 1 holds as written. Findings 1 and 2 concern the numbers and the
narrative that surround it.

## 4. Convention and interpretation risks

| risk | evidence | effect on the disproof |
|---|---|---|
| ≻c might not be BI at p = 1/2 | Yao, p. 3: "more combinatorially B-important (denoted by i ≻c j) if I_n(i) > I_n(j) for p = 1/2", recalled "from Chang et al. (2002)" | none (confirmed) |
| strict versus non-strict | all violations are strict (no ties found) | none |
| F versus G system | BI coincides at p = 1/2 (checked) | none |
| first half: n ≥ 2i versus i ≤ ⌈n/2⌉ | Yao, p. 10 states both (finding 1) | disproof unaffected; smallest-n table changes for 14 of 38 k |
| range of t | Yao, p. 39: "conjecture (2.34) is made for the case of p = 1/2 only … and thus make (2.34) possibly hold for all segments", so unbounded t is intended | all violations found have t ≥ 9. If the 2002 original meant small t only (t ≤ 8), it is untouched. Low risk given Yao's remark, but it must be checked in the original. |
| i restricted to the next k-interval | all minimal witnesses satisfy it; the scan fails for all n up to 2500 (k ≤ 10) | none for the finite claims; Theorem 1 would need finding 11 |
| scope 2 < k < n/2 | Yao, p. 15 | k = 2 and k = 1 statements are out of scope (finding 6) |
| wording of the 2002 original | not read (Springer authentication redirect) | unknown. This is the main residual risk, sharpened by finding 2. |
| other p | the conjecture is for p = 1/2 only; the uniform analogue (2.22) was already disproved by Chang et al. for t ≥ 3 (Yao, p. 37) | none |

## 5. Verifier attacks

1. **Reproduction.** Running the project's `certify.py`, `certify.mjs` (Node 22) and `certify.gp` (PARI/GP) on the
   committed certificates prints "ALL 38 CERTIFICATES VERIFIED" in all three.
   * `find_first.py 3 40`, run in a temporary directory, reproduces the committed JSON exactly (k, n, i, j, t).
   * `lemma_checks.py 60 40` (python-flint 0.9.0) reproduces `lemma_checks_output.txt` byte for byte.
   * `notes/k2_and_extension_probe.py` reproduces 4,322,340 checks with 0 failures for k = 2.
2. **Mutation attack** (`rt_attack_project_verifiers.py`, run in a temporary copy, project untouched). I fed each
   verifier 14 single-record mutants and one file of 37 genuine records plus 1 mutant. All three verifiers reject every
   mutant and the mixed file. This includes the ceiling-reading witness (3, 65, 33, 31): consistent with their n ≥ 2i
   convention, but it shows the convention is hard-coded. The JSON and `.gpvec` certificate files agree, and every
   t field equals (j − 1)/k.
3. **Weaknesses found.**
   * **(i) Minimality is not independently checked.** The certificates prove failure but not minimality. Minimality
     rests on `find_first.py` alone within the project. My scan confirms it (n ≥ 2i).
   * **(ii) The documented pipeline regenerates the certificates before verifying them.** The README's reproduce line
     runs `find_first.py`, which overwrites `certificates/first_counterexamples.json` in place, before the verifiers
     read it. A bug in the discovery code would therefore propagate silently into the verified file. *Fix:* write
     discovery output to a scratch path and diff it against the committed file.
   * **(iii) The three verifiers are not fully independent.** All three rely on Lemma 0 (the product formula). Only
     `certify.py` tests Lemma 0 against the definition, and only for n ≤ 12. My counting DP (method B), which does not
     use Lemma 0, agrees on all witnesses, so this is a documentation point rather than a defect.

## 6. Residual risks

1. **The original statement is unread.** The wording of the 2002 original (Chang–Chen–Hwang, J. Combin. Optim. 6)
   may carry qualifiers: an n-range, a t-range, tie handling, or the middle component. Finding 2 makes this more than a
   formality: their reported grid contains violations that double precision resolves for k = 3 and 4.
2. **Later sources are unread.** The 2012 IIE journal version and the 2012 Kuo–Zhu book (ch. 8) might restate (2.34)
   with changes, or report its status. Both were blocked (HTTP 403).
3. **The citing-work screen is thin.** It covered 25 + 43 citing records at title and metadata level only. A paper
   whose body discusses (2.34) under a different title cannot be excluded.
4. **The theorem is non-effective as written.** Statements such as "for all n ≥ n_min" are computational only in my
   replication, up to the scanned bounds: n_min + 3000 for k ≤ 13 and k = 20, 30, 40; n_min + 600 otherwise. The
   project's `verify/exact_threshold.py`, added during this review, supplies a rigorous tail bound. Only its logic
   was spot-checked (finding 10). It needs its own independent review before any "fails exactly for n ≥ N_k"
   statement is published.
5. **Some supporting numerics are not certified.** The sign sequences of e(tk) beyond t = 40 in this report come from
   mpmath at 120–200 digits, not from interval arithmetic. The project's certified signs cover t ≤ 40, k ≤ 60. None
   of the disproof depends on them.

## 7. What a human expert must check

1. **Read the 2002 original.** Read Chang, Chen & Hwang (2002), J. Combin. Optim. 6(2):183–197,
   DOI 10.1023/A:1013803728112. Check:
   * the exact statement of the conjecture that Yao numbers (2.34): quantifiers, n-range, t-range, the first-half
     convention, strictness;
   * how their computations were done (precision, tolerance), and whether their tables show near-ties at k = 3 or 4,
     n ≥ 80.
2. **Read the 2012 sources.** Read Zhu, Yao & Kuo, IIE Trans. 44(4):277–290 (2012), and Kuo & Zhu (2012), Wiley,
   ch. 8. Record the conjecture numbering and any status update.
3. **Fix the convention.** Decide the first-half convention and publish n_min under both readings.
4. **Referee the proof.** A reliability theorist, or anyone fluent in linear recurrences, should check Lemma 2 and
   Theorem 1 as rewritten with findings 7–9. The proof is short and standard in technique.
5. **Reframe the claims.** "(2.34) fails for every k ≥ 3", with explicit finite witnesses, is the contribution. The
   k = 2 statement and the p = 1/2 k-bonacci reduction are known or standard and should be credited.
6. **Rewrite the history of the miss** after item 1, so the manuscript does not imply that floating point explains it.
