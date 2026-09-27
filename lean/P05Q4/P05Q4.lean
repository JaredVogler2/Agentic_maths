/-
P05 Corollary Q4, unconditional within Lean: for every n ≥ 17 there is an IRDCS of [1, n] (pairwise distinct
moduli, exact partition, every class hitting [1, n] at least twice) whose moduli are all ≥ 4.

Inputs: the frozen P05 package `lean/P05` (the N3 bases 41..81 and M3 bases 109..326, kernel-checked there) and
the 200 direct certificates n = 17..216 of `results/P05/minmod4/Q4_manifest.sha256`, kernel-checked here by
`decide +kernel` against the checker `checkRange` proved sound in `P05/Core.lean`. No `native_decide`.
-/
import P05
import P05Q4.Lift
import P05Q4.Checks

namespace P05

theorem baseQ4 : ∀ n, 17 ≤ n → n ≤ 216 → HasQ4 n := by
  intro n h1 h2
  obtain ⟨L, hL, hf⟩ := checkRange_sound _ _ _ _ okQ4 n h1 (by omega)
  exact ⟨L, hL, fun c hc => by have := hf c hc; exact (q4fam_iff _).1 this⟩

/-- **P05 Corollary Q4.** For every `n ≥ 17` there is an IRDCS of `[1, n]` with every modulus `≥ 4`. -/
theorem mainQ4 : ∀ n, 17 ≤ n → HasQ4 n := q4_of_bases baseN3 baseM3 baseQ4

end P05

#print axioms P05.mainQ4
