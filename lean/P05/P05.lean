/-
P05 main theorem, unconditional within Lean: for every n ≥ 17 there is an IRDCS of [1, n]
(pairwise distinct moduli, exact partition, every class hitting [1, n] at least twice) whose moduli are all ≥ 3.

The finite hypothesis (351 base covers) is discharged by `decide +kernel`: the Lean kernel itself
evaluates the checker `checkRange`, proved sound in `P05/Core.lean`, on chunks of at most ten
certificates (`P05/Check/*.lean`, assembled in `P05/Checks.lean`). No `native_decide`, no axioms beyond
Lean's standard ones (`#print axioms` below).
-/
import P05.Core
import P05.Checks

namespace P05

theorem baseN3 : ∀ a, 41 ≤ a → a ≤ 81 → HasN3 a := by
  intro a h1 h2
  obtain ⟨L, hL, hf⟩ := checkRange_sound _ _ _ _ okN3 a h1 (by omega)
  exact ⟨L, hL, fun c hc => by have := hf c hc; exact (n3fam_iff _).1 this⟩

theorem baseM3 : ∀ n, 109 ≤ n → n ≤ 326 → HasM3 n := by
  intro n h1 h2
  obtain ⟨L, hL, hf⟩ := checkRange_sound _ _ _ _ okM3 n h1 (by omega)
  exact ⟨L, hL, fun c hc => by have := hf c hc; exact (m3fam_iff _).1 this⟩

theorem baseP : ∀ n, 17 ≤ n → n ≤ 108 → HasP n := by
  intro n h1 h2
  obtain ⟨L, hL, hf⟩ := checkRange_sound _ _ _ _ okP n h1 (by omega)
  exact ⟨L, hL, fun c hc => by have := hf c hc; exact (pfam_iff _).1 this⟩

/-- **P05 Main Theorem.** For every `n ≥ 17` there is an IRDCS of `[1, n]` with every modulus `≥ 3`. -/
theorem main : ∀ n, 17 ≤ n → HasP n := main_of_bases baseN3 baseM3 baseP

/-- Side result: every `n ≥ 109` has an IRDCS all of whose moduli are divisible by 3. -/
theorem m3_from_109 : ∀ n, 109 ≤ n → HasM3 n := m3_all baseN3 baseM3

end P05

#print axioms P05.main
#print axioms P05.m3_from_109
