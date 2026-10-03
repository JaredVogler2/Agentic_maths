# Red-team replication: MO 499017 scope claim (PS-L055), 2026-10-03

**Claim attacked:** "MathOverflow answer 499017 (rev. 2025-08-11 to 2026-08-17) does not ask or answer whether the
least modulus of a cover of [1,n] can be arbitrarily large; no other answer to question 462981 concerns covers."

**Verdict:** REPRODUCED. Not refuted. 47 automated checks, 0 failures. Caveats are listed below.

**Correlation warning:** I am the same model family as the discovery agent, and I used the same public API. My
agreement is correlated evidence. It is not independent human confirmation.

## Method (independent of the discovery agent's code)

1. I fetched fresh StackExchange API snapshots on 2026-10-03. Saved in `replication_2026-10-03/mo499017_api/`:
   - question 462981 (`q.json`)
   - all answers, with bodies (`a.json`)
   - the comments on 499017 (`c.json`) and on the question (`qc.json`)
   - the revision list (`r.json`)
   - the **bodies of every revision** of 499017 (`rbody.json`); the discovery audit read only the current body.

   sha256 of `a.json` is `36b9d8f5…c223` and of `rbody.json` is `149c2f39…89b6`.
2. Audit script: `replication_2026-10-03/mo499017_audit.js` (Node, BigInt exact arithmetic). Log:
   `mo499017_audit.log`. It has three parts:
   - **(A) Text scan.** A regex red-flag list (arbitrar, unbounded, least/smallest/minimum modul…, m_1→∞, m_1 ≥ ⟨symbol⟩,
     "every M", 4M−3, IRDCS, "restricted disjoint") runs over each of the 4 revisions, the 5 other answers, the
     question body and the 6 comments. The script also extracts every numbered question and every sentence that
     mentions m_1.
   - **(B) Decoding.** Each of the 3 explicit covers in the answer is decoded from the Myerson–Poon–Simpson compact
     notation and checked against the definition: exact partition of [1,n] (re-checked from the congruences alone),
     distinct moduli > 1, at least 2 points per class. The script reports the least modulus and the exact heft.
   - **(C) Controls.** 6 negative controls for the decoder, plus a boundary scan. 4 planted sentences test that the
     scanner fires (one is the MPS wording itself). A brute-force positive control finds the shortest cover.

## Results

- **Metadata:** 499017 was created 2025-08-11 and last edited 2026-08-17. It has 4 numbered revisions, and rev 4 is
  identical to the current body. Question 462981 has `answer_count = 6`, and the API returned all 6:
  499017, 499014, 463030, 463023, 463022, 462993.
- **Every revision** has exactly four questions, with the same wording throughout:
  - Q1: three-hit covers.
  - Q2: "for every n ≥ 17 … a cover of length n with m_1 ≥ 3". This is a fixed bound for all lengths, not an
    unbounded least modulus.
  - Q3: all moduli divisible by 4.
  - Q4: heft > 1.07 or < 0.98.

  The only places m_1 appears are the definition, Q2 and the heft definition. There were 0 red-flag hits in all
  4 revisions. The updates of 9, 16 and 17 August 2026 concern only Q3 and Q4.
- **Explicit covers in the answer** (all valid; the hefts match the printed fractions exactly):

  | Cover | Classes | Least modulus |
  |---|---|---|
  | n = 344 | 50, all moduli divisible by 4 | 4 |
  | n = 47 | 18, heft 1727336269/1610012880 | 7 |
  | n = 123 | 45, heft as printed | 16 |

  These are single finite examples with least moduli 4, 7 and 16. None is a family, and none is claimed to bear on
  the large-least-modulus question.
- **Other answers:**
  - 499014: semi-magic squares. Its "smallest r" and "modulo m" are about matrices.
  - 463030: strongly pseudoperfect numbers.
  - 463023: FunSearch and algorithm discovery. Its only match is the word "uncover".
  - 463022: bijective proofs, Gog/Magog.
  - 462993: Ripà's (n, k) problem.

  None mentions congruences or covers of an interval. None of the question body or the 6 comments is relevant.
- **Controls:**
  - All 4 planted sentences trigger the scanner.
  - All 6 negative controls are rejected:
    - n = 47 with the last modulus dropped
    - 7 changed to 8
    - the n = 344 list read with n = 343 and with n = 348
    - a duplicated modulus
    - a class of size 1
  - Brute force finds the shortest cover at n = 11 (moduli {3, 4, 5, 6, 9}), and it decodes as valid.

## Issues found along the way (do not affect the claim)

1. **Mis-designed control (my own error).** My first-draft control assumed the n = 344 list is invalid at n = 345.
   It is not. Decoded greedily, the list is a valid cover for exactly n ∈ {344, 345, 346, 347}. I confirmed this with
   a separate Python one-liner. I replaced the control with n = 343 and n = 348 and recorded the observation in the
   log.
2. **Definition nuance.** The MO definition says m_1 < … < m_r but does not state m_1 > 1, unlike MPS and WCNT. This
   does not matter here, because a modulus-1 class would be all of [1,n].
3. **Wording precision.** The claim says "rev. 2025-08-11 to 2026-08-17". Revision 2 (2026-08-09) was written by
   Josiah Wilson, not Myerson, and Myerson approved it in a comment. This is still within the stated range.

## Residual gaps (not checkable by me)

- The API does not show deleted answers or edits after today's snapshot.
- The claim covers only 499017 and question 462981. Other MathOverflow or Math.SE posts, and the published Discrete
  Math version of MPS (403 for the discovery agent), are outside this check.
- The "no prior answer" verdict for the wider literature still depends on the owner actions listed in STATUS.md.

Compute: well under 1 CPU-minute on 1 core.
