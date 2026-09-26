# T2-N02 — Bulgarian solitaire basin sizes (Pham's geometric-growth conjecture)

**take2 ID:** T2-N02 (a new take2 problem; unrelated to repository P02). **Queue:** ACTIVE since 2026-09-26.
Scouting record: `../SCOUTING/scout_oeis.md` § OEIS-BULGARIAN. Verification and pilot:
`../SCOUTING/verify_T2-N02.md` and `../SCOUTING/pilots/T2-N02/`, including the orchestrator's independent check in
`orchestrator_check/`.

## Frozen problem statement
**Bulgarian solitaire.** Map a partition λ to B(λ) = (λ_i − 1 for the parts λ_i > 1) ∪ (ℓ(λ)), where ℓ(λ) is the
number of parts. Brandt's classification: for n = C(m,2) + r with 0 <= r <= m, the recurrent partitions are the
staircase (m−1, …, 1, 0) plus a 0/1 vector with r ones. The cycles correspond to binary necklaces of length m with r
black beads (B = 1). For a necklace N, O_N is its orbit (basin): the cycle plus every partition whose trajectory
enters it.

**Conjecture 3.1.4** (N. Pham, UMN senior thesis, advisor V. Reiner; the only source, undated):
<https://www-users.cse.umn.edu/~reiner/HonorsTheses/NhungPham_thesis.pdf>.
1. *Growth.* For every primitive necklace P with |P| >= 3 there is an integer c_P with |O_{P^k}| = c_P^{k−1}·|O_P|
   for all k >= 1.
2. *Symmetry.* c_P = c_{P'}, where P' is the colour swap of P.

Proven in the thesis: |O_{(BW)^k}| = T_k(2) (a Chebyshev value), |O_{(BWW)^k}| = 5^k, and
|O_{(BBW)^k}| = 7·5^(k−1). Pham, arXiv:2208.14496 (Integers 2023), proves rationality of the limiting level
generating function H_P. Harris–Nguyen (Australas. J. Combin. 93, 2025) prove two instances of the conjecture that
H_P and H_{P*} share a denominator, where P* = reverse(swap(P)).

## Status (2026-09-26)
| # | result | label |
|---|---|---|
| F1 | The **symmetry clause (2) is false as stated**: c(BBWBWW) = 30 but c(BBWWBW) = 38, a colour-swap pair. Orbit sizes 65 / 1950 / 58500 and 80 / 3040 / 115520 at n = 18 / 72 / 162. Nine colour-swap pairs with \|P\| <= 8 violate the clause | `VERIFIED_FINITE_RESULT` (3 independent implementations, including complete forward enumeration of p(72)); novelty `NOVELTY_REQUIRES_EXPERT_REVIEW` (it may be a wording slip for P*) |
| F2 | The **growth clause (1) holds exactly** for all 68 primitive P with 3 <= \|P\| <= 8, at every k computed (up to k = 12). New constants c_P for \|P\| = 6, 7, 8 | `EXPERIMENTAL_OBSERVATION` |
| F3 | c_P = c_{P*} (P* = reverse + swap) for all 68 P; c_P != c_{rev P} for all 9 chiral mirror pairs | `EXPERIMENTAL_OBSERVATION`; refined `CONJECTURE` |
| F4 | Correction: the thesis's Conjecture 3.3.3 bounds the maximum length by \|P\|²k + γ_P. The maximum length grows by an exact constant per k in the data | `EXPERIMENTAL_OBSERVATION` |
| F5 | The level generating functions do not satisfy a first-order linear recurrence in k (a proof must use another mechanism) | `EXPERIMENTAL_OBSERVATION` (negative) |

## Plan (attack wave C)
1. **Short note (Tier D).** F1–F5 with full data tables and certificates. Before any public claim, a human should
   ask Pham, Reiner or Harris–Nguyen whether "colour swap" was meant as P*.
2. **Theorem attempt (Tier C), time-boxed.** Prove the growth law for small |P|, starting with |P| = 4
   (c = 15, 10, 15). Look for a transfer-matrix / memoised-subtree structure (Pham's "quasi-infinite forest"), and
   for a formula or characterisation of c_P, e.g. via H_P(1) or the denominator of H_P.
3. **Data extension (optional).** Memoised subtree counting could push beyond the brute-force wall of about
   10^10–10^11 elements per orbit.

## Files
| path | contents |
|---|---|
| `README.md` | this file |
| `../SCOUTING/verify_T2-N02.md` | hostile literature check and pilot report (sources dated 2026-09-26) |
| `../SCOUTING/pilots/T2-N02/` | C and Python counters (`bsorb.c`, `fwd.c`, `validate.py`), data (`data/orbit_sizes.csv`, `data/orbit_table.md`), certificate (`data/CERTIFICATE_colour_swap.md`), orchestrator check |
