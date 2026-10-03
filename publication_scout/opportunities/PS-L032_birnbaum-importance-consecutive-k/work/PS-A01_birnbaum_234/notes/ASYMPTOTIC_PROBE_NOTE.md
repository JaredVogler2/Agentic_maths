# Note — n → ∞ versions of the other conjectures (exploratory; `OBSERVED_PATTERN`, not a proof)

For fixed components i, j and n → ∞, sign(I_n(i) − I_n(j)) → sign(e_p(i−1) − e_p(j−1)), where
R(m) = c λ^m (1 + e_p(m)). A component in the middle of the system behaves like e = 0. (This is Lemma 6 of
`PROOF_DRAFT.md` for general p, with the same proof.) Each of Yao's conjectures therefore has an n → ∞ version, which is
an inequality between values of e_p. `asymptotic_patterns_probe.py` tests these on the grid p = 0.005, 0.010, …, 0.995
for k = 2..12.

## First run — numerical artifact

The first run used the order-(k+1) recurrence R(m) = R(m−1) − p q^k R(m−k−1) at 60 digits. It reported "failures" at
small p. They are an artifact of catastrophic cancellation: about log10(1/λ) digits are lost per step, roughly 86 digits
over 104 steps at p = 0.02. Exact integer checks at p = 1/50 (k = 2, 3, 4, n ≤ 1500) show no failure.

## Second run — stable recurrence

The second run uses the positive order-k recurrence R(m) = p Σ_j q^j R(m−1−j), which has no cancellation:
* No failure for p ≤ 0.95 for any k ≤ 12.
* Isolated flags remain at p ≥ 0.955 for k ≥ 7, where the compared quantities are below 10^−60.
* Exact integer checks at p = 199/200 (k = 7, 9, 10, 12; n ≤ 400) show no failure.

So nothing here contradicts (2.32), (2.33) or (2.35)–(2.39). Proving their n → ∞ versions for all p would need an
analysis of e_p(m) as a function of p, which is out of scope for this project.
