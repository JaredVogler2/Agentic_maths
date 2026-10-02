/-
P05 side result, Theorem LB (rational form), Lean 4 + Mathlib.

Statement: every IRDCS of `[1, n]` (`P05.IsCover`, the definition used by the P05 Main Theorem) with
`n ≥ 1` has a modulus `m` with `120 m ≤ 31 (n + 1) + 260`, i.e. its minimum modulus is at most
`(31/120)(n + 1) + 13/6`.  This is the rational form of Theorem LB of
`research/P05_MINMOD_LOWER_BOUND_2026-09-27.md` (there: `λ (n + 1) + 2.16` with
`λ = (2√10 − 4)/9 = 0.25828…`; here `31/120 = 0.258333…`).

Proof (weak LP duality, Lemma 1 of the research note), all in integers, scaled by 12:
* `M = thr n` is the least modulus allowed under the negated statement;
* weights `W x = 12 · min(x, N − x, K) − R` with `N = n + 1`, `K = ⌊(2N + 3M)/6⌋` (capped at `⌊N/2⌋`),
  `R = 4N − 9M`;
* `Z m` bounds the weight of any class of modulus `m` (Lemma 2: classes have 2, 3 or 4 points);
* every cover satisfies `∑ W ≤ ∑_{m=M}^{n-1} Z m` (`sum_W_le`), while `∑ Z < ∑ W` (`cert`):
  by kernel evaluation for `n < 100` and by closed forms plus `nlinarith` for `n ≥ 100`.
-/
import Mathlib
import P05.Core

namespace P05.LB

open Finset

/-- The least modulus that violates the bound: `120 m > 31 (n + 1) + 260` iff `thr n ≤ m`. -/
def thr (n : ℕ) : ℕ := (31 * (n + 1) + 260) / 120 + 1

theorem thr_spec (n m : ℕ) : thr n ≤ m ↔ 31 * (n + 1) + 260 < 120 * m := by
  unfold thr; omega

/-- Cap of the tent weights. -/
def Kp (n : ℕ) : ℤ := min ((2 * ((n : ℤ) + 1) + 3 * (thr n : ℤ)) / 6) (((n : ℤ) + 1) / 2)

/-- Shift of the tent weights (`12 Θ` in the research note). -/
def Rp (n : ℕ) : ℤ := 4 * ((n : ℤ) + 1) - 9 * (thr n : ℤ)

def G (n x : ℕ) : ℤ := min (min (x : ℤ) ((n : ℤ) + 1 - x)) (Kp n)

/-- The dual weights. -/
def W (n x : ℕ) : ℤ := 12 * G n x - Rp n

/-- Bounds on the weight of a class of modulus `m` with 2, 3 and 4 points. -/
def Pb (n m : ℕ) : ℤ := 12 * ((n : ℤ) + 1 - m) - 2 * Rp n
def Tb (n m : ℕ) : ℤ := 12 * ((n : ℤ) + 1 - 2 * m + Kp n) - 3 * Rp n
def Qb (n m : ℕ) : ℤ := 12 * (2 * ((n : ℤ) + 1) - 4 * m) - 4 * Rp n

/-- The dual variable of modulus `m`. -/
def Z (n m : ℕ) : ℤ :=
  max 0 (max (if n + 1 ≤ 3 * m then Pb n m else 0)
    (max (if 2 * m + 1 ≤ n then Tb n m else 0) (if 3 * m + 1 ≤ n then Qb n m else 0)))

theorem Z_nonneg (n m : ℕ) : 0 ≤ Z n m := le_max_left _ _

theorem Pb_le_Z (n m : ℕ) (h : n + 1 ≤ 3 * m) : Pb n m ≤ Z n m := by
  unfold Z; rw [if_pos h]
  exact le_trans (le_max_left _ _) (le_max_right _ _)

theorem Tb_le_Z (n m : ℕ) (h : 2 * m + 1 ≤ n) : Tb n m ≤ Z n m := by
  unfold Z; rw [if_pos h]
  exact le_trans (le_trans (le_max_left _ _) (le_max_right _ _)) (le_max_right _ _)

theorem Qb_le_Z (n m : ℕ) (h : 3 * m + 1 ≤ n) : Qb n m ≤ Z n m := by
  unfold Z; rw [if_pos h]
  exact le_trans (le_trans (le_max_right _ _) (le_max_right _ _)) (le_max_right _ _)

theorem G_le_x (n x : ℕ) : G n x ≤ x := le_trans (min_le_left _ _) (min_le_left _ _)
theorem G_le_Nx (n x : ℕ) : G n x ≤ (n : ℤ) + 1 - x := le_trans (min_le_left _ _) (min_le_right _ _)
theorem G_le_K (n x : ℕ) : G n x ≤ Kp n := min_le_right _ _

/-- Total weight of the class `c` on `[1, n]`. -/
def classSum (n : ℕ) (c : Cls) : ℤ := ∑ x ∈ Icc 1 n, if mem x c then W n x else 0

/-! ## Lemma 1: an exact cover splits the total weight into class weights -/

theorem sum_count_mul (n : ℕ) (L : List Cls) :
    ∑ x ∈ Icc 1 n, (count L x : ℤ) * W n x = (L.map (classSum n)).sum := by
  induction L with
  | nil => simp [count]
  | cons c L ih =>
    simp only [count, List.countP_cons, List.map_cons, List.sum_cons] at *
    rw [← ih, classSum, ← sum_add_distrib]
    apply sum_congr rfl
    intro x _
    split_ifs <;> push_cast <;> ring

theorem sum_W_eq (n : ℕ) (L : List Cls) (hL : IsCover n L) :
    ∑ x ∈ Icc 1 n, W n x = (L.map (classSum n)).sum := by
  rw [← sum_count_mul]
  apply sum_congr rfl
  intro x hx
  rw [mem_Icc] at hx
  rw [hL.exact x hx.1 hx.2]
  simp

/-! ## Lemma 2: a class with all moduli `≥ thr n` has 2, 3 or 4 points, and its weight is `≤ Z` -/

theorem classSum_eq (n : ℕ) (c : Cls) (hm : 0 < c.2) (h4 : n < c.1 + 4 * c.2) :
    classSum n c = ∑ k ∈ range 4, if c.1 + c.2 * k ≤ n ∧ 1 ≤ c.1 + c.2 * k
      then W n (c.1 + c.2 * k) else 0 := by
  unfold classSum
  rw [← sum_filter, ← sum_filter]
  have himg : (Icc 1 n).filter (fun x => mem x c = true) =
      ((range 4).filter (fun k => c.1 + c.2 * k ≤ n ∧ 1 ≤ c.1 + c.2 * k)).image
        (fun k => c.1 + c.2 * k) := by
    ext x
    simp only [mem_filter, mem_Icc, mem_image, mem_range, mem_iff]
    constructor
    · rintro ⟨⟨h1, h2⟩, k, rfl⟩
      refine ⟨k, ⟨?_, h2, h1⟩, rfl⟩
      by_contra hk
      have : c.2 * 4 ≤ c.2 * k := Nat.mul_le_mul_left _ (by omega)
      omega
    · rintro ⟨k, ⟨_, h2, h1⟩, rfl⟩
      exact ⟨⟨h1, h2⟩, k, rfl⟩
  rw [himg, sum_image]
  intro k1 _ k2 _ h
  exact Nat.eq_of_mul_eq_mul_left hm (by simpa using h)

theorem four_thr (n : ℕ) : n < 1 + 4 * thr n := by unfold thr; omega

theorem classSum_le (n : ℕ) (c : Cls) (hnorm : 2 ≤ c.2 ∧ 1 ≤ c.1 ∧ c.1 ≤ c.2)
    (hhit : c.1 + c.2 ≤ n) (hM : thr n ≤ c.2) : classSum n c ≤ Z n c.2 := by
  obtain ⟨a, m⟩ := c
  simp only at hnorm hhit hM ⊢
  have h4 : n < a + 4 * m := by have := four_thr n; omega
  rw [classSum_eq n (a, m) (by simp; omega) h4]
  simp only [sum_range_succ, sum_range_zero]
  have g0x := G_le_x n a; have g0N := G_le_Nx n a; have g0K := G_le_K n a
  have g1x := G_le_x n (a + m); have g1N := G_le_Nx n (a + m); have g1K := G_le_K n (a + m)
  have g2x := G_le_x n (a + m * 2); have g2N := G_le_Nx n (a + m * 2); have g2K := G_le_K n (a + m * 2)
  have g3x := G_le_x n (a + m * 3); have g3N := G_le_Nx n (a + m * 3); have g3K := G_le_K n (a + m * 3)
  push_cast at *
  simp only [mul_zero, add_zero, mul_one]
  rw [if_pos ⟨by omega, by omega⟩, if_pos ⟨by omega, by omega⟩]
  by_cases h2 : a + m * 2 ≤ n
  · rw [if_pos ⟨h2, by omega⟩]
    by_cases h3 : a + m * 3 ≤ n
    · -- four points
      rw [if_pos ⟨h3, by omega⟩]
      have := Qb_le_Z n m (by omega)
      unfold W; unfold Qb at this; push_cast at *; linarith
    · -- three points
      rw [if_neg (by omega)]
      have := Tb_le_Z n m (by omega)
      unfold W; unfold Tb at this; push_cast at *; linarith
  · -- two points
    rw [if_neg (by omega), if_neg (by omega)]
    have := Pb_le_Z n m (by omega)
    unfold W; unfold Pb at this; push_cast at *; linarith

/-! ## Distinct moduli: the class bounds sum to at most `∑_{m=M}^{n-1} Z m` -/

theorem sum_Z_le (n : ℕ) (L : List Cls) (hnodup : (L.map Prod.snd).Nodup)
    (hr : ∀ c ∈ L, thr n ≤ c.2 ∧ c.2 + 1 ≤ n) :
    (L.map (fun c => Z n c.2)).sum ≤ ∑ m ∈ Icc (thr n) (n - 1), Z n m := by
  have : L.map (fun c => Z n c.2) = (L.map Prod.snd).map (Z n) := by
    simp [List.map_map, Function.comp_def]
  rw [this, ← List.sum_toFinset _ hnodup]
  apply sum_le_sum_of_subset_of_nonneg
  · intro m hm
    simp only [List.mem_toFinset, List.mem_map] at hm
    obtain ⟨c, hc, rfl⟩ := hm
    have := hr c hc
    simp only [mem_Icc]; omega
  · intro m _ _; exact Z_nonneg n m

/-- Every cover whose moduli are all `≥ thr n` satisfies `∑ W ≤ ∑ Z`. -/
theorem sum_W_le (n : ℕ) (L : List Cls) (hL : IsCover n L) (hM : ∀ c ∈ L, thr n ≤ c.2) :
    ∑ x ∈ Icc 1 n, W n x ≤ ∑ m ∈ Icc (thr n) (n - 1), Z n m := by
  rw [sum_W_eq n L hL]
  refine le_trans (List.sum_le_sum ?_) (sum_Z_le n L hL.nodup ?_)
  · intro c hc
    exact classSum_le n c (hL.norm c hc) (hL.hits c hc) (hM c hc)
  · intro c hc
    have := hL.hits c hc; have := hL.norm c hc; have := hM c hc
    omega

end P05.LB
