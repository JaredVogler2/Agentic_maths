# T2-R04 (IRDCS with every class hit >= 3 times) — take2 audit

Take2 ID: **T2-R04** (= repository P04; MathOverflow Q1 on incongruent restricted disjoint covering systems).
Auditor: take2 audit agent, 2026-09-26. Governing program: `Prompt2` §21. Naming: `take2/README.md`.
Status of this file: IN PROGRESS (written incrementally; sections marked TODO are not yet filled).

## 1. Frozen problem statement

Frozen from `research/P04_SOURCE_DOSSIER.md` and `results/P04/REPORT.md` §1 (unchanged by this audit).

* A **class** is (a, m) with m >= 2 and 1 <= a <= m; as a set S(a,m) = {x in [1,n] : x ≡ a (mod m)}; its **hits**
  are |S(a,m)|.
* An **H-cover of length n** is a finite set of classes with pairwise distinct moduli such that every x in [1,n] lies in
  exactly one class and every class has >= H hits. An **IRDCS** (incongruent restricted disjoint covering system,
  Myerson–Poon–Simpson) is an H = 2 cover. For an IRDCS, t = number of 2-hit classes.
* **T2-R04 question (MathOverflow 462981, answer by G. Myerson, "Q1"; originally Myerson–Poon–Simpson 2009 Open
  Problem (4) = IWOCA 2007 Open Problem (6)):** does an H = 3 cover exist for some n? Equivalently (restriction
  lemma), does some IRDCS have t = 0?
* Definition caveat (already noted in REPORT §1): the dossier literally allows m_1 >= 1; with m = 1 the problem is
  trivial, so m >= 2 is intended and used by every verifier and solver.
* Acceptance: an explicit certificate (n; list of (a_i, m_i)) accepted by two independent verifiers. Also valuable:
  certified non-existence for a new range of n, or structural theorems (Prompt2 tiers B–E).

## 2. What exists (file map)

TODO

## 3. Strongest results with labels

TODO

## 4. Reproducibility check

TODO

## 5. Issues found

TODO

## 6. Current literature / open status (dated, with URLs)

TODO

## 7. Publishable partial results and gaps

TODO

## 8. Bottleneck

TODO

## 9. Expected return

TODO

## 10. Recommendation and concrete next steps

TODO
