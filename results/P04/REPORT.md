# P04 research report: exact congruence covers in which every class is hit at least three times

**Status (2026-09-23, about 23:15 UTC): OPEN. No H = 3 cover was found, and there is no proof that none exists. P04 is NOT solved.** (Openness and prior art were re-checked on 2026-09-25 from the primary sources; see §2 and §3(a).) This is the negative-result version of the discovery package. Every result below carries a label from `prompts/00_VERIFICATION_PROTOCOL.md`. The label `SOLVED` is not used anywhere.

**Abstract.** P04 asks whether some n admits an exact cover of [1,n] by congruence classes with pairwise distinct moduli m >= 2 in which every class contains at least three points of [1,n]. The case H = 2 is the ordinary IRDCS of Myerson–Poon–Simpson (2009). Five independently written exhaustive solvers found no H = 3 cover:
* at least two independent code bases agree for **every n <= 108**;
* for every n <= 84 there are at least three, including DRAT/DRUP proofs checked by the repository's own proof checker;
* **n = 109..114** rest on one reviewed code base (`dlx.c`).

Four adversarial code reviews found no soundness bug. The following are proved and refereed by independent agents (not yet by human experts):
* structural lemmas: positions, restriction, lanes, maximal extension;
* Theorem A (the classes cannot all have exactly 3 points);
* Theorems B and B6 (every H = 3 cover has a class of modulus <= n/5, respectively <= n/6, so at least 6 hits);
* Theorem C (an IRDCS form of B6).

Over the LP relaxation used, Farkas certificates reach no further than "some class has >= 6 hits" at every tested n. This is a float-LP computation, not a theorem, and stronger relaxations are not excluded. On the construction side:
* there are 36 IRDCS with exactly two 2-hit classes, at 29 lengths between 53 and 107 (plus 3 with exactly three, at n = 54, 55, 56); each is accepted by both verifiers at H = 2 and rejected at H = 3;
* an exhaustive scan (one code base) shows that **no IRDCS with at most one 2-hit class exists for any n <= 71**;
* heuristic searches (restricted to moduli >= 4) found nothing better than two 2-hit classes up to n = 200. A heuristic "not found" says nothing about existence.

The data do not decide the question either way. Openness and prior art were re-checked on 2026-09-25 (`research/PRIOR_ART_AUDIT_2026-09-25.md`; §2):
* Q1 is still open on MathOverflow;
* **Emanuel's 2011 PhD thesis already reports an exhaustive search with no such cover for n <= 105.** For n <= 105 our coverage table is therefore an independent multi-solver re-verification of a known result. Beyond the thesis, our range adds 106 <= n <= 108 (two code bases) and 109 <= n <= 114 (one).

Machine-generated numbers are in `results/P04/COVERAGE.md`; regenerate them with `python3 results/P04/summarize_ledger.py`. The numbers quoted here were derived from the ledger at about 2026-09-23T23:13Z (1,339 lines, sha256 `8333a8d2317a5e4f…`). Runs still in progress are listed in §8.

---

## 1. Frozen problem statement (`research/P04_SOURCE_DOSSIER.md`)

A **class** is a pair (a, m), with m >= 2 and the residue normalised to 1 <= a <= m. As a set it is S(a,m) = {x ∈ [1,n] : x ≡ a (mod m)}, and its **hits** are |S(a,m)|.

An **H-cover of length n** is a set of classes that satisfies all of:
* the moduli are pairwise distinct;
* every x ∈ [1,n] lies in exactly one class;
* every class has at least H hits.

**P04 (MathOverflow Q1, G. Myerson):** does an H = 3 cover exist for some n?

An **IRDCS** is an H = 2 cover. For an IRDCS, t denotes its number of 2-hit classes. By the restriction lemma, P04 is equivalent to asking for an IRDCS with t = 0.

*Definition note.* The dossier's formal list literally says `1 <= m_1`. With m = 1 allowed, the single class x ≡ 0 (mod 1) would be a trivial cover. The intended definition has m >= 2. Both verifiers and all five solvers use m >= 2 (`research/P04_ENDSEARCH_REVIEW.md` F8, `research/P04_CPSAT_VERIFIER_REVIEW.md` §7.1).

## 2. Openness status

* **Recorded classification:** `OPEN_CONFIRMED_FROM_CURRENT_MATHOVERFLOW_AS_OF_2026-09-23`. This comes from the offline dossier, prepared 2026-09-23. The dossier reports that the MathOverflow answer was last edited 2026-08-17 and states Q1 with no solution or update. The neighbouring "all moduli divisible by 4" question (Q3) was solved in August 2026 (n = 344) and was not targeted.
* **Not re-checked (by the P04 agents).** Every P04 agent ran without network access; MathOverflow, arXiv and GitHub are blocked. No P04 agent re-checked openness or searched for prior art.
* **Novelty not checked (by the P04 agents).** None of our partial results (the finite ranges, Theorems A/B/B6/C, the near-miss certificates) was compared with the literature during the P04 work.
* **Re-checked on 2026-09-25** by a web-enabled review session (`research/PRIOR_ART_AUDIT_2026-09-25.md`, findings F5 and F7). It read, in full or by the relevant chapters, Myerson–Poon–Simpson 2009 (authors' preprint), their IWOCA 2007 paper, Emanuel's 2011 PhD thesis *Covering systems* (Macquarie University) and the current MathOverflow page.
  * **Openness:** `OPEN_CONFIRMED_AS_OF_2026-09-25`. The MathOverflow answer was still last edited 2026-08-17, with Q1 unanswered. The question itself goes back to Myerson–Poon–Simpson: 2009 Open Problem (4), 2007 Open Problem (6).
  * **Prior art for the finite range.** Emanuel 2011, Chapter 4: "An exhaustive search has thus far shown that there are no IRDCS with minhits ≥3 for lengths up to and including 105." One program was used, with no certificates published. So our range goes beyond the thesis only for 106 <= n <= 114; see §3(a).
  * **Related structural results in the thesis.**
    * A constraint on the "primary positions" of the author's backtracking search, (n+2)/3 <= x <= (2n+1)/3. It is close in spirit to our positional lemma (§3(b)).
    * Order bounds t <= ⌊(31n+111)/100⌋ for minhits 3, and about 0.218n + 1.915 for minhits 4.
    * Hit counting over the modulus ranges (n/(k+1), n/k], related to the counting behind Theorems B and B6.
  * **Not found in any source read:** Theorems A, B, B6 and C, the near-miss certificates, and the t_min data.
* **Required before any public claim:** cite Emanuel 2011 for n <= 105; a human or Lean review of the theorems; an external `drat-trim` check.

## 3. Main results

### 3(a) Exhaustive non-existence range

Coverage table, produced by `results/P04/summarize_ledger.py` (per-n matrix in `results/P04/COVERAGE.md`):

| statement (for every n <= N) | all accepted UNSAT lines | UNCONDITIONAL lines only |
|---|---|---|
| no H = 3 cover, >= 1 code base | **N = 114** | N = 108 |
| no H = 3 cover, >= 2 independent code bases | **N = 108** | N = 95 (n = 100 also has two) |
| no H = 3 cover, >= 3 independent code bases | N = 84 | N = 80 |

Definitions:
* **Independent code bases:** `endsearch.c`, `dlx.c`, `cpsat_solver.py` (OR-Tools CP-SAT), `sat_solver.py` (CaDiCaL/Glucose) and `bruteforce_count.py`.
* **"Unconditional":** no symmetry breaking, no pruning rule, no lemma and no restriction.
* **The other accepted lines** use only reflection symmetry breaking (`dlx --sym`, `endsearch -s`, the CP-SAT/SAT lex-leader) and/or the `dlx --probe` row-deletion rule. All of these were argued sound and re-derived by reviewers.
* **Ignored lines:** 252 RESTRICTED mod-4 lines; 16 lines conditional on ASSUMPTION; 8 UNKNOWN lines; 2 NOTE lines; 1 superseded line (the old plain-engine n = 100 line from an unreproducible `dlx.c` revision, DLX review F2).

Which solvers back which n (U = unconditional, S = symmetry/pruning):

| n | code bases with an accepted UNSAT line | label |
|---|---|---|
| 1–2 | endsearch U, dlx U, CP-SAT U, SAT U (trivial: no class with >= 3 hits) | VERIFIED_FINITE_RESULT |
| 3–61 | all five U; SAT proofs DRAT/DRUP-checked | VERIFIED_FINITE_RESULT |
| 62–80 | endsearch U, dlx U, CP-SAT U, SAT U (CaDiCaL DRAT-checked; Glucose DRUP-checked to 72) | VERIFIED_FINITE_RESULT |
| 81–84 | endsearch U, dlx U, SAT S (cube-and-conquer + reflection lex-leader; stitched DRAT proof checked) | VERIFIED_FINITE_RESULT |
| 85–95 | endsearch U (count mode), dlx U (plain dancing links) | VERIFIED_FINITE_RESULT |
| 96–99 | endsearch U; dlx S (fast mode `--engine inc --sym --probe 99 --probe-len 2 --order 2`) | VERIFIED_FINITE_RESULT |
| 100 | endsearch U (3-part split, 287,141,017 nodes, 641.6 s wall, added about 23:12 UTC); dlx U (plain engine, re-run with the committed source) and S (fast mode) | VERIFIED_FINITE_RESULT |
| 101–108 | endsearch U (3-part split; n = 103: 760,951,097 nodes; n = 104: 1,039,303,053; n = 105: 1,450,320,567; n = 106: 1,978,378,831; n = 107: 2,590,365,477; n = 108: 3,508,401,638), dlx S | VERIFIED_FINITE_RESULT |
| **109–114** | **dlx S only** (fast mode, 2–3 parts; n = 114 has 2.39e9 nodes; the DLX frontier stopped after 114) | EXPERIMENTAL_SIGNAL (exhaustive, one reviewed code base) |

**Correction to earlier wording (now resolved).** Commit `cdce1d5` said "every n <= 100 now has two independent solvers", and Referee note R8 in `research/P04_PROOF_ATTEMPT_2.md` listed n = 100 among the two-solver n. Both counted dlx's plain and fast engines as two solvers; under the code-base definition above n = 100 then had one code base. The unconditional endsearch run at n = 100 (ledger, about 23:12 UTC) closed this gap, so every n <= 102 now has two code bases.

**Why "UNSAT" is trusted.** For each code base:
* **endsearch.c** (`research/P04_ENDSEARCH_REVIEW.md`).
  * Line-by-line review, with 4,233 checks and 23/23 mutants killed.
  * A Python transcription of its specification reproduces the search tree exactly up to n = 66.
  * The reviewer reproduced the logged n = 71..82 exactly.
  * In the ledger, its count-mode node counts equal dlx plain + 1 at every n = 1..95 (every n where both exist). The two programs visit the identical MRV tree, so the code is independent but the algorithm is shared.
  * The split driver was proved and tested sound.
  * The source was later patched for review findings F1–F4 (option parsing and driver only). The review's `--quick` suite on the current source (sha `ca694f65…`, the source behind the n = 99..108 confirmations) passes: **2,829 checks, 0 failures, 0 warnings** (re-run twice this session, the second time in the fact-check).
* **dlx.c** (`research/P04_DLX_REVIEW.md`).
  * `--sym`, `--probe` and `--part` were re-derived and found sound.
  * An independent Python replica reproduces the C fast-mode tree exactly: whole H = 3 trees for n = 1..55, 60 and 64..84, and upper trees plus random level-4 subtrees at n = 101, 104, 107, 110 and 112.
  * A deletion trace on instances that have covers never deletes a row of a cover.
  * 27/27 mutants were killed.
  * The frontier binary is byte-identical to the committed source. The provenance of the n = 101..113 ledger lines was checked; the n = 114 line was added after the review.
* **sat_solver.py** (`research/P04_SAT_REVIEW.md`).
  * The CNF equals an independent from-definition derivation, compared as a clause multiset.
  * All 183 ledger CNF hashes rebuild.
  * The forward DRAT checker agrees with an independent reference checker on 3,870 genuine and mutated proofs, and never verifies a satisfiable weakening.
  * No claimed proof uses a RAT lemma.
  * `drat-trim` has not been run.
* **cpsat_solver.py** (`research/P04_CPSAT_VERIFIER_REVIEW.md`).
  * The CP-SAT proto equals the definition, and only INFEASIBLE maps to UNSAT.
  * The lane option and the lex-leader option are sound.
  * The seven n whose lines were conditional (71, 73–75, 77–79) were re-run on the plain model and are now ledgered as unconditional.
* **bruteforce_count.py.** Plain backtracking. Its H = 2 counts (n <= 28) are reproduced by CP-SAT enumeration, DLX and SAT counting, and by the reviewers' enumerators.

**Prior art for this range (added 2026-09-25).** Emanuel's 2011 PhD thesis, Chapter 4, reports an exhaustive search showing that no H = 3 cover exists for any n <= 105. It used one program and published no certificates. For n <= 105 the coverage table above is therefore an independent multi-solver re-verification, with DRAT/DRUP-checked SAT proofs for n <= 84, of a known result. Beyond the thesis, the table adds **106 <= n <= 108** (two code bases) and **109 <= n <= 114** (one code base). See §2 and `research/PRIOR_ART_AUDIT_2026-09-25.md`.

**Auxiliary finite results** (not part of the coverage table):
* *Restricted:* no H = 3 cover containing a modulus-4 class exists, for n = 9..260 (252 ledger lines, CP-SAT on a lane relaxation). This is EXPERIMENTAL_SIGNAL. The theory note it cites, `research/P04_THEORY.md`, **is not in the repository**, so the relaxation was never refereed. The result is conditional on that unrefereed relaxation ("Theorem 4.3" of the missing note).
* *Consistency check:* no H = 3 cover with all moduli > n/5 for n = 10..108 and n = 110 (referee's endsearch runs). Theorem B already implies this.

### 3(b) Theorems (proved and refereed by independent agents, except the last two table rows)

The PROVED rows are labelled **PROOF_DRAFT**. Each PROVED row except the last two (heft identity, pencil lemma) was refereed by an independent agent with independent exact code, and nothing marked PROVED was found false or gapped. None has been reviewed by a human expert or formalised.

| result | statement (one line) | status | pointer |
|---|---|---|---|
| Positional lemma | In an H = 3 cover every class has start a with 3a <= n and end e with 3e >= 2n+3. Hence r <= ⌊n/3⌋, every x <= q (the smallest modulus) is a start, and (n+1)/(k+1) <= m <= (n−1)/(k−1). | PROVED + REFEREED. One sub-bullet ("m <= n/c ⇒ k >= c") holds only for integer c. The referee's correction to k > c−1 is now applied in `P04_PROOF_ATTEMPT.md` (commit `4ef1deb`); the slip was harmless because only c = 5, 6 are used. Related prior work (2026-09-25): Emanuel 2011, Ch. 4, confines the "primary positions" of his backtracking search to (n+2)/3 <= x <= (2n+1)/3. | PROOF_ATTEMPT L1.1; REFEREE §1 |
| ℤ-disjointness | If lcm(m,m') <= n, two classes of a cover are disjoint as residue classes of ℤ. | PROVED + REFEREED | L1.2 |
| Restriction lemma | Traces on a sub-interval form a cover. Consequences: P04 ⇔ an IRDCS with t = 0; an H = 3 cover of length n gives an IRDCS of length n−j with t <= j for j <= q; in a minimal cover the classes of 1 and n have exactly 3 points. | PROVED + REFEREED | L1.3 |
| Maximal extension | Via Mirsky–Newman / Davenport–Rado, every cover extends to a finite maximal interval with all hits non-decreasing. | PROVED + REFEREED | L1.4 |
| Lane lemma | If modulus p ∈ {2,3} is used, every other modulus is divisible by p and every other lane carries a shorter H = 3 cover. So a minimal cover has q >= 4. | PROVED + REFEREED; general gcd form in the CP-SAT review §4 | L1.5 |
| Reflection | x ↦ n+1−x maps covers to covers with the same moduli and hits. | PROVED + REFEREED | L1.6 |
| **Theorem A** | No H = 3 cover has every class with exactly 3 points. | PROVED + REFEREED; searches for n <= 150 | PROOF_ATTEMPT §2 |
| **Theorem B** | Every H = 3 cover has a modulus <= n/5, hence a class with >= 5 hits; fractional form for n >= 10. Corollary B2: classes with m <= n/5 carry >= n/10 − 11/2 points. Corollary B3 is the IRDCS form. | PROVED + REFEREED (Farkas weight certificate; exact for n <= 400, analytic for n >= 56) | PROOF_ATTEMPT §3; REFEREE §3 |
| **Theorem B6** | Every H = 3 cover has a modulus <= n/6, hence a class with >= 6 hits. Corollary B6.4: those classes carry >= A(n) − B(n) > 0 points for n >= 54, and >= (2223/160000)n − 38113/4000 for n >= 686. | PROVED, computer-assisted + REFEREED (exact vertex enumeration of 1,167 vertices; exact A > B for 54 <= n <= 900, referee to 2,000; per-n Farkas certificates for 6 <= n <= 53; brute force at n = 11) | PROOF_ATTEMPT_2 §2; `proof2_checks.py verifyB6 900` |
| **Theorem C** | 2t + P >= A(n) − B(n), with P the points in classes of m <= n/6. For n >= 192 an IRDCS with t <= 1 has a modulus <= n/6. If all moduli exceed n/6, then t >= 0.00694n − 4.77. | PROVED, computer-assisted + REFEREED; tested on all 262,646 IRDCS with n <= 36 | PROOF_ATTEMPT_2 §2.3, R6 |
| LP with <= 5-hit classes | Infeasible for every n. | PROVED (referee upgrade R5) | PROOF_ATTEMPT_2 R5 |
| Heft identity | (n−1)(Σ1/m_i − 1) = 1 + Σ(σ_i − 1), with σ_i = (a_i − 1 + n − e_i)/m_i. | Proof written; re-derived by the construction checker (§11.5), not by a proof referee | CONSTRUCTION_NOTES §6.1 |
| Pencil lemma | Classes through an external point c are disjoint on [1,n] iff their pairwise lcms are >= c (right side) or >= n+1−c (left side). | Proof written; re-derived by the construction checker, not by a proof referee; checked for n < 40 (checker: n <= 35, 1,116,360 cases) | CONSTRUCTION_NOTES §5, §11.5 |

**Reach of the LP method (CHECKED, float LP; not a theorem).**
* With classes of <= 6 hits the LP is feasible for n ∈ {43, 50, 60, 70, 80, 90, 100, 120, 150}. So at those n, B6 is exactly what Farkas certificates over this relaxation can give.
* The continuum threshold lies in [8/51, 4/25). This is a numerical grid-LP value, and neither end has an exact certificate.
* At n = 120 there is a fractional cover with all moduli >= 18 and every y <= 0.057.
* These limits hold for this relaxation only. Stronger relaxations (lane, Mirsky–Newman, Chvátal–Gomory cuts) are not excluded.

### 3(c) Near-miss data

**Certificates with few 2-hit classes.**
* **36 files with exactly two 2-hit classes, at 29 lengths:** 53, 55, 57, 58, 60, 61, 65, 66, 68, 69, 72, 77, 79, 81, 82, 84, 85, 86, 87, 88, 89, 90, 91, 94, 97, 100, 101, 106, 107. They are in `results/P04/construct/near_miss/`, indexed with SHA-256 in `results/P04/README.md`. The n = 58 cover is the one printed in PROOF_ATTEMPT_2 §1.1; n = 60, 65, 66 are the construction checker's covers (CONSTRUCTION_NOTES §11.3); all four were saved as JSON in commit `4ef1deb`.
* **3 files with exactly three 2-hit classes:** n = 54, 55, 56 (n = 54 and 56 from CONSTRUCTION_NOTES §11.3; n = 55 is the n = 54 cover extended by one point).
* All 39 were re-checked in the fact-check with both verifiers: ACCEPT at H = 2, REJECT at H = 3.
* Label: VERIFIED_FINITE_RESULT for "these IRDCS exist". They are not P04 candidates.

**No IRDCS with t <= 1 for n <= 71.**
* **n <= 16:** H = 2 brute-force counts, plus the n = 11 cover (t = 4) and its mirror image.
* **n = 17..52:** endsearch `-t 2 -L 3` UNSAT.
* **n = 53:** exhaustive count of t <= 2 covers = 2, which are the stored certificate and its mirror image.
* **n = 54..71:** endsearch `-t 1 -L 3` UNSAT (n = 70: 4,186,245,682 nodes, 6,877 s; n = 71: 6,885,341,695 nodes, 11,317 s), with sound reflection symmetry breaking.
* **Scope.** For n >= 17 this rests on one code base; the proof referee validated its cap logic against dlx for n = 20..36 (R8).
* **Status of the scan.** Stopped at n = 72 (the run was killed by a container restart before finishing); each n costs about 1.5–1.7× the previous one (1.46–1.67 over n = 65..71).

**t_min(n)** (exact values):

| t_min | n |
|---|---|
| 5 | 17, 19 |
| 4 | 11, 18, 20–23, 27–29, 31–36, 40 |
| 3 | 24–26, 30, 37–39, 41–52, 54, 56 |
| **2** | **53, 55, 57, 58, 60, 61, 65, 66, 68, 69** |
| none (no IRDCS) | 1–10, 12–16 |

Notes: the values at 40 (t <= 4 SAT) and 51, 52 (t <= 3 SAT) come from the construction checker's endsearch runs (CONSTRUCTION_NOTES §11.3); no certificate is stored for them. t_min(56) = 3 uses N_{<=2}(56) = 0, which rests on endsearch alone (run with and without its symmetry cut; a CP-SAT cross-check ended UNKNOWN).

Only bounds are known elsewhere:
* 59, 62–64, 67: >= 2 (the construction checker's tabu runs found t = 3 covers there; not stored);
* 70, 71: >= 2 (t <= 1 scan; no t = 2 certificate known at these n);
* the other certified lengths 72..107: ∈ {1, 2};
* all other n <= 114: >= 1.

**Exact low-defect counts** (single code base):
* N_{<=3}(n) = 0 for n = 31..36 (and for every n <= 36 except 24–26 and 30, where t_min = 3); then 2, 14, 12, 0, 6, 4, 10, 14, 30, 22, 22, 24 for n = 37..48.
* N_{<=2}(n) = 2, 0, 2, 0, 6, 2 for n = 53..58.
* Growth of N_{<=3} is about ×1.2 per unit of n (least squares over the nonzero values for n = 37..48: ×1.18; ×1.06–1.25 depending on the fit), against about ×1.5–1.7 for all IRDCS.

**Structure of the 36 t = 2 near-misses:**
* heft ∈ [0.999, 1.013];
* a run of 3–15 consecutive moduli, all used;
* a backbone with m <= n/5 carrying about 0.19n–0.54n points;
* mostly 3- and 4-hit classes;
* no 2-hit class has the shape that restricting an H = 3 cover would leave: a = m never occurs, and a + 2m − n ranges over 2..75, never 1.

### 3(d) Negative results and killed conjectures

Killed by counterexample:
1. "t >= 3 always": false at n = 53.
2. "Some class starts or ends in the middle third": false at n = 53.
3. "No exact cover of [1, 2M+1] with moduli <= M": false for M = 21..37.
4. "Every IRDCS has a crossing 2-hit class": false at n = 20, 23, 29, 32, 34, 35 and 44.
5. "t_min = 2 for odd n, 3 for even n": false at n = 58 (also at 60, 66 and 68).
6. "Fixing the minimum-modulus class makes the LP infeasible": false at n = 60.

Negative results about methods:
* **Plain LP.** Feasible for every tested n >= 11, with fractional t_min = 0.
* **Two-sided relaxation.** Q_min is about 0.26–0.31n. **Conjecture T** (Q = ⌈0.35n⌉ is infeasible for every n >= 18) is open; it is checked for n = 18..40, 50, 60, 70 and 80. These checks are CP-SAT INFEASIBLE answers with no checkable proof; the referee re-ran only n = 50 and 60, and n = 90 is UNKNOWN.
* **Pencils.** Covers made of 2 pencils: none. Covers made of 3 pencils: very rare.
* **Heuristics** (incomplete; all restricted to moduli >= 4, CONSTRUCTION_NOTES §11.4). Tabu, LNS and DFS found no t <= 1 cover for n = 58..120, and nothing better than t = 2 up to n = 200. 5,442 LNS repairs were exhaustively refuted inside their neighbourhoods. The tools missed known t = 2 covers in calibration runs. "Not found" here says nothing about existence.
* **Packings with holes** (moduli >= 5). Never better than 2 × (best t).
* **Exploratory, unreviewed:**
  * reflection-symmetric covers (every class its own mirror image) cannot exist for even n, because n/2 and n/2+1 would share a class of modulus 1; for odd n there is only an exploratory CP-SAT probe over an unrecorded range;
  * the fixed ℤ-disjoint small-modulus cores that were tried (n = 150..300) were infeasible;
  * the small deletion-minimal infeasible point sets that were found sit at both ends.

## 4. Methods attempted

* **Two verifiers:** Python and C.
* **CP-SAT:** UNSAT for n <= 80.
* **Dancing links (dlx.c):** plain engine n <= 95 and n = 100; fast mode n <= 114.
* **endsearch MRV:** UNSAT for n <= 108; it also drives the scans.
* **SAT with DRAT/DRUP proofs:** n <= 84.
* **Brute force:** n = 3..61 (n = 1, 2 are trivial).
* **LP/Farkas:** Theorems B, B6, C.
* **Other probes:** unsat cores and end-window relaxations; periodic cores; symmetric covers; lanes and the mod-4 relaxation.
* **Construction:** tabu, LNS, pencils, maximal extension, restricted CP-SAT.

## 5. Independent reviews

Every review found **no soundness bug**.
* **PROOF_REFEREE:** wording issues only (now applied to PROOF_ATTEMPT in commit `4ef1deb`).
* **PROOF_ATTEMPT_2 referee:** constant rounding, three factual slips, LP scope; corrected in place.
* **ENDSEARCH review:** F1–F4 applied.
* **DLX review:** F1–F4 applied; F2 ledger NOTE plus a committed-source re-run; F5 deferred.
* **SAT review:** M1–M3 applied; `drat-trim` still pending.
* **CP-SAT/verifier review:** D1 applied; the 7 conditional n re-run; corpus additions and Python MALFORMED handling not applied.
* **Construction checker** (CONSTRUCTION_NOTES §11): every certificate valid; corrected the T = 2 landscape, the "moduli >= 4" scope of heuristic negatives and the LNS bookkeeping.

## 6. Compute spent (estimate)

* **Ledger:** 21.4 CPU-hours as Σ wall seconds × threads (dlx 13.9, endsearch 5.4, CP-SAT 1.2, brute force 0.4, mod-4 0.3, SAT 0.2). This overstates CPU time on the oversubscribed VM.
* **Scans:** 3.7 hours (sum of every `secs=` field in the two-hit-class scan logs).
* **Runs in progress:** about 1.5 hours.
* **Agent-reported:** about 2.5 hours, plus 1–3 hours unreported.
* **Total:** about 28–32 CPU-hours, over about 6 hours of wall-clock time.

## 7. Reproduction

* `python3 results/P04/summarize_ledger.py`
* **Verifiers:** loop both over `near_miss/*.json`.
* **endsearch:** `gcc -O3 -march=native -DW=2 -o /tmp/es src/p04/endsearch.c; /tmp/es -H 3 -c 1 96`
* **endsearch frontier:** `python3 src/p04/run_frontier.py 100 100 --parts 3 --depth 4` (appends to the ledger).
* **dlx:** `gcc -O3 -march=native -o /tmp/dlx src/p04/dlx.c; /tmp/dlx -n 100 --min-hits 3 --engine inc --sym --probe 99 --probe-len 2 --order 2`
* **CP-SAT:** `python3 -m src.p04.cpsat_solver --n 80 --min-hits 3 --threads 1 --ledger none`
* **SAT:** `python3 src/p04/sat_solver.py solve --n 84 --H 3 --cnc 3 --sym-depth 200 --check-proof --no-ledger`
* **Theorem checks:** `python3 src/p04/referee_checks.py all`; `python3 src/p04/proof2_checks.py verifyB6 900`; `python3 src/p04/proof2_checks.py referee 2000 400`; `python3 src/p04/proof2_checks.py smallB6`
* **Test suites:** `tests/p04/test_*.py`.

## 8. Caveats

1. Openness and novelty were not checked online during the P04 work. A check on 2026-09-25 (§2) found that Q1 is still open, and that the finite range n <= 105 is prior art (Emanuel 2011). Theorems A, B, B6 and C were not found in the sources read.
2. n = 109..114 rest on a single code base, and so does the t <= 1 scan for n >= 17.
3. Only the SAT proofs are checkable, and only by the repository's own checker. endsearch and plain dlx share the MRV algorithm.
4. The theorems are agent-refereed only.
5. `research/P04_THEORY.md` is missing.
6. Provenance quirks: `git_commit` records HEAD at run time; one dlx plain n = 100 line is superseded; the n = 114 line was not provenance-checked by the review; the endsearch n = 103 run was paused for about 11 minutes (ledger NOTE, 23:13 UTC), so its recorded wall seconds will include the pause.
7. A heuristic "not found" is weak evidence, and the heuristics were restricted to moduli >= 4.
8. Exhaustive cost grows about ×1.3–1.5 per unit n. Heuristic extrapolations of t_min (CONJECTURE, based on three data points) would put a first cover, if one exists, near n ≈ 130–250. **The finite range excludes only covers of length <= 114. It is not an argument for or against existence.**
9. No runs are live. The endsearch confirmation at n = 109 and the t <= 1 scan at n = 72 were stopped: container restarts at about 12:12 and 18:12 UTC on 2026-09-24 killed the n = 109 confirmation and the n = 72 scan before they finished (the runs restarted at 12:14 were killed at 18:12), and they were not restarted again.

## 9. Next experiments

1. **Let the endsearch confirmation continue through n = 109..114** (each n about 1.3–1.5× the previous one). The n = 100 gap is closed.
2. **Web novelty check (done 2026-09-25, §2), off-box `drat-trim` re-check, and a human or Lean review of B6 and C.**
3. **Continue the t <= 1 scan**, and spot-check it with a second code base.
4. **Needle search at n = 110..200** with 10–100× the previous budget.
5. **Structural work:** Conjecture T at n = 90..114; a t-optimised Farkas certificate; integral arguments.

**Recommendation.** Do not push DLX further by brute force. Move the main effort to a structural idea or to the next portfolio target.

---

## Fact-check log (numeric fact-checker, 2026-09-23, about 23:05–23:20 UTC)

Scope: every number and range in this report, `results/P04/README.md`, `results/P04/COVERAGE.md` and `RESEARCH_STATUS.md`, checked against the ledger, the logs, the research notes and the certificate files. The repository changed during the check (endsearch n = 102 and n = 100 finished; seven certificates were saved in commit `4ef1deb`), so the numbers above are those at about 23:13 UTC (ledger 1,339 lines, sha256 `8333a8d2317a5e4f…`).

**Checked and confirmed (no change needed).**
* **Coverage frontiers.** An independent script (own acceptance filter, own family mapping, supersession by node count in the NOTE) reproduces `summarize_ledger.py` exactly: N = 114 / 102 (>= 1 base), 102 / 95 (>= 2), 84 / 80 (>= 3); the per-base ranges (endsearch 1–102; dlx 1–114, unconditional 1–95 and 100; CP-SAT 1–80; SAT 1–84, unconditional 1–80; brute force 3–61); the ignored-line counts; the proof-checked ranges (CaDiCaL DRAT 1–80, Glucose DRUP 5–72, cnc DRAT 81–84, 0 RAT lemmas); per-base compute.
* **Ledger values.** DLX n = 114: 2,393,615,773 nodes, 5,641.753 s, 3 parts. DLX n = 101..113 node totals match the DLX review table. Endsearch n = 99..102 use source `ca694f65`. The seven CP-SAT unconditional re-runs (71, 73–75, 77–79) exist. The mod-4 lines cover exactly n = 9..260 (252 lines).
* **Certificates.** I rebuilt the C verifier (`gcc -O2 -std=c99`) and ran it and `verifiers/p04_verify.py` on all 39 files in `near_miss/`: every file is ACCEPTED at `--min-hits 2` and REJECTED at `--min-hits 3` by both. File names match n and t. Every README row (classes, modulus range, 2-hit classes, sha256 prefix) was recomputed: 39/39 match. The §11.3 texts match the saved files. The n = 58 text cover of PROOF_ATTEMPT_2 §1.1 was also verified independently and equals the saved file.
* **Structure claims.** Heft [0.99905, 1.01283]; runs 3–15; a + 2m − n ∈ [2, 75]; m − a >= 1; minimum modulus 6–13.
* **t_min and counts.** An independent C enumerator (branch on the lowest uncovered point) reproduces all IRDCS counts and t histograms for n = 11..30 (matching `bruteforce_counts.json` and PROOF_ATTEMPT Table 4.1), #{t <= 4} = 26, 4, 6, 20, 30, 14, 38 for n = 30..36, and N_{<=3}(37..41) = 2, 14, 12, 0, 6. So t_min for n <= 41 is confirmed with a second code base. The sum of IRDCS counts for n <= 36 is 262,646. The t <= 1 scan logs show UNSAT for n = 54..69 and no SAT line.
* **Theorem constants** match the source notes: n/5, n/6, 1,167 vertices, 54 <= n <= 900 (referee 2,000), 6 <= n <= 53, n >= 686, δ = 2223/160000, 38113/4000, 192, 0.00694n − 4.77 (safe rounding of 0.006947n − 4.764), n/10 − 11/2, n >= 56, n <= 400, [8/51, 4/25), y <= 0.0568, and the LP n list.
* **Review and test counts.** 4,233 checks and 23/23 mutants (endsearch), 27/27 (DLX), 183 CNF hashes and 3,870 checker runs (SAT); 20, 26, 23 and 16 test functions in `test_cpsat.py`, `test_cpsat_verifier_review.py`, `test_sat.py` and `test_sat_review.py`. `tests/p04/test_endsearch.py --quick` re-run: 2,829 checks, 0 failures, 0 warnings (28 s). Finding IDs: F1–F9, F1–F5, M1–M5, D1 and O1–O5 all exist.
* **Other facts.** All README paths exist except the flagged `research/P04_THEORY.md`. The reproduction-command flags exist in the CLIs. The dossier dates and n = 344 are correct. The killed-conjecture n values and Conjecture T range match the sources.

**Discrepancies found and fixed.**
1. *Frontier (live change).* Endsearch n = 102 (23:00 UTC) and n = 100 (23:12 UTC) landed during the check. So >= 2 code bases now holds for n <= 102 (was <= 99 plus 101), unconditional >= 1 for n <= 102 (was 101), and the single-code-base range is 103..114 (was 100, 102..114). Updated here, in RESEARCH_STATUS.md, in README.md (live logs, `frontier.jsonl`), and in COVERAGE.md (regenerated).
2. *`summarize_ledger.py` bug.* `log_seconds` summed only the first `secs=` field per line, so the t <= 3 times in `min_two_hit_cap.txt` were missed. Fixed (sum every field): scan compute 3.56 → 3.67 h. Ledger compute is now 21.36 CPU-h (was 19.34 before the two endsearch lines).
3. *Near-miss counts.* "32 certificates at 25 lengths, n = 58 text only" is superseded: there are now 36 t = 2 files at 29 lengths (plus 58, 60, 65, 66) and 3 t = 3 files. The README index got 7 new rows and RESEARCH_STATUS was updated.
4. *t_min table.* Added 60, 65, 66 (= 2) and 54, 56 (= 3, certified). Took 40 (= 4) and 51, 52 (= 3) from the checker's endsearch runs. Removed the "t_min(60) UNVERIFIED" entry, now certified.
5. *"N_{<=3}(n) = 0 for n <= 36" was false* (t = 3 covers exist at n = 24–26 and 30). Corrected to n = 31..36.
6. *Growth ×1.1 was not supported.* Least squares gives ×1.18 (range ×1.06–1.25), matching the construction checker. Corrected.
7. *Node-count identity range.* "n = 71..97" was impossible, since dlx plain has no line at 96..97. The ledger shows endsearch = dlx plain + 1 at every n = 1..95. Corrected here and in RESEARCH_STATUS.
8. *DLX replica range.* "Whole trees for n <= 84" overstated it: the review says n = 1..55, 60 and 64..84. Corrected.
9. *Third-point wording.* "Misses n+1 by 2..75" was off by one. Corrected to "a + 2m − n ∈ [2, 75], never 1; a = m never occurs".
10. *Backbone share.* The measured range is 0.19n–0.54n, not 0.2n–0.5n. Corrected here and in RESEARCH_STATUS.
11. *t <= 1 scan cost.* "About 1.65× per n" became "1.5–1.7×" (measured 1.46–1.67 for n = 65..69).
12. *Scope of the heuristic negatives.* Added "moduli >= 4", per the construction checker.
13. *Heft identity and pencil lemma.* Were "not refereed"; the construction checker has since re-derived both.
14. *RESEARCH_STATUS* said the first referee's corrections were "not yet applied" to PROOF_ATTEMPT.md. They were applied in `4ef1deb`. Corrected.
15. *Compute total.* Updated to about 28–32 CPU-h to reflect items 1–2 (an estimate).

**Not verified (left as stated, attributed).** Agent-reported compute; the float-LP results; the t = 3 covers at 59, 62–64, 67 and the endsearch SAT runs behind t_min(40, 51, 52), which have no stored certificate; the construction checker's CP-SAT runs; external claims about MathOverflow (no network).

---

## Audit log

**Audit by the claims auditor, 2026-09-23, about 22:56–23:00 UTC.** The ledger was unchanged at that time (1,336 lines, sha256 `3e808924e2bf58f4…`). I compared this report and `RESEARCH_STATUS.md` with `research/P04_PROOF_REFEREE.md`, the Referee notes of `research/P04_PROOF_ATTEMPT_2.md`, the four code reviews, `research/P04_CONSTRUCTION_NOTES.md` (including the construction checker's §11, written concurrently), `results/P04/COVERAGE.md` and the ledger.

**Result.** Nothing in the report or in `RESEARCH_STATUS.md` claims or hints that P04 is solved, or that the answer is likely negative or positive.
* The finite ranges are stated as finite.
* The single-code-base ranges (n = 100, 102..114, and the t <= 1 scan for n >= 17) are labelled.
* The symmetry and pruning lines are separated from the unconditional ones.
* The caveats about the offline openness check, the self-written DRAT checker and the superseded n = 100 DLX line are present.
* Every theorem statement matches its refereed version, including the corrected B6.4 constant (R4), the R5 upgrade, the Theorem C constants (R6) and the R7 scope.

I made the following minimal corrections.

| # | where | problem | fix |
|---|---|---|---|
| A1 | Abstract | "The LP/Farkas method **provably** reaches no further than >= 6 hits". R5 of PROOF_ATTEMPT_2 says "K = 6 feasible" is a float-LP result at tested n, and [REF] §6.5 / R7 say stronger relaxations are not excluded. | Reworded as a float-LP finding at the tested n, not a theorem. |
| A2 | §3(a), endsearch | "Node counts equal dlx plain + 1 for every n = 71..97". dlx plain has no ledger lines at n = 96..99. | Changed to 71..95. I checked the identity in the ledger for n = 66..95. |
| A3 | §3(a), dlx | "whole trees for n <= 84". The DLX review lists whole H = 3 trees for n = 1..55, 60 and 64..84 only. | Corrected. |
| A4 | §3(a), mod-4 line | It was not stated that the result depends on the missing, unrefereed "Theorem 4.3". | Added the conditionality. |
| A5 | §3(b) heading and intro | "Each was refereed", but two rows (heft identity, pencil lemma) are not refereed. | Scoped to the refereed rows. |
| A6 | §3(b), positional lemma | "one sub-bullet corrected to k > c−1". The correction was never applied: `P04_PROOF_ATTEMPT.md` still reads "If m ≤ n/c then k ≥ c", and it contains no referee notes at all. The same file also still has the overstatement "no linear or weighting argument can reach small moduli" ([REF] §6.5). | Changed to "not yet applied". I also added this to §5 and to caveat 4. PROOF_ATTEMPT.md itself was not edited. |
| A7 | §3(b), LP reach | "So B6 is exactly what Farkas certificates … can give", and the threshold was stated as fact. | Scoped to the tested n, and the threshold marked as a numerical grid-LP value (referee note in §2.4). |
| A8 | §3(c), low-defect counts | **Wrong in substance.** "N_{<=3}(n) = 0 for n <= 36" contradicts the t_min table in this report (t_min = 3 at 24–26 and 30) and Table 4.1 of PROOF_ATTEMPT. The error came from the summary of `P04_CONSTRUCTION_NOTES.md` §0. Its own §3 table and `construct/counts_lowdefect.txt` give 0 only for n = 31..36. | Corrected to "0 for n = 31..36 (also 27–29, 40)". The same error remains in `P04_CONSTRUCTION_NOTES.md` §0, which I did not edit. |
| A9 | §3(c), t_min | See the note below this table. | Left the fact-checker's table unchanged; added the pointer to this note. |
| A10 | §3(d), Conjecture T | "checked for n = 18..40, 50, 60, 70 and 80" did not say that these are unproved CP-SAT answers that were mostly not re-run (R8). | Added the scope. |
| A11 | §3(d), exploratory | "symmetric covers do not exist" was stated in general form. | Replaced with what was actually shown: a one-line argument for even n, and only an unrecorded-range probe for odd n. The "periodic cores" and "cores at both ends" items were scoped the same way. |
| A12 | Abstract, §3(d), caveat 7 | A heuristic "not found" was listed without saying that every heuristic run excluded moduli 2 and 3 (CONSTRUCTION_NOTES §11.4 item 2), and without an explicit disclaimer. | Added "moduli >= 4" and "says nothing about existence". |
| A13 | §8, caveat 8 | "The finite range is evidence, not an argument, for non-existence" leans towards a negative answer. The extrapolation "near n ≈ 130–250" was not labelled. | Made neutral. The extrapolation is now labelled CONJECTURE (R10 of PROOF_ATTEMPT_2; CONSTRUCTION_NOTES "CONJECTURE, weak"). |
| A14 | §5 | The PROOF_REFEREE entry did not say that its corrections are unapplied. | Added. |
| A15 | §3(c), growth | "×1.1" is fit-dependent (CONSTRUCTION_NOTES §11.4 item 5). | Added the range ×1.06–1.25; the number itself is unchanged. |

**Note for A9 (t_min certificates).** The table above predates newer certificates, so it is incomplete but not wrong. I re-verified every certificate below with both verifiers (ACCEPT at `--min-hits 2`, REJECT at `--min-hits 3`, with the stated t). None is a JSON file in the repository yet, so they should be saved to `results/P04/construct/`.
* **n = 60, t = 2.** R8 says no certificate is stored "in the repository or in /tmp". In fact one is in `/tmp/p04_proof/mtmin.txt` (sha256 `f3d56e0e…`; the first proof attempt's positional CP-SAT run), and the same cover is now printed in `P04_CONSTRUCTION_NOTES.md` §11.3. With the t <= 1 scan, **t_min(60) = 2**, so the "UNVERIFIED" note is resolved.
  `{"n":60,"classes":[[6,8],[7,9],[10,13],[5,14],[12,15],[8,16],[11,17],[17,18],[13,19],[1,20],[18,21],[15,22],[2,24],[3,26],[4,27],[20,28],[9,35]]}`
* **n = 65 and n = 66, t = 2** (CONSTRUCTION_NOTES §11.3). With the t <= 1 scan, **t_min = 2** at both.
* **n = 54, t = 3.** The table value t_min(54) = 3 needs a t = 3 certificate. None was in the repository: the P05 n = 54 files have t = 12 and t = 9. One is in `/tmp/p04_proof/mt.txt`:
  `{"n":54,"classes":[[1,9],[5,10],[9,11],[12,12],[8,13],[14,15],[7,16],[16,17],[4,18],[13,19],[18,20],[3,23],[6,24],[2,25],[17,26],[11,30]]}`
  A second one is in CONSTRUCTION_NOTES §11.3.
* **n = 56, t = 3** (CONSTRUCTION_NOTES §11.3). With N_{<=2}(56) = 0 from the §1.1 enumeration of PROOF_ATTEMPT_2, **t_min(56) = 3**.
* **Not verified by me.** The construction checker also reports endsearch SAT at T = 3 for n = 49..52 and at T = 4 for n = 40. That would make t_min(51) = t_min(52) = 3 and t_min(40) = 4 exact.
* **Action for the fact-checker:** update the t_min table.
* **Error in the construction checker's §11.3 table.** It lists n = 58 as "2–3" (open). This is wrong: the verified t = 2 cover of PROOF_ATTEMPT_2 §1.1 and the t <= 1 scan give t_min(58) = 2.

**Re-checked by the auditor, with no change needed:**
* All 32 near-miss files: ACCEPT at H = 2 by both verifiers, REJECT at H = 3 by both.
* The n = 58 text certificate: t = 2, both verifiers.
* The COVERAGE headline (114/101, 99/95, 84/80) and the single-code-base list (100, 102–114).
* The t <= 1 scan log: UNSAT for n = 55..69, and n = 70 still running.
* The `-s` and `-S` reflection options used by the scan were reviewed as sound (ENDSEARCH review §1).
* The mod-4 lines: 252 lines, n = 9..260, all RESTRICTED, citing the missing theory note.
* The theorem statements and constants against [REF] §1–§3 and R1–R6.
* The CLI flags in §7 exist in the current sources.

**Not re-checked by the auditor:**
* The writer's re-run of the endsearch `--quick` suite (2,829 checks).
* The compute estimates.
* Openness and novelty. This is still impossible offline: the status rests on the dossier dated 2026-09-23.

**Follow-up by the orchestrator (about 23:25 UTC).** Items flagged above as open have since been done:
* A6 and A14: the first referee's corrections are now applied in `research/P04_PROOF_ATTEMPT.md` (commit `4ef1deb`).
* A8: the "N_{<=3}(n) = 0 for n <= 36" error in `P04_CONSTRUCTION_NOTES.md` §0 is corrected (commit `4ef1deb`).
* A9: the certificates at n = 54, 56 (t = 3) and 58, 60, 65, 66 (t = 2) are saved as JSON in
  `results/P04/construct/near_miss/` and accepted by both verifiers at H = 2, rejected at H = 3. The n = 58 entry of the
  construction checker's §11.3 table is corrected to 2.
* Next experiment 1 of the draft (endsearch at n = 100) is done: UNSAT, so two code bases now cover every n <= 102.
* Update at about 23:32 UTC: the endsearch confirmation at n = 103 is UNSAT (760,951,097 nodes; its 1,864 s wall time
  includes the 11-minute pause noted in caveat 6). Two code bases now cover every n <= 103, and the single-code-base
  range is n = 104..114 (ledger 1,340 lines, sha256 `a4d63a66dc2e2ab7…`). The report text above was updated to match;
  the Fact-check and Audit logs are left as written.
* Update at about 23:44 UTC: the t <= 1 scan at n = 70 is UNSAT (4,186,245,682 nodes, 6,877 s), so no IRDCS with at
  most one 2-hit class exists for any n <= 70; the scan continues at n = 71.
* Update at about 23:59 UTC: the endsearch confirmation at n = 104 is UNSAT (1,039,303,053 nodes, 1,620 s). Two
  code bases now cover every n <= 104; the single-code-base range is n = 105..114 (ledger 1,341 lines, sha256
  `7fcc38574833d047…`).
* Update at about 04:20 UTC (2026-09-24): endsearch confirmations at n = 105..108 are UNSAT (node counts in §3(a));
  two code bases now cover every n <= 108, and the single-code-base range is n = 109..114. The t <= 1 scan is UNSAT
  at n = 71 (6,885,341,695 nodes). Ledger 1,345 lines, sha256 `e026b70d63fd77b9…`.
* Update at about 18:20 UTC (2026-09-24): the background runs were stopped: container restarts at about 12:12 and 18:12 UTC on 2026-09-24 killed the n = 109 confirmation and the n = 72 scan before they finished (the runs restarted at 12:14 were killed at 18:12), and they were not restarted again. The P04 record therefore ends at n <= 108 (two code bases), n <= 114 (one code base) and n <= 71 (t <= 1 scan).
