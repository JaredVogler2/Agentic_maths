# PS-L021 hypothesis match and prior-art check (2026-10-03)

Agent session, Daily Autonomous Discovery Program. All sources were accessed on 2026-10-03. PDFs were downloaded for
reading only and are not stored in the repository. Their SHA-256 hashes are in `pdf_SHA256SUMS` under `pdfs/2026-10-03/`.
Exact checks for this document: `work/A4_hypothesis_match/` (`hypothesis_check.py`/`.out`/`.json`,
`swap_lemma_check.py`/`.out`, `cumulants_from_moments.py`/`.out`, `pure_higher_moment_scan.py`/`.out`).

## 0. Bottom line

* **The published paper has now been read in full.** It is the publisher PDF of Chen & Whitt, QUESTA 97:101–124, hosted by
  the author at `http://www.columbia.edu/~ww2040/Extremal_T_Questa_pub.pdf` (Springer header and page numbers 101–124).
  We found the URL through the Wayback copy of `~ww2040/allpapers.html`, because the live index page is behind a
  Cloudflare challenge. The PDF links themselves download directly.
* **Published Theorem 1 covers the steady state only** (n = ∞). The transient claims (n < ∞) are in **Theorem 3**,
  which is stated as a `≤_{2,2}` stochastic order of W_n and W, and in the authors' own published restatement
  (display (1) of Chen–Whitt, QUESTA 101 (2022), Sect. 1), which covers 1 ≤ n ≤ ∞ and k ≥ 2.
* **All seven counterexamples satisfy every stated hypothesis** of the statement each one targets:
  * C1–C4 target Theorem 3 (37) and display (1)(a) for n < ∞.
  * S1–S3 target Theorem 1(a) (10), Theorem 3 (38) and display (1)(a) for n = ∞.

  No stated hypothesis requires densities, a shape condition on G, or a restriction on n. **Kill criterion (a) is not
  triggered.**
* **No explicit counterexample to the k ≥ 2 orderings was found** in any source read: the correction, the cumulants
  working paper (2022), the "three-point and two-point" working paper (2021b), the "two-point" working paper, the
  published transient-mean paper (2022), Yan Chen's 2022 PhD thesis, Páles–Szostok 2025, or the citation lists.
  **Kill criterion (b) is not triggered** as of 20261003, subject to the gaps listed in §4.
* **Two new facts lower the expected novelty margin. Both are recorded honestly.**
  1. Theorem 3's conclusion `W_1 ≤_{2,2} W_2` is defined for all t ∈ ℝ, and as t → −∞ it implies that the **means**
     are ordered. The k = 1 counterexamples that the paper itself cites (Wolff–Wang 2003 §8; Chen–Whitt 2021b)
     therefore already contradict Theorem 3 as stated. Nobody says so in what we read: the correction blames only the
     proof (Lemma 5). This is F06.
  2. At n = ∞, mean ordering implies ordering of every moment. The reason is that every k ≥ 2 cumulant of W is
     provably line-1 ordered for every G (a swap argument), all cumulants of W are ≥ 0, and moments are increasing
     polynomials in the cumulants. Steady-state k ≥ 2 counterexamples can therefore exist **only** where the known
     k = 1 failure occurs. S1–S3 are such cases, with the gap in E[W]² exceeding the gap in the correctly ordered
     variance and higher cumulants. This is F05, a proof draft. In every transient counterexample, and in all 119
     float-screened transient violations, the mean also fails on the same side (F07).

  So the k ≥ 2 counterexamples are not "independent of" the known mean failures. They show that those failures carry
  over to the moments that Theorems 1 and 3 claimed, and the correction left this open: "Theorems 1–3 become
  conjectures remaining to be proved or disproved".

## 1. Sources and inspection levels (new today)

| # | source | URL | inspection | key content |
|---|---|---|---|---|
| P1 | Chen & Whitt, *Extremal GI/GI/1 queues given two moments: exploiting Tchebycheff systems*, QUESTA 97:101–124 (2021), publisher PDF (author-hosted) | columbia.edu/~ww2040/Extremal_T_Questa_pub.pdf | **full_text** (pp. 101–113 read; Sect. 1.1, 2.1, 2.2, 4 in detail; references) | Theorem 1 (p. 105), Sect. 2.1 definitions (p. 104), (34) (p. 110), Lemmas 4–5 and Theorem 3 (p. 111) |
| P2 | Correction, QUESTA 102:553–556 (2022), author-hosted publisher PDF | ~ww2040/correction_note_2022.pdf | full_text (same text as S1 of 2026-10-02) | Lemma 5 counterexample; "Theorems 1–3 become conjectures remaining to be proved or disproved" |
| P3 | Errata draft 14 Mar 2022 | ~ww2040/Extremal_errata_031422.pdf | full_text (diffed against P2: same content, pre-typeset) | — |
| P4 | Chen & Whitt, *Extremal Cumulants in GI/GI/1 Queues Given Two Moments: Exploiting Tchebycheff Systems*, working paper, "History: March 14, 2022" (= S5) | ~ww2040/Extremal_cumulants_031422.pdf | full_text (all 15 pp.) | Theorem 1: truncated cumulants C_{k,m}, 2 ≤ k, 1 ≤ m ≤ ∞, ordered under the conditions M_a ≤ ρM_s (a), ρM_s ≤ M_a (b), M_a = ρM_s (c). §6: "We cannot apply (25) with Theorem 1 to immediately obtain tight bounds on all the moments, because we do not in general have a tight bound for the first cumulant". No moment counterexample. Conjectures 1–2 concern the mean only. |
| P5 | Chen & Whitt, *Extremal GI/GI/1 Queues Given Two Moments: Three-Point and Two-Point Distributions*, working paper, 12 Apr 2021 (= S6, "2021b") | ~ww2040/Extremal_ThreeTwo_041221.pdf | full_text (grepped for moment/counterexample; §3.4 skimmed) | Mean (k = 1) counterexamples only, by simulation and optimisation. No statement about E[W^k], k ≥ 2. |
| P6 | Chen & Whitt, *… The Case of Two-Point Distributions*, submitted to ORL, 4 Apr 2021 | ~ww2040/Extremal_Two_040421.pdf | full_text (grepped) | Same as P5, mean only. |
| P7 | Chen & Whitt, *Applying optimization theory to study extremal GI/GI/1 transient mean waiting times*, QUESTA 101:197–220 (2022), publisher PDF (author-hosted) | ~ww2040/Chen_Whitt_Opt_2022.pdf | full_text (Sect. 1 read) | Published display (1), identical in content to the 2021-04-04 preprint: "for interarrival-time and service-time distributions with bounded support, Theorems 1 and 3 of [7] show that the following order relations hold for all n, 1 ≤ n ≤ ∞ … and k ≥ 2". |
| P8 | Yan Chen, *Extremal Queueing Theory*, PhD thesis, Columbia (2022), doi:10.7916/jev0-cy73 | Wayback copy of academiccommons download (live site has an anti-bot wall) | full_text (grepped; Ch. 2 statements read) | Restates display (1) as (2.1) and Theorem 2.3 = published Theorem 1, still as proved. The correction is not mentioned. |
| P9 | Páles & Szostok, *Orderings on measures induced by higher-order monotone functions*, arXiv:2503.21678 (Crelle 2025) | arxiv.org/pdf/2503.21678 | full_text (grepped) | Cites P1 once ("application in queueing systems"). No queueing result or counterexample. |
| P10 | van Eekelen & van Leeuwaarden, *Distributionally robust views on extremal queues*, QUESTA 100:485–487 (2022) | IDEAS/RePEc record; web snippet | metadata + snippet | 3-page "views" note. The snippet says it works under mean–**MAD** (not variance) constraints and gives bounds for all moments. It is not the variance setting of Theorems 1–3. **Not read in full.** |
| P11 | Semantic Scholar citations (2026-10-03) of P1 (16 records), P2 (0), P7 (2); OpenAlex citations of P2 (2: the correction itself and arXiv 2310.09995) | API | metadata | No new citer since 2026-10-02 beyond those listed in SOURCES.md S8. OpenAlex rate-limited for P1 and P7. |
| P12 | Web searches (2026-10-03): "Distributionally robust views on extremal queues"; "GI/GI/1 waiting time higher moments extremal two-point counterexample Chen Whitt conjecture 2024 2025 2026" (extended); "extremal GI/GI/1 two moments Tchebycheff 2023–2025 arXiv" | — | snippet | Nothing found on k ≥ 2 counterexamples or on later work resolving Theorems 1–3. |

The task text names "Wenzhe Ding?". No paper by such an author on this topic turned up in the citation lists or the
searches. We record nothing about it because nothing was found, and we do not make up a citation.

## 2. The exact published hypotheses (quotes from P1)

* **Model (Sect. 1.1, p. 102):** "independent and identically distributed (i.i.d.) service times {V_n} … with cdf G,
  which is independent of a sequence of i.i.d. interarrival times {U_n} … with cdf F"; "E[U] ≡ 1 and … scv c_a²";
  "E[V] ≡ τ ≡ ρ and scv c_s², where ρ < 1"; "initial workload W_0 having cdf H_0 with a finite mean"; Lindley
  recursion (1); "If P(W_0 = 0) = 1, then W_n = max{S_k : 0 ≤ k ≤ n}".
* **Classes (Sect. 2.1, p. 104):** "Let P_2(m, c², M) be subset of P_2(m, c²) denoting all cdf's with support in the
  closed interval [0, M], where 1 + c² < M < ∞." "P_{a,2}(1, c_a², M_a) is the set of all interarrival-time cdf's F
  with mean 1, scv c_a² and compact support within [0, M_a]". F_0 and F_u are given exactly as in our STATUS.md.
* **Moment condition (Sect. 2.2, pp. 104–105):** "we require that the service time V has a finite moment generating
  function (mgf)" (9). "We remark that condition (9) can be relaxed … it suffices to have E[V^{k+1}] < ∞".
* **Theorem 1 (higher steady-state moments), p. 105:** "Consider the GI/GI/1 model where F ∈ P_{a,2}(1, c_a²) and
  G ∈ P_{s,2}(ρ, c_s²). (a) Let the service-time cdf G be fixed satisfying (9). Then,
  E[W(F_u, G)^k] ≤ E[W(F, G)^k] ≤ E[W(F_0, G)^k] (10) for all F ∈ P_{a,2}(1, c_a², M_a) and k ≥ 2. For each F and
  k ≥ 2, these extrema are unique."
* **(34), p. 110:** "for random variables X(F) with cdf F on the bounded interval [0, M], X(F_0) ≤_{3−cx} X(F)
  ≤_{3−cx} X(F_u)."
* **Order definition (33), p. 110:** "X_1 ≤_{2,n} X_2 … if and only if E[((X_1 − t)^+)^n] ≤ E[((X_2 − t)^+)^n] for
  all t ∈ ℝ". Also: "X_1 ≤_{2,2} X_2 implies X_1 ≤_{2,n} X_2 for all n > 2".
* **Theorem 3 (order for transient and steady-state waiting times), p. 111:** "Let the systems start empty or with
  ordered initial waiting times W_{1,0} ≤_{2,2} W_{2,0}. If U_1 ≥_{3−cx} U_2 and V_1 ≤_{3−cx} V_2, then
  W_{1,n} ≤_{2,2} W_{2,n} for all n ≥ 1 (37) and W_1 ≤_{2,2} W_2 (38) for the associated steady-state waiting
  times." "The proof of Theorem 1 follows directly from the following theorem."
* **Restatement, P7 Sect. 1 (published):** "let W_n(F, G) be the waiting time of customer (arrival) n starting empty
  … For these performance measures and for interarrival-time and service-time distributions with bounded support,
  Theorems 1 and 3 of [7] show that the following order relations hold for all n, 1 ≤ n ≤ ∞ (n = ∞ means
  steady-state), and k ≥ 2: (a) E[W_n(F_u, G)^k] ≤ E[W_n(F, G)^k] ≤ E[W_n(F_0, G)^k] for all G".

**How Theorem 3 gives moments.** Take V_1 = V_2 = G, so V_1 ≤_{3-cx} V_2 holds trivially.
* Upper side: U_1 = F, U_2 = F_0 (U_1 ≥_{3-cx} U_2 by (34)). Then W_n(F,G) ≤_{2,2} W_n(F_0,G).
* Lower side: U_1 = F_u, U_2 = F. Then W_n(F_u,G) ≤_{2,2} W_n(F,G).

For nonnegative W, (33) at t = 0 gives E[W^2] ordered. Using ≤_{2,2} ⇒ ≤_{2,k} gives E[W^k] ordered for k > 2. So a
violation of E[W_n^k] ordering for any k ≥ 2 contradicts (37) (n < ∞) or (38) (n = ∞).

## 3. Counterexample × hypothesis table

All entries below are exact (Fractions/sympy, `work/A4_hypothesis_match/hypothesis_check.out`), except the S rows'
moment values, which are rigorous enclosures (F02).

| hypothesis (source) | C1 | C2 | C3a | C3b | C4 | S1 | S2 | S3 |
|---|---|---|---|---|---|---|---|---|
| targets | Thm 3 (37), (1)(a) | Thm 3 (37), (1)(a) | Thm 3 (37), (1)(a) | Thm 3 (37), (1)(a) | Thm 3 (37), (1)(a) | Thm 1(a) (10), Thm 3 (38), (1)(a) n=∞ | same | same |
| side of line 1 | upper | lower | upper | upper | lower | upper | lower | lower |
| n | 2 | 2 | 2 | 3 | 3 | ∞ | ∞ | ∞ |
| k | 2 | 2 | 3 | 4 | 3 | 2, 3, 4 | 2 | 2 |
| F ∈ P_{a,2}(1, c², [0, M]) (Sect. 2.1) | sat. (c²=1/10, M=6/5) | sat. (1/10, 6/5) | sat. (1/10, 7/5) | sat. | sat. (1/10, 7/5) | sat. (F_C; 1/10, 7/5) | sat. (F_B; 1/10, 6/5) | sat. (F_A; 1/10, 6/5) |
| 1 + c² < M < ∞ (Sect. 2.1) | sat. 11/10 < 6/5 | sat. | sat. 11/10 < 7/5 | sat. | sat. | sat. | sat. | sat. |
| F_0, F_u as defined (Sect. 2.1) and in P_{a,2} | sat. | sat. | sat. | sat. | sat. | sat. | sat. | sat. |
| G mean ρ, ρ < 1 (Sect. 1.1) | sat. ρ = 9/10 | sat. 9/10 | sat. 9/10 | sat. 9/10 | sat. 19/20 | sat. 9/10 | sat. 9/10 | sat. 9/10 |
| G ∈ P_{s,2}(ρ, c_s²) (any scv) | sat. c_s² = 1/4 | sat. 1/4 | sat. 19/225 | sat. | sat. 456634/1128125 | sat. 19/225 | sat. 1/4 | sat. 1/4 |
| G bounded support (P7 "bounded support") | sat. max 9/8 | sat. | sat. max 109/100 | sat. | sat. max 431/100 | sat. | sat. | sat. |
| G finite mgf (9) (Thm 1(a)) | sat. (bounded) | sat. | sat. | sat. | sat. | sat. | sat. | sat. |
| U, V independent, i.i.d. (Sect. 1.1) | sat. (by construction in all three implementations) | sat. | sat. | sat. | sat. | sat. | sat. | sat. |
| start empty W_0 = 0 (Thm 3; P7 "starting empty") | sat. | sat. | sat. | sat. | sat. | n/a (steady state) | n/a | n/a |
| Thm 3 order premise U_1 ≥_{3cx} U_2 ((34); E[U³] check) | sat. | sat. | sat. | sat. | sat. | sat. | sat. | sat. |
| density / shape condition on F or G | none stated | — | — | — | — | — | — | — |
| restriction on n | Thm 3: "all n ≥ 1"; P7: "1 ≤ n ≤ ∞" | — | — | — | — | — | — | — |
| restriction on k | "k ≥ 2" | — | — | — | — | — | — | — |
| **claimed inequality** | **violated** (exact) | **violated** | **violated** | **violated** | **violated** | **violated** (rigorous encl.) | **violated** | **violated** |

Notes.
* The published Theorem 1 has no transient part. C1–C4 contradict Theorem 3 (37) (via (33) at t = 0) and display (1)
  of the published P7 (n < ∞). They do not contradict Theorem 1 itself.
* The corrected Lemma 3 (P2 §3) requires Y to have "a continuous positive density function over the interval [a, b]".
  This is a hypothesis of a lemma used for Theorem 2 and the cumulants paper, not of Theorems 1 or 3. Even if a
  reader imposed it, F01's smoothing bound shows that C1 and C2 survive replacement by laws with continuous densities.
  The analogous smoothing for C3/C4/S1–S3 has not been written.
* Uniqueness clauses ("these extrema are unique") are moot once the inequality fails.
* The cumulants paper P4's Theorem 1(a) (truncated cumulants, condition M_a ≤ ρM_s) is **not contradicted**: in all
  instances the k ≥ 2 truncated cumulants are line-1 ordered (exact, 60/60 comparisons, `swap_lemma_check.out`), and so
  are the steady-state cumulants (float, `cumulants_from_moments.out`). F05 shows why this holds for every G.

## 4. Pre-registered kill criteria (from STATUS.md, 2026-10-02), applied

* **(a) The published Theorems 1–3 carry hypotheses that exclude every counterexample family: NOT TRIGGERED.** Every
  stated hypothesis is satisfied (table above). The only extra published condition, the finite mgf (9), holds for
  bounded G.
* **(b) A prior publication already gives an explicit counterexample to the k ≥ 2 orderings: NOT TRIGGERED** within
  the sources read (P1–P12 plus the 2026-10-02 set S1–S9). Related prior art found today (PARTIAL, not a collision):
  * The k = 1 counterexamples (Wolff–Wang 2003 §8, cited on p. 105 of P1; Chen–Whitt 2021b = P5) already refute
    Theorem 3 as stated, through the t → −∞ limit of (33). This is an elementary observation (F06) that we did not
    find written anywhere. It means "Theorem 3 is false" is a weak novelty claim. The k ≥ 2 moment statements
    (Theorem 1 and display (1)) are not refuted by k = 1 failures alone, because mean failure does not imply moment
    failure.
  * P4 proves the cumulant analogue for k ≥ 2, and its §6 explicitly notes that moment bounds would need a tight bound
    for the mean. An expert could combine this with the k = 1 failures to suspect S1–S3. The authors did not do this
    in what we read.
* **Remaining audit gaps** (needed before level 8 novelty re-audit):
  * Google Scholar "cited by" for P1 and P2. Not accessible to the agent; OpenAlex was rate-limited today.
  * MathSciNet/zbMATH reviews of P1 and P2 (human-only).
  * Full text of van Eekelen–van Leeuwaarden QUESTA 100:485–487 (paywalled; MAD setting per snippet).
  * Any 2025–2026 Chen–Whitt follow-up not listed on the archived Whitt index (archived 2024 snapshot).

## 5. Consequences for the claim

* What can honestly be claimed, as **correction of a published claim**: explicit counterexamples, satisfying all
  stated hypotheses, to
  * QUESTA 97 Theorem 1(a) for k = 2, 3, 4 (S1, upper side) and k = 2 (S2, S3, lower side);
  * Theorem 3 (37)/(38);
  * the published display (1)(a) of QUESTA 101 for n = 2, 3 and n = ∞.
* Mechanism, stated precisely for n = ∞ (F05, proof draft): mean order implies the order of all moments. A
  steady-state k ≥ 2 counterexample therefore has to sit on top of a k = 1 failure. The transient analogue is only an
  observed pattern (F07).
* Correlated-evidence caveat: everything here, including the reading of the hypotheses, was done by agent sessions.
  No human has checked it.
