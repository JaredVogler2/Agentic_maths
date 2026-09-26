# T2-R05 (IRDCS with minimum modulus >= 3) — take2 audit

take2 ID: **T2-R05** = repository P05 (MathOverflow Q2: irredundant distinct covering systems of every length n >= 17 with minimum modulus >= 3).
Audit date: 2026-09-26. Auditor: take2 audit subagent (Prompt2 §21 workflow). Status of this file: IN PROGRESS (written incrementally).

## 1. Frozen problem statement

**Source.** MathOverflow question 462981 ("Open problems which might benefit from computational experiments"),
answer by Gerry Myerson on incongruent restricted disjoint covering systems (IRDCS), question **Q2**; repository
dossier `research/P04_SOURCE_DOSSIER.md` (Q2) and `prompts/P05_EXACT_CONGRUENCE_COVER_MIN_MODULUS.md`. The
definition of IRDCS is that of Myerson, Poon and Simpson (MPS), *Incongruent restricted disjoint covering systems*,
Discrete Math. 309 (2009) 4428-4434, DOI 10.1016/j.disc.2009.02.002.

**Definition (frozen, as in `research/P05_PROOF.md` §1).** An IRDCS of length n (n >= 1) is a finite set of
congruences x = a_i (mod m_i), with pairwise distinct moduli m_i >= 2, such that
* (C2) every x in [1, n] satisfies exactly one of the congruences, and
* (C3) every congruence is satisfied by at least two integers of [1, n].
Classes need not be disjoint in Z; only exactness on [1, n] is required ("restricted", "disjoint").
"Incongruent" = distinct moduli (C1).

**Question Q2 (T2-R05).** Is it true that for **every** n >= 17 there is an IRDCS of length n whose minimum modulus is
>= 3 (equivalently, every modulus is >= 3)?

**Context.** MPS obtain IRDCS for every n >= 17 by the doubling {(1,2)} U 2C, which necessarily uses modulus 2. Covers
exist for n = 11 and every n >= 17 and for no other n (MPS; re-verified in the repository for n <= 24).

**Repository's candidate answer (frozen for this audit).** YES, conditional on a finite hypothesis (H) of 351
explicit certificates (Main Theorem, `research/P05_PROOF.md` §8), with the corollary "a cover with minimum modulus
>= 3 exists iff n = 11 or n >= 17" (Corollary 8.1, which adds a finite non-existence table for n <= 16). Stronger
companion statement: an IRDCS with **every modulus divisible by 3** exists for 98 <= n <= 107 and every n >= 109,
and (candidate characterisation) for no other n.

Take2 does **not** re-derive the theorem (Prompt2 §21); this audit runs the verification / publication workflow.

## 2. What exists (file map)
_(pending)_

## 3. Strongest results with labels
_(pending)_

## 4. Reproducibility check
_(pending)_

## 5. Issues found
_(pending)_

## 6. Current literature / open status (dated, with URLs)
_(pending)_

## 7. Publishable partial results and gaps
_(pending)_

## 8. Bottleneck
_(pending)_

## 9. Expected return
_(pending)_

## 10. Recommendation and concrete next steps
_(pending)_
