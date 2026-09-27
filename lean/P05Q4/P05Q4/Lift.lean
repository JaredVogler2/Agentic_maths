/-
P05 Corollary Q4 — the two-lane lift (Lean 4 core only, no Mathlib).

`research/P05_MINMOD4_COROLLARY_2026-09-27.md`, step 1: put an M3 cover (every modulus divisible by 3) on the
odd lane and an N3 cover (no modulus divisible by 3) on the even lane, and lift both by 2. The lifted moduli are
`2·m`, so they are all even and `≥ 4`, and the two lanes cannot share a modulus because `2 d₁ = 2 d₂` would force
`d₁ = d₂`, one divisible by 3 and the other not. Reuses the definitions and lane lemmas of `P05/Core.lean`
(the frozen P05 package, which this file does not modify).
-/
import P05.Core

namespace P05

/-- `[1, n]` has an IRDCS all of whose moduli are `≥ 4`. -/
def HasQ4 (n : Nat) : Prop := ∃ L, IsCover n L ∧ ∀ c ∈ L, 4 ≤ c.2

/-- The two-lane lift: M3 on the odd lane (length `⌈n/2⌉`), N3 on the even lane (length `⌊n/2⌋`). -/
theorem q4_step (n : Nat) (hn : 4 ≤ n)
    (h1 : HasM3 ((n - 1) / 2 + 1)) (h2 : HasN3 ((n - 2) / 2 + 1)) : HasQ4 n := by
  obtain ⟨L1, hL1, hf1⟩ := h1
  obtain ⟨L2, hL2, hf2⟩ := h2
  refine ⟨L1.map (lift 2 1) ++ L2.map (lift 2 2), ⟨?_, ?_, ?_, ?_⟩, ?_⟩
  · intro c hc
    simp only [List.mem_append, List.mem_map] at hc
    rcases hc with ⟨c', hc', rfl⟩ | ⟨c', hc', rfl⟩
    · have := hL1.norm c' hc'; simp only [lift]; omega
    · have := hL2.norm c' hc'; simp only [lift]; omega
  · intro c hc
    simp only [List.mem_append, List.mem_map] at hc
    rcases hc with ⟨c', hc', rfl⟩ | ⟨c', hc', rfl⟩
    · have := hL1.hits c' hc'; have := hL1.norm c' hc'; simp only [lift]; omega
    · have := hL2.hits c' hc'; have := hL2.norm c' hc'; simp only [lift]; omega
  · rw [List.map_append, map_snd_lift, map_snd_lift]
    unfold List.Nodup
    rw [List.pairwise_append]
    refine ⟨nodup_map_mul 2 (by decide) _ hL1.nodup, nodup_map_mul 2 (by decide) _ hL2.nodup, ?_⟩
    intro a ha b hb hab
    obtain ⟨d1, hd1, rfl⟩ := List.mem_map.1 ha
    obtain ⟨d2, hd2, rfl⟩ := List.mem_map.1 hb
    obtain ⟨c1, hc1, rfl⟩ := List.mem_map.1 hd1
    obtain ⟨c2, hc2, rfl⟩ := List.mem_map.1 hd2
    have := hf1 c1 hc1; have := hf2 c2 hc2
    omega
  · intro x hx1 hxn
    unfold count
    rw [List.countP_append]
    have hc1 : ∀ c ∈ L1, 1 ≤ c.1 := fun c hc => (hL1.norm c hc).2.1
    have hc2 : ∀ c ∈ L2, 1 ≤ c.1 := fun c hc => (hL2.norm c hc).2.1
    have o1 := count_lift_off 2 1 x L1
    have o2 := count_lift_off 2 2 x L2
    unfold count at o1 o2
    by_cases r1 : x % 2 = 1
    · have hx : x = 1 + 2 * ((x - 1) / 2 + 1 - 1) := by omega
      have h1 := count_lift 2 1 ((x - 1) / 2 + 1) L1 (by decide) (by omega) hc1
      rw [← hx, hL1.exact _ (by omega) (by omega)] at h1
      unfold count at h1
      rw [h1, o2 (by omega)]
    · have hx : x = 2 + 2 * ((x - 2) / 2 + 1 - 1) := by omega
      have h2 := count_lift 2 2 ((x - 2) / 2 + 1) L2 (by decide) (by omega) hc2
      rw [← hx, hL2.exact _ (by omega) (by omega)] at h2
      unfold count at h2
      rw [h2, o1 (by omega)]
  · intro c hc
    simp only [List.mem_append, List.mem_map] at hc
    rcases hc with ⟨c', hc', rfl⟩ | ⟨c', hc', rfl⟩
    · have := hL1.norm c' hc'; simp only [lift]; omega
    · have := hL2.norm c' hc'; simp only [lift]; omega

/-- Every `n ≥ 217` has an IRDCS with minimum modulus `≥ 4`, given the frozen N3 and M3 bases
(for `n ≥ 217` both lanes are long enough: `⌈n/2⌉ ≥ 109` and `⌊n/2⌋ ≥ 108 ≥ 41`). -/
theorem q4_from_217 (baseN3 : ∀ a, 41 ≤ a → a ≤ 81 → HasN3 a)
    (baseM3 : ∀ n, 109 ≤ n → n ≤ 326 → HasM3 n) : ∀ n, 217 ≤ n → HasQ4 n := fun n hn =>
  q4_step n (by omega) (m3_all baseN3 baseM3 _ (by omega)) (n3_all baseN3 _ (by omega))

/-- **Corollary Q4, conditional on the finite bases.** -/
theorem q4_of_bases (baseN3 : ∀ a, 41 ≤ a → a ≤ 81 → HasN3 a)
    (baseM3 : ∀ n, 109 ≤ n → n ≤ 326 → HasM3 n)
    (baseQ4 : ∀ n, 17 ≤ n → n ≤ 216 → HasQ4 n) : ∀ n, 17 ≤ n → HasQ4 n := by
  intro n hn
  by_cases h : n ≤ 216
  · exact baseQ4 n hn h
  · exact q4_from_217 baseN3 baseM3 n (by omega)

def q4fam (m : Nat) : Bool := Nat.ble 4 m

theorem q4fam_iff (m : Nat) : q4fam m = true ↔ 4 ≤ m := by
  unfold q4fam; rw [Nat.ble_eq]

end P05
