# EXPERT-REVIEW PACKET — PS-A01: Birnbaum-importance conjecture (2.34) for Lin/Con/k/n:F systems

**Prepared:** 2026-09-27 by the publication_scout program. This is an AI-generated research package.
**Status:**
* Mathematics: `PROOF_DRAFT` (red-team reviewed by an AI agent, no fatal findings).
* Finite claims: `INDEPENDENTLY_VERIFIED_CANDIDATE`.
* Novelty: `OPENNESS_UNCONFIRMED`.
* Overall: **not yet `EXPERT_REVIEW_READY`** until a human has read the two blocked sources in §6. Everything else in
  the package is ready.

**No one has been contacted.** Outreach requires the human researcher's explicit authorisation.

## 1. One-paragraph summary

Yao (2011, PhD thesis, U. Tennessee) lists eight conjectured Birnbaum-importance patterns for linear
consecutive-k-out-of-n:F systems as open, several attributed to Chang, Chen & Hwang (2002). One of them, (2.34), says
that at p = 1/2 component i is more important than component tk + 1 whenever i > tk + 1 and t ≥ 2 (first half of the
system). We show it fails for every k ≥ 3:
* in the middle of every sufficiently large system, for infinitely many t (Theorem 1);
* even for adjacent components tk + 2 versus tk + 1 (Theorem 1′).

For 3 ≤ k ≤ 40 we determine exactly the set of failing n under both first-half readings, by a computer-assisted proof
(Theorem 2). For example, for k = 3 it fails exactly for n ≥ 72 under the reading n ≥ 2i. At p = 1/2 BI comparisons
reduce to products of k-bonacci numbers. The failure comes from the rotating sign of the k-bonacci Binet error at
multiples of k. The violations are exponentially small (10^−13.7 to 10^−463.5 relative).

## 2. Exact main claims

| # | claim | evidence |
|---|---|---|
| T1 | For every k ≥ 3 there are infinitely many t ≥ 2 with I_n(⌊n/2⌋) < I_n(tk+1) at p = 1/2 for all large n | proof (`MANUSCRIPTS/PS-A01/paper/manuscript.md` §5; `ACTIVE_PROJECTS/PS-A01_birnbaum_234/PROOF_DRAFT.md`) |
| T1′ | For every k ≥ 3 there are infinitely many t with I_n(tk+2) < I_n(tk+1) for all large n | proof (same) |
| T2 | For 3 ≤ k ≤ 40 the exact failing sets under both readings (manuscript §6, `tables/first_counterexamples.md`) | computer-assisted: exact integer scan + Arb-certified tail bound; independent PARI/GP re-verification |
| C | Smallest counterexamples for k = 3..40 (e.g. k = 3: n = 72, i = 36, j = 34 under n ≥ 2i; n = 65 under i ≤ ⌈n/2⌉) | 76 certificates, three verifiers (Python, GP, Node BigInt incl. a Lemma-0-free counting DP) |
| N | The other seven conjectures show no failure in exact tests up to the ranges stated | exact search logs |

## 3. What appears new (subject to §6)

* The failure of (2.34) for every k ≥ 3, with explicit witnesses and exact failing sets for k ≤ 40.
* The link between BI patterns at p = 1/2 and the sign of the k-bonacci Binet error at multiples of k, including the
  identity y^k = 1/(2 − y) that makes e(tk) a sum of geometric sequences in t.
* **Not new:** the reduction to binary strings without k-runs of zeros, Lemma 0, and the k = 2 case. These are
  credited as standard or known.

## 4. Strongest related prior art

* Yao (2011), thesis, §2.3.2. Read in full. It states the conjectures and "neither proves nor finds counterexamples".
* Chang, Chen & Hwang (2002), J. Combin. Optim. 6(2):183–197. **Not read** (paywall). It is the origin of (2.34).
* Zhu, Yao & Kuo (2012), IIE Trans. 44(4):277–290. **Not read** (paywall). It is the journal version.
* Kuo & Zhu (2012), Wiley book, ch. 8 (per the red-team audit). **Not read.**
* Classical k-bonacci root facts: Miles (1960), Miller (1971), Wolfram (1998). Dresden & Du (2014) on the Binet formula.

## 5. Evidence and verification status

| item | status |
|---|---|
| proofs of T1, T1′ | written; reviewed line by line by an independent AI red-team agent (no fatal error; all findings addressed); **not yet checked by a human** |
| T2 | exact scan plus certified bound (Arb), re-verified by independent GP code. The GP program's own two bugs (a vacuous pass; fixed precision) were caught and fixed |
| certificates | 76 certificates, 3 languages, 3 formulas for N, plus a Lemma-0-free DP; mutation-tested by the red team |
| replication | the red-team agent re-derived BI three ways before reading our code, and agrees on every certificate and on minimality |

## 6. Unresolved bibliographic questions (blocking `EXPERT_REVIEW_READY`)

1. What exactly does Chang, Chen & Hwang (2002) state?
   * Quantifiers, n- and t-ranges, strictness, and the first-half convention.
   * How were their computations done? Yao reports they covered k = 3..8, n = 60, 70, …, 200. That grid contains
     failures that double precision detects for k = 3 and 4.
2. Do Zhu, Yao & Kuo (2012) or Kuo & Zhu (2012) restate (2.34) differently, or report its status?
3. Is there any later work (2012–2026) on these conjectures that we missed? We screened 68 citing records at title level
   only.

## 7. Reproducibility

```
cd publication_scout/ACTIVE_PROJECTS/PS-A01_birnbaum_234
python3 verify/certify.py certificates/first_counterexamples.json
node verify/certify.mjs certificates/first_counterexamples_ceil.json
gp -q -f verify/certify.gp < /dev/null
gp -q -f verify/exact_threshold.gp < /dev/null
python3 verify/exact_threshold.py 3 40        # needs python-flint (Arb)
```

Every step runs in under a minute on one CPU. Software: Python 3.11, python-flint 0.9.0, PARI/GP 2.15.4, Node 22.

## 8. Known weaknesses

* Practical relevance is nil: the violations are below 10^−13 relative.
* T1 is not effective beyond k = 40. The first failing t and n_0(k, t) are known only computationally.
* The explanation of why earlier computations missed the failures for k = 3 and 4 is unknown (see §6.1).
* The whole package was produced by AI agents. Their agreement is correlated evidence, not independent human
  verification.

## 9. Questions for an expert reviewer

1. Is Yao's restatement of (2.34) faithful to Chang, Chen & Hwang (2002)? In particular, is t unbounded and is ≻c
   strict?
2. Which first-half convention is standard in this literature, n ≥ 2i or i ≤ ⌈n/2⌉?
3. Are Lemma 2(b) (simple roots via Φ') and the arc argument in Lemma 5 acceptable as written?
4. Is the computer-assisted Theorem 2 presented in a form a reliability journal would accept (code, certificates,
   independent re-verification)?
5. Are any of the other patterns (2.32), (2.33), (2.35)–(2.39) known to be proved or disproved since 2012?
6. Would the community see value in the negative result (exact verification of the other patterns over large ranges)?
7. Which venue fits best: IISE Transactions (as a technical note), IEEE Transactions on Reliability, Operations
   Research Letters, or Discrete Applied Mathematics?
8. Is the k-bonacci Binet-error sign result (at multiples of k) known in the Fibonacci literature?

## 10. Suggested subject-matter experts (from the literature found; affiliations not verified)

| name | why relevant (source) |
|---|---|
| Xiaoyan Zhu | co-author of Zhu, Yao & Kuo (2012), Yao, Zhu & Kuo (2011), Kuo & Zhu (2012); advisor of the thesis (per the scout record) |
| Way Kuo | co-author of the 2011/2012 BI-pattern papers and of the 2012 monograph |
| Qingzhu Yao | author of the 2011 thesis that lists the conjectures |
| Frank K. Hwang, Hsun-Wen Chang, R. J. Chen | authors of the 2002 origin paper on structural BI of consecutive-k systems |
| Gregory P. Dresden | author on k-generalized Fibonacci Binet formulas (for the number-theoretic side) |

## 11. Draft outreach text (DO NOT SEND without explicit authorisation from the human researcher)

> Subject: Conjecture (2.34) on structural Birnbaum importance of Lin/Con/k/n:F systems
>
> Dear Professor [name],
>
> In working through the Birnbaum-importance patterns listed as conjectures in Q. Yao's 2011 dissertation (with
> X. Zhu and W. Kuo), we found that conjecture (2.34), "i ≻c tk+1 for i > tk+1, t ≥ 2", fails for every k ≥ 3. The
> smallest case is k = 3, n = 72, with I(36) < I(34) by a relative 2·10^−14. The failures are exact and are certified by
> independent programs. For every k ≥ 3 we have a proof via the sign of the k-bonacci Binet error at multiples of k,
> and for k ≤ 40 the exact set of failing n.
>
> Before circulating a preprint we would value your view on whether the 2002 statement by Chang, Chen and Hwang
> matches Yao's restatement, and whether these reversals are already known. A 10-page draft, the certificates and the
> verification code are available at [link].
>
> [name, affiliation]
