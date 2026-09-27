# ATTACK_PLAN — PS-A01 (conjecture (2.34))

Prompt §11 requires at least three substantially different strategies, and a verifier before any large search.

| # | strategy | method | status / outcome |
|---|---|---|---|
| A | Exact exhaustive falsification | BI as exact integer polynomials (python-flint) with exact tests at p = 1/2 (≻c) and exact real-root counting on (0,1) (≻u), over all (k, n, i) in a range; independent counting DP | **done**: 125,934 checks in Yao's range, 0 failures (reproduces "no counterexample"); 774,792 checks for k ≤ 12, n ≤ 30k+1: 24,476 failures, all of (2.34) and all strict |
| B | Asymptotic theorem via linear recurrences | reduce ≻c at p = 1/2 to products of k-bonacci numbers; Binet expansion; sign of the relative error at multiples of k via y^k(2 − y) = 1; root geometry (Rouché, Descartes, circle intersection); Galois argument for non-vanishing coefficients | **proof drafted** (`PROOF_DRAFT.md` Theorem 1): (2.34) is false for every k ≥ 3 and all large n |
| C | Exact identity for the boundary case | k = 2 is Fibonacci; Vajda-type identity F_{c+r}F_{c+s} − F_cF_{c+r+s} = (−1)^c F_rF_s | **proof drafted** (Proposition 1): (2.34) holds for k = 2 |
| D | Certificates and interval arithmetic | smallest-n witnesses per k by suffix-minima search; three standalone verifiers with different formulas for N; Arb/Acb ball checks of Lemmas 2–5 and certified signs of e(tk) | **done** for k = 3..40 (certificates) and k = 3..60 (lemmas) |
| E | Formalisation (optional) | Lean 4: the finite certificates by `decide`/kernel reduction (integers of about 3,000 bits at k = 40), and possibly the k = 2 identity | not started; no Lean toolchain in this container (the repository's Lean CI could run it) |
| F | Other conjectures of the same list | (2.32), (2.33), (2.35)–(2.39): extend exact checks; for the uniform (≻u) ones, adapt the asymptotic method to general p (roots of x^k − p Σ q^j x^{k−1−j}) | exact checks done for k ≤ 20 (Yao range) and k ≤ 12, n ≤ 30k+1: 0 failures; theory not attempted |

## Kill / reframe criteria (from the deep dive, still in force)

1. The authors' intended meaning of (2.34) excludes components near the middle, or ties/strictness differ. Check
   against Chang–Chen–Hwang (2002) and the IIE Transactions version (Zhu, Yao & Kuo 2012); the red team re-reads Yao.
2. A publication before 2026-09-27 already reports failures of (2.34) or proves Theorem 1. See `NOVELTY_AUDIT.md`.
3. An error in Lemma 0 or in the p = 1/2 reduction. This is guarded by the self-tests in `verify/certify.py`, which
   compare Lemma 0 with the definition of BI by enumeration.

## Next actions

1. Independent red team and replication in `RED_TEAM/PS-A01_RED_TEAM.md` (a separate agent re-derives everything
   without reading our code first).
2. Novelty audit (13-step protocol, prompt §16).
3. Manuscript (`MANUSCRIPTS/PS-A01/paper/`), venue file, expert-review packet.
4. Optional: uniform-in-p analogues (strategy F), which would strengthen the paper, and a Lean certificate
   (strategy E).
