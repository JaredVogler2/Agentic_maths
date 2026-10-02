/-
Theorem LB (rational form), formal statement.
-/
import P05LB.Cert

namespace P05.LB

open Finset

theorem cert (n : ℕ) (hn : 1 ≤ n) (hM : thr n + 1 ≤ n) :
    ∑ m ∈ Icc (thr n) (n - 1), Z n m < ∑ x ∈ Icc 1 n, W n x := by
  rcases lt_or_ge n 100 with h | h
  · exact cert_small n h hn hM
  · exact cert_large n h

/-- **Theorem LB (rational form).** Every IRDCS of `[1, n]` with `n ≥ 1` has a modulus `m` with
`120 m ≤ 31 (n + 1) + 260`; that is, its minimum modulus is at most `(31/120)(n + 1) + 13/6`. -/
theorem mainLB (n : ℕ) (hn : 1 ≤ n) (L : List Cls) (hL : IsCover n L) :
    ∃ c ∈ L, 120 * c.2 ≤ 31 * (n + 1) + 260 := by
  by_contra hcon
  push_neg at hcon
  have hM : ∀ c ∈ L, thr n ≤ c.2 := fun c hc => (thr_spec n c.2).2 (hcon c hc)
  -- the class containing 1 has modulus ≤ n - 1, so `thr n + 1 ≤ n`
  have h1 := hL.exact 1 le_rfl hn
  have hne : ∃ c ∈ L, mem 1 c = true := by
    unfold count at h1
    by_contra hno
    push_neg at hno
    rw [List.countP_eq_zero.2 (fun c hc => by simpa using hno c hc)] at h1
    exact absurd h1 (by decide)
  obtain ⟨c, hc, _⟩ := hne
  have hthr : thr n + 1 ≤ n := by
    have := hL.hits c hc; have := hL.norm c hc; have := hM c hc; omega
  exact absurd (sum_W_le n L hL hM) (not_le.2 (cert n hn hthr))

end P05.LB
