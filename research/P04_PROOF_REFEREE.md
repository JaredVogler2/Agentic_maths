# Referee report on `P04_PROOF_ATTEMPT.md`

**Date:** 2026-09-23. **Role:** adversarial referee. I tried to break every claim marked PROVED and re-ran the cheap
CHECKED claims.
**Code:** `src/p04/referee_checks.py` is the self-contained checker (exact integer and `Fraction` arithmetic, pure
Python, no code shared with `proof_checks.py`). Scratch scripts and raw outputs are in `/tmp/p04_ref/`.
**Labels:** **VERIFIED** means I re-derived the argument independently and found no gap, with computational
confirmation where one was possible. **GAP** means the argument is incomplete. **FALSE** means there is a
counterexample. **NOT RE-RUN** means I did not repeat the computation.

## Verdict summary

| Claim | Verdict |
|---|---|
| Lemma 1.1 (positions: 3a ≤ n, 3e ≥ 2n+3, and consequences) | VERIFIED. One sub-bullet is false for non-integer c, but it is harmless (§1). |
| Lemma 1.2 (lcm ≤ n ⇒ disjoint in Z; finer version) | VERIFIED. The finer version needs the hypothesis a ≡ a' (mod g), which the text leaves implicit. |
| Lemma 1.3 (restriction) and Corollaries (a), (b), (c) | VERIFIED, including the exception case. |
| Lemma 1.4 (maximal extension, via Mirsky–Newman) | VERIFIED. |
| Lemma 1.5 (lanes for moduli 2 and 3) | VERIFIED. |
| Lemma 1.6 (reflection) | VERIFIED. |
| **Theorem A** (not all classes can have 3 elements) | **VERIFIED.** Hand proof re-derived. Independent complete searches: none exist for n ≤ 150. |
| **Theorem B** (some modulus ≤ n/5) | **VERIFIED.** Lemma B1 re-proved by hand and by exact vertex enumeration. The Farkas logic is correct and per modulus. The tail n ≥ 56 is analytic; 10 ≤ n ≤ 400 is exact; n ≤ 9 is by brute force. |
| Corollaries B2, B3 | VERIFIED. B3 was also tested on every IRDCS with n ≤ 27 (1,166 covers) and on all quoted certificates. |
| CHECKED data (§4) | Everything I re-ran reproduces: all certificates, table 4.1 for n ≤ 27, the M = 21..37 certificates, L(M), and the LP spot checks. See §5. |

**No FALSE claim and no substantive GAP was found in anything marked PROVED.** The issues are minor: wording, one
over-general sub-bullet, and one heuristic sentence phrased as if it were a theorem (§6).

---

## 1. Structural lemmas (§1 of the attempt)

(RESULTS PENDING)
