# Red-team replication: F06 (definition (33) forces mean order; Theorem 3 refuted)

Date: 2026-10-03. Replicator: an independent red-team subagent. It is the same model family as the discovery agent, so agreement between the two is **correlated evidence, not independent confirmation**.
Code: `red_team/replication_2026-10-03/rt_f06_def33_mean.mjs`, written in JavaScript with BigInt exact rationals. No discovery-agent code was imported or copied. Output: `rt_f06_def33_mean.out`.
Inputs read as data only: `verification/certificates.json` (parameters of C1–C4).

## Source check
Checked against the published PDF, QUESTA 97:101–124. The local copy has SHA-256 816924b2…fdce7, matching `literature/pdf_SHA256SUMS`.
- p. 110, (33): "X1 ≤2,n X2 … iff E[((X1 − t)+)^n] ≤ E[((X2 − t)+)^n] **for all t ∈ R**." The claim quotes it correctly.
- The same page cites Denuit–Lefèvre–Shaked [11], Thm 3.2: ≤3-cx ⇔ ≤2,2 plus equal first two moments. This only makes sense with t ranging over all of R, so it supports the reading.
- Theorem 3 (p. 111) needs only these hypotheses: start empty (or ordered W_0), U1 ≥3-cx U2, V1 ≤3-cx V2. Take V1 = V2 = G, U1 = F, U2 = F0. By (34), (37) then gives W_n(F,G) ≤2,2 W_n(F0,G) for n ≥ 1. The lower side follows the same way.
- Indexing: the paper's (1) defines W_n = [W_{n−1}+V_n−U_n]^+ with W_0 = 0, so W_1 = (V−U)^+. This matches the certificates.

## Algebra
Take X_i ≥ 0 and t ≤ 0. Then ψ_i(t) = E[(X_i−t)^2], so ψ1−ψ2 = ΔE[X^2] − 2tΔE[X]. If ΔE[X] > 0, this tends to +∞ as t → −∞. Hence (33) with t ∈ R implies E X1 ≤ E X2. **The claim is correct.**

## Independent computation (exact)
These methods differ from the agent's (they used Lindley iteration and pathwise enumeration):
- E[W_n] from Spitzer's transient identity Σ_{m≤n} E[S_m^+]/m, quoted in the paper after (2).
- The full law of W_n from a forward DP over the pairs (S_k, running max).
- An exact sup over t ∈ R of ψ1−ψ2, done piecewise-quadratically (left-tail slope, atoms, and interior vertices).
- An explicit witness t* where (33) fails, cross-checked against the closed form ΔE[X^2] − 2t*ΔE[X].

Counts: 5 certificates, 15 P2-membership checks, 10 exact 3-cx order checks (F0 ≤3cx F ≤3cx Fu, all true), 20 Spitzer-vs-DP mean agreements (all equal), 10 (certificate, n) mean comparisons, 10 explicit-t* violations of (33), 10 evaluations at t = 0, 7 negative controls (0 failed), 2 boundary tests.

Results:
- **Mean violations:** mean mis-ordered on the stated side in 10/10 cases: each certificate at its own n, and also at n = 1. Exact values:
  - C1, n = 2: ΔE[W] = 2735/64009.
  - C2, n = 2: ΔE[W] = 112128/1677025.
  - C1–C4 all have a sup over t of +∞. The explicit witness t* lies in [−1.32, −1].
- **New point: Theorem 3 (37) already fails at n = 1** for all 5 certificates, through the mean. For example, C1 at n = 1 has ΔE[W_1] = 3/115 > 0, while ΔE[W_1^2] = −1/920 is correctly ordered. This agrees with F03, which covers only k ≥ 2. It also fits the correction's Lemma 5 counterexample. Under the definition as printed, the ≤2,2 failure therefore starts at n = 1, not n = 2.
- Negative controls:
  - F := F0 (or Fu): sup = 0, no false positive.
  - A ≤st B: sup = 0.
  - Point mass vs {0,2}: sup = 0.
  - Swapped order: unbounded, as expected.
- Boundary test, under a t ≥ 0-only reading: X1 = 1 and X2 = {0: .9, 4: .1}. Here ψ1 ≤ ψ2 at every tested t ≥ 0 grid point, yet the sup over t ∈ R is unbounded. So the mean-order consequence depends on the t ∈ R reading, as F06 says.

## Issues found (none invalidate the claim)
1. **Wording correction (minor).** F06 says "our C1–C4 also refute it directly at t = 0". With n = 2 in (33), that holds for C1, C2, C3a and C3b (ψ at t = 0 has the wrong sign). It does **not** hold for C4: ΔE[W_3^2] ≈ −8.603e−4 < 0 is correctly ordered (exact rational in the .out). C4 fails at t = 0 only through ≤2,3 or ≤2,4 (the j = 3, 4 moments). Those orders follow from ≤2,2 only through the paper's cited Corollary 1 of [25], and under a t ≥ 0-only reading that corollary was not checked. F06 should say "C1–C3 at t = 0 with n = 2; C4 via ≤2,3".
2. F06 might also note that the mean failure, and hence the refutation of (37), appears already at n = 1 in all 5 certificates (above).
3. **Not checked:** the k = 1 counterexamples in Wolff–Wang §8 [31] were not read. The claim that the paper "itself cites" k = 1 failures rests on p. 105 lines 260–263, which I confirmed in the text.

## Verdict
The claim is reproduced, not refuted. The definition is read correctly. The implication from (33) to mean order is elementary and correct. The certificates satisfy Theorem 3's hypotheses (3-cx orders checked exactly here) and violate mean order, so (37) is false as stated. The caveat is that this is correlated agent evidence, and a human should confirm the reading of (33) as t ∈ R. The printed text says t ∈ R.
