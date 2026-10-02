# Theorem LB in Lean (rational form), 2026-10-02

Status: **Lean-verified** (Lean 4.24.0 + Mathlib v4.24.0, kernel-checked, standard axioms only). This closes "Next
steps" item 3 of `research/P05_MINMOD_LOWER_BOUND_2026-09-27.md`. The P05 Main Theorem package is unchanged.

## Statement
`lean/P05LB/P05LB/Main.lean`:

```lean
theorem P05.LB.mainLB (n : ℕ) (hn : 1 ≤ n) (L : List Cls) (hL : IsCover n L) :
    ∃ c ∈ L, 120 * c.2 ≤ 31 * (n + 1) + 260
```

In words: every IRDCS of [1, n] with n ≥ 1 has minimum modulus at most (31/120)(n + 1) + 13/6.

`IsCover` is the definition in `lean/P05/P05/Core.lean`, the one the formal P05 Main Theorem uses:
* classes (a, m) with 2 ≤ m and 1 ≤ a ≤ m;
* pairwise distinct moduli;
* every x in [1, n] lies in exactly one class;
* every class has at least two points (a + m ≤ n).

`#print axioms P05.LB.mainLB` gives `[propext, Classical.choice, Quot.sound]`. No `sorry`, no `native_decide`, no
`Lean.ofReduceBool`.

**Comparison with Theorem LB.** The research note proves min modulus ≤ λ(n + 1) + 2.16 with
λ = (2√10 − 4)/9 = 0.258284…. Both constants of the Lean form are slightly larger: 31/120 = 0.258333… and
13/6 = 2.1667. So the Lean statement is a little weaker, but it has the same consequence for least lengths:

  L(M) ≥ ⌈(120M − 260)/31⌉ − 1 > 3.8709·M − 9.39.

The research note states L(M) > 3.87·M − 9.4. The analytic, irrational-constant version stays `PROOF_DRAFT`, with
exact certificates for small n.

## Proof structure
The proof is the LP-duality argument of the research note (Lemmas 1 and 2, tent weights), in integers scaled by 12.
Write N = n + 1. Suppose every modulus is ≥ M := thr n = ⌊(31N + 260)/120⌋ + 1. Put

* K = min(⌊(2N + 3M)/6⌋, ⌊N/2⌋), the stationary-point cap κN of the research note, floored;
* R = 4N − 9M, which is 12Θ;
* W(x) = 12·min(x, N − x, K) − R;
* Z(m) = max(0, P(m) [if 3m ≥ N], T(m) [if 2m < n], Q(m) [if 3m < n]), where P, T and Q are the 2-, 3- and 4-point
  bounds of Lemma 2.

| Lean file / lemma | Content |
|---|---|
| `Basic.lean`, `sum_W_eq` | Lemma 1, partition step: Σ_x W(x) = Σ over classes of the class weight (uses `count = 1`) |
| `Basic.lean`, `classSum_eq`, `classSum_le` | Lemma 2: 4M > n − 1, so a class has 2, 3 or 4 points, and its weight is ≤ Z(m) |
| `Basic.lean`, `sum_Z_le`, `sum_W_le` | distinct moduli in [M, n − 1] and Z ≥ 0 give Σ_x W ≤ Σ_{m=M}^{n−1} Z(m) |
| `Cert.lean`, `cert_small` | Σ Z < Σ W for every n < 100, by kernel evaluation (`decide`) |
| `Cert.lean`, `sum_tent`, `ap_sum` | closed form Σ_{x=1}^{N−1} min(x, N − x, k) = k(N − k) for 2k + 2 ≤ N |
| `Cert.lean`, `tele` | 96·Σ_{i<k} max(0, t − 12i) ≤ max(0, 2t + 12)², by telescoping |
| `Cert.lean`, `final_ineq'`, `cert_large` | n ≥ 100: split [M, n − 1] at ⌈N/3⌉; exact AP sum of T below, telescoping bound for P⁺ and (T − P)⁺ above; the remaining degree-2 integer inequality by `nlinarith` |
| `Main.lean`, `mainLB` | the class containing 1 gives M ≤ n − 1; then Σ W ≤ Σ Z < Σ W |

Differences from the paper proof:
* Sums of linear terms are evaluated exactly (AP sums and telescoping), not bounded by integrals.
* The case analysis "pairs above N/3, triples and quads below" is the same. Above N/3 the proof uses
  Z ≤ P⁺ + (T − P)⁺, so it does not need the side condition d ≥ 1/15.
* For n ≥ 100 the margin is large. In units of 96·12·(weight), the certificate is ≥ 0.03N² + 1171N − 1729.
* Small n are checked by the kernel and not by Python.

How the parameters were chosen: the same integer scheme was first checked in Python for every N ≤ 60,000, with a
brute-force check for N < 400 that Z(m) dominates every class weight. Python found 0 failures. The Lean proof does
not depend on this check.

## Reproduce
```
cd lean/P05LB
lake exe cache get   # Mathlib oleans
lake build           # about 1 min after the cache; prints the axioms of P05.LB.mainLB
```
CI: `.github/workflows/p05-lb-lean.yml` builds the project and fails unless the axiom line is exactly the standard
one.

## Remaining gates (unchanged)
* Human expert review of the side package (Theorem LB plus the least-length table).
* A specialist prior-art check (label `NO_PRIOR_STATEMENT_FOUND_2026-09-27`).
* The Lean proof removes the need to referee the arithmetic of Theorem LB's rational form. What a referee should
  still check is that `IsCover` is the intended IRDCS definition. It is the same definition already used for the
  formal P05 Main Theorem.
