# Part II outline: the three-hits question (T2-R04) as a possible second part of a joint IRDCS paper

Written 2026-09-26 by the take2 publication-workflow agent for T2-R05. Source: `take2/T2-R04_irdcs-three-hits/AUDIT.md`
(T2-R04 = repository P04 = MathOverflow 462981 Q1 = MPS 2009 Open Problem (4)), in particular its §3 (results and
labels), §5 (issues I1-I10), §7 (publication rows) and §10 (next steps). Nothing here has been put into `main.tex`. All
labels below are those of the T2-R04 audit; this outline does not upgrade any of them.

## 1. The decision (human)

Should the Q1 material appear as **Part II of one joint paper** with the T2-R05 result (`main.tex` = Part I), as a
**separate short note**, or **not at all** for now?

| option | for | against |
|---|---|---|
| A. Joint paper, e.g. "On two questions of Myerson on incongruent restricted disjoint covering systems" (the working title proposed in the T2-R04 audit §7) | shared definitions, literature and certificate/verifier infrastructure; both parts answer or bear on questions from the same MathOverflow list; one expert (G. Myerson) can review both; the Q1 material is too thin to stand alone | Part II has no resolution of Q1, only obstructions and data. Its new finite range (n = 106..114) has no checkable certificate. It needs a paper-grade write-up of an exact LP-duality certificate. It would lengthen and could **delay** Part I, and priority risk is the dominant risk for Part I (`../AUDIT.md` §8) |
| B. Separate short note later (e.g. *Integers* or *J. Integer Sequences*, venue fit unverified) | Part I goes out now, unchanged; Part II can mature (certificates, human check of Theorem B) | two submissions; some duplicated preliminaries |
| C. Do not publish the Q1 material yet | no extra work | the obstruction theorems and near-miss data stay unpublished |

**Constraint from both audits:** Part II must not delay Part I. If option A is chosen, Part I should be frozen first
(expert review started, archive DOI prepared), and Part II added only if it is ready at the same time.

## 2. What Part II would contain

Notation: an *H-cover of length n* is a set of classes with distinct moduli that partitions [n], every class having at
least H points; an IRDCS is an H = 2 cover. Q1 asks whether an H = 3 cover exists for some n. t denotes the number of
classes with exactly two points.

| section | content (T2-R04 audit item) | label (T2-R04 audit) | work still needed |
|---|---|---|---|
| II.1 Question and prior work | Q1 = MPS 2009 Open Problem (4) and MathOverflow 462981 Q1. Emanuel 2011 Ch. 4: no IRDCS with every class hit >= 3 times for n <= 105, a positional constraint, and the order bound t <= floor((31n + 111)/100) | prior art (cite prominently) | none |
| II.2 Preliminaries | restriction lemma (Q1 is equivalent to an IRDCS with t = 0), the lane/positions lemmas, reflection, the heft identity (S8) | mostly `LIKELY_KNOWN` / folklore | attribution: MPS doubling; Emanuel's primary positions and doubling remark |
| II.3 Theorem B | every H = 3 cover of [1, n] has a class of modulus <= n/5 (>= 5 hits), with a fully human-readable proof by a piecewise-linear weight (S3); Corollaries B2, B3 | `PROOF_DRAFT`; re-derived line by line by the T2-R04 audit; `NO_PRIOR_ART_FOUND` | a human check |
| II.4 Theorems B6 and C | B6: some modulus <= n/6. C: every IRDCS satisfies 2t + P >= A(n) - B(n), so an IRDCS with all moduli > n/6 has t >= 2 for n >= 192 and t >= 0.00694n - 4.77 in general (S1, S2). These are computer-assisted with an **exact** certificate: a 1167-vertex arrangement, exact rationals, an analytic tail, and Farkas certificates for n <= 53. **They are vacuous for n <= 114 (B6) and n <= 191 (C)**, since no H = 3 cover exists there (issue I6) | `PROOF_DRAFT` (computer-assisted); `NO_PRIOR_ART_FOUND` -> `NOVELTY_REQUIRES_EXPERT_REVIEW` (LP-duality weight certificates are a standard technique) | a paper-grade write-up of the certificate (tables of the weights as exact rationals, the arrangement argument), code and hashes as supplementary material, and a human check of the B6 reduction |
| II.5 LP reach | the LP with classes of <= 5 hits is infeasible for every n (proved); the continuum threshold is in [8/51, 4/25) (S9) | first part `PROOF_DRAFT`; rest `EXPERIMENTAL_OBSERVATION` (float LP) | state the numerical part as numerical |
| II.6 Finite range | Emanuel: none for n <= 105. Independent multi-solver confirmation with DRAT/DRUP proofs for n <= 84, externally checked by drat-trim at n = 40, 60, 70, 80. Extension to n = 106..108 by two implementations of one MRV search, and to 109..114 by a single code base (S4) | n <= 105: `KNOWN_RESULT` (re-verified); 106..108: `VERIFIED_FINITE_RESULT` (repository-internal, node counts only); 109..114: single code base | either a checkable certificate for 106..108 or the honest wording "two implementations of the same search" (issue I3); flag 109..114 as single-code-base |
| II.7 Data | 36 IRDCS with exactly two 2-hit classes at 29 lengths 53..107, and 3 with exactly three (S5); no IRDCS with t <= 1 for n <= 71 (single code base for 42 <= n <= 71) and a t_min(n) table (S6) | S5 `VERIFIED_FINITE_RESULT`; S6 `VERIFIED_FINITE_RESULT` with a single code base for 42..71 | archive the 39 near-miss certificates with a manifest, next to Part I's archive; a second code base for spot values of S6 |
| II.8 Remarks | Theorem A (no H = 3 cover with all classes of exactly 3 points), with its 10-line proof, stated as a known result (S7) | **`KNOWN_RESULT_NEW_PROOF`**: implied by Emanuel 2011 Ch. 4 (issue I1) | relabel; do not present it as new |
| II.9 Open problems | Q1 itself; improving Emanuel's order bound by the LP method (T2-R04 §10 step 3, an untested idea); an integral argument in the band (n/6.4, n/2) | `CONJECTURE`-grade ideas | none |

## 3. What must stay out of Part II (T2-R04 audit §5)

* The "no H = 3 cover containing a modulus-4 class for n = 9..260" lines. They depend on a "Theorem 4.3" of a missing
  note (`research/P04_THEORY.md`) (I4).
* Any claim of "new totals" for the IRDCS counts n <= 36. They are in OEIS A123298 and Emanuel 2011 App. A.1 (I2); cite
  them as a validation of the enumerators instead.
* The extrapolation "a first H = 3 cover, if one exists, near n = 130-250" (I9). It rests on three data points and is
  not evidence.
* The t <= 1 scan presented as evidence about Q1 (I10). It implies non-existence of H = 3 covers only for n <= 72;
  present it as data about the IRDCS landscape.

## 4. Shared material between the parts

* Definitions: classes, S_n(a, m), IRDCS / H-covers, reflection (Part I Lemma 2.1).
* Literature: MPS 2007/2009, Emanuel 2011/2012, OEIS A123298, MathOverflow 462981 (Part I `refs.bib`, verified
  2026-09-26).
* Certificate and verifier infrastructure: JSON certificates, SHA-256 manifests with the convention of
  `../MANIFEST_H4.md`, a short reference checker, and the same-model caveat on all checkers.
* The AI-use disclosure and authorship decision, which apply to both parts.

## 5. Suggested order of work if option A is chosen

1. Freeze Part I and start its expert review (G. Myerson), including a question on whether B6/C and the near-miss data
   are known or of interest (T2-R04 audit §10 step 6).
2. Apply the T2-R04 labelling fixes I1-I3, I6 in a take2 copy of the Part II material (T2-R04 audit §10 step 2).
3. Write Part II §§II.1-II.3 and II.6-II.9 (cheap). Then write II.4, the exact certificate, as the main cost.
4. Decide at that point whether Part II is ready; if not, fall back to option B.
