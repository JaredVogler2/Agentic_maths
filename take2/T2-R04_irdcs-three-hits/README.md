# T2-R04 — IRDCS in which every class is hit at least 3 times (repository P04, MathOverflow Q1)

**take2 ID:** T2-R04 (= repository P04). **Queue:** `PARKED` as a research target (audit of 2026-09-26). Its
publishable pieces go to the T2-R05 publication workflow as "Part II" of a joint IRDCS paper. take2 edits nothing
outside `take2/`.

## Frozen problem statement
A class is (a, m) with m >= 2, 1 <= a <= m. An H-cover of length n is a set of classes with pairwise distinct moduli
such that every x in [1, n] lies in exactly one class and every class contains >= H points of [1, n]. An IRDCS
(Myerson–Poon–Simpson) is an H = 2 cover. **Q1** (MathOverflow 462981, answer 499017; MPS 2009 Open Problem (4)):
does an H = 3 cover exist for some n? Open as of 2026-09-26 (answer last edited 2026-08-17).

## Status and labels (details in `AUDIT.md`)
| result | label |
|---|---|
| No H = 3 cover for n <= 108 (two code bases), n <= 114 (one) | `VERIFIED_FINITE_RESULT` (repository-internal); n <= 105 is `KNOWN_RESULT` (Emanuel 2011, Ch. 4) |
| Theorem B / B6 (some modulus <= n/5 / <= n/6) and Theorem C (2t + P >= A(n) − B(n)) | `PROOF_DRAFT` (B6, C computer-assisted, exact); `NO_PRIOR_ART_FOUND` → `NOVELTY_REQUIRES_EXPERT_REVIEW` |
| Theorem A (not all classes of size 3) | `KNOWN_RESULT_NEW_PROOF` (corollary of Emanuel's order bound t < ⌊n/3⌋) |
| 36 IRDCS with exactly two 2-hit classes (29 lengths, 53..107); no IRDCS with <= one 2-hit class for n <= 71 | `VERIFIED_FINITE_RESULT` (the n <= 71 scan: one code base for n >= 17); `NO_PRIOR_ART_FOUND` |
| IRDCS counts n <= 36 | `KNOWN_RESULT` (OEIS A123298; Emanuel App. A.1) |

Bottleneck: conceptual (the LP method stops near n/6.4; heuristics plateau at two 2-hit classes); exhaustive search
grows about ×1.3–1.5 per n.

## Files
| file | contents |
|---|---|
| `AUDIT.md` | full take2 audit (Prompt2 §21): file map, labels, reproducibility, issues I1–I10, literature (dated URLs), publishable parts, bottleneck, expected return, next steps |
| `enc_h3.py` | take2's independent from-the-definition CNF encoder (`python3 enc_h3.py N H out.cnf`); used with CaDiCaL and drat-trim to obtain externally checked UNSAT proofs at n = 40, 60, 70, 80 (AUDIT §4 R14) |
