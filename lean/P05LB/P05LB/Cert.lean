/-
The certificate inequality `∑_{m=M}^{n-1} Z m < ∑_{x=1}^{n} W x` for every `n ≥ 1` with `thr n + 1 ≤ n`.
`n < 100`: kernel evaluation (`decide`).  `n ≥ 100`: closed forms, a telescoping bound and `nlinarith`.
-/
import P05LB.Basic

namespace P05.LB

open Finset

/-! ## Small `n`: kernel evaluation -/

set_option maxRecDepth 100000 in
theorem cert_small : ∀ n < 100, 1 ≤ n → thr n + 1 ≤ n →
    ∑ m ∈ Icc (thr n) (n - 1), Z n m < ∑ x ∈ Icc 1 n, W n x := by
  decide

/-! ## Sum identities -/

/-- Arithmetic progressions. -/
theorem ap_sum (α β : ℤ) (k : ℕ) :
    2 * ∑ i ∈ range k, (α + β * i) = 2 * k * α + β * k * (k - 1) := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [sum_range_succ, mul_add, ih]; push_cast; ring

/-- Telescoping bound for the positive part of a decreasing progression of step 12. -/
theorem tele (t : ℤ) (k : ℕ) :
    96 * ∑ i ∈ range k, max 0 (t - 12 * i) ≤ (max 0 (2 * t + 12)) ^ 2 := by
  set H : ℕ → ℤ := fun i => (max 0 (2 * (t - 12 * i) + 12)) ^ 2 with hH
  have step : ∀ i : ℕ, 96 * max 0 (t - 12 * i) ≤ H i - H (i + 1) := by
    intro i
    simp only [hH]
    push_cast
    set u : ℤ := 2 * (t - 12 * i) + 12 with hu
    have e : 2 * (t - 12 * ((i : ℤ) + 1)) + 12 = u - 24 := by rw [hu]; ring
    rw [e]
    rcases le_or_gt u 0 with h0 | h0
    · rw [max_eq_left h0, max_eq_left (by linarith), max_eq_left (by linarith)]; simp
    rcases le_or_gt u 24 with h1 | h1
    · rw [max_eq_right h0.le, max_eq_left (by linarith : u - 24 ≤ 0)]
      rcases le_or_gt (t - 12 * (i : ℤ)) 0 with h2 | h2
      · rw [max_eq_left h2]; nlinarith [sq_nonneg u]
      · rw [max_eq_right h2.le]; nlinarith
    · rw [max_eq_right h0.le, max_eq_right (by linarith : (0 : ℤ) ≤ u - 24),
        max_eq_right (by linarith : (0 : ℤ) ≤ t - 12 * i)]
      nlinarith
  calc 96 * ∑ i ∈ range k, max 0 (t - 12 * i)
      = ∑ i ∈ range k, 96 * max 0 (t - 12 * i) := by rw [mul_sum]
    _ ≤ ∑ i ∈ range k, (H i - H (i + 1)) := sum_le_sum (fun i _ => step i)
    _ = H 0 - H k := by rw [sum_range_sub']
    _ ≤ H 0 := by have : 0 ≤ H k := by simp only [hH]; positivity
                  linarith
    _ = (max 0 (2 * t + 12)) ^ 2 := by simp [hH]

/-- `∑_{x=1}^{N-1} min(x, N − x, k) = k (N − k)` for `2k + 2 ≤ N`. -/
theorem sum_tent (N k : ℕ) (hk : 2 * k + 2 ≤ N) :
    ∑ x ∈ Ico 1 N, min (min (x : ℤ) ((N : ℤ) - x)) (k : ℤ) = k * ((N : ℤ) - k) := by
  rw [← sum_Ico_consecutive _ (show 1 ≤ k + 1 by omega) (show k + 1 ≤ N by omega),
    ← sum_Ico_consecutive _ (show k + 1 ≤ N - k by omega) (show N - k ≤ N by omega)]
  have h1 : ∑ x ∈ Ico 1 (k + 1), min (min (x : ℤ) ((N : ℤ) - x)) (k : ℤ)
      = ∑ x ∈ Ico 1 (k + 1), (x : ℤ) := by
    apply sum_congr rfl; intro x hx; rw [mem_Ico] at hx
    rw [min_eq_left (show (x : ℤ) ≤ (N : ℤ) - x by omega), min_eq_left (show (x : ℤ) ≤ k by omega)]
  have h2 : ∑ x ∈ Ico (k + 1) (N - k), min (min (x : ℤ) ((N : ℤ) - x)) (k : ℤ)
      = ∑ x ∈ Ico (k + 1) (N - k), (k : ℤ) := by
    apply sum_congr rfl; intro x hx; rw [mem_Ico] at hx
    rw [min_eq_right (by apply le_min <;> omega)]
  have h3 : ∑ x ∈ Ico (N - k) N, min (min (x : ℤ) ((N : ℤ) - x)) (k : ℤ)
      = ∑ x ∈ Ico (N - k) N, ((N : ℤ) - x) := by
    apply sum_congr rfl; intro x hx; rw [mem_Ico] at hx
    rw [min_eq_right (show (N : ℤ) - x ≤ x by omega), min_eq_left (show (N : ℤ) - x ≤ k by omega)]
  rw [h1, h2, h3, sum_Ico_eq_sum_range, sum_Ico_eq_sum_range, sum_Ico_eq_sum_range,
    show k + 1 - 1 = k by omega, show N - (N - k) = k by omega]
  have hc : ((N - k : ℕ) : ℤ) = (N : ℤ) - k := by rw [Nat.cast_sub (show k ≤ N by omega)]
  have hc2 : ((N - k - (k + 1) : ℕ) : ℤ) = (N : ℤ) - 2 * k - 1 := by
    rw [Nat.cast_sub (show k + 1 ≤ N - k by omega), hc]; push_cast; ring
  have a1 := ap_sum 1 1 k
  have a3 := ap_sum (k : ℤ) (-1) k
  have e1 : ∑ i ∈ range k, ((1 + i : ℕ) : ℤ) = ∑ i ∈ range k, (1 + 1 * (i : ℤ)) := by
    apply sum_congr rfl; intro i _; push_cast; ring
  have e3 : ∑ i ∈ range k, ((N : ℤ) - ((N - k + i : ℕ) : ℤ))
      = ∑ i ∈ range k, ((k : ℤ) + (-1) * (i : ℤ)) := by
    apply sum_congr rfl; intro i _; push_cast [Nat.cast_add, hc]; ring
  simp only [sum_const, card_range, nsmul_eq_mul]
  rw [e1, e3, hc2]
  linarith

/-! ## Large `n` -/

theorem regime (n : ℕ) (hn : 100 ≤ n) :
    31 * ((n : ℤ) + 1) + 261 ≤ 120 * (thr n : ℤ) ∧ 120 * (thr n : ℤ) ≤ 31 * ((n : ℤ) + 1) + 380 ∧
    Kp n = (2 * ((n : ℤ) + 1) + 3 * (thr n : ℤ)) / 6 := by
  have h1 : 31 * (n + 1) + 261 ≤ 120 * thr n := by unfold thr; omega
  have h2 : 120 * thr n ≤ 31 * (n + 1) + 380 := by unfold thr; omega
  refine ⟨by exact_mod_cast h1, by exact_mod_cast h2, ?_⟩
  unfold Kp
  apply min_eq_left
  have : 3 * (thr n : ℤ) + 6 ≤ (n : ℤ) + 1 := by omega
  omega

theorem final_ineq' (N M K m0 : ℤ) (hN : 101 ≤ N) (hM1 : 31 * N + 261 ≤ 120 * M) (hM2 : 120 * M ≤ 31 * N + 380)
    (hK1 : 6 * K ≤ 2 * N + 3 * M) (hK2 : 2 * N + 3 * M ≤ 6 * K + 5)
    (hm1 : N ≤ 3 * m0) (hm2 : 3 * m0 ≤ N + 2) (X : ℤ)
    (hX : X ≤ (max 0 (2 * (12 * (K - m0) - (4 * N - 9 * M)) + 12)) ^ 2) :
    48 * (2 * (m0 - M) * (12 * (N - 2 * M + K) - 3 * (4 * N - 9 * M)) - 24 * (m0 - M) * (m0 - M - 1))
      + (2 * (12 * (N - m0) - 2 * (4 * N - 9 * M)) + 12) ^ 2 + X
      < 96 * (12 * K * (N - K) - (N - 1) * (4 * N - 9 * M)) := by
  rcases le_or_gt (2 * (12 * (K - m0) - (4 * N - 9 * M)) + 12) 0 with h | h
  · rw [max_eq_left h] at hX
    nlinarith [mul_nonneg (sub_nonneg.2 hM1) (sub_nonneg.2 hM2), mul_nonneg (sub_nonneg.2 hK1) (sub_nonneg.2 hK2),
      mul_nonneg (sub_nonneg.2 hm1) (sub_nonneg.2 hm2), mul_nonneg (sub_nonneg.2 hM1) (sub_nonneg.2 hK1),
      mul_nonneg (sub_nonneg.2 hM1) (sub_nonneg.2 hm1), mul_nonneg (sub_nonneg.2 hK1) (sub_nonneg.2 hm1),
      mul_nonneg (sub_nonneg.2 hM2) (sub_nonneg.2 hK2), mul_nonneg (sub_nonneg.2 hM2) (sub_nonneg.2 hm2),
      mul_nonneg (sub_nonneg.2 hK2) (sub_nonneg.2 hm2), mul_nonneg (sub_nonneg.2 hM1) (sub_nonneg.2 hK2),
      mul_nonneg (sub_nonneg.2 hM1) (sub_nonneg.2 hm2), mul_nonneg (sub_nonneg.2 hK1) (sub_nonneg.2 hm2),
      mul_nonneg (sub_nonneg.2 hM2) (sub_nonneg.2 hK1), mul_nonneg (sub_nonneg.2 hM2) (sub_nonneg.2 hm1),
      mul_nonneg (sub_nonneg.2 hK2) (sub_nonneg.2 hm1), mul_nonneg (sub_nonneg.2 hN) (sub_nonneg.2 hM1)]
  · rw [max_eq_right h.le] at hX
    nlinarith [mul_nonneg (sub_nonneg.2 hM1) (sub_nonneg.2 hM2), mul_nonneg (sub_nonneg.2 hK1) (sub_nonneg.2 hK2),
      mul_nonneg (sub_nonneg.2 hm1) (sub_nonneg.2 hm2), mul_nonneg (sub_nonneg.2 hM1) (sub_nonneg.2 hK1),
      mul_nonneg (sub_nonneg.2 hM1) (sub_nonneg.2 hm1), mul_nonneg (sub_nonneg.2 hK1) (sub_nonneg.2 hm1),
      mul_nonneg (sub_nonneg.2 hM2) (sub_nonneg.2 hK2), mul_nonneg (sub_nonneg.2 hM2) (sub_nonneg.2 hm2),
      mul_nonneg (sub_nonneg.2 hK2) (sub_nonneg.2 hm2), mul_nonneg (sub_nonneg.2 hM1) (sub_nonneg.2 hK2),
      mul_nonneg (sub_nonneg.2 hM1) (sub_nonneg.2 hm2), mul_nonneg (sub_nonneg.2 hK1) (sub_nonneg.2 hm2),
      mul_nonneg (sub_nonneg.2 hM2) (sub_nonneg.2 hK1), mul_nonneg (sub_nonneg.2 hM2) (sub_nonneg.2 hm1),
      mul_nonneg (sub_nonneg.2 hK2) (sub_nonneg.2 hm1), mul_nonneg (sub_nonneg.2 hN) (sub_nonneg.2 hM1), h]

theorem cert_large (n : ℕ) (hn : 100 ≤ n) :
    ∑ m ∈ Icc (thr n) (n - 1), Z n m < ∑ x ∈ Icc 1 n, W n x := by
  obtain ⟨hM1, hM2, hK⟩ := regime n hn
  set M := thr n with hMdef
  set m0 := (n + 3) / 3 with hm0
  have hMm0 : M ≤ m0 := by omega
  have hm0n : m0 ≤ n := by omega
  -- integer names
  set Ni : ℤ := (n : ℤ) + 1 with hNi
  set Ki : ℤ := Kp n with hKi
  have hK1 : 6 * Ki ≤ 2 * Ni + 3 * M := by omega
  have hK2 : 2 * Ni + 3 * M ≤ 6 * Ki + 5 := by omega
  have hm1 : Ni ≤ 3 * (m0 : ℤ) := by omega
  have hm2 : 3 * (m0 : ℤ) ≤ Ni + 2 := by omega
  -- left-hand side: the total weight
  have hKnat : Ki = (Ki.toNat : ℤ) := by rw [Int.toNat_of_nonneg (by omega)]
  have hW : ∑ x ∈ Icc 1 n, W n x = 12 * (Ki * (Ni - Ki)) - n * Rp n := by
    have ht := sum_tent (n + 1) Ki.toNat (by omega)
    rw [← hKnat] at ht
    have hIcc : Icc 1 n = Ico 1 (n + 1) := by ext x; simp only [mem_Icc, mem_Ico]; omega
    unfold W
    rw [sum_sub_distrib, ← mul_sum, hIcc]
    unfold G
    rw [← hKi]
    push_cast at ht
    rw [ht]
    simp only [sum_const, Nat.card_Ico, nsmul_eq_mul]
    push_cast; ring
  -- right-hand side: split at m0 = ⌈N/3⌉
  have hIcc2 : Icc M (n - 1) = Ico M n := by
    ext x; simp only [mem_Icc, mem_Ico]; omega
  rw [hIcc2, ← sum_Ico_consecutive _ hMm0 hm0n]
  -- lower part: Z ≤ Tb
  have hlow : ∑ m ∈ Ico M m0, Z n m ≤ ∑ m ∈ Ico M m0, Tb n m := by
    apply sum_le_sum
    intro m hm
    rw [mem_Ico] at hm
    have hT0 : 0 ≤ Tb n m := by unfold Tb Rp; rw [← hKi]; omega
    have hTQ : Qb n m ≤ Tb n m := by unfold Tb Qb Rp; rw [← hKi]; omega
    unfold Z
    rw [if_neg (by omega)]
    apply max_le hT0
    apply max_le (by simp [hT0])
    apply max_le
    · split_ifs <;> simp [hT0]
    · split_ifs <;> simp [hT0, hTQ]
  have hlowsum : 2 * ∑ m ∈ Ico M m0, Tb n m
      = 2 * (m0 - M : ℕ) * Tb n M + (-24) * (m0 - M : ℕ) * ((m0 - M : ℕ) - 1) := by
    rw [sum_Ico_eq_sum_range, ← ap_sum]
    congr 1; apply sum_congr rfl; intro i _
    unfold Tb; push_cast; ring
  -- upper part: Z ≤ (Pb)⁺ + (Tb − Pb)⁺
  have hup : ∑ m ∈ Ico m0 n, Z n m ≤ ∑ i ∈ range (n - m0),
      (max 0 (Pb n m0 - 12 * i) + max 0 ((Tb n m0 - Pb n m0) - 12 * i)) := by
    rw [sum_Ico_eq_sum_range]
    apply sum_le_sum
    intro i _
    have eP : Pb n (m0 + i) = Pb n m0 - 12 * i := by unfold Pb; push_cast; ring
    have eT : Tb n (m0 + i) - Pb n (m0 + i) = (Tb n m0 - Pb n m0) - 12 * i := by
      unfold Pb Tb; push_cast; ring
    rw [← eP, ← eT]
    have a1 : 0 ≤ max 0 (Pb n (m0 + i)) := le_max_left _ _
    have a2 : Pb n (m0 + i) ≤ max 0 (Pb n (m0 + i)) := le_max_right _ _
    have a3 : 0 ≤ max 0 (Tb n (m0 + i) - Pb n (m0 + i)) := le_max_left _ _
    have a4 : Tb n (m0 + i) - Pb n (m0 + i) ≤ max 0 (Tb n (m0 + i) - Pb n (m0 + i)) := le_max_right _ _
    unfold Z
    rw [if_neg (show ¬ (3 * (m0 + i) + 1 ≤ n) by omega)]
    apply max_le (by linarith)
    apply max_le
    · split_ifs <;> linarith
    · apply max_le
      · split_ifs <;> linarith
      · linarith
  have hupsum := tele (Pb n m0) (n - m0)
  have hupsum2 := tele (Tb n m0 - Pb n m0) (n - m0)
  rw [sum_add_distrib] at hup
  have hPpos : 0 ≤ 2 * Pb n m0 + 12 := by unfold Pb Rp; omega
  rw [max_eq_right hPpos] at hupsum
  -- the final inequality
  have eTP : Tb n m0 - Pb n m0 = 12 * (Ki - m0) - (4 * Ni - 9 * M) := by
    unfold Tb Pb Rp; rw [← hKi]; ring
  have hfin := final_ineq' Ni M Ki m0 (by omega) hM1 hM2 hK1 hK2 hm1 hm2
    ((max 0 (2 * (Tb n m0 - Pb n m0) + 12)) ^ 2) (by rw [eTP])
  have hm0M : ((m0 - M : ℕ) : ℤ) = (m0 : ℤ) - M := by rw [Nat.cast_sub hMm0]
  rw [hm0M] at hlowsum
  have eTM : Tb n M = 12 * (Ni - 2 * M + Ki) - 3 * (4 * Ni - 9 * M) := by
    unfold Tb Rp; rw [← hKi]
  have ePm : Pb n m0 = 12 * (Ni - m0) - 2 * (4 * Ni - 9 * M) := by unfold Pb Rp; ring
  have eR : Rp n = 4 * Ni - 9 * M := by unfold Rp; ring
  rw [eTM] at hlowsum
  have hsq : (2 * Pb n m0 + 12) ^ 2 = (2 * (12 * (Ni - m0) - 2 * (4 * Ni - 9 * M)) + 12) ^ 2 := by
    rw [ePm]
  rw [hW, eR]
  have hn' : (n : ℤ) = Ni - 1 := by omega
  rw [hn']
  linarith [hlow, hlowsum, hup, hupsum, hupsum2, hfin, hsq]

end P05.LB
