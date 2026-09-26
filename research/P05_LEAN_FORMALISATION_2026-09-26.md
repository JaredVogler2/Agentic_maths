# P05 Lean 4 formalisation (2026-09-26 scheduled run)

**Result.** The P05 Main Theorem is proved in Lean 4 (v4.24.0, core library only, no Mathlib), **including the
finite hypothesis H351**:

```lean
theorem P05.main : ∀ n, 17 ≤ n → HasP n
theorem P05.m3_from_109 : ∀ n, 109 ≤ n → HasM3 n
-- 'P05.main' depends on axioms: [propext, Classical.choice, Quot.sound]
```

There is no `sorry`, no `native_decide` and no `Lean.ofReduceBool`/`trustCompiler`. The 351 certificates are checked
by the Lean **kernel** (`decide +kernel`) running a checker whose soundness is proved in Lean.

This closes item 7 of `research/P05_PUBLICATION_READINESS_2026-09-26.md` ("formalize the short recursion/induction
core in Lean"), and goes further: the finite part is also kernel-checked, not left to the external verifiers.

## Files (`lean/P05/`)

| file | content |
|---|---|
| `P05/Core.lean` | definitions; `mem_iff`, `mem_iff_mod`, `two_hits_iff`; lane lifting (`mem_lift`, `mem_lift_mod`, `count_lift`, `count_lift_off`); `n3_step`, `n3_all`; `m3_step`, `m3_all`; `main_of_bases`; the checker and `checkCover_sound`, `checkRange_sound`, `checkRange_append` |
| `P05/Certs.lean` | the 351 H351 certificates as Lean data, **generated** by `gen_certs.py` from `results/P05/verification/H351_manifest.sha256` (every SHA-256 re-checked at generation) |
| `P05/Check/*.lean` | 37 generated modules, each kernel-checking at most 10 certificates (one module per chunk keeps kernel memory small) |
| `P05/Checks.lean` | generated: joins the chunks into `okN3 : checkRange tableN3 n3fam 41 41`, `okM3 : … 109 218`, `okP : … 17 92` |
| `P05.lean` | `baseN3`, `baseM3`, `baseP`, `main`, `m3_from_109`, `#print axioms` |
| `.github/workflows/p05-lean.yml` | CI: regenerates `Certs.lean` and `Check/` and fails on any diff, runs `lake build`, checks the axiom list |

Build: `cd lean/P05 && lake build`. It takes about 4 minutes wall (5.3 CPU-minutes), with peak kernel memory about 2 GB
per module.

## What the definitions say (fidelity to `research/P05_FINITE_LEMMA_SPEC.md`)

* A class is `(a, m)`. `mem x (a, m)` is `a ≤ x ∧ (x − a) % m = 0`. `mem_iff`: this is `∃ k, x = a + m k`.
  `mem_iff_mod`: for `x ≥ 1` and `1 ≤ a ≤ m` it is exactly the spec's congruence `x ≡ a (mod m)`.
* `IsCover n L` has four fields:
  * `norm`: `2 ≤ m` and `1 ≤ a ≤ m`;
  * `hits`: `a + m ≤ n`. `two_hits_iff` proves this is equivalent to "at least two distinct points of `[1, n]`
    in the class";
  * `nodup`: the moduli are pairwise distinct;
  * `exact`: every `x ∈ [1, n]` is in exactly one class (`List.countP (mem x) L = 1`).
* The families: `HasP n` (all `m ≥ 3`), `HasN3 n` (all `m % 3 ≠ 0`), `HasM3 n` (all `m % 3 = 0`), each meaning
  `∃ L, IsCover n L ∧ family(L)`.

So `P05.main` is literally the headline statement: for every n ≥ 17 an IRDCS of [1, n] (distinct moduli, exact
partition, at least 2 hits per class) with every modulus at least 3.

## Proof structure (mirrors `research/P05_PROOF.md` §2–§8)

1. **Lane lifting.** `lift q r (c, d) = (r + q(c − 1), q d)`. `mem_lift`: `r + q(t − 1)` lies in the lifted class
   iff `t` lies in `(c, d)`. `mem_lift_mod`: a lifted class stays inside lane `r (mod q)`.
2. **N3 step** (`n3_step`, a ≥ 6): `(1, 2)` on the odd lane and `2 · N3(⌊a/2⌋)` on the even lane. `n3_all` is well-founded
   recursion from the bases 41..81; the recursive call is `a/2 ≥ 41`, valid for `a ≥ 82`.
3. **M3 step** (`m3_step`, n ≥ 6): lane 1 gets `3 · M3(⌊(n−1)/3⌋+1)`, lane 2 gets `3 · N3(⌊(n−2)/3⌋+1)`, lane 3 gets
   `(3, 3)`. The moduli are separated as in the paper (`3·d` with `3 | d` vs `3 ∤ d`, and `3·d ≥ 6 > 3`), all by
   `omega`. `m3_all` recurses from the bases 109..326; the lane lengths are ≥ 109 and ≥ 41 for n ≥ 327.
4. **Main.** `main_of_bases`: n ≤ 108 uses P, n ≥ 109 uses M3. An M3 modulus is ≥ 2 and divisible by 3, so it is ≥ 3.
5. **Finite part.** `checkCover` checks normalisation, hits, the family, distinct moduli and exact coverage of every
   `x ∈ [1, n]`, using `Nat.ble`/`Nat.beq` and structural recursion so the kernel can evaluate it with its GMP
   arithmetic. `checkCover_sound` proves that `checkCover n L fam = true` implies `IsCover n L` and the family.

## Negative controls (run 2026-09-26)

With the kernel checker, the N3 n = 41 certificate is accepted. Each of these is rejected:
* the same certificate with one residue shifted;
* the same certificate with one class dropped;
* the same certificate checked against the M3 family;
* the same certificate checked as a length-42 cover.

## Trust boundary

This proof trusts the Lean 4 kernel (v4.24.0) and the three standard axioms. It does not trust:
* the Python, C and Rust verifiers;
* the generator `gen_certs.py`. The generated data is only the claimed covers; if it were wrong, the kernel check
  would fail. CI also re-runs the generator against the frozen manifest.

The statement's definitions are short, but a human should still read them (§ "What the definitions say") to confirm
they match the intended mathematics. That reading is the only remaining link between the formal theorem and the
paper's statement.

Caveat: this formalisation was written by an instance of the same model family as the rest of the P05 work. The Lean
kernel check is independent of that authorship; the choice of definitions is not.
