# Statement fidelity: Theorem M against MPS open problem (1)

Date: 2026-10-03 (UTC). Agent: PS-L055 finish-slot run (Part C step C9, §9.6). Every quotation below was read today
from a downloaded copy unless marked otherwise. SHA-256 hashes identify the copies; the full texts are not committed.

**Verdict.** Theorem M answers the question as worded in all four primary formulations that could be read, and in
the published-version wording quoted by Emanuel. The question asks only that the least modulus can be arbitrarily
large, and Theorem M gives that. Three wording points need care in any write-up (§4): the compound form of MPS
problem (1), the numbering, and Conjecture 5.1. None is a mismatch with the claim. The published Discrete Mathematics
version was **not** read (ScienceDirect HTTP 403), so the owner should check it (owner action O1).

A correction to the run's task text: here IRDCS means **incongruent restricted disjoint covering system** (MPS's
term). It does not mean "irredundant distinct covering system". "Incongruent" means the moduli are distinct.
"Restricted" means each class has at least two points in the interval. "Disjoint" means each point of [1, n] lies
in exactly one class. Irredundancy is not part of the definition, though disjointness together with the two-point
condition forces something like it.

## 1. Verbatim sources

| # | Source | Inspection | Where | Verbatim wording |
|---|---|---|---|---|
| S1 | G. Myerson, J. Poon, J. Simpson, *Incongruent restricted disjoint covering systems*, author manuscript of Discrete Math. 309 (2009) 4428–4434 (doi:10.1016/j.disc.2009.02.002), Curtin repository via figshare API, file 62384035 (sha256 `57b15428…2a74`, md5 `3d9f464f…b547b199` matches the repository's) | full text | manuscript p. 10, §5 "Open Problems" | "(1) Do there exist IRDCS with all moduli odd? Can the smallest modulus of an IRDCS be arbitrarily large?" |
| S1′ | same | full text | manuscript p. 4, §2 | "A natural question to ask concerning IRDCS is whether they exist with the least modulus arbitrarily large. As noted above the same question is asked about (unrestricted) incongruent covering systems. The best example we have found in this direction is the following length 47 IRDCS … whose least modulus is 10." |
| S1″ | same | full text | manuscript p. 1 (definition) | "We define a restricted disjoint covering system on [1, n] as a set of congruence classes such that each integer in the interval [1, n] belongs to exactly one class, and each class contains at least two members of the interval. … we describe such a system as incongruent if the moduli are distinct." |
| S2 | Myerson, Poon, Simpson, *Computing incongruent restricted disjoint covering systems*, IWOCA 2007 proceedings pp. 137–142 (https://www.mimuw.edu.pl/~rytter/MYPAPERS/IWOCA2007.pdf, sha256 `95bcb011…f094`) | full text of the paper | proceedings p. 142 (PDF p. 152), §4 | "(3) Can the smallest modulus of an IRDCS be arbitrarily large?" (problem (2) there is the odd-moduli question) |
| S2′ | same | full text | p. 137 | alternate definition: "a sequence of positive integers s1, …, sn with the property that si = m for some m if and only if si+km = m for all k for which i + km is in [1, n], and further such that any integer appearing in the sequence appears at least twice." |
| S3 | G. Myerson (ed.), Western Number Theory Problems, 18 & 20 Dec 2006, problem 006:13 (Myerson and Simpson), https://westcoastnumbertheory.org/wp-content/uploads/2017/09/wcnt-problems-2006.pdf (sha256 `b73662c4…14bef4`) | full text of the problem | PDF p. 4 | definition "a collection of congruences x ≡ ai (mod mi), i = 1, …, t, with 1 < m1 < … < mt, such that every x in [1, n] satisfies exactly one of the congruences, and every congruence is satisfied by at least two numbers in [1, n]"; question "(iii) Are there IRDCS with arbitrarily large values of m1?" |
| S4 | P. R. Emanuel, *Covering systems*, PhD thesis, Macquarie University 2011, doi:10.25949/19441907 (file 02whole.pdf, sha256 `0d1f003a…80c8`) | full text, searched; Ch. 1, §2.x list, Ch. 5 opening and §5.2 read | abstract; PDF p. 40; Ch. 5, PDF pp. 69–70 | Abstract: "(1) Can the smallest modulus of some IRDCS be arbitrarily large?" Ch. 5: "For our purposes, the problem of interest is explicitly stated in [23]. **Question.** Can the smallest modulus of an IRDCS be arbitrarily large?" Here [23] is the *published* MPS 2009 paper. Also "Conjecture 5.1. [23] For all sufficiently large M there exists an IRDCS of length 4M − 3 with minimum modulus M." |
| S5 | G. Myerson, MathOverflow answer 499017 to question 462981, community wiki, created 2025-08-11, last edited 2026-08-17 (StackExchange API, body sha256 of JSON `64b49bd7…bc48`) | full text, with comments and the list of all answers to 462981 | — | uses the same definition ("each of the congruences is satisfied by at least two of the integers"); asks three-hit (Q1), "for every n ≥ 17 … m_1 ≥ 3" (Q2), all moduli divisible by 4 (Q3, answered n = 344) and heft (Q4). **It does not ask the arbitrarily-large-minimum question and contains no answer to it.** |

## 2. Definitions checked against Theorem M

Theorem M (`research/P05_MPS1_CONSTRUCTION_2026-10-02.md`): for t ≥ 5 with gcd(t, 6) = 1 there is an IRDCS of
[1, 45t] whose moduli are exactly [12t − h, 31t + h], h = (t − 1)/2, so its least modulus is (23t + 1)/2.

| Source requirement | Theorem M | Status |
|---|---|---|
| Classes are congruence classes S(m, a); membership in [1, n] is the whole trace of the class | Fact 0 (a ≤ d and a + md ≥ N) makes each listed progression the whole trace | matches |
| Moduli distinct (incongruent); 1 < m1 (S3) | moduli are the distinct integers 12t − h, …, 31t + h, all ≥ 58 | matches |
| Each x in [1, n] in exactly one class | exact partition (Lemmas 1–5 and the plan) | matches |
| Each class has ≥ 2 members in [1, n] | every class has 2 or 3 members | matches |
| Alternate sequence definition (S2′) | equivalent to the above (MPS say so); checked directly below | matches |
| Quantifier: "can the smallest modulus be arbitrarily large" / "arbitrarily large values of m1" means for every B some IRDCS (of some length) has m1 > B | (23t + 1)/2 → ∞ along t ≡ 1, 5 (mod 6) | matches |

The question puts no constraint on n, so the restriction to lengths n = 45t does not matter. It asks for no minimum
modulus exactly equal to every M, and it does not ask for a given length.

**Definition-level re-check (new today, independent of the generator's own checker).** The checker is
`verification/fidelity_check.py`. It reduces each generated class to a congruence (a mod m) and then recomputes
membership over the whole interval from the congruence alone. It checks S3's definition (D1) and the sequence
definition S2′ (D2), and it asserts that the modulus set equals [12t − h, 31t + h] and that min = (23t + 1)/2.
Result: **66 objects checked** (every admissible t, 5 ≤ t ≤ 200), all pass (`verification/fidelity_check_5_200.log`).
There were four negative controls at t = 7 (shifted residue, dropped class, duplicated modulus, wrong length), and
all four were rejected (`verification/negative_controls_t7.log`). Caveat: this checker calls the repository
generator, and the generator, the checker and the proof all come from the same LLM family, so this is correlated
evidence.

## 3. Does MO answer 499017 already answer MPS (1)?

No. I read it in full today through the StackExchange API (body, comment list, all six answers to 462981). It never
asks or answers whether the least modulus can be arbitrarily large. Its Q2, "for every n ≥ 17 a cover of length n
with m₁ ≥ 3", is a different question, about all lengths with a fixed bound; none of the
answer's updates (9 and 16 August 2026) concerns the minimum modulus. The other answers to 462981 (499014 semi-magic squares, 463030, 463023, 463022, 462993) are unrelated.
The numbering trap: MO "first question" (three hits) is MPS problem (4) in the manuscript and (6) in IWOCA. MO
"second question" is not an MPS problem.

## 4. Wording points to handle in a write-up (not mismatches)

1. **Compound problem (1).** In the DM manuscript, problem (1) has two parts: odd moduli, and arbitrarily large
   smallest modulus. Emanuel 2011/2012 answered the odd part. Theorem M answers only the second sentence. A write-up
   should cite it as "the second part of Problem (1) of [MPS09] (Problem (3) of [MPS07]; WCNT 006:13(iii))".
2. **Numbering may differ in the published version.** The manuscript and IWOCA number the problems differently.
   Emanuel cites "Conjecture 5.1 [23]" from the published paper, and this conjecture is not in the manuscript, so
   the published text differs. Emanuel quotes the question from the published version as "Can the smallest modulus
   of an IRDCS be arbitrarily large?" (secondary source, full text). The owner should read the published §5 for the
   exact number (O1).
3. **Conjecture 5.1** (existence of an IRDCS of length exactly 4M − 3 with minimum modulus exactly M, for all large
   M) is stronger than MPS (1) and **is not proved by Theorem M**. Theorem M gives minimum modulus exactly
   (23t + 1)/2 only for admissible t, at length 45t < 4·(23t + 1)/2 − 3 once t ≥ 5. A write-up must not claim
   Conjecture 5.1. Emanuel's "weaker conjecture that for all M there exists an IRDCS with minimum modulus M" (exactly
   M) is also **not** settled by Theorem M, which reaches only M = (23t + 1)/2. The F02 families add further values
   of M but not all of them. Theorem M does show that the least length L(M) is below 4M − 3 for the values of M it
   reaches with t ≥ 5: 45t versus 46t − 1.

## 5. Conclusion

Statement fidelity is **confirmed** for "Can the smallest modulus of an IRDCS be arbitrarily large?" (S1, S2, S3,
S4). Definitions, quantifier and parameter ranges match, with no hidden hypothesis. Residual items: (O1) read the
published DM version's §5 and confirm the problem number and wording; and keep Conjecture 5.1 and the "every M"
variant out of the claim.
